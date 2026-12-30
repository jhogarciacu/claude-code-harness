#!/usr/bin/env bash
# Corre todas las verificaciones del arnés: estructura, lint y formato, pruebas de cada plugin y sintaxis de scripts.
# Uso: ./pruebas.sh
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1

echo "== Estructura del marketplace y los plugins"
python3 herramientas/validar.py

echo "== Lint y formato"
# ruff es una dependencia solo de desarrollo (S1-03). uvx baja esta versión la primera vez y luego usa su copia.
# Sin ella no se puede verificar, así que cuenta como falla; las pruebas corren de todas formas.
RUFF="ruff@0.17.8" # la misma versión que exige ruff.toml
lint=0
if ! command -v uvx >/dev/null; then
    echo "✗ falta uvx (docs.astral.sh/uv): no se puede verificar el lint ni el formato"
    lint=1
else
    uvx "$RUFF" check . || lint=1
    uvx "$RUFF" format --check . || lint=1
fi

echo "== Pruebas"
total=0
fallidas=()
# Cada carpeta con archivos test_*.py, en herramientas/ y en cualquier parte de plugins/.
# Una carpeta que falla no detiene las demás: al final se listan todas las que fallaron.
while IFS= read -r carpeta; do
    if ! salida=$(python3 -m unittest discover -s "$carpeta" 2>&1); then
        echo "$salida"
        echo "✗ fallan las pruebas de $carpeta"
        fallidas+=("$carpeta")
        continue
    fi
    corridas=$(echo "$salida" | sed -n 's/^Ran \([0-9]*\) test.*/\1/p')
    echo "-- $carpeta: ${corridas:-0} pruebas"
    total=$((total + ${corridas:-0}))
done < <(find herramientas plugins -name 'test_*.py' -printf '%h\n' 2>/dev/null | sort -u)

if [ "${#fallidas[@]}" -gt 0 ]; then
    echo "✗ fallaron las pruebas de ${#fallidas[@]} carpeta(s):"
    printf '  - %s\n' "${fallidas[@]}"
    exit 1
fi

if [ "$total" -eq 0 ]; then
    echo "✗ no se ejecutó ninguna prueba"
    exit 1
fi

if [ "$lint" -ne 0 ]; then
    echo "✗ las pruebas pasan, pero el lint o el formato no"
    exit 1
fi

echo "== Sintaxis de scripts"
for script in ./*.sh; do
    bash -n "$script"
done
echo "✓ todo en verde ($total pruebas)"
