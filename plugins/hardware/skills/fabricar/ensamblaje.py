"""BOM y posiciones en el formato de cada fabricante, a partir de los CSV que exporta KiCad.

Fuentes, consultadas el 2026-12-30:
- JLCPCB, BOM: jlcpcb.com/help/article/bill-of-materials-for-pcb-assembly y su plantilla Sample-BOM_JLCSMT.xlsx
  (columnas Comment, Designator, Footprint y "JLCPCB Part #", opcional; designadores separados por coma).
- JLCPCB, posiciones: jlcpcb.com/help/article/pick-place-file-for-pcb-assembly ("Layer - Top / Bottom", mm, rotación
  en grados, positiva en sentido antihorario) y su plantilla Sample-CPL_JLCSMT.xlsx (encabezados y sufijo "mm").
- PCBWay, BOM: pcbway.com/assembly-file-requirements.html (.xls, .xlsx o .csv) y su plantilla Sample_BOM_PCBWay.xlsx
  (los encabezados con * son los obligatorios).
- PCBWay, posiciones: la misma página ("Only surface mounting parts are listed in the Centroid"),
  pcbway.com/smt_ordering_guide.html (Excel, .txt o .pos, en mm) y a-sample-of-PCBWay-Centroid-File.txt (encabezados, T/B).
"""

from __future__ import annotations

import csv
import re

FORMATOS = ("jlcpcb", "pcbway")


def _orden(ref: str) -> list:
    """R2 antes que R10."""
    return [(1, int(p), "") if p.isdigit() else (0, 0, p) for p in re.split(r"([0-9]+)", ref)]


def _tipo(ref: str, huellas: dict[str, set[str]]) -> str:
    atributos = huellas.get(ref, set())
    return "SMD" if "smd" in atributos else "thru-hole" if "through_hole" in atributos else ""


def tabla_bom(fabricante: str, bom: list[dict], huellas: dict[str, set[str]]) -> list[list[str]]:
    """Una línea por componente distinto, sin las piezas DNP."""
    grupos: dict[tuple, list[str]] = {}
    for f in bom:
        if not f["DNP"]:
            clave = (
                f["Value"],
                f["Footprint"].rsplit(":", 1)[-1],
                f["Manufacturer"],
                f["MPN"],
                f.get("LCSC", ""),
                _tipo(f["Refs"], huellas) if fabricante == "pcbway" else "",
            )
            grupos.setdefault(clave, []).append(f["Refs"])
    lineas = sorted(
        ((sorted(refs, key=_orden), clave) for clave, refs in grupos.items()), key=lambda g: _orden(g[0][0])
    )
    if fabricante == "jlcpcb":
        return [["Comment", "Designator", "Footprint", "JLCPCB Part #"]] + [
            [valor, ",".join(refs), huella, lcsc] for refs, (valor, huella, _, _, lcsc, _) in lineas
        ]
    return [
        [
            "Item #",
            "*Designator",
            "*Qty",
            "Manufacturer",
            "*Mfg Part #",
            "Description / Value",
            "*Package/Footprint",
            "Type",
            "Your Instructions / Notes",
        ]
    ] + [
        [str(i), ",".join(refs), str(len(refs)), marca, mpn, valor, huella, tipo, ""]
        for i, (refs, (valor, huella, marca, mpn, _, tipo)) in enumerate(lineas, 1)
    ]


def tabla_posiciones(fabricante: str, posiciones: list[dict], huellas: dict[str, set[str]]) -> list[list[str]]:
    """Sin las huellas sin designador: el fabricante no puede relacionarlas con la BOM (`fabricar` ya las avisa)."""
    filas = sorted((f for f in posiciones if f["Ref"]), key=lambda f: _orden(f["Ref"]))

    def mm(valor: str) -> str:
        return f"{float(valor):.4f}mm"

    def giro(valor: str) -> str:
        return f"{float(valor) % 360:g}"

    if fabricante == "jlcpcb":
        lados = {"top": "Top", "bottom": "Bottom"}
        return [["Designator", "Mid X", "Mid Y", "Layer", "Rotation"]] + [
            [f["Ref"], mm(f["PosX"]), mm(f["PosY"]), lados[f["Side"]], giro(f["Rot"])] for f in filas
        ]
    lados = {"top": "T", "bottom": "B"}
    return [["Designator", "Footprint", "Mid X", "Mid Y", "TB", "Rotation", "Comment"]] + [
        [f["Ref"], f["Package"], mm(f["PosX"]), mm(f["PosY"]), lados[f["Side"]], giro(f["Rot"]), f["Val"]]
        for f in filas
        if _tipo(f["Ref"], huellas) != "thru-hole"
    ]


def notas(fabricante: str, bom: list[dict], posiciones: list[dict], huellas: dict[str, set[str]]) -> list[str]:
    """Lo que el formato del fabricante deja vacío u omite. Solo informa: no es un error del diseño."""
    montadas = sorted((f["Refs"] for f in bom if not f["DNP"]), key=_orden)
    salida = []
    if fabricante == "jlcpcb":
        sin_lcsc = sorted((f["Refs"] for f in bom if not f["DNP"] and not f.get("LCSC", "").strip()), key=_orden)
        if sin_lcsc:
            salida.append(
                f"{len(sin_lcsc)} de {len(montadas)} componentes sin número de LCSC: JLCPCB no recibe su MPN "
                f"(su plantilla no tiene esa columna) y hay que elegir la pieza al pedir: {', '.join(sin_lcsc)}"
            )
        return salida
    omitidas = sorted(
        (f["Ref"] for f in posiciones if f["Ref"] and _tipo(f["Ref"], huellas) == "thru-hole"), key=_orden
    )
    if omitidas:
        salida.append(
            f"{len(omitidas)} piezas thru-hole fuera de las posiciones (PCBWay solo lista las SMD): {', '.join(omitidas)}"
        )
    sin_tipo = [r for r in montadas if not _tipo(r, huellas)]
    if sin_tipo:
        salida.append(
            f"{len(sin_tipo)} componentes sin tipo SMD o thru-hole en su huella: la columna Type va vacía: {', '.join(sin_tipo)}"
        )
    return salida


def escribir(
    carpeta, fabricante: str, bom: list[dict], posiciones: list[dict], huellas: dict[str, set[str]]
) -> list[str]:
    """Escribe los dos archivos en la carpeta y devuelve sus nombres."""
    nombres = [f"bom-{fabricante}.csv", f"posiciones-{fabricante}." + ("csv" if fabricante == "jlcpcb" else "txt")]
    tablas = [tabla_bom(fabricante, bom, huellas), tabla_posiciones(fabricante, posiciones, huellas)]
    for nombre, tabla in zip(nombres, tablas):
        with open(f"{carpeta}/{nombre}", "w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t" if nombre.endswith(".txt") else ",").writerows(tabla)
    return nombres
