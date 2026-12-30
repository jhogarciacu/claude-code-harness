# Arquitectura del arnés

<!-- Cómo está hecho y cómo se usa el arnés. Viene del plan de A-02 a A-08; las decisiones que lo explican están en Docs/decisiones.md. -->

## Objetivo
Que cada proyecto cargue **solo lo que necesita**:

- **Un área sola.** Un proyecto de firmware carga el núcleo y `firmware`. No ve reglas de KiCad ni de MCP.
- **Varias áreas.** Por ejemplo, un servidor MCP con algo de optimización activa `ia` y `software`.
- **Proyecto completo.** Se activa `sistema` y se carga todo el arnés: las cinco áreas más las reglas que unen las capas (placa ↔ firmware ↔ host ↔ IA).

## Pilares, compositor y capas
El **núcleo** (plugin `arnes`) está en todos los proyectos y sostiene cuatro pilares:

| Pilar | Qué cubre | Con qué |
|---|---|---|
| Gobierno | Reglas, flujo de trabajo, convenciones de git e idioma | `global/CLAUDE.md`, `/arnes:tarea`, `/arnes:cerrar` |
| Gestión | Contexto (Norte), requisitos, investigación, plan y decisiones | Esqueleto `Docs/`, `contexto.py` |
| Calidad | Pruebas, revisiones, cierre de tarea y de fase, trazabilidad | Los cuatro agentes, `/arnes:cerrar`, `arnes.py trazar` |
| Protección | Lo irreversible y los secretos | Hooks `proteger_*.py`, los únicos que se cumplen con código y no solo con instrucciones |

El **compositor** (`/arnes:iniciar` y `/arnes:capas`) arma cada proyecto: crea el esqueleto y activa capas. No es una capa.

Las **capas** traen solo lo de su dominio: reglas con fuente, lista de revisión, hooks si hay algo irreversible y comandos ya probados en un caso real. No traen agentes propios. El diseño completo está en [A-14](tareas.md#a-14); las bases de datos, el despliegue y los procesos de la empresa van en `software`, y la automatización industrial espera un proyecto real.

**Trazabilidad:** `arnes.py trazar` lee `Docs/`, `CLAUDE.md` y `README.md`, e informa los IDs citados que no existen y los requisitos sin prueba. No cambia ni bloquea nada. Las reglas de qué cuenta como definición y como cita están en `skills/capas/trazar.py`.

## Cómo se usa

En cualquier proyecto se escribe **`/arnes:capas`** en el chat de Claude Code (VSCode o terminal). Muestra qué capas están activas, deja marcar las que se necesitan y aplica el cambio solo para ese proyecto.

| Caso | Qué marcar en `/arnes:capas` |
|---|---|
| Solo firmware | `firmware` |
| Firmware + app de escritorio | `firmware` y `software` |
| Servidor MCP | `ia` |
| Producto completo | `sistema` (trae las cinco) |

- La activación queda en el `.claude/settings.json` del proyecto (`enabledPlugins`), que se versiona con el proyecto.
- A nivel de usuario (en todos los proyectos) solo se instala `arnes` (núcleo).
- Las áreas se activan siempre **por proyecto**, nunca a nivel de usuario.
- Sin `/arnes:capas` también se puede, desde la terminal y en la carpeta del proyecto: `claude plugin install <área>@claude-code-harness --scope project`. El panel `/plugin` sirve en la terminal, pero no en la extensión de VSCode.

## Cómo activar el arnés en un proyecto

### Una sola vez por computador
1. Clonar el arnés y enlazar el CLAUDE.md global:
   ```bash
   git clone git@github.com:jhogarciacu/claude-code-harness.git ~/Escritorio/proyectos/claude-arnes
   ~/Escritorio/proyectos/claude-arnes/instalar.sh
   ```
2. Instalar Claude Code para terminal (si no está) y el núcleo, desde bash:
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   claude plugin marketplace add ~/Escritorio/proyectos/claude-arnes
   claude plugin install arnes@claude-code-harness
   claude plugin list            # arnes@claude-code-harness debe salir ✔ enabled
   ```
   Desde aquí, cualquier carpeta tiene el núcleo: reglas generales, los 4 agentes, `/arnes:capas` y `/arnes:iniciar` y la protección de hardware.

### Instalación estable y desarrollo (S1-01)
Claude Code lee en vivo los plugins de un marketplace agregado desde una carpeta, sin copiarlos (documentación oficial, *plugins/loading*, "In-place and copied plugins"), y el CLAUDE.md global es un enlace a la misma carpeta. Por eso lo que esté en la rama activa de `claude-arnes` es lo que cargan todos los proyectos.
- `~/Escritorio/proyectos/claude-arnes` queda siempre en `main`: es la instalación estable. Se actualiza con `git pull --ff-only` después de cada merge.
- `~/Escritorio/proyectos/claude-arnes-dev` es un `git worktree` del mismo repo, donde se trabaja la rama de la tarea o del sprint.
- No se mueve el marketplace a otra carpeta: `claude plugin marketplace remove` desinstala sus plugins y no hay comando para cambiarle la ruta (documentación oficial, *plugins/cli-reference*, "plugin marketplace remove" y "plugin marketplace add").

### Activar capas con `/arnes:capas`
1. Abrir la carpeta del proyecto con Claude Code (`code .` o `claude`) y aceptar que se confía en ella. Sin eso, Claude Code ignora la configuración del proyecto.
2. Escribir `/arnes:capas`. El comando:
   1. **muestra el estado:** qué capas están activas en este proyecto;
   2. **muestra la lista de capas** para marcar (selección múltiple). La lista sale del marketplace, así que cada capa nueva aparece sola;
   3. **aplica la selección:** activa y desactiva capas solo en este proyecto;
   4. **si la carpeta es nueva o le faltan piezas**, ofrece crear el `CLAUDE.md` (con las listas de revisión de cada capa y las secciones del proyecto: comandos, definición de terminado y carpetas protegidas), `Docs/` (contexto, requisitos, plan, pruebas, decisiones e investigación; desde A-11 se recomienda `/arnes:iniciar`) y el `.gitignore` de cada capa. **Nunca sobrescribe:** si algo ya existe, propone lo que falta y espera el OK;
   5. **recuerda el último paso:** abrir una conversación nueva para que las capas carguen. `/arnes:capas` no puede recargar la conversación en la que se ejecuta.
3. En la conversación nueva, cada capa activa anuncia "Arnés activo: <capa> <versión>". Basta con preguntar "¿qué arnés está activo?".

Para cambiar las capas después, o para quitar alguna, se vuelve a escribir `/arnes:capas`.

### Clonar un proyecto en otro computador
1. Hacer una vez la instalación por computador.
2. Clonar el proyecto, abrirlo y confiar en la carpeta.
3. Escribir `/arnes:capas`. Muestra las capas que el proyecto tiene anotadas. Si en ese computador el marketplace no viene de una carpeta local, avisa que una capa anotada puede no cargar y da el comando para instalarla (`claude plugin install <capa>@claude-code-harness --scope project`, en la terminal). Según la documentación oficial, un plugin anotado solo en el `.claude/settings.json` del proyecto no siempre se carga hasta instalarlo en el computador.

## Qué trae cada plugin

| Plugin | Depende de | Contenido |
|---|---|---|
| `arnes` (núcleo) | — | Agentes probador, verificador, simplificador y revisor. Arranque guiado `/arnes:iniciar` y Norte del proyecto al abrir la sesión (hook `contexto.py`). Comandos `/arnes:tarea` y `/arnes:cerrar` para arrancar y cerrar una tarea del plan (S1-02; la parte mecánica está en `skills/capas/plan.py`). Comandos `/arnes:capas` (menú) y `/arnes:firmware`, `/arnes:hardware`, `/arnes:software`, `/arnes:ia`, `/arnes:sistema` (atajos). `arnes.py trazar` comprueba la trazabilidad (S1-14). Hook de protección de hardware (ver decisión D-2) y de git (S1-08) |
| `firmware` | `arnes` (núcleo) | Reglas: no grabar ni tocar fuses sin OK, archivos generados de CubeMX, `sdkconfig` y Kconfig. Lista de revisión: `volatile`, ISR, pila, watchdog, endianness, timeouts de buses y estado seguro. Verificación: warnings como error, análisis estático y presupuesto de flash/RAM. El simplificador no toca drivers ni ISR sin OK |
| `hardware` | `arnes` (núcleo) | Reglas: límites eléctricos, huellas y capacidades del fabricante con fuente; no editar `.kicad_*` a mano salvo que se pida (un hook pide confirmación); ERC, DRC con paridad y BOM con `kicad-cli`; ERC/DRC en verde no es "funciona"; fabricación desde una versión con commit; seguridad física. Lista de revisión de esquemático y PCB y reglas para los agentes |
| `software` | `arnes` (núcleo) | Reglas con su fuente (A-06): bases de datos y migraciones, despliegue e infraestructura, secretos, automatización de procesos de la empresa, dependencias, optimización con medición y verificación. Hook `proteger_software.py` (`PreToolUse` sobre Bash): pide confirmación ante SQL destructivo, migraciones, despliegues, borrar volúmenes de Docker y publicar paquetes; un simulacro no pregunta. Lista de revisión: datos, secretos, entradas, errores, procesos, concurrencia, dependencias, rendimiento y portabilidad |
| `ia` | `arnes` (núcleo) | Reglas: seguridad MCP (prompt injection, permisos mínimos de herramientas, secretos), evals aparte de las pruebas con mocks, no versionar pesos ni datasets, costo de las llamadas |
| `sistema` | las cinco | Solo lo que une las capas: el protocolo entre capas tiene una única fuente (esquema) y se versiona; cambiar un lado obliga a cambiar el otro en la misma tarea; matriz de compatibilidad de versiones; pruebas de integración y HIL; trazabilidad de requisitos entre capas |

`sistema` **no copia** las reglas de las áreas: las activa con `dependencies`. Así cada regla vive en un solo lugar.

## Cómo llegan las reglas a Claude
Según la documentación oficial de plugins, el `CLAUDE.md` que está dentro de un plugin no se carga.

- **Reglas que deben estar siempre activas:** cada área tiene un `reglas.md`, y el hook `SessionStart` (`hooks/anunciar.py`, el mismo en todos los plugins) lo inyecta al empezar la sesión y después de cada compactación. Solo se carga si el área está activa en el proyecto.
- **Listas de revisión para los agentes:** `/arnes:capas` las copia al `CLAUDE.md` del proyecto.
- **Confirmado en la documentación (A-02):** los subagentes cargan toda la jerarquía de `CLAUDE.md` (usuario y proyecto). No está documentado que reciban el contexto del `SessionStart`. Por eso las listas de revisión **van al `CLAUDE.md` del proyecto**, y el plugin no las inyecta.

## Estructura del repo
Estado al 2026-12-30 (S-1). Las capas `ia` y `sistema` todavía son esqueletos.

```
.claude-plugin/marketplace.json     # lista los 6 plugins
plugins/
  arnes/      núcleo: agents/ (probador, verificador, simplificador, revisor)
              hooks/ (anunciar.py, contexto.py: Norte al abrir la sesión, proteger_hardware.py, proteger_git.py)
              skills/capas/ (arnes.py, esqueleto.py, plan.py, trazar.py, plantillas/) · skills/iniciar/, tarea/ y cerrar/ · un skill por capa
  firmware/   reglas.md · hooks/ (anunciar.py, proteger_generados.py)
  hardware/   reglas.md · hooks/ (anunciar.py, proteger_kicad.py) · skills/reglas/, skills/fabricar/ y skills/revisar/
  software/   reglas.md · hooks/ (anunciar.py, proteger_software.py)
  ia/         reglas.md · hooks/anunciar.py (esqueleto)
  sistema/    reglas.md · hooks/anunciar.py (esqueleto; depende de las otras capas)
global/CLAUDE.md                    # reglas generales (enlazado a ~/.claude/CLAUDE.md)
herramientas/validar.py             # valida marketplace, manifiestos, hooks y copias de anunciar.py
ruff.toml                           # reglas de lint y formato (solo desarrollo)
pruebas.sh                          # corre todas las verificaciones
CLAUDE.md                           # reglas de trabajo en este repo
Docs/                               # contexto, requisitos, plan, pruebas, decisiones, investigación, arquitectura y tareas
```

Las listas de revisión de cada capa no están en su plugin: viven en `plugins/arnes/skills/capas/plantillas/capas/<capa>.md` y `/arnes:capas` las copia al `CLAUDE.md` del proyecto (ver "Cómo llegan las reglas a Claude").
