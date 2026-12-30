#!/usr/bin/env python3
"""Hook PreToolUse de la capa firmware: pide confirmación antes de editar archivos generados.

Un archivo generado se pierde al regenerar: lo correcto es cambiar su fuente.
Este hook no bloquea (a veces editar `sdkconfig` a mano es legítimo); pide
confirmación con el motivo y la fuente que habría que cambiar.

Archivos de STM32CubeMX (los que tienen bloques `USER CODE BEGIN … END`): la
edición se simula en memoria (respetando `replace_all` y el orden de MultiEdit)
y se compara todo lo que queda **fuera** de los bloques antes y después. Si solo
cambia el contenido de los bloques, no pregunta.

Cubre Edit, Write, MultiEdit y NotebookEdit, y en Bash las formas comunes de
escribir un archivo: `>`, `>>`, `tee`, `sed -i`, `perl -i`, `cp`, `mv`,
`install`, `truncate`, `patch` y `dd of=`, también dentro de `bash -c "..."`.
En Bash no pregunta por las carpetas de compilación: guardar ahí un log o copiar
un binario es normal. Tampoco por borrar, que es parte de regenerar, ni por escribir fuera del
proyecto y de la carpeta actual.

Límite conocido: analiza el texto del comando. No ve lo que escribe un script,
`python -c`, `find -exec`, `xargs` ni una ruta guardada en una variable.

Si la entrada no es válida, no dice nada y sale con 0: un error del hook no
debe trabar el trabajo. Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

HERRAMIENTAS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
_HAL = re.compile(r"^(STM32\w*_HAL_Driver|CMSIS)$", re.IGNORECASE)
_BUILD = re.compile(r"^(build|\.pio|cmake-build-.*|build[-_].*)$")
_MARCA = re.compile(r"USER CODE (BEGIN|END)\b[^\n]*")


def _relativa(ruta: str, base: str | None) -> list[str]:
    """Partes de la ruta real, relativas al proyecto si está dentro de él."""
    real = os.path.realpath(ruta)
    if base:
        base = os.path.realpath(base)
        if real == base or real.startswith(base + os.sep):
            real = os.path.relpath(real, base)
    return [p for p in real.split(os.sep) if p]


def motivo_por_ruta(ruta: str, base: str | None = None, con_build: bool = True) -> str | None:
    """Motivo para pedir confirmación según la ruta, o None. `con_build`: si cuentan las carpetas de compilación."""
    partes = _relativa(ruta, base)
    nombre = partes[-1] if partes else ""
    carpetas = partes[:-1]
    if nombre == "sdkconfig":
        return "`sdkconfig` lo genera menuconfig; cámbialo con `idf.py menuconfig` o en `sdkconfig.defaults`"
    if nombre == "dependencies.lock":
        return "`dependencies.lock` lo escribe el gestor de componentes de ESP-IDF"
    if nombre.endswith(".ioc"):
        return f"`{nombre}` es el proyecto de STM32CubeMX; se edita con CubeMX, que regenera el código"
    if nombre.endswith((".pb.c", ".pb.h", ".pb-c.c", ".pb-c.h", ".pb.cc")):
        return f"`{nombre}` lo genera protobuf/nanopb; cambia el `.proto` o el `.options` y regenera"
    if re.match(r"^startup_stm32\w*\.s$", nombre, re.IGNORECASE) or re.search(r"_(FLASH|RAM)\.ld$", nombre):
        return f"`{nombre}` lo genera STM32CubeMX/CubeIDE (arranque o linker script); cambiarlo requiere OK y se pierde al regenerar"
    if "managed_components" in carpetas:
        return "`managed_components/` lo descarga el gestor de componentes de ESP-IDF; no se edita"
    if "Drivers" in carpetas and any(_HAL.match(c) for c in carpetas):
        return "es código del fabricante (HAL/CMSIS); un parche se propone y se documenta aparte"
    if "Middlewares" in carpetas and any(c in {"Third_Party", "ST"} for c in carpetas):
        return "es middleware que agrega CubeMX (FreeRTOS, USB de ST…); un parche se propone y se documenta aparte"
    if con_build and any(_BUILD.match(c) for c in carpetas):
        return "está en una carpeta de compilación; se regenera en cada build"
    return None


def esqueleto(texto: str) -> str:
    """El texto sin el contenido de los bloques USER CODE (los marcadores se conservan).

    Solo cuenta como bloque un BEGIN seguido directamente de un END. Un BEGIN sin
    cerrar no vuelve editable el código generado que le sigue.
    """
    marcas = list(_MARCA.finditer(texto))
    partes, posicion, i = [], 0, 0
    while i < len(marcas):
        inicio = marcas[i]
        fin = marcas[i + 1] if i + 1 < len(marcas) else None
        if inicio.group(1) == "BEGIN" and fin is not None and fin.group(1) == "END":
            partes.append(texto[posicion : inicio.end()])
            partes.append(texto[fin.start() : fin.end()])
            posicion = fin.end()
            i += 2
        else:
            i += 1
    partes.append(texto[posicion:])
    return "\u0000".join(partes)


def _aplicar(texto: str, edicion: dict) -> str | None:
    """Simula una edición de Claude Code. None si no se puede aplicar (Claude Code la rechazará)."""
    viejo, nuevo = edicion.get("old_string"), edicion.get("new_string", "")
    if not isinstance(viejo, str) or not viejo or not isinstance(nuevo, str) or viejo not in texto:
        return None
    return texto.replace(viejo, nuevo) if edicion.get("replace_all") is True else texto.replace(viejo, nuevo, 1)


def motivo_cubemx(ruta: str, herramienta: str, entrada: dict) -> str | None:
    """En archivos de CubeMX, pregunta solo si la edición cambia algo fuera de los bloques USER CODE."""
    texto = _texto_cubemx(ruta)
    if texto is None:
        return None
    if herramienta == "Write":
        despues = entrada.get("content")
        if not isinstance(despues, str):
            return None
    else:
        ediciones = entrada.get("edits") if herramienta == "MultiEdit" else [entrada]
        if not isinstance(ediciones, list):
            return None
        despues = texto
        for edicion in ediciones:
            despues = _aplicar(despues, edicion) if isinstance(edicion, dict) else None
            if despues is None:
                return None
    if esqueleto(despues) == esqueleto(texto):
        return None
    return f"`{os.path.basename(ruta)}` lo genera STM32CubeMX y esta edición cambia algo fuera de los bloques USER CODE, que se pierde al regenerar"


# ---------------------------------------------------------------------------
# Bash: qué archivos escribe un comando

_PUNTUACION = "();<>|&\n"
_SEPARADORES = set("();|&\n")
_SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "eval"}
_HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_]\w*)\1")
_PROFUNDIDAD_MAX = 4
_MAX_CODIGO = 5 * 1024 * 1024
# `<`, `>` y demás entre comillas son texto: se cambian por caracteres de uso privado mientras se separa.
_OCULTAR = {ord(c): chr(0xE000 + i) for i, c in enumerate(_PUNTUACION)}
_MOSTRAR = {0xE000 + i: c for i, c in enumerate(_PUNTUACION)}
# Lo citado o, fuera de comillas, un comentario hasta el fin de la línea (puede traer un apóstrofo suelto).
_CITADO = re.compile(r"\\.|'[^']*'|\"(?:\\.|[^\"\\])*\"|(?<![^\s;&|()])#[^\n]*", re.S)


def _sin_heredocs(comando: str) -> str:
    """Quita el cuerpo de los heredocs, que es texto, salvo el que recibe una shell (`bash <<EOF`)."""
    lineas, salida, i = comando.split("\n"), [], 0
    while i < len(lineas):
        linea = lineas[i]
        salida.append(linea)
        i += 1
        for marca in _HEREDOC.finditer(linea):
            cierre = next((j for j in range(i, len(lineas)) if lineas[j].strip() == marca.group(2)), None)
            if cierre is None:
                continue  # `1 << n` o un heredoc sin cerrar: no hay texto que quitar
            cuerpo = lineas[i:cierre]
            i = cierre + 1
            programa = re.split(r"[;&|(]", linea[: marca.start()])[-1].split()
            if programa and os.path.basename(programa[0]) in _SHELLS:
                salida.extend(cuerpo)
    return "\n".join(salida)


def _tokens(comando: str) -> list[str]:
    texto = _CITADO.sub(lambda m: "" if m.group()[0] == "#" else m.group().translate(_OCULTAR), comando)
    lex = shlex.shlex(texto, posix=True, punctuation_chars=_PUNTUACION)
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def _editados_en_sitio(args: list[str]) -> list[str]:
    """Archivos de `sed -i` o `perl -i`. El primer argumento es el programa, salvo que venga con `-e` o `-f`."""
    if not any(re.match(r"^(-[A-Za-z0-9]*i|--in-place)", a) for a in args):
        return []
    archivos, hay_programa, saltar = [], False, False
    for a in args:
        if saltar:
            saltar = False
        elif re.match(r"^-[A-Za-z0-9]*[ef]$", a) or a in {"--expression", "--file"}:
            hay_programa = saltar = True
        elif a.startswith(("--expression=", "--file=")):
            hay_programa = True
        elif not a.startswith("-"):
            archivos.append(a)
    return archivos if hay_programa else archivos[1:]


def _destinos(programa: str, args: list[str], cwd: str) -> list[str]:
    """Archivos que escribe un programa conocido."""
    rutas = [a for a in args if not a.startswith("-")]
    if programa in {"sed", "perl"}:
        return _editados_en_sitio(args)
    if programa in {"tee", "truncate"}:
        return rutas
    if programa == "patch":
        return rutas[:1]
    if programa == "dd":
        return [a[3:] for a in args if a.startswith("of=")]
    if programa in {"cp", "mv", "install"} and len(rutas) > 1:
        destino = rutas[-1]
        if destino.endswith("/") or os.path.isdir(os.path.join(cwd, destino)):
            return [os.path.join(destino, os.path.basename(r.rstrip("/"))) for r in rutas[:-1]]
        return [destino]
    return []


_SOLO_LEEN = {"grep", "rg", "echo", "printf", "cat", "ls", "man", "git"}
_ESCRIBEN = {"sed", "perl", "tee", "truncate", "patch", "dd", "cp", "mv", "install"}


def escritos_por_bash(comando: str, cwd: str, profundidad: int = 0) -> list[str]:
    """Rutas (absolutas si `cwd` lo es) de los archivos que el comando escribe."""
    try:
        tokens = _tokens(_sin_heredocs(comando))
    except ValueError:  # comillas sin cerrar: Bash tampoco lo ejecuta
        return []
    escritos: list[str] = []
    segmento: list[str] = []
    en_redireccion = None
    for token in [*tokens, "\n"]:
        if token and set(token) <= _SEPARADORES:  # un argumento vacío (`sed -i ''`) no separa
            cwd = _cerrar_segmento(segmento, cwd, escritos, profundidad)
            segmento, en_redireccion = [], None
        elif token and set(token) <= set(_PUNTUACION):
            en_redireccion = token
            if segmento and segmento[-1].isdigit():
                segmento.pop()  # el `2` de `2>&1` no es un argumento
        else:
            texto = token.translate(_MOSTRAR)
            if en_redireccion is None:
                segmento.append(texto)
            elif ">" in en_redireccion:
                escritos.append(os.path.join(cwd, texto))
            en_redireccion = None
    return escritos


def _cerrar_segmento(segmento: list[str], cwd: str, escritos: list[str], profundidad: int) -> str:
    """Agrega a `escritos` lo que escribe un segmento y devuelve la carpeta en la que queda la shell."""
    if len(segmento) == 2 and segmento[0] == "cd":
        return os.path.join(cwd, segmento[1])
    for i, token in enumerate(segmento):
        programa = os.path.basename(token)
        if programa in _SOLO_LEEN:
            break  # `grep patch sdkconfig`: lo que sigue es texto
        if programa in _ESCRIBEN:
            escritos.extend(os.path.join(cwd, r) for r in _destinos(programa, segmento[i + 1 :], cwd))
            break
        if programa in _SHELLS and profundidad < _PROFUNDIDAD_MAX:
            for interno in segmento[i + 1 :]:
                if " " in interno:
                    escritos.extend(escritos_por_bash(interno, cwd, profundidad + 1))
            break
    return cwd


def motivo_bash(comando: str, base: str | None, cwd: str) -> str | None:
    for ruta in escritos_por_bash(comando, cwd):
        try:
            if base and not (_dentro(ruta, base) or _dentro(ruta, cwd)):
                continue  # una copia fuera del proyecto, por ejemplo en /tmp
            motivo = motivo_por_ruta(ruta, base, con_build=False)
            if motivo is None and _texto_cubemx(ruta) is not None:
                motivo = (
                    f"`{os.path.basename(ruta)}` lo genera STM32CubeMX y por Bash no se puede comprobar que el cambio "
                    "quede dentro de los bloques USER CODE; con Edit sí"
                )
        except ValueError:  # un byte nulo en la ruta
            continue
        if motivo:
            return motivo
    return None


def _dentro(ruta: str, carpeta: str) -> bool:
    real = os.path.realpath(carpeta)
    return os.path.commonpath([os.path.realpath(ruta), real]) == real


def _texto_cubemx(ruta: str) -> str | None:
    """El texto del archivo si es de CubeMX. No abre un FIFO, que se quedaría esperando, ni un archivo enorme."""
    try:
        if not os.path.isfile(ruta) or os.path.getsize(ruta) > _MAX_CODIGO:
            return None
        with open(ruta, encoding="utf-8", errors="replace") as f:
            texto = f.read()
    except OSError:
        return None
    return texto if "USER CODE BEGIN" in texto else None


def evaluar(herramienta: str, entrada: dict, base: str | None = None, cwd: str = "") -> str | None:
    if not isinstance(herramienta, str) or not isinstance(entrada, dict):
        return None
    if herramienta == "Bash":
        comando = entrada.get("command")
        return motivo_bash(comando, base, cwd) if isinstance(comando, str) else None
    if herramienta not in HERRAMIENTAS:
        return None
    ruta = entrada.get("notebook_path") if herramienta == "NotebookEdit" else entrada.get("file_path")
    if not isinstance(ruta, str) or not ruta:
        return None
    try:
        motivo = motivo_por_ruta(ruta, base)
        if motivo is None and herramienta != "NotebookEdit":
            motivo = motivo_cubemx(ruta, herramienta, entrada)
    except ValueError:  # por ejemplo, un byte nulo en la ruta
        return None
    return motivo


def main() -> int:
    try:
        datos = json.load(sys.stdin)
    except ValueError:
        return 0
    if not isinstance(datos, dict):
        return 0
    base = os.environ.get("CLAUDE_PROJECT_DIR") or datos.get("cwd")
    cwd = datos.get("cwd")
    motivo = evaluar(
        datos.get("tool_name"),
        datos.get("tool_input"),
        base if isinstance(base, str) else None,
        cwd if isinstance(cwd, str) else "",
    )
    if motivo:
        salida = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": f"El arnés (capa firmware) pide confirmación: {motivo}.",
            }
        }
        print(json.dumps(salida, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
