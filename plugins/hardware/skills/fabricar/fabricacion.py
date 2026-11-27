#!/usr/bin/env python3
"""Reglas de fabricante, ancho de pista y salidas de fabricación para proyectos de KiCad.

Subcomandos (todos aceptan --proyecto <carpeta>; por defecto, la carpeta actual):
  placa                      Capas de cobre, grosor de cobre y espesor que se leen del .kicad_pcb.
  reglas --fabricante F      Muestra el bloque de reglas del fabricante para esta placa.
         [--escribir]        ...y lo escribe en el .kicad_dru del proyecto (crea el archivo o
                             reemplaza solo el bloque del arnés; las reglas propias se conservan).
  pista --corriente A ...    Ancho de pista para una corriente (fórmula de la calculadora de KiCad).
  fabricar [--aceptar-avisos] [--rehacer]
                             Con el árbol de git limpio: ERC, DRC con las reglas del fabricante,
                             DRC con los valores recomendados, y Gerber, taladro, posiciones, BOM
                             y .zip en fabricacion/<commit>/.

Salida: 0 si todo bien, 1 si se detuvo (error o violaciones), 2 si el uso es incorrecto.
Solo usa la biblioteca estándar y kicad-cli (KiCad 10).
"""

from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import fabricantes  # noqa: E402

INICIO = "# >>> arnés hardware: reglas del fabricante (generado; se regenera con /hardware:reglas)"
FIN = "# <<< arnés hardware"
CAPAS_GERBER = ["F.Mask", "B.Mask", "F.SilkS", "B.SilkS", "F.Paste", "B.Paste", "Edge.Cuts"]

# Calculadora de ancho de pista de KiCad 10.0.8 (implementa IPC-2221):
#   pcb_calculator/calculator_panels/panel_track_width.cpp, líneas 401-441:
#   Imax = k · ΔT^0.44 · A^0.725, A = grosor · ancho en mil², k = 0.048 externa y 0.024 interna.
#   pcb_calculator/units_scales.h, línea 39: 1 oz/ft² = 34.40 µm.
K_EXTERNA, K_INTERNA = 0.048, 0.024
UM_POR_OZ_KICAD = 34.40


class Detener(Exception):
    """Error que se muestra al usuario tal cual, con salida 1."""


# --------------------------------------------------------------------------- lectura del .kicad_pcb

def _bloque(texto: str, inicio: int) -> str:
    """Desde el '(' en `inicio` hasta su ')' correspondiente (respeta cadenas entre comillas)."""
    nivel, i, en_cadena = 0, inicio, False
    while i < len(texto):
        c = texto[i]
        if en_cadena:
            if c == "\\":
                i += 1
            elif c == '"':
                en_cadena = False
        elif c == '"':
            en_cadena = True
        elif c == "(":
            nivel += 1
        elif c == ")":
            nivel -= 1
            if nivel == 0:
                return texto[inicio:i + 1]
        i += 1
    raise Detener("el .kicad_pcb está incompleto (paréntesis sin cerrar)")


def _primero(texto: str, etiqueta: str) -> str | None:
    m = re.search(r"\(" + re.escape(etiqueta) + r"[\s)]", texto)
    return _bloque(texto, m.start()) if m else None


def leer_placa(ruta_pcb: str) -> dict:
    """Capas de cobre, grosor de cobre (mm) por capa y espesor de la placa."""
    with open(ruta_pcb, encoding="utf-8") as f:
        texto = f.read()
    if not texto.lstrip().startswith("(kicad_pcb"):
        raise Detener(f"{os.path.basename(ruta_pcb)} no es un PCB de KiCad")
    capas_bloque = _primero(texto, "layers")
    if not capas_bloque:
        raise Detener("no se encontró la lista de capas en el .kicad_pcb")
    cobre = re.findall(r'\(\s*\d+\s+"([^"]+\.Cu)"\s+(?:signal|power|mixed|jumper)', capas_bloque)
    grosores: dict[str, float] = {}
    stackup = _primero(texto, "stackup")
    if stackup:
        for m in re.finditer(r'\(layer\s+"([^"]+\.Cu)"', stackup):
            capa = _bloque(stackup, m.start())
            if re.search(r'\(type\s+"copper"\)', capa):
                g = re.search(r"\(thickness\s+([0-9.]+)", capa)
                if g:
                    grosores[m.group(1)] = float(g.group(1))
    general = _primero(texto, "general")
    espesor = None
    if general:
        m = re.search(r"\(thickness\s+([0-9.]+)\)", general)
        espesor = float(m.group(1)) if m else None
    return {"capas": cobre, "grosor_cobre_mm": grosores, "espesor_mm": espesor}


def mm_a_oz(mm: float) -> float | None:
    """Grosor en mm al peso de cobre publicado más cercano (±15 %), o None."""
    um = mm * 1000
    oz, ref = min(fabricantes.OZ_A_UM.items(), key=lambda par: abs(par[1] - um))
    return oz if abs(ref - um) <= 0.15 * ref else None


def cobre_de_placa(placa: dict) -> tuple[float | None, float | None]:
    """(oz exterior, oz interior más grueso) según el stackup."""
    g = placa["grosor_cobre_mm"]
    externas = [g[c] for c in ("F.Cu", "B.Cu") if c in g]
    internas = [v for c, v in g.items() if c not in ("F.Cu", "B.Cu")]
    ext = mm_a_oz(max(externas)) if externas else None
    inn = mm_a_oz(max(internas)) if internas else None
    return ext, inn


# --------------------------------------------------------------------------- proyecto

def archivos(proyecto: str) -> dict:
    pros = glob.glob(os.path.join(proyecto, "*.kicad_pro"))
    if len(pros) != 1:
        raise Detener(f"se esperaba un .kicad_pro en {proyecto} y hay {len(pros)}")
    base = os.path.splitext(pros[0])[0]
    rutas = {"nombre": os.path.basename(base), "pro": pros[0], "sch": base + ".kicad_sch",
             "pcb": base + ".kicad_pcb", "dru": base + ".kicad_dru"}
    for clave in ("sch", "pcb"):
        if not os.path.isfile(rutas[clave]):
            raise Detener(f"falta {os.path.basename(rutas[clave])}")
    return rutas


# --------------------------------------------------------------------------- reglas (.kicad_dru)

def _mm(valor: float) -> str:
    return f"{valor:.4f}".rstrip("0").rstrip(".") + "mm"


def regla_dru(r: fabricantes.Regla) -> str:
    lineas = [f"# Fuente: {r.fuente}", f'(rule "{r.nombre}"']
    if r.capa:
        lineas.append(f"\t(layer {r.capa})" if r.capa in ("outer", "inner") else f'\t(layer "{r.capa}")')
    if r.condicion:
        lineas.append(f'\t(condition "{r.condicion}")')
    limites = ([f"(min {_mm(r.valor)})"] if r.valor is not None else []) + \
              ([f"(max {_mm(r.maximo)})"] if r.maximo is not None else [])
    lineas.append(f"\t(constraint {r.restriccion} {' '.join(limites)}))")
    return "\n".join(lineas)


def bloque_fabricante(fabricante: str, capas: int, oz_ext: float, oz_int: float | None) -> tuple[str, list, list, list[str]]:
    """Texto del bloque del arnés, las reglas mínimas, las recomendadas y lo que falta en la fuente."""
    todas, faltan = fabricantes.reglas(fabricante, capas, oz_ext, oz_int)
    fab = fabricantes.FABRICANTES[fabricante]
    minimas = [r for r in todas if r.nivel == "minimo"]
    recomendadas = [r for r in todas if r.nivel == "recomendado"]
    cabecera = [INICIO,
                f"# arnes-fabricante: {fabricante}",
                f"# arnes-placa: {capas} capas, cobre exterior {oz_ext} oz, interior {oz_int if oz_int is not None else '-'} oz",
                f"# Fuente: {fab.nombre}, {fab.url} (consultada el {fabricantes.CONSULTA})",
                "# Solo los mínimos del fabricante (error en el DRC). Los valores recomendados los revisa",
                "# `fabricacion.py fabricar` en una segunda pasada. Las reglas propias van DESPUÉS de este",
                "# bloque: KiCad aplica la última regla que coincide."]
    cabecera += [f"# Sin dato en la fuente: {f}" for f in faltan]
    texto = "\n".join(cabecera + [regla_dru(r) for r in minimas] + [FIN])
    return texto, minimas, recomendadas, faltan


def dru_con_bloque(actual: str | None, bloque: str) -> str:
    """El .kicad_dru con el bloque del arnés puesto (o reemplazado) justo después de la versión."""
    if actual is None or not actual.strip():
        return "(version 1)\n" + bloque + "\n"
    if INICIO in actual:
        if actual.count(INICIO) != 1 or actual.count(FIN) != 1 or actual.index(FIN) < actual.index(INICIO):
            raise Detener("el .kicad_dru tiene el bloque del arnés roto (marcas repetidas o desordenadas); revísalo en Board Setup")
        antes = actual[:actual.index(INICIO)]
        despues = actual[actual.index(FIN) + len(FIN):]
        return antes + bloque + despues
    m = re.match(r"(\s*(?:#[^\n]*\n\s*)*)(\(version\s+\d+\))", actual)
    if not m:
        raise Detener("el .kicad_dru no empieza con (version N); revísalo en Board Setup → Custom Rules")
    return actual[:m.end()] + "\n" + bloque + actual[m.end():]


def fabricante_del_dru(texto: str) -> str | None:
    m = re.search(r"^# arnes-fabricante: (\w+)$", texto, re.M)
    return m.group(1) if m else None


def cobre_del_dru(texto: str) -> float | None:
    """Cobre exterior (oz) con el que se generó el bloque del arnés, tal como lo anotó `reglas`."""
    m = re.search(r"^# arnes-placa: \d+ capas, cobre exterior ([0-9.]+) oz", texto, re.M)
    if not m:
        return None
    # La clave de OZ_A_UM, para que el bloque regenerado se escriba igual ("1", no "1.0").
    return next((oz for oz in fabricantes.OZ_A_UM if oz == float(m.group(1))), None)


def comprobar_sintaxis(texto: str) -> None:
    """Chequeo propio: kicad-cli ignora en silencio un .kicad_dru con errores (comprobado en 10.0.8)."""
    sin_comentarios = "\n".join(l for l in texto.splitlines() if not l.lstrip().startswith("#"))
    nivel, en_cadena = 0, False
    for c in sin_comentarios:
        if en_cadena:
            en_cadena = c != '"'
        elif c == '"':
            en_cadena = True
        elif c == "(":
            nivel += 1
        elif c == ")":
            nivel -= 1
            if nivel < 0:
                raise Detener("el .kicad_dru tiene un ')' de más")
    if nivel != 0 or en_cadena:
        raise Detener("el .kicad_dru tiene paréntesis o comillas sin cerrar")


# --------------------------------------------------------------------------- ancho de pista

def ancho_pista_mm(corriente_a: float, delta_t_c: float, cobre_um: float, interna: bool) -> float:
    """Ancho mínimo (mm) según la fórmula de la calculadora de KiCad (IPC-2221)."""
    if corriente_a <= 0 or delta_t_c <= 0 or cobre_um <= 0:
        raise ValueError("corriente, ΔT y cobre deben ser positivos")
    k = K_INTERNA if interna else K_EXTERNA
    grosor_mil = cobre_um / 25.4
    area_mil2 = (corriente_a / (k * delta_t_c ** 0.44)) ** (1 / 0.725)
    return area_mil2 / grosor_mil * 0.0254


def cobre_a_um(texto: str) -> float:
    m = re.fullmatch(r"\s*([0-9]*\.?[0-9]+)\s*(oz|um|µm)\s*", texto.lower())
    if not m:
        raise ValueError(f"cobre no válido: {texto!r} (usa por ejemplo 1oz o 35um)")
    valor = float(m.group(1))
    return valor * UM_POR_OZ_KICAD if m.group(2) == "oz" else valor


# --------------------------------------------------------------------------- kicad-cli

def kicad_cli() -> str:
    ruta = shutil.which("kicad-cli")
    if not ruta:
        raise Detener("no se encontró kicad-cli. Instala KiCad 10 (con Flatpak el comando es "
                      "`flatpak run --command=kicad-cli org.kicad.KiCad`)")
    return ruta


def correr(args: list[str], aceptar: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess:
    entorno = dict(os.environ, LC_ALL="C", LANG="C")  # descripciones en inglés: se pueden leer
    r = subprocess.run([kicad_cli(), *args], capture_output=True, text=True, env=entorno)
    if r.returncode not in aceptar:
        raise Detener(f"kicad-cli {' '.join(args[:3])} falló (código {r.returncode}): {(r.stderr or r.stdout).strip()[:500]}")
    return r


def violaciones(informe: dict) -> list[dict]:
    """Todas las violaciones de un informe JSON de ERC o DRC."""
    todas = list(informe.get("violations", []))
    for hoja in informe.get("sheets", []):
        todas += hoja.get("violations", [])
    todas += informe.get("unconnected_items", []) + informe.get("schematic_parity", [])
    return todas


def resumen(vs: list[dict]) -> str:
    conteo: dict[tuple, int] = {}
    for v in vs:
        clave = (v.get("severity", "?"), v.get("type", "?"))
        conteo[clave] = conteo.get(clave, 0) + 1
    return ", ".join(f"{n} {t} ({s})" for (s, t), n in sorted(conteo.items(), key=lambda x: -x[1])) or "ninguna"


def unicas(vs: list[dict]) -> list[dict]:
    """Sin repetir la misma violación (tipo y objetos) que aparece en dos pasadas de DRC."""
    vistas, salida = set(), []
    for v in vs:
        clave = (v.get("type"), tuple(sorted(i.get("uuid", "") for i in v.get("items", []))))
        if clave not in vistas:
            vistas.add(clave)
            salida.append(v)
    return salida


def regla_de(v: dict) -> str | None:
    m = re.search(r"(?:rule|regla) '([^']+)'", v.get("description", ""))
    return m.group(1) if m else None


def _leer_informe(salida: str) -> list[dict]:
    with open(salida, encoding="utf-8") as f:
        return violaciones(json.load(f))


def erc(rutas: dict, salida: str) -> list[dict]:
    correr(["sch", "erc", "--severity-error", "--severity-warning", "--exit-code-violations",
            "--format", "json", "-o", salida, rutas["sch"]], aceptar=(0, 5))
    return _leer_informe(salida)


def drc(pcb: str, salida: str, paridad: bool = True) -> list[dict]:
    args = ["pcb", "drc", "--severity-error", "--severity-warning", "--exit-code-violations",
            "--refill-zones", "--format", "json", "-o", salida]
    if paridad:
        args.append("--schematic-parity")
    correr(args + [pcb], aceptar=(0, 5))
    return _leer_informe(salida)


def drc_solo(rutas: dict, reglas: list, salida: str) -> list[dict]:
    """DRC sobre una copia del PCB con solo estas reglas; devuelve las violaciones que vienen de ellas.

    Sirve para los valores recomendados y para comprobar que ninguna regla propia del proyecto
    (que va después del bloque y por eso manda) afloje un mínimo del fabricante. Tampoco cuentan
    las severidades ni las exclusiones del proyecto: en la copia del .kicad_pro todas las severidades
    pasan a "error" y no hay exclusiones, para que nada oculte una violación (quien llama decide si
    es error o aviso).
    """
    if not reglas:
        return []
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy2(rutas["pcb"], tmp)
        with open(rutas["pro"], encoding="utf-8") as f:
            pro = json.load(f)
        severidades = pro.setdefault("board", {}).setdefault("design_settings", {}).setdefault("rule_severities", {})
        for clave in severidades:
            severidades[clave] = "error"
        # Ni las exclusiones que el proyecto marcó en el DRC: en esta pasada solo cuentan los valores del fabricante.
        pro["board"]["design_settings"]["drc_exclusions"] = []
        with open(os.path.join(tmp, os.path.basename(rutas["pro"])), "w", encoding="utf-8") as f:
            json.dump(pro, f, indent=2)
        texto = "(version 1)\n" + "\n".join(regla_dru(r) for r in reglas) + "\n"
        comprobar_sintaxis(texto)
        with open(os.path.join(tmp, rutas["nombre"] + ".kicad_dru"), "w", encoding="utf-8") as f:
            f.write(texto)
        vs = drc(os.path.join(tmp, os.path.basename(rutas["pcb"])), salida, paridad=False)
    nombres = {r.nombre for r in reglas}
    return [v for v in vs if regla_de(v) in nombres]


# --------------------------------------------------------------------------- git

def git(proyecto: str, *args: str) -> str:
    r = subprocess.run(["git", "-C", proyecto, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise Detener(f"git {' '.join(args)}: {r.stderr.strip() or 'falló'} (el proyecto debe estar en un repo de git)")
    return r.stdout


# Archivos locales que KiCad escribe al abrir el proyecto o al correr el DRC (kicad-cli 10.0.8 crea el
# .kicad_prl): no son parte del diseño. Son los mismos que ignora la plantilla .gitignore de la capa,
# fabricacion/ (las salidas de este script) incluido.
_LOCALES = re.compile(r"(^|/)(fabricacion/|[^/]*-backups/|fp-info-cache$|_autosave-|~[^/]*\.lck$)|\.kicad_prl$")


def commit_limpio(proyecto: str) -> str:
    """Hash corto del commit actual; se detiene si hay cambios sin commit en el proyecto."""
    sucio = [l for l in git(proyecto, "status", "--porcelain", "--untracked-files=all", "--", ".").splitlines()
             if not _LOCALES.search(l[3:].strip('"'))]
    if sucio:
        lista = "\n  ".join(sucio[:10])
        raise Detener(f"hay cambios sin commit; las salidas de fabricación salen de una versión con commit:\n  {lista}")
    return git(proyecto, "rev-parse", "--short=10", "HEAD").strip()


# --------------------------------------------------------------------------- comandos

def cmd_placa(proyecto: str) -> int:
    rutas = archivos(proyecto)
    placa = leer_placa(rutas["pcb"])
    ext, inn = cobre_de_placa(placa)
    print(f"Placa: {rutas['nombre']}")
    print(f"  Capas de cobre: {len(placa['capas'])} ({', '.join(placa['capas'])})")
    print(f"  Cobre exterior: {ext if ext is not None else 'no reconocido'} oz · interior: {inn if inn is not None else '-'} oz")
    print(f"  Espesor: {placa['espesor_mm'] if placa['espesor_mm'] is not None else 'no encontrado'} mm")
    return 0


def _datos_placa(rutas: dict, cobre: str | None, oz_respaldo: float | None = None) -> tuple[dict, int, float, float | None]:
    """Datos de la placa. `cobre` y `oz_respaldo` solo completan el cobre exterior si el stackup no lo dice."""
    placa = leer_placa(rutas["pcb"])
    capas = len(placa["capas"])
    ext, inn = cobre_de_placa(placa)
    if cobre:
        pedido = mm_a_oz(cobre_a_um(cobre) / 1000)
        if pedido is None:
            raise Detener(f"--cobre {cobre}: no corresponde a ningún grosor publicado ({', '.join(f'{k} oz' for k in fabricantes.OZ_A_UM)})")
        if ext is not None and pedido != ext:
            raise Detener(f"--cobre {cobre} contradice el stackup de la placa ({ext} oz). Corrige el stackup en "
                          "Board Setup → Physical Stackup o quita --cobre")
        ext = pedido
    elif ext is None:
        ext = oz_respaldo
    if ext is None:
        raise Detener("no se reconoce el grosor del cobre exterior en el stackup; indícalo con --cobre (por ejemplo 1oz)")
    return placa, capas, ext, inn


def cmd_reglas(proyecto: str, fabricante: str, escribir: bool, cobre: str | None) -> int:
    rutas = archivos(proyecto)
    placa, capas, ext, inn = _datos_placa(rutas, cobre)
    bloque, _, recomendadas, faltan = bloque_fabricante(fabricante, capas, ext, inn)
    actual = None
    if os.path.exists(rutas["dru"]):
        with open(rutas["dru"], encoding="utf-8") as f:
            actual = f.read()
    nuevo = dru_con_bloque(actual, bloque)
    comprobar_sintaxis(nuevo)
    print(bloque)
    print(f"\nRecomendados (se revisan al fabricar, no van al .kicad_dru): {len(recomendadas)}")
    for r in recomendadas:
        print(f"  - {r.nombre}: {r.restriccion} · {r.fuente}")
    for aviso in fabricantes.avisos_espesor(fabricante, capas, placa["espesor_mm"]):
        print(f"⚠ {aviso}")
    if not escribir:
        print(f"\nNo se escribió nada. Para escribirlo en {os.path.basename(rutas['dru'])}: agrega --escribir "
              "(con KiCad cerrado o sin el diálogo Board Setup abierto).")
        return 0
    with open(rutas["dru"], "w", encoding="utf-8") as f:
        f.write(nuevo)
    accion = "actualizado" if actual else "creado"
    print(f"\n✓ {os.path.basename(rutas['dru'])} {accion}. Las reglas propias que había se conservaron después del bloque.")
    return 0


def cmd_pista(corriente: float, delta_t: float, cobre: str, interna: bool, clase: str | None) -> int:
    if clase is not None and (not clase.strip() or re.search(r"['\"\\]", clase)):
        raise ValueError(f"clase de red no válida para una regla: {clase!r} (sin comillas ni barra invertida)")
    um = cobre_a_um(cobre)
    ancho = ancho_pista_mm(corriente, delta_t, um, interna)
    capa = "interna" if interna else "externa"
    print(f"Ancho mínimo: {ancho:.3f} mm para {corriente} A, ΔT {delta_t} °C, cobre {um:.1f} µm, capa {capa}.")
    print("Fórmula: calculadora de KiCad 10.0.8 (IPC-2221), panel_track_width.cpp líneas 401-441; válida solo para cobre.")
    if clase:
        nombre = re.sub(r"\W", "_", clase)
        print("\nRegla para el .kicad_dru (después del bloque del arnés):")
        print(f"# {corriente} A, ΔT {delta_t} °C, cobre {um:.1f} µm (calculadora de KiCad, IPC-2221)")
        print(f'(rule "corriente_{nombre}_{capa}"\n\t(layer {"inner" if interna else "outer"})\n'
              f"\t(condition \"A.hasNetclass('{clase}')\")\n\t(constraint track_width (min {_mm(math.ceil(ancho * 1000) / 1000)})))")
    return 0


def cmd_fabricar(proyecto: str, aceptar_avisos: bool, rehacer: bool) -> int:
    rutas = archivos(proyecto)
    commit = commit_limpio(proyecto)
    if not os.path.exists(rutas["dru"]):
        raise Detener("el proyecto no tiene .kicad_dru: primero /hardware:reglas para cargar las reglas del fabricante")
    with open(rutas["dru"], encoding="utf-8") as f:
        dru = f.read()
    comprobar_sintaxis(dru)
    fabricante = fabricante_del_dru(dru)
    if fabricante not in fabricantes.FABRICANTES:
        raise Detener("el .kicad_dru no tiene el bloque del arnés: primero /hardware:reglas")
    placa, capas, ext, inn = _datos_placa(rutas, None, cobre_del_dru(dru))
    bloque, minimas, recomendadas, faltan = bloque_fabricante(fabricante, capas, ext, inn)
    if bloque not in dru:
        raise Detener("el bloque del arnés en el .kicad_dru no corresponde a esta placa (cambiaron capas o cobre, "
                      "o se editó a mano): regenéralo con /hardware:reglas")

    final = os.path.join(proyecto, "fabricacion", commit)
    if os.path.exists(final) and not rehacer:
        raise Detener(f"ya existe {os.path.relpath(final, proyecto)}; usa --rehacer para generarlo de nuevo")
    # La salida anterior solo se borra si la nueva sale completa (justo antes del renombre). Se trabaja en <commit>.parcial y solo se renombra si todo sale bien; si falla, quedan los informes.
    destino = final + ".parcial"
    if os.path.exists(destino):
        shutil.rmtree(destino)
    informes = os.path.join(destino, "informes")
    os.makedirs(informes)

    v_erc = erc(rutas, os.path.join(informes, "erc.json"))
    v_drc = drc(rutas["pcb"], os.path.join(informes, "drc.json"))
    v_min = drc_solo(rutas, minimas, os.path.join(informes, "drc-minimos.json"))
    v_rec = drc_solo(rutas, recomendadas, os.path.join(informes, "drc-recomendado.json"))
    fab = fabricantes.FABRICANTES[fabricante]
    avisos_placa = fabricantes.avisos_espesor(fabricante, capas, placa["espesor_mm"])
    lista_avisos = avisos_placa + [f"sin dato en la fuente: {f}" for f in faltan]
    res_rec = resumen([dict(v, severity="warning") for v in v_rec])
    # Toda violación de un mínimo del fabricante es error, sea cual sea la severidad que le dé el proyecto.
    errores = unicas([v for v in v_erc + v_drc if v.get("severity") == "error"] + v_min)
    avisos = unicas([v for v in v_erc + v_drc if v.get("severity") != "error"])
    print(f"ERC: {resumen(v_erc)}")
    print(f"DRC (proyecto, con las reglas de {fab.nombre}): {resumen(v_drc)}")
    print(f"DRC (solo mínimos del fabricante, sin reglas propias): {resumen(v_min)}")
    print(f"DRC (valores recomendados): {res_rec}")
    for a in lista_avisos:
        print(f"⚠ {a}")
    if errores:
        raise Detener(f"{len(errores)} errores de ERC/DRC: no se generan salidas. Detalle en {os.path.relpath(informes, proyecto)}")
    hay_avisos = bool(avisos or v_rec or avisos_placa)
    if hay_avisos and not aceptar_avisos:
        raise Detener(f"hay {len(avisos) + len(v_rec) + len(avisos_placa)} avisos. Revísalos; para fabricar igual, "
                      "el responsable debe aceptarlos (--aceptar-avisos)")

    gerber = os.path.join(destino, "gerber")
    os.makedirs(gerber)
    correr(["pcb", "export", "gerbers", "--check-zones", "-o", gerber + os.sep,
            "-l", ",".join(placa["capas"] + CAPAS_GERBER), rutas["pcb"]])
    correr(["pcb", "export", "drill", "-o", gerber + os.sep, rutas["pcb"]])
    correr(["pcb", "export", "pos", "--format", "csv", "--units", "mm", "--side", "both",
            "-o", os.path.join(destino, "posiciones.csv"), rutas["pcb"]])
    correr(["sch", "export", "bom", "-o", os.path.join(destino, "bom.csv"), rutas["sch"]])

    salidas = sorted(os.listdir(gerber))
    drills = [s for s in salidas if s.lower().endswith(".drl")]
    gerbers = [s for s in salidas if not s.lower().endswith((".drl", ".gbrjob"))]
    if not drills or len(gerbers) < len(placa["capas"]) + len(CAPAS_GERBER):
        raise Detener(f"faltan salidas en {os.path.relpath(gerber, proyecto)}: {', '.join(salidas) or 'vacía'}")
    zip_ruta = os.path.join(destino, f"{rutas['nombre']}-{commit}-gerber.zip")
    with zipfile.ZipFile(zip_ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for s in salidas:
            z.write(os.path.join(gerber, s), s)

    version = correr(["version"]).stdout.strip()
    with open(os.path.join(destino, "resumen.md"), "w", encoding="utf-8") as f:
        f.write(f"# Fabricación de {rutas['nombre']}\n\n"
                f"- Commit: `{commit}`\n- KiCad: {version}\n"
                f"- Fabricante: {fab.nombre} ({fab.url}, "
                f"capacidades consultadas el {fabricantes.CONSULTA})\n"
                f"- Placa: {capas} capas, cobre exterior {ext} oz, espesor {placa['espesor_mm']} mm\n"
                f"- ERC: {resumen(v_erc)}\n- DRC (proyecto): {resumen(v_drc)}\n"
                f"- DRC (solo mínimos del fabricante): {resumen(v_min)}\n"
                f"- DRC (recomendados): {res_rec}\n"
                f"- Avisos aceptados por el responsable: {'sí' if aceptar_avisos and hay_avisos else 'no hubo'}\n")
        for a in lista_avisos:
            f.write(f"- ⚠ {a}\n")
        if aceptar_avisos and hay_avisos:
            f.write("\n## Avisos aceptados por el responsable\n"
                    f"- ERC y DRC del proyecto: {resumen(avisos)}\n- Valores recomendados: {res_rec}\n"
                    + "".join(f"- {a}\n" for a in avisos_placa)
                    + "- Detalle de cada uno: informes/\n")
        f.write("\n## Archivos\n" + "".join(f"- gerber/{s}\n" for s in salidas)
                + f"- {os.path.basename(zip_ruta)}\n- posiciones.csv\n- bom.csv\n- informes/\n")
    if os.path.exists(final):
        shutil.rmtree(final)
    os.rename(destino, final)
    print(f"✓ Salidas en {os.path.relpath(final, proyecto)}: {len(gerbers)} Gerber, {len(drills)} taladro, "
          f"{os.path.basename(zip_ruta)}, posiciones.csv, bom.csv y resumen.md")
    print("  Antes de pedir la placa, revisa el .zip en un visor de Gerber (por ejemplo, el de KiCad).")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--proyecto", default=os.getcwd())
    sub = p.add_subparsers(dest="comando", required=True)
    sub.add_parser("placa")
    r = sub.add_parser("reglas")
    r.add_argument("--fabricante", required=True, choices=sorted(fabricantes.FABRICANTES))
    r.add_argument("--escribir", action="store_true")
    r.add_argument("--cobre", help="grosor del cobre exterior si el stackup no lo dice (1oz, 35um)")
    t = sub.add_parser("pista")
    t.add_argument("--corriente", type=float, required=True, help="A")
    t.add_argument("--delta-t", type=float, default=10.0, help="aumento de temperatura permitido, °C (por defecto 10)")
    t.add_argument("--cobre", default="1oz", help="1oz, 2oz, 35um… (por defecto 1oz)")
    t.add_argument("--interna", action="store_true", help="capa interna (por defecto, externa)")
    t.add_argument("--clase", help="clase de red para la que se imprime la regla")
    f = sub.add_parser("fabricar")
    f.add_argument("--aceptar-avisos", action="store_true")
    f.add_argument("--rehacer", action="store_true")
    a = p.parse_args(argv)
    proyecto = os.path.abspath(a.proyecto)
    try:
        if a.comando == "placa":
            return cmd_placa(proyecto)
        if a.comando == "reglas":
            return cmd_reglas(proyecto, a.fabricante, a.escribir, a.cobre)
        if a.comando == "pista":
            return cmd_pista(a.corriente, a.delta_t, a.cobre, a.interna, a.clase)
        return cmd_fabricar(proyecto, a.aceptar_avisos, a.rehacer)
    except (Detener, fabricantes.SinDato, ValueError, OSError) as e:
        sys.stdout.flush()  # que el detalle ya impreso salga antes que el error
        print(f"✗ {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
