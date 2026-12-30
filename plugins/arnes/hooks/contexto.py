#!/usr/bin/env python3
"""Hook SessionStart del núcleo: mantiene el proyecto atado a su Norte.

- Si el proyecto tiene `Docs/contexto.md`, inyecta a Claude (additionalContext) su bloque `## Norte`,
  recortado a LIMITE caracteres, y le recuerda que toda tarea debe servir a un requisito.
- Si no lo tiene, al abrir la sesión (o tras /clear) le pide ofrecer `/arnes:iniciar` una vez; el
  responsable puede decir que no.
- No actúa en la carpeta personal ni en `/`. En el repo del propio arnés inyecta su Norte como en cualquier
  proyecto, pero nunca ofrece `/arnes:iniciar`: allí no trabaja, a propósito.

Solo va en el núcleo (no es una copia compartida como `anunciar.py`). Si algo falla no imprime nada y
sale con 0: un contexto que no se pudo leer no debe trabar la sesión. Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import json
import os
import re
import sys

LIMITE = 2000
MARKETPLACE = "claude-code-harness"
CONTEXTO = os.path.join("Docs", "contexto.md")
_COMENTARIO = re.compile(r"<!--.*?-->", re.DOTALL)
# Un campo por llenar: la línea entera vale "..." (como la deja la plantilla), p. ej. "- **Para quién:** ...".
_SIN_LLENAR = re.compile(r"^\s*(?:-\s*)?(?:\*\*[^*\n]+\*\*\s*)?\.\.\.\s*$", re.MULTILINE)
RECORDATORIO = (
    "Antes de planear o proponer una tarea: tiene que servir a un requisito de `Docs/requisitos.md` y no "
    "chocar con el Norte ni con «No entra» de `Docs/contexto.md`. Si no sirve a ninguno, avísalo y anótala "
    "en «Propuestas» de `Docs/plan.md` en vez de hacerla. El contexto solo cambia con el OK del responsable."
)


def raiz_proyecto(carpeta: str) -> str:
    """La carpeta con `.git` más cercana hacia arriba (sin pasar de la carpeta personal), o la misma carpeta.
    Así una subcarpeta de un proyecto, o del repo del arnés, se trata como el proyecto entero."""
    casa = os.path.realpath(os.path.expanduser("~"))
    actual = os.path.realpath(carpeta)
    while actual not in (casa, os.path.dirname(actual)):
        if os.path.exists(os.path.join(actual, ".git")):
            return actual
        actual = os.path.dirname(actual)
    return os.path.realpath(carpeta)


def _excluida(carpeta: str) -> bool:
    return os.path.realpath(carpeta) in {os.path.realpath(os.path.expanduser("~")), os.path.realpath(os.sep)}


def _es_el_arnes(carpeta: str) -> bool:
    """Se reconoce por el nombre del marketplace, no por la ruta: vale en cualquier copia o worktree."""
    try:
        with open(os.path.join(carpeta, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
            return json.load(f).get("name") == MARKETPLACE
    except (OSError, ValueError, AttributeError):
        return False


def norte(texto: str) -> str | None:
    """El bloque `## Norte` sin comentarios ni líneas vacías, o None si no está o está vacío."""
    texto = _COMENTARIO.sub("", texto)
    lineas, dentro = [], False
    for linea in texto.splitlines():
        if re.match(r"##\s", linea):
            if dentro:
                break
            dentro = linea[2:].strip().lower() == "norte"
            continue
        if dentro and linea.strip():
            lineas.append(linea.rstrip())
    return "\n".join(lineas) or None


def construir(carpeta: str, origen: str = "startup") -> dict | None:
    """Salida JSON del hook, o None si no hay nada que decir."""
    carpeta = raiz_proyecto(carpeta)
    if _excluida(carpeta):
        return None
    ruta = os.path.join(carpeta, CONTEXTO)
    if not os.path.isfile(ruta):
        if origen not in ("startup", "clear") or _es_el_arnes(carpeta):
            return None  # en resume, compact o fork ya se ofreció en esta conversación
        texto = (
            "Arnés: este proyecto no tiene `Docs/contexto.md` (su Norte: qué es, para quién y qué no es). "
            "Antes de atender lo primero que pida el usuario, ofrécele en una línea arrancarlo con "
            "`/arnes:iniciar`. Si dice que no o pide otra cosa, haz lo que pide y no insistas en esta conversación."
        )
        if os.path.isfile(os.path.join(carpeta, "Docs", "vision.md")):
            texto += (
                " Tiene `Docs/vision.md` del esqueleto anterior: `/arnes:iniciar` puede pasar su contenido al contexto."
            )
        return _salida(texto)
    try:
        with open(ruta, encoding="utf-8") as f:
            bloque = norte(f.read())
    except (OSError, ValueError):
        return None
    if not bloque:
        return _salida(
            "Arnés: `Docs/contexto.md` no tiene un bloque `## Norte` con contenido. Avísale al "
            "responsable y propón completarlo. " + RECORDATORIO
        )
    sin_llenar = bool(_SIN_LLENAR.search(bloque))  # antes de recortar: el campo vacío puede quedar fuera
    if len(bloque) > LIMITE:
        bloque = (
            bloque[:LIMITE].rstrip() + "\n… (recortado: el Norte debería ser corto; léelo completo en Docs/contexto.md)"
        )
    texto = f"Norte del proyecto (de `Docs/contexto.md`):\n\n{bloque}\n\n{RECORDATORIO}"
    if sin_llenar:
        texto += " El Norte tiene campos sin llenar («...»): propón completarlos con el responsable."
    return _salida(texto)


def _salida(texto: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": texto}}


def main() -> int:
    try:
        datos = json.load(sys.stdin)
        if not isinstance(datos, dict):
            datos = {}
    except ValueError:
        datos = {}
    try:
        carpeta = datos.get("cwd") if isinstance(datos.get("cwd"), str) else None
        carpeta = carpeta or os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
        origen = datos.get("source") if isinstance(datos.get("source"), str) else "startup"
        salida = construir(carpeta, origen)
    except Exception:  # noqa: BLE001 - un hook de contexto nunca debe trabar la sesión
        return 0
    if salida is not None:
        print(json.dumps(salida, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
