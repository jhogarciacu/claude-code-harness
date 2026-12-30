"""Capacidades de fabricación de PCB de JLCPCB y PCBWay, con la fuente de cada valor.

Cada regla dice de qué fila de la página del fabricante sale. Lo que la página no
publica no se inventa: queda en la lista de faltantes que devuelve `reglas()`.

Niveles:
- "minimo": lo que el fabricante dice que puede hacer. Va al `.kicad_dru` del
  proyecto y el DRC lo marca como error.
- "recomendado": el valor preferido o de precio estándar. Se revisa en una segunda
  pasada de DRC (`fabricacion.py fabricar`) y se reporta como aviso. Va aparte
  porque KiCad aplica solo la última regla que coincide para cada restricción
  (comprobado con kicad-cli 10.0.8): un mínimo y un recomendado sobre la misma
  restricción no pueden convivir en el mismo archivo.

Dos reglas del mismo nivel con la misma restricción, capa y condición se taparían
entre sí; por eso el mínimo y el máximo de una restricción van en la misma regla.

Toda medida está en mm. Fecha de consulta de las dos páginas: 2026-11-26.
"""

from __future__ import annotations

from dataclasses import dataclass

CONSULTA = "2026-11-26"
MIL = 0.0254  # mm por mil (thou)

# Grosor de cobre: equivalencia oz ↔ µm tal como la publica PCBWay
# ("1oz/2oz/3oz/4oz…(35um/70um/105um/140um…)", tabla Standard PCB, filas de cobre).
OZ_A_UM = {0.5: 18, 1: 35, 1.5: 50, 2: 70, 3: 105, 4: 140}


class SinDato(Exception):
    """La fuente no publica el valor necesario para esta combinación."""


@dataclass(frozen=True)
class Regla:
    nombre: str  # nombre único de la regla en el .kicad_dru
    restriccion: str  # tipo de constraint de KiCad
    valor: float | None  # mínimo, en mm (None si la regla solo pone máximo)
    maximo: float | None = None  # mm
    nivel: str = "minimo"
    capa: str | None = None  # None, "outer", "inner" o un nombre de capa
    condicion: str | None = None  # expresión de KiCad
    fuente: str = ""


@dataclass(frozen=True)
class Fabricante:
    clave: str
    nombre: str
    url: str
    capas_max: int
    espesor_mm: tuple[float, float]
    espesor_fuente: str


FABRICANTES = {
    "jlcpcb": Fabricante(
        "jlcpcb",
        "JLCPCB",
        "https://jlcpcb.com/capabilities/pcb-capabilities",
        32,
        (0.4, 4.5),
        "Rigid PCB Specifications: espesor 0.4–4.5 mm (la FAQ de la misma página dice 0.4–3.2 mm)",
    ),
    "pcbway": Fabricante(
        "pcbway",
        "PCBWay",
        "https://www.pcbway.com/capabilities.html",
        14,
        (0.2, 3.2),
        "Standard PCB: Board thickness 0.2-3.2mm; Layer count 1-14 layers",
    ),
}

# PCBWay, Advanced PCB fila 27: espesor mínimo según número de capas (nivel normal).
_PCBWAY_ESPESOR_MIN = {4: 0.60, 6: 0.9, 8: 1.20, 10: 1.40, 12: 1.70, 14: 2.00}


def _silk(prefijo: str, url_fila: str, alto: float, grueso: float) -> list[Regla]:
    """Serigrafía: siempre como recomendado (afecta la legibilidad, no la fabricación de la placa)."""
    reglas = []
    for lado in ("F", "B"):
        capa = f"{lado}.SilkS"
        reglas.append(
            Regla(
                f"{prefijo}_serigrafia_alto_{lado}",
                "text_height",
                alto,
                nivel="recomendado",
                capa=capa,
                fuente=f"{url_fila}: alto mínimo de texto {alto} mm",
            )
        )
        reglas.append(
            Regla(
                f"{prefijo}_serigrafia_trazo_{lado}",
                "text_thickness",
                grueso,
                nivel="recomendado",
                capa=capa,
                fuente=f"{url_fila}: ancho mínimo de línea {grueso} mm",
            )
        )
    return reglas


def _jlcpcb(capas: int, oz_ext: float, oz_int: float | None) -> tuple[list[Regla], list[str]]:
    r: list[Regla] = []
    faltan: list[str] = []
    multicapa = capas >= 3
    # Traces: pista/separación mínima según capas y cobre exterior.
    if multicapa:
        tabla = {1: 0.09, 2: 0.15}
        fila = "Traces, Multilayer"
    elif capas == 1:
        tabla = {1: 0.10}
        fila = "Traces, 1- and 2-layer"
    else:
        tabla = {1: 0.10, 2: 0.16, 2.5: 0.2, 3.5: 0.25, 4.5: 0.3}
        fila = "Traces, 2-layer" if oz_ext != 1 else "Traces, 1- and 2-layer"
    if oz_ext not in tabla:
        raise SinDato(
            f"JLCPCB no publica pista mínima para {capas} capas con {oz_ext} oz exterior "
            f"(publica: {', '.join(str(k) for k in tabla)} oz)"
        )
    pista = tabla[oz_ext]
    r.append(Regla("jlcpcb_pista", "track_width", pista, fuente=f"{fila}, {oz_ext} oz: ancho mínimo {pista} mm"))
    r.append(
        Regla("jlcpcb_separacion", "clearance", pista, fuente=f"{fila}, {oz_ext} oz: separación mínima {pista} mm")
    )
    if multicapa:
        faltan.append(
            "JLCPCB no publica pista/separación propia de capas internas: se aplica el valor de arriba a todas las capas"
        )

    # Drilling.
    if capas == 1:
        r.append(Regla("jlcpcb_taladro", "hole_size", 0.3, fuente="Drilling, 1 capa: diámetro 0.3–6.3 mm"))
        r.append(
            Regla(
                "jlcpcb_taladro_max",
                "hole_size",
                None,
                maximo=6.3,
                nivel="recomendado",
                fuente="Drilling: diámetro máximo 6.3 mm (los mayores se fresan por CNC)",
            )
        )
    else:
        r.append(
            Regla("jlcpcb_taladro", "hole_size", 0.15, fuente="Drilling, 2 capas y multicapa: diámetro mínimo 0.15 mm")
        )
        r.append(
            Regla(
                "jlcpcb_via",
                "via_diameter",
                0.25,
                condicion="A.Type == 'Via'",
                fuente="Drilling: vía mínima 0.15 mm de taladro / 0.25 mm de diámetro",
            )
        )
        r.append(
            Regla(
                "jlcpcb_taladro_preferido",
                "hole_size",
                0.2,
                maximo=6.3,
                nivel="recomendado",
                fuente="Drilling: taladro mínimo preferido 0.2 mm; máximo 6.3 mm (los mayores se fresan por CNC)",
            )
        )
    r.append(Regla("jlcpcb_npth", "hole_size", 0.50, condicion="!A.isPlated()", fuente="Drilling: NPTH mínimo 0.50 mm"))

    # Anillo anular PTH.
    if capas >= 2:
        grupo = "Multilayer" if multicapa else "2-layer"
        anillos = {1: (0.15, 0.20) if multicapa else (0.18, 0.25), 2: (0.254, None)}
        if oz_ext in anillos:
            minimo, recomendado = anillos[oz_ext]
            r.append(
                Regla(
                    "jlcpcb_anillo",
                    "annular_width",
                    minimo,
                    fuente=f"Drilling, anillo anular PTH {grupo} {oz_ext} oz: mínimo {minimo} mm",
                )
            )
            if recomendado:
                r.append(
                    Regla(
                        "jlcpcb_anillo_recomendado",
                        "annular_width",
                        recomendado,
                        nivel="recomendado",
                        fuente=f"Drilling, anillo anular PTH {grupo} {oz_ext} oz: recomendado {recomendado} mm",
                    )
                )
        else:
            faltan.append(f"JLCPCB no publica anillo anular para {oz_ext} oz: no hay regla de anillo")

    # Capas internas (cobre a taladro).
    if multicapa:
        r.append(
            Regla(
                "jlcpcb_interna_via",
                "hole_clearance",
                0.2,
                capa="inner",
                condicion="A.Type == 'Via'",
                fuente="Traces: cobre a vía en capa interna 0.2 mm (aplicado como hole_clearance)",
            )
        )
        r.append(
            Regla(
                "jlcpcb_interna_pth",
                "hole_clearance",
                0.3,
                capa="inner",
                condicion="A.Type == 'Pad' && A.isPlated()",
                fuente="Traces: cobre a PTH en capa interna 0.3 mm (aplicado como hole_clearance)",
            )
        )
        if oz_int is not None and oz_int not in (0.5, 1, 2):
            faltan.append(f"JLCPCB solo publica cobre interno de 0.5, 1 y 2 oz; la placa tiene {oz_int} oz")

    # Outline y Legend.
    r.append(Regla("jlcpcb_borde", "edge_clearance", 0.2, fuente="Outline: cobre al borde (fresado) ≧0.2 mm"))
    r += _silk("jlcpcb", "Legend", 1.0, 0.15)
    # Sin la condición, silk_clearance también revisa serigrafía contra serigrafía (comprobado con
    # kicad-cli 10.0.8), que la fuente no pide.
    r.append(
        Regla(
            "jlcpcb_serigrafia_pad",
            "silk_clearance",
            0.15,
            nivel="recomendado",
            condicion="A.Type == 'Pad' || B.Type == 'Pad'",
            fuente="Legend: pad a serigrafía 0.15 mm",
        )
    )
    return r, faltan


def _pcbway(capas: int, oz_ext: float, oz_int: float | None) -> tuple[list[Regla], list[str]]:
    r: list[Regla] = []
    faltan: list[str] = []
    std = "Standard PCB"
    r.append(Regla("pcbway_pista", "track_width", 0.1, fuente=f"{std}: Min trace 0.1mm/4mil"))
    r.append(Regla("pcbway_separacion", "clearance", 0.1, fuente=f"{std}: Min spacing 0.1mm (4mil)"))
    r.append(Regla("pcbway_taladro", "hole_size", 0.15, maximo=6.0, fuente=f"{std}: CNC drill 0.15-6.0mm"))
    r.append(
        Regla(
            "pcbway_taladro_sin_cargo",
            "hole_size",
            0.2,
            nivel="recomendado",
            fuente=f"{std}: taladros <0.2mm tienen cargo extra",
        )
    )
    r.append(Regla("pcbway_anillo", "annular_width", 0.15, fuente=f"{std}: Min annular ring 0.15mm(6mil)"))
    r += _silk("pcbway", std, 0.8, 0.15)

    if capas >= 3:
        adv = "Advanced PCB (nivel normal)"
        um_ext = OZ_A_UM.get(oz_ext)
        externas = {18: (4, 5), 35: (5, 6), 70: (7, 8), 105: (10, 12)}
        internas = {18: (4, 4), 35: (4, 5), 70: (6, 8), 105: (8, 11)}
        if um_ext in externas:
            p, s = externas[um_ext]
            r.append(
                Regla(
                    "pcbway_pista_externa",
                    "track_width",
                    p * MIL,
                    nivel="recomendado",
                    capa="outer",
                    fuente=f"{adv} fila 15, cobre {um_ext} µm: pista ≥{p} mil",
                )
            )
            r.append(
                Regla(
                    "pcbway_separacion_externa",
                    "clearance",
                    s * MIL,
                    nivel="recomendado",
                    capa="outer",
                    fuente=f"{adv} fila 15, cobre {um_ext} µm: separación ≥{s} mil",
                )
            )
        else:
            faltan.append(f"PCBWay (Advanced) no publica pista externa para {oz_ext} oz")
        um_int = OZ_A_UM.get(oz_int) if oz_int is not None else None
        if um_int in internas:
            p, s = internas[um_int]
            r.append(
                Regla(
                    "pcbway_pista_interna",
                    "track_width",
                    p * MIL,
                    nivel="recomendado",
                    capa="inner",
                    fuente=f"{adv} fila 14, cobre {um_int} µm: pista ≥{p} mil",
                )
            )
            r.append(
                Regla(
                    "pcbway_separacion_interna",
                    "clearance",
                    s * MIL,
                    nivel="recomendado",
                    capa="inner",
                    fuente=f"{adv} fila 14, cobre {um_int} µm: separación ≥{s} mil",
                )
            )
        else:
            faltan.append(f"PCBWay (Advanced) no publica pista interna para {oz_int} oz")
        aislamiento = {4: 7, 6: 8, 8: 9}
        mil = aislamiento.get(capas, 10 if capas >= 10 else None)
        if mil:
            r.append(
                Regla(
                    "pcbway_aislamiento_interno",
                    "hole_clearance",
                    mil * MIL,
                    nivel="recomendado",
                    capa="inner",
                    fuente=f"{adv} fila 13, {capas} capas: anillo de aislamiento interno ≥{mil} mil",
                )
            )
        else:
            faltan.append(f"PCBWay no publica aislamiento interno para {capas} capas")
        r.append(
            Regla("pcbway_borde", "edge_clearance", 0.20, fuente=f"{adv} fila 19: pista a borde 0.20mm (nivel medium)")
        )
        r.append(
            Regla(
                "pcbway_borde_normal",
                "edge_clearance",
                0.25,
                nivel="recomendado",
                fuente=f"{adv} fila 19: pista a borde 0.25mm (nivel normal)",
            )
        )
        r.append(
            Regla(
                "pcbway_entre_taladros",
                "hole_to_hole",
                13 * MIL,
                fuente=f"{adv} fila 10: separación entre taladros <13mil no fabricable",
            )
        )
        r.append(
            Regla(
                "pcbway_entre_taladros_normal",
                "hole_to_hole",
                16 * MIL,
                nivel="recomendado",
                fuente=f"{adv} fila 10: separación entre taladros de componente ≥16 mil (normal)",
            )
        )
    else:
        faltan.append(
            "PCBWay no publica separación al borde ni entre taladros para 1-2 capas (la tabla Advanced es de 3 capas o más)"
        )
    return r, faltan


def reglas(fabricante: str, capas: int, oz_ext: float, oz_int: float | None = None) -> tuple[list[Regla], list[str]]:
    """Reglas del fabricante para esa placa y lo que la fuente no publica."""
    if fabricante not in FABRICANTES:
        raise SinDato(f"fabricante desconocido: {fabricante} (hay: {', '.join(FABRICANTES)})")
    fab = FABRICANTES[fabricante]
    if not 1 <= capas <= fab.capas_max:
        raise SinDato(f"{fab.nombre}: {capas} capas fuera de lo publicado (1–{fab.capas_max})")
    return (_jlcpcb if fabricante == "jlcpcb" else _pcbway)(capas, oz_ext, oz_int)


def avisos_espesor(fabricante: str, capas: int, espesor: float | None) -> list[str]:
    """Avisos si el espesor de la placa está fuera de lo publicado."""
    if espesor is None:
        return ["no se encontró el espesor de la placa en el .kicad_pcb"]
    fab = FABRICANTES[fabricante]
    avisos = []
    bajo, alto = fab.espesor_mm
    if not bajo <= espesor <= alto:
        avisos.append(f"espesor {espesor} mm fuera de {bajo}–{alto} mm ({fab.espesor_fuente})")
    if fabricante == "pcbway" and capas in _PCBWAY_ESPESOR_MIN and espesor < _PCBWAY_ESPESOR_MIN[capas]:
        avisos.append(
            f"PCBWay pide ≥{_PCBWAY_ESPESOR_MIN[capas]} mm para {capas} capas (Advanced PCB fila 27); la placa tiene {espesor} mm"
        )
    return avisos
