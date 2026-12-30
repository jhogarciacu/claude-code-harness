"""Tareas del plan de un proyecto: buscar una por su ID y cambiar su estado.

Lo usan `arnes.py tarea` y los comandos /arnes:tarea y /arnes:cerrar.

- Una tarea es una fila de una tabla de `Docs/plan.md` cuya primera columna se llama `ID`
  (en la plantilla: `| ID | Tarea | Fase | Requisito | Estado | Verificación |`). Si no está
  en el plan, se busca en las tablas de `Docs/tareas.md` (por ejemplo, los ítems de un sprint).
- El detalle opcional de la tarea es su sección en `Docs/tareas.md`: el título que empieza
  con el ID (`### A-14: …`), hasta el siguiente título del mismo nivel o mayor.
- Cambiar el estado toca **solo** la celda `Estado` de esa fila en `Docs/plan.md`. Si la
  tabla no tiene esa forma, falla con un mensaje en vez de adivinar.

Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import os
import re
import tempfile
from dataclasses import dataclass

PLAN = os.path.join("Docs", "plan.md")
TAREAS = os.path.join("Docs", "tareas.md")
_SEPARADOR = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")
_TITULO = re.compile(r"^(#{1,6})\s+(.*)$")
_CERCO = re.compile(r"^ {0,3}(`{3,}|~{3,})")


class ErrorPlan(Exception):
    """Error que se muestra al usuario tal cual."""


@dataclass
class Fila:
    archivo: str  # ruta relativa al proyecto
    numero: int  # índice de la línea en el archivo
    encabezado: list[str]
    celdas: list[str]
    seccion: str | None  # títulos bajo los que está la tabla, de mayor a menor: «A › B»


def _barras(linea: str) -> list[int]:
    """Posiciones de las `|` que separan celdas: todas menos las escapadas (`\\|`).

    Como en las tablas de GitHub (GFM), una `|` dentro de `código` también separa celdas;
    solo `\\|` la protege.
    """
    posiciones, i = [], 0
    while i < len(linea):
        if linea[i] == "\\":
            i += 2
            continue
        if linea[i] == "|":
            posiciones.append(i)
        i += 1
    return posiciones


def en_codigo(lineas: list[str]) -> list[bool]:
    """Para cada línea, si está dentro de un bloque de código cercado (``` o ~~~), cercos incluidos."""
    marcas, cerco = [], None
    for linea in lineas:
        abre = _CERCO.match(linea)
        if cerco is None:
            if abre:
                cerco = abre.group(1)
            marcas.append(cerco is not None)
        else:
            marcas.append(True)
            if (
                abre
                and abre.group(1)[0] == cerco[0]
                and len(abre.group(1)) >= len(cerco)
                and not linea[abre.end() :].strip()
            ):
                cerco = None
    return marcas


def celdas(linea: str) -> list[str] | None:
    """Celdas de una fila de tabla, o None si la línea no es una fila `| … |`."""
    texto = linea.rstrip("\r\n")
    barras = _barras(texto)
    if len(barras) < 2 or texto[: barras[0]].strip() or texto[barras[-1] + 1 :].strip():
        return None
    return [texto[a + 1 : b].strip() for a, b in zip(barras, barras[1:])]


def limpiar_id(celda: str) -> str:
    """El ID de la primera celda, sin negritas ni enlaces (`**A-01**`, `[A-01](…)`)."""
    texto = celda.strip().strip("*_").strip()
    enlace = re.fullmatch(r"\[([^\]]*)\]\([^)]*\)", texto)
    return (enlace.group(1) if enlace else texto).strip().strip("*_").strip()


def _leer(ruta: str) -> list[str]:
    try:
        with open(ruta, encoding="utf-8", newline="") as f:
            return f.read().splitlines(keepends=True)
    except UnicodeDecodeError:
        raise ErrorPlan(f"{ruta} no está en UTF-8") from None


def filas(lineas: list[str], archivo: str, claves: tuple[str, ...] = ("ID",)) -> list[Fila]:
    """Filas de todas las tablas cuya primera columna se llama como una de `claves`."""
    encontradas, titulos, i = [], [], 0
    codigo = en_codigo(lineas)
    while i < len(lineas):
        if codigo[i]:
            i += 1
            continue
        titulo = _TITULO.match(lineas[i].rstrip("\r\n"))
        if titulo:
            nivel = len(titulo.group(1))
            titulos = [(n, texto) for n, texto in titulos if n < nivel] + [(nivel, titulo.group(2).strip())]
        encabezado = celdas(lineas[i])
        if (
            encabezado
            and encabezado[0] in claves
            and i + 1 < len(lineas)
            and _SEPARADOR.match(lineas[i + 1].rstrip("\r\n"))
        ):
            j = i + 2
            while j < len(lineas):
                fila = celdas(lineas[j])
                if fila is None:
                    break
                ruta = " › ".join(texto for n, texto in titulos if n > 1) or None
                encontradas.append(Fila(archivo, j, encabezado, fila, ruta))
                j += 1
            i = j
            continue
        i += 1
    return encontradas


def _buscar(proyecto: str, archivo: str, tarea: str) -> list[Fila]:
    ruta = os.path.join(proyecto, archivo)
    if not os.path.isfile(ruta):
        return []
    return [f for f in filas(_leer(ruta), archivo) if limpiar_id(f.celdas[0]) == tarea]


def buscar(proyecto: str, tarea: str) -> Fila:
    """La fila de la tarea: primero en Docs/plan.md y, si no está, en Docs/tareas.md."""
    if not os.path.isfile(os.path.join(proyecto, PLAN)):
        raise ErrorPlan(f"no hay {PLAN} en este proyecto; arráncalo con /arnes:iniciar")
    for archivo in (PLAN, TAREAS):
        encontradas = _buscar(proyecto, archivo, tarea)
        if len(encontradas) > 1:
            lineas = ", ".join(str(f.numero + 1) for f in encontradas)
            raise ErrorPlan(f"{tarea} aparece en varias filas de {archivo} (líneas {lineas}); deja una sola")
        if encontradas:
            return encontradas[0]
    raise ErrorPlan(f"{tarea} no está en las tablas de tareas de {PLAN} ni de {TAREAS}")


def seccion(proyecto: str, tarea: str) -> str | None:
    """El texto de la sección de la tarea en Docs/tareas.md, o None si no tiene."""
    ruta = os.path.join(proyecto, TAREAS)
    if not os.path.isfile(ruta):
        return None
    lineas = _leer(ruta)
    codigo = en_codigo(lineas)
    patron = re.compile(rf"^(#{{1,6}})\s+\**{re.escape(tarea)}\**(?=[\s:.,]|$)")
    for i, linea in enumerate(lineas):
        inicio = patron.match(linea)
        if not inicio or codigo[i]:
            continue
        nivel = len(inicio.group(1))
        fin = i + 1
        while fin < len(lineas):
            otro = _TITULO.match(lineas[fin].rstrip("\r\n"))
            if otro and not codigo[fin] and len(otro.group(1)) <= nivel:
                break
            fin += 1
        return "".join(lineas[i:fin]).rstrip() + "\n"
    return None


def cambiar_estado(proyecto: str, tarea: str, estado: str) -> tuple[str, str]:
    """Cambia la celda Estado de la tarea en Docs/plan.md. Devuelve (antes, después)."""
    estado = estado.strip()
    if not estado or "\n" in estado or "\r" in estado:
        raise ErrorPlan("el estado tiene que ser una línea de texto no vacía")
    if len(_barras(f"|{estado}|")) != 2:
        raise ErrorPlan("el estado no puede llevar `|`: rompería la tabla")
    fila = buscar(proyecto, tarea)
    if fila.archivo != PLAN:
        raise ErrorPlan(f"{tarea} no está en {PLAN} sino en {fila.archivo}: su estado se anota a mano en su sección")
    if "Estado" not in fila.encabezado:
        raise ErrorPlan(f"la tabla de {tarea} en {PLAN} no tiene columna Estado")
    columna = fila.encabezado.index("Estado")
    if columna >= len(fila.celdas):
        raise ErrorPlan(f"la fila de {tarea} en {PLAN} tiene menos celdas que el encabezado")
    ruta = os.path.join(proyecto, PLAN)
    lineas = _leer(ruta)
    linea = lineas[fila.numero]
    barras = _barras(linea)
    antes = linea[barras[columna] + 1 : barras[columna + 1]].strip()
    lineas[fila.numero] = linea[: barras[columna] + 1] + f" {estado} " + linea[barras[columna + 1] :]
    _escribir(ruta, "".join(lineas))
    return antes, estado


def _escribir(ruta: str, texto: str) -> None:
    """Escribe de forma atómica y conserva los permisos del archivo."""
    carpeta = os.path.dirname(ruta)
    modo = os.stat(ruta).st_mode & 0o777
    fd, temporal = tempfile.mkstemp(dir=carpeta, prefix=".plan.", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        os.chmod(temporal, modo)
        os.replace(temporal, ruta)
    except BaseException:
        if os.path.exists(temporal):
            os.remove(temporal)
        raise
