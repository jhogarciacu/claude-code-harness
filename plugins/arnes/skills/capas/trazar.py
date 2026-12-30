"""Trazabilidad de un proyecto: IDs citados que no existen y requisitos sin prueba.

Lo usan `arnes.py trazar` y /arnes:cerrar. Solo lee e informa: no cambia ni bloquea nada.

- **Dónde se define un ID:** en la primera celda de una tabla cuya primera columna es `ID` o `Fase`,
  al principio de un título (`### T-03: …`) o, en `Docs/decisiones.md`, al principio de una
  decisión (`- **D-01.** …` o la celda `Decisión` de una fila).
- **Dónde se cita:** en cualquier otro lugar de `Docs/`, `CLAUDE.md` o `README.md`. No cuentan los
  comentarios HTML, los bloques de código, el destino de los enlaces ni el `código` en línea, salvo
  que sea justo un ID (`F-01`).
- `A-17a` cuenta como definido si existe `A-17`: es una parte de esa tarea.
- **Un requisito tiene prueba** si alguna tabla de `Docs/pruebas.md` con primera columna
  `Requisito` lo nombra y la celda siguiente no está vacía. Vale la de «No verificable
  automáticamente»: ahí se dice cómo se verifica.

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

import plan

REQUISITOS = os.path.join("Docs", "requisitos.md")
PRUEBAS = os.path.join("Docs", "pruebas.md")
DECISIONES = os.path.join("Docs", "decisiones.md")
# Los prefijos que escriben las plantillas: criterio, requisito, tarea, decisión, fuente o fase,
# aceptación del cliente, hipótesis y pregunta abierta.
_ID = r"[ERTDFAHP]-\d+[a-w]?"  # sin x: `T-0x` es un ejemplo, no un ID
_CITA = re.compile(rf"(?<![\w-]){_ID}(?![\w-])")
_TITULO = re.compile(rf"^#{{1,6}}\s+\**({_ID})(?![\w-])")
_DECISION = re.compile(rf"^\s*(?:[-*]\s+|\|[^|]*\|\s*)\**({_ID})(?![\w-])")
_COMENTARIO = re.compile(r"<!--.*?-->", re.DOTALL)
_ENLACE = re.compile(r"\]\([^)]*\)")
_CODIGO = re.compile(r"`([^`]*)`")
_VACIAS = {"", "...", "…", "—", "-"}


@dataclass
class Informe:
    rotos: dict[str, list[str]] = field(default_factory=dict)  # ID citado sin definir → «archivo:línea»
    sin_prueba: list[str] = field(default_factory=list)
    requisitos: int = 0


def _documentos(proyecto: str) -> list[str]:
    """Rutas relativas de los .md de Docs/, CLAUDE.md y README.md."""
    rutas = [n for n in ("CLAUDE.md", "README.md") if os.path.isfile(os.path.join(proyecto, n))]
    for carpeta, subcarpetas, archivos in os.walk(os.path.join(proyecto, "Docs")):
        subcarpetas.sort()
        rutas += [os.path.relpath(os.path.join(carpeta, a), proyecto) for a in sorted(archivos) if a.endswith(".md")]
    return rutas


def _leer(proyecto: str, relativa: str) -> list[str]:
    """Líneas del documento sin comentarios ni bloques de código, con la numeración original."""
    try:
        with open(os.path.join(proyecto, relativa), encoding="utf-8") as f:
            texto = f.read()
    except UnicodeDecodeError:
        raise plan.ErrorPlan(f"{relativa} no está en UTF-8") from None
    lineas = _COMENTARIO.sub(lambda m: "\n" * m.group().count("\n"), texto).split("\n")
    return ["" if codigo else linea for linea, codigo in zip(lineas, plan.en_codigo(lineas))]


def _definidos(relativa: str, lineas: list[str]) -> set[str]:
    celdas = [plan.limpiar_id(f.celdas[0]) for f in plan.filas(lineas, relativa, ("ID", "Fase")) if f.celdas]
    ids = {m.group() for celda in celdas if (m := _CITA.match(celda))}  # «F-0» y también «F-0: Banco»
    patrones = [_TITULO] + ([_DECISION] if relativa == DECISIONES else [])
    return ids | {m.group(1) for linea in lineas for p in patrones if (m := p.match(linea))}


def _citados(linea: str) -> list[str]:
    linea = _ENLACE.sub("]", linea)
    linea = _CODIGO.sub(lambda m: m.group(1) if re.fullmatch(_ID, m.group(1)) else " ", linea)
    return _CITA.findall(linea)


def trazar(proyecto: str) -> Informe:
    if not os.path.isfile(os.path.join(proyecto, REQUISITOS)):
        raise plan.ErrorPlan(f"no hay {REQUISITOS} en este proyecto; arráncalo con /arnes:iniciar")
    documentos = {r: _leer(proyecto, r) for r in _documentos(proyecto)}
    definidos = set().union(*(_definidos(r, lineas) for r, lineas in documentos.items()))
    informe = Informe()
    for relativa, lineas in documentos.items():
        for n, linea in enumerate(lineas, 1):
            for cita in dict.fromkeys(_citados(linea)):
                if cita not in definidos and cita.rstrip("abcdefghijklmnopqrstuvwxyz") not in definidos:
                    informe.rotos.setdefault(cita, []).append(f"{relativa}:{n}")
    probados = {
        cita
        for f in plan.filas(documentos.get(PRUEBAS, []), PRUEBAS, ("Requisito",))
        if len(f.celdas) > 1 and f.celdas[1] not in _VACIAS
        for cita in _citados(f.celdas[0])
    }
    requisitos = [plan.limpiar_id(f.celdas[0]) for f in plan.filas(documentos[REQUISITOS], REQUISITOS)]
    requisitos = [r for r in requisitos if re.fullmatch(_ID, r)]
    informe.requisitos = len(requisitos)
    informe.sin_prueba = [r for r in requisitos if r not in probados]
    return informe
