#!/usr/bin/env python3
"""Hook PreToolUse del arnés: dos cosas que Claude no hace con git en ningún proyecto.

Lee del stdin el JSON que envía Claude Code antes de ejecutar `Bash` y bloquea:

- **`git push` a la rama principal**, con cualquier forma de nombrarla (`main`,
  `HEAD:main`, `+main`, `--delete main`, `--all`, `--mirror`, o sin rama cuando
  la actual es la principal). La principal es la que dice
  `refs/remotes/<remoto>/HEAD`; si no está, `main` y `master`.
- **`git commit` con un `.env` o una llave privada**, contando lo que agregue un
  `git add` del mismo comando, `-a` y las rutas dadas al commit. Un `.env.example`
  o un certificado público no cuentan: de un `.pem` o `.key` se mira el contenido.

Nada más: el resto de git sigue el flujo normal de permisos. Si de verdad hay que
hacerlo, lo ejecuta el responsable a mano.

Límite conocido: analiza el texto del comando. No ve alias de git, scripts ni un
secreto escrito dentro de otro archivo.

Ante cualquier error sale con 0 y no imprime nada: un hook no traba la sesión.
Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from proteger_hardware import _segmentos  # noqa: E402 - el mismo separador de comandos

_SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "eval"}
_PROFUNDIDAD_MAX = 4
# Lo que puede ir antes de `git` sin cambiar qué se ejecuta.
_PREFIJOS = {
    "sudo",
    "env",
    "command",
    "time",
    "nohup",
    "timeout",
    "nice",
    "then",
    "do",
    "else",
    "if",
    "while",
    "!",
    "{",
}
_ASIGNACION = re.compile(r"^[A-Za-z_]\w*=")
_CON_VALOR_GIT = {"-C", "-c", "--git-dir", "--work-tree", "--namespace"}
_CON_VALOR_PUSH = {"-o", "--push-option", "--repo", "--receive-pack", "--exec"}
_CON_VALOR_COMMIT = {"--message", "--file", "--author", "--date", "--template", "--reuse-message", "--reedit-message"}
_CON_VALOR_COMMIT |= {"--fixup", "--squash", "--trailer", "--cleanup"}

_ENV_DE_EJEMPLO = re.compile(r"\.(example|sample|template|dist|defaults?|ejemplo|plantilla)$", re.I)
_LLAVE_POR_NOMBRE = re.compile(r"^id_(rsa|dsa|ecdsa|ed25519)$|\.(p12|pfx|jks|keystore|ppk)$", re.I)
_LLAVE_POR_CONTENIDO = re.compile(r"\.(pem|key)$", re.I)
_MAX_LLAVE = 1024 * 1024


def _git(cwd: str, *args: str) -> str:
    """Salida de una orden de git que solo consulta; vacía si falla."""
    r = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args], cwd=cwd, capture_output=True, text=True, errors="replace", timeout=3
    )
    return r.stdout if r.returncode == 0 else ""


def _sin_redirecciones(args: list[str]) -> list[str]:
    """Quita `> archivo`, `2>&1` y parecidos: no son argumentos del programa."""
    salida, saltar = [], False
    for arg in args:
        if saltar:
            saltar = False
        elif arg and set(arg) <= set("<>&|"):
            saltar = True
            if salida and salida[-1].isdigit():
                salida.pop()
        else:
            salida.append(arg)
    return salida


def _posicionales(args: list[str], con_valor: set[str], cortas: str = "") -> list[str]:
    """Argumentos que no son opciones ni valores de opciones. `cortas`: letras que piden un valor (`-am x`)."""
    salida, saltar, solo_rutas = [], False, False
    for arg in args:
        if saltar:
            saltar = False
        elif solo_rutas or not arg.startswith("-") or arg == "-":
            salida.append(arg)
        elif arg == "--":
            solo_rutas = True
        else:
            saltar = arg in con_valor or (not arg.startswith("--") and arg[-1] in cortas)
    return salida


# ---------------------------------------------------------------------------
# git push


def _principales(cwd: str, remoto: str) -> set[str]:
    cabeza = _git(cwd, "symbolic-ref", "--short", f"refs/remotes/{remoto}/HEAD").strip()
    return {cabeza.removeprefix(f"{remoto}/")} if cabeza else {"main", "master"}


def _motivo_push(args: list[str], cwd: str, rama: str | None) -> str | None:
    if "--dry-run" in args or "-n" in args:
        return None
    if "--all" in args or "--branches" in args or "--mirror" in args:
        return "`git push` de todas las ramas incluye la principal"
    remoto, *referencias = _posicionales(args, _CON_VALOR_PUSH) or ["origin"]
    if not referencias and "--tags" in args:
        return None
    actual = rama or _git(cwd, "symbolic-ref", "--short", "HEAD").strip()
    principales = _principales(cwd, remoto)
    for referencia in referencias or ["HEAD"]:
        destino = referencia.lstrip("+").split(":")[-1].removeprefix("refs/heads/")
        if destino in {"HEAD", "@"}:
            destino = actual
        if destino in principales:
            return f"`git push` a la rama principal (`{destino}`)"
    return None


# ---------------------------------------------------------------------------
# git commit


def es_secreto(ruta: str, *carpetas: str) -> bool:
    """True si el archivo es un `.env` o una llave privada. `carpetas`: dónde buscarlo para leerlo."""
    nombre = os.path.basename(ruta)
    if nombre == ".env" or nombre.startswith(".env."):
        return not _ENV_DE_EJEMPLO.search(nombre)
    if _LLAVE_POR_NOMBRE.search(nombre):
        return True
    if _LLAVE_POR_CONTENIDO.search(nombre):
        for carpeta in carpetas:
            try:
                with open(os.path.join(carpeta, ruta), "rb") as f:
                    return b"PRIVATE KEY-----" in f.read(_MAX_LLAVE)
            except OSError:
                continue
    return False


def _motivo_commit(args: list[str], cwd: str, agregados: list[str]) -> str | None:
    if "--dry-run" in args:
        return None
    filtro = ["--name-only", "--diff-filter=ACMR"]
    rutas = agregados + _git(cwd, "diff", "--cached", *filtro).splitlines()
    if "--all" in args or any(re.match(r"^-[a-zA-Z]*a", a) for a in args):
        rutas += _git(cwd, "diff", *filtro).splitlines()
    dadas = _posicionales(args, _CON_VALOR_COMMIT, "mFCct")
    if dadas:
        rutas += _git(cwd, "diff", *filtro, "HEAD", "--", *dadas).splitlines()
    raiz = _git(cwd, "rev-parse", "--show-toplevel").strip() or cwd
    secretos = sorted({r for r in rutas if es_secreto(r, raiz, cwd)})
    if secretos:
        return f"el commit incluye {', '.join(f'`{s}`' for s in secretos[:5])}, que parece un secreto"
    return None


def _por_agregar(args: list[str], cwd: str) -> list[str]:
    """Lo que agregaría este `git add`, según git y sin agregarlo."""
    args = [a for a in args if a not in {"-p", "--patch", "-i", "--interactive", "-e", "--edit"}]
    return re.findall(r"^add '(.*)'$", _git(cwd, "add", "--dry-run", *args), re.M)


# ---------------------------------------------------------------------------


def _orden_git(segmento: list[str]) -> list[str] | None:
    """Los argumentos de git si el segmento lo ejecuta, o None."""
    for i, token in enumerate(segmento):
        if os.path.basename(token) == "git":
            return segmento[i + 1 :]
        if not (token in _PREFIJOS or token.startswith("-") or token.isdigit() or _ASIGNACION.match(token)):
            return None
    return None


def evaluar(comando: str, cwd: str, profundidad: int = 0) -> str | None:
    """Motivo para bloquear el comando, o None."""
    agregados: list[str] = []
    rama = None  # la rama a la que cambia un `git switch` del mismo comando
    for segmento in _segmentos(comando):
        segmento = _sin_redirecciones(segmento)
        if not segmento:
            continue
        if segmento[0] == "cd" and len(segmento) == 2:
            cwd = os.path.join(cwd, os.path.expanduser(segmento[1]))
            continue
        if any(os.path.basename(t) in _SHELLS for t in segmento[:3]) and profundidad < _PROFUNDIDAD_MAX:
            for interno in segmento[1:]:
                motivo = evaluar(interno, cwd, profundidad + 1) if " " in interno else None
                if motivo:
                    return motivo
        args = _orden_git(segmento)
        if args is None:
            continue
        carpeta = cwd
        while args and args[0].startswith("-"):
            if args[0] == "-C" and len(args) > 1:
                carpeta = os.path.join(carpeta, args[1])
            args = args[2:] if args[0] in _CON_VALOR_GIT else args[1:]
        if not args or not os.path.isdir(carpeta):
            continue
        orden, args = args[0], args[1:]
        motivo = None
        if orden == "push":
            motivo = _motivo_push(args, carpeta, rama)
        elif orden == "add":
            agregados += _por_agregar(args, carpeta)
        elif orden == "commit":
            motivo = _motivo_commit(args, carpeta, agregados)
        elif orden in {"switch", "checkout"} and "--" not in args:
            ramas = _posicionales(args, set())
            rama = ramas[0] if ramas else rama
        if motivo:
            return motivo
    return None


def main() -> int:
    try:
        datos = json.load(sys.stdin)
        if not isinstance(datos, dict) or datos.get("tool_name") != "Bash":
            return 0
        entrada = datos.get("tool_input")
        comando = entrada.get("command") if isinstance(entrada, dict) else None
        if not isinstance(comando, str) or "git" not in comando:
            return 0
        cwd = datos.get("cwd")
        motivo = evaluar(comando, cwd if isinstance(cwd, str) else os.getcwd())
        if motivo:
            salida = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": f"Bloqueado por el arnés: {motivo}. "
                    "Si de verdad hay que hacerlo, lo ejecuta el responsable a mano.",
                }
            }
            print(json.dumps(salida, ensure_ascii=False))
    except Exception:  # un error del hook nunca traba la sesión
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
