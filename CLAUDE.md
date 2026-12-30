# claude-code-harness

El arnés de Claude Code del responsable: un núcleo (`plugins/arnes`) instalado en todos los proyectos y capas (`firmware`, `hardware`, `software`, `ia`, `sistema`) que se activan por proyecto. Las reglas generales están en `global/CLAUDE.md`, enlazado a `~/.claude/CLAUDE.md`. **Lo que diga este archivo manda** sobre ellas en este repo.

## Contexto del proyecto
- El Norte está en `Docs/contexto.md`: qué es el arnés, para quién y qué **no** es. Se lee antes de planear o proponer algo.
- `Docs/plan.md` es el índice de fases y tareas. El detalle de todas las tareas está en `Docs/tareas.md`, una sección por tarea, y cómo está hecho el arnés, en `Docs/arquitectura.md`.
- Toda tarea cita el requisito de `Docs/requisitos.md` al que sirve. Si una idea no sirve a ninguno, o choca con el Norte o con "No entra", se avisa y va a "Propuestas" del plan.
- El contexto solo cambia con el OK del responsable, y el cambio se anota en su historial y en `Docs/decisiones.md`.
- `/arnes:iniciar` y `/arnes:capas` no trabajan en este repo (a propósito): sus documentos se editan a mano, con la misma estructura de las plantillas.

## Reglas propias del proyecto
- **Todo cambio de un plugin sube su `version`** en `plugins/<plugin>/.claude-plugin/plugin.json`, y la tabla del README se actualiza.
- **Lo instalado y el desarrollo van en carpetas distintas** (S1-01). El marketplace y el `~/.claude/CLAUDE.md` global se leen de `~/Escritorio/proyectos/claude-arnes`, que se queda siempre en `main`: ahí no se edita ni se hace commit, solo `git pull --ff-only` después de cada merge. Se desarrolla en el worktree `~/Escritorio/proyectos/claude-arnes-dev`, en la rama de la tarea o del sprint. Así una rama a medio hacer no llega a los demás proyectos.
- `global/CLAUDE.md` rige en todos los proyectos desde que se guarda: un cambio ahí se anuncia en el cierre de la tarea.
- `hooks/anunciar.py` tiene su copia canónica en `plugins/arnes/hooks/`. Se edita esa y se copia a los demás plugins; `herramientas/validar.py` comprueba que sean iguales.
- Python 3 con la biblioteca estándar solamente. Los hooks nunca traban la sesión: ante un error, salen con 0 y no imprimen nada.
- Los datos de Claude Code (eventos de hooks, formato de plugins, opciones de la CLI) salen de su documentación oficial o se prueban con `claude -p`; los de herramientas externas (`kicad-cli`, fabricantes), de su documento con la fuente citada.
- Las pruebas con `claude -p` se hacen en carpetas del scratchpad, nunca en proyectos reales del responsable.
- Las plantillas de `plugins/arnes/skills/capas/plantillas/` usan marcadores `$nombre` y solo las llena `arnes.py`.

## Comandos
- Pruebas, estructura, lint, formato y sintaxis: `./pruebas.sh`
- Validar con Claude Code: `claude plugin validate .` y `claude plugin validate plugins/<plugin>`
- Trazabilidad (IDs rotos y requisitos sin prueba): `python3 plugins/arnes/skills/capas/arnes.py trazar`
- Una prueba suelta: `python3 -m unittest discover -s <carpeta del test>`
- Lint y formato (`ruff`, solo para desarrollar): los comprueba `./pruebas.sh`. Para arreglarlos: `uvx ruff@0.17.8 check --fix .` y `uvx ruff@0.17.8 format .`. La versión se cambia a la vez en `ruff.toml`, `pruebas.sh` y aquí.

## Definición de terminado
- Pruebas según `Docs/pruebas.md` (unitarias con mutación de lo nuevo y `claude -p` si cambia el comportamiento), `./pruebas.sh` en verde y `claude plugin validate` si cambió un plugin.
- Estado actualizado en `Docs/plan.md`, y verificación y cierre en la sección de la tarea en `Docs/tareas.md` (qué se verificó, cómo y qué no). Requisitos y la tabla requisito → prueba al día. Decisiones nuevas en `Docs/decisiones.md`.
- README al día si cambió algo visible para el usuario.
- Cierre con los agentes del arnés: probador → verificador → simplificador → revisor.
- **En un sprint** (por ejemplo S-1, ver `Docs/tareas.md`): una rama y un PR para todo el sprint, un commit por ítem con su ID (`S1-03: …`). Por ítem: probador si hay lógica nueva y `./pruebas.sh` en verde, más una línea de verificación en la sección del sprint. Al cerrar el sprint: verificador → simplificador → revisor una sola vez sobre la rama, y una subida de `version` por plugin tocado.

## Carpetas que no se tocan
- Las copias de `hooks/anunciar.py` en las capas: se edita la canónica del núcleo y se copia.
- `~/.claude/` (instalación y caché de plugins): se cambia con `claude plugin …`, no a mano.
