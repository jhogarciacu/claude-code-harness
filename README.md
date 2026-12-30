# claude-code-harness

Arnés de trabajo propio para Claude Code. Tiene un **núcleo** que se instala una vez y vale para todos los proyectos, y **áreas** que se activan solo en los proyectos que las necesitan.

| Plugin | Estado | Qué trae |
|---|---|---|
| `arnes` (el núcleo) | ✅ 0.7.0 | Arranque guiado `/arnes:iniciar` (esqueleto de proyecto con contexto, requisitos, investigación, plan y pruebas) y Norte del proyecto al abrir cada sesión; `/arnes:tarea` y `/arnes:cerrar` para trabajar una tarea; `/arnes:capas` y atajos por capa; agentes probador, verificador, simplificador y revisor; trazabilidad con `arnes.py trazar`; protección al grabar firmware y en git, y anuncio "Arnés activo" |
| `firmware` | ✅ 0.3.0 | Reglas y lista de revisión de firmware: datasheet, grabación segura, archivos generados, código sensible y verificación según la herramienta (ESP-IDF, PlatformIO, Zephyr, CMake/Make). Pide confirmación antes de editar archivos generados (`sdkconfig`, `.ioc`, `*.pb.c`, HAL, build), también con Bash (`sed -i`, `>`, `cp`…), y, en CubeMX, solo fuera de `USER CODE` |
| `hardware` | ✅ 0.5.1 | Reglas y lista de revisión de hardware: límites eléctricos y huellas con fuente, ERC/DRC y BOM con `kicad-cli`, fabricación y seguridad física. Comandos `/hardware:reglas` (reglas de JLCPCB y PCBWay en el `.kicad_dru` y ancho de pista por corriente), `/hardware:fabricar` (Gerber, taladro, posiciones, BOM y `.zip` desde un commit, con ERC y DRC antes) y `/hardware:revisar` (revisión de la placa por riesgo, con informe). Pide confirmación antes de editar a mano archivos de KiCad (`.kicad_sch`, `.kicad_pcb`, librerías, `.kicad_pro`) y salidas de fabricación |
| `software` | ✅ 0.2.1 | Reglas y lista de revisión de software: bases de datos y migraciones, despliegue e infraestructura, secretos, automatización de procesos de la empresa, dependencias, optimización con medición y verificación según el lenguaje. Pide confirmación antes de SQL destructivo (`DROP`, `TRUNCATE`, `DELETE`/`UPDATE` sin `WHERE`), migraciones, despliegues (Terraform, kubectl, Helm, nubes y plataformas), borrar volúmenes de Docker y publicar paquetes; un simulacro (`--dry-run`, `--check`) no pregunta |
| `ia` | 🟡 esqueleto 0.1.0 (A-07) | Seguridad MCP, evals, datasets y costos |
| `sistema` | 🟡 esqueleto 0.1.0 (A-08) | Proyecto completo: activa las cuatro capas y agrega el contrato entre capas |

"Esqueleto" significa que la capa ya se puede activar, se anuncia y trae sus reglas principales; su lista de revisión completa llega en su tarea.

Las reglas generales están en `global/CLAUDE.md`, enlazado a `~/.claude/CLAUDE.md`: español, tareas aprobadas, git por ramas, honestidad al reportar y seguridad. Los agentes leen además el `CLAUDE.md` de cada proyecto, y **las reglas del proyecto mandan** sobre las globales.

## Instalación (una vez por computador)
```bash
git clone git@github.com:jhogarciacu/claude-code-harness.git ~/Escritorio/proyectos/claude-arnes
~/Escritorio/proyectos/claude-arnes/instalar.sh      # enlaza el CLAUDE.md global (respalda el que exista)
curl -fsSL https://claude.ai/install.sh | bash        # Claude Code para terminal, si no está
claude plugin marketplace add ~/Escritorio/proyectos/claude-arnes
claude plugin install arnes@claude-code-harness
claude plugin list                                    # arnes@claude-code-harness debe salir ✔ enabled
```
El núcleo queda activo en **todos** los proyectos, tanto en la terminal como en VSCode. Los comandos `claude plugin …` se escriben en bash: la extensión de VSCode no tiene el panel `/plugin`.

## Arrancar un proyecto: `/arnes:iniciar`
Todo proyecto, de cliente, producto o propio, arranca con el mismo esqueleto, use las capas que use:

| Archivo | Qué es |
|---|---|
| `Docs/contexto.md` | **El corazón del proyecto.** Empieza con el **Norte**: qué es, para quién, qué problema resuelve, qué **no** es y cuándo sale bien. Después: problema, usuarios, valor, alcance (entra y no entra), restricciones, criterios de éxito y principios. En proyectos de cliente agrega la sección Cliente (con roles, sin datos personales); en productos, Producto y mercado |
| `Docs/requisitos.md` | R-01…, con tipo, prioridad, origen y cómo se verifica |
| `Docs/plan.md` | Fases con su hito, tareas que citan su requisito y el cierre de cada fase contra los criterios de éxito |
| `Docs/pruebas.md` | Niveles, comandos, convenciones y la tabla requisito → prueba |
| `Docs/decisiones.md` | Decisiones con fecha y motivo |
| `Docs/investigacion.md` | Fuentes de los datos técnicos (F-01…) y preguntas abiertas (P-01…): lo que no se sabe queda ahí, no se inventa |
| `CLAUDE.md` y `.gitignore` | Reglas propias, comandos y definición de terminado, más las secciones de cada capa activa |

`/arnes:iniciar` pregunta si lo tienes claro:
- **Lo tengo claro:** lo cuentas a tu manera, Claude lo ordena y pregunta solo lo que falta.
- **No lo tengo claro:** Claude te ayuda a definirlo por etapas (problema, usuario, valor, alcance, restricciones, éxito).

En los dos caminos recomienda capas y muestra el borrador. Solo con tu OK, `arnes.py iniciar` crea los archivos. **Nunca sobrescribe:** en un proyecto que ya tiene algo, solo crea lo que falta y lo dice.

**El Norte en cada sesión:** al abrir Claude Code, el núcleo le pasa a Claude el Norte del proyecto y le recuerda que toda tarea debe servir a un requisito; si no, la anota como propuesta. Si el proyecto no tiene `Docs/contexto.md`, Claude te ofrece `/arnes:iniciar` una vez (puedes decir que no). No actúa en tu carpeta personal ni en `/`; en el repo del arnés pasa su Norte, pero no ofrece arrancarlo.

**Proyectos de antes de la 0.7.0:** `/arnes:capas` avisa que falta `Docs/investigacion.md` y te ofrece crearlo.

## Elegir las capas de un proyecto: `/arnes:…`
Abre la carpeta del proyecto con Claude Code (`code .` o `claude`), **acepta que confías en ella** y escribe `/arnes` en el chat. Aparecen estos comandos:

| Comando | Qué hace |
|---|---|
| `/arnes:iniciar` | **Arranque guiado** del proyecto: Norte, alcance, requisitos, capas y esqueleto (ver arriba) |
| `/arnes:capas` | **Menú.** Muestra las capas activas y pregunta qué quieres: proyecto completo, elegir capas (marcas varias), quitarlas todas o dejarlo como está |
| `/arnes:firmware` | Activa la capa firmware, sin quitar las demás |
| `/arnes:hardware` | Activa la capa hardware |
| `/arnes:software` | Activa la capa software |
| `/arnes:ia` | Activa la capa ia |
| `/arnes:sistema` | Activa el proyecto completo: las cinco capas |

- Para **quitar** capas, usa `/arnes:capas`. También acepta todo de una vez: `/arnes:capas firmware software` o `/arnes:capas ninguna`.
- Si el proyecto no tiene esqueleto, cualquiera de los comandos te ofrece `/arnes:iniciar` o, si prefieres, las plantillas vacías. **Nunca sobrescribe**: de lo que ya existe, te propone lo que falta y espera tu OK.
- **Abre una conversación nueva** para que las capas carguen y pregunta "¿qué arnés está activo?".
- No trabajan en tu carpeta personal, en `/` ni en el repo del arnés, porque ahí un cambio afectaría a todos los proyectos.
- *Probado en la terminal (`claude -p`) y en VSCode, incluido el selector de `/arnes:capas`.*

Con la capa `hardware` activa, en un proyecto de KiCad hay tres comandos más. `/hardware:fabricar` necesita `kicad-cli` 10:

| Comando | Qué hace |
|---|---|
| `/hardware:reglas` | Carga en el `.kicad_dru` las reglas mínimas de JLCPCB o PCBWay según las capas y el cobre de la placa, y calcula el ancho de pista por corriente |
| `/hardware:revisar` | Revisa la placa por riesgo a partir de su ficha (`Docs/placa.md`): cada punto con estado y evidencia, hallazgos de S0 a S4 y un informe en `Docs/revisiones/` que apruebas tú. No certifica ni bloquea `/hardware:fabricar` |
| `/hardware:fabricar` | Con el árbol de git limpio, corre ERC y DRC y genera Gerber, taladro, posiciones (sin piezas DNP), BOM con fabricante y MPN, `.zip` y sumas SHA-256 en `fabricacion/<commit>/`. Avisa si la BOM y las posiciones no cuadran o si falta un fabricante o un MPN. La BOM y las posiciones salen también en el formato de JLCPCB o PCBWay; con `--otro-fabricante "<nombre>"`, genéricas para cualquier otro |

Las capas quedan anotadas en el `.claude/settings.json` del proyecto, que se versiona con él. Con el marketplace agregado desde la carpeta local, anotarlas basta para que carguen. Para cambiarlas o quitarlas, usa `/arnes:capas`.

## Trabajar una tarea: `/arnes:tarea` y `/arnes:cerrar`
- **`/arnes:tarea T-03`** busca la tarea en `Docs/plan.md` (y su detalle en `Docs/tareas.md`, si existe), explica qué se va a hacer (archivos, enfoque, dependencias y riesgos) y **espera tu OK**. Con el OK crea la rama `T-03/<descripción>` (en un sprint se queda en la rama del sprint) y marca la tarea "En curso".
- **`/arnes:cerrar`** cierra la tarea de la rama actual con la definición de terminado del proyecto: probador → verificador → simplificador → revisor. Las propuestas del simplificador se aplican solo con tu OK, y si cambiaron algo **vuelve a pasar el verificador**. Anota qué se verificó y qué no, deja la tarea "Hecha, falta el commit" y pregunta si se hace el commit; nunca hace push.

**Al cerrar la última tarea de una fase**, compara el hito y los criterios de éxito con lo que de verdad se midió y lo anota en el plan. Lo que no se midió queda «sin medir», nunca como cumplido.

**Trazabilidad:** `/arnes:cerrar` ejecuta `arnes.py trazar`, que informa los IDs citados que no existen y los requisitos sin prueba. También puedes pedirlo en cualquier momento ("revisa la trazabilidad"). Solo informa.

El estado de la tarea lo cambia `arnes.py tarea <ID> --estado "<texto>"`, que toca solo esa celda del plan.

## Uso de los agentes
Pídelos en lenguaje natural o con `@`:
- "usa el **verificador** antes de cerrar la tarea"
- "que el **probador** escriba las pruebas de la tarea" (las diseña desde los requisitos, comprueba que fallen si se quita lo que prueban y actualiza la tabla requisito → prueba)
- "pásale el **simplificador** a la rama" (o "...y aplica los cambios")
- "que el **revisor** revise la rama antes del PR"

Orden recomendado al cerrar una tarea: **probador → verificador → simplificador → revisor**. El revisor también revisa que la tarea cite un requisito y que el cambio no se salga del alcance ni del Norte.

## Hook de git
También viene con el núcleo, así que vale en **todos** los proyectos. Claude no puede hacer dos cosas, en ningún modo; si hacen falta, las ejecutas tú:
- **`git push` a la rama principal**, incluidos `--all`, `--mirror` y el primer push de un repo nuevo. La principal es la que indica el remoto o, si no se sabe, `main` y `master`.
- **`git commit` con un `.env` o una llave privada.** `.env.example` y los certificados públicos sí se pueden.

No ve alias de git, scripts propios ni un secreto escrito dentro de otro archivo. Si la rama o la carpeta vienen en una variable (`$RAMA`), supone que son las actuales. Es una ayuda, no una garantía: para que nadie pueda subir a la principal, protégela también en GitHub.

## Hook de protección de hardware
Viene con el núcleo (plugin `arnes`), así que protege en **todos** los proyectos (decisión D-2); no hay que configurar nada. Requiere `python3` (solo biblioteca estándar).

| Decisión | Ejemplos |
|---|---|
| **Bloquea** (lo ejecutas tú a mano) | `espefuse burn_*`, `idf.py efuse-burn*`, `avrdude` escribiendo fuses o lock (incluye UPDI: `syscfg0`, `bodcfg`…, y `-T "write lfuse…"`), `STM32_Programmer_CLI -ob/-optionbytes RDP=…`, `-lockRDP1/2`, `-otp write`, `-ssp/-sfi`, `st-flash --area=option\|otp\|optcr`, `openocd … lock`/`option_write`/`options_write`, `nrfjprog --rbp`, `pio run -t fuses\|bootloader`, `picotool otp set`, `arduino-cli burn-bootloader`, `bossac -s/-l`, `stm32flash -j`, `flashrom --wp-*`, `dfu-programmer setsecure`, `minipro -c config -w`, `pymcuprog write -m fuses`, `blhost efuse-program-once`, `commander device lock`, `fastboot … lock`, `make/cmake fuses\|lockbits\|burn-fuses\|burn-lock`, y `git bisect run`/`rebase -x`/`submodule foreach` que lancen cualquiera de los anteriores |
| **Pide confirmación** | `idf.py flash`, `esptool write_flash`, `espflash flash`, `pio run -t upload`, `pio test` en una placa, `west flash`, `st-flash write`, `STM32_Programmer_CLI -w/-e/-rdu`, `openocd … program`/`program_esp`/`unlock`, `pyocd flash`, `probe-rs download`, `cargo flash/embed`, `nrfjprog --program/--eraseuicr`, `nrfutil dfu`, `avrdude -U flash:w`, `dfu-util -D`, `picotool load`, `flashrom -w`, J-Link, J-Flash, openFPGALoader, iceprog, ipecmd, pk2cmd, fastboot, bmaptool, `make/ninja/cmake flash\|upload\|program\|erase\|lock`, copiar `.uf2/.bin/.hex` a `/media/…`, `dd of=/dev/…` o `cat img > /dev/sdX`, `mkfs`/`wipefs` sobre `/dev/…`. También lo irreversible cuando solo aparece **dentro de un texto** que nadie ejecuta de forma evidente (`sed … e`, `awk system()`, `curl -d '…'`) |

**En modo automático se bloquea también lo que pide confirmación**, porque ahí nadie la responde: vale para los modos `auto`, `bypassPermissions` y `dontAsk`. Para grabar, ejecútalo tú o cambia a un modo que pregunte.

**Cómo detecta:**
- Busca la herramienta en **cualquier posición** del comando. Por eso no importan los prefijos ni la forma de lanzarla: `sudo -u x`, `timeout 30`, `nice -n 10`, `xargs`, `docker run`, `ssh host`, bucles `for/while/if`, `python3 ruta/espefuse.py`, `python -m`, `pio pkg exec --`.
- Analiza el texto entre comillas como otro comando: `bash -lc "…"`, `ssh host "…"`, `eval "…"`, `"$(…)"`, comillas invertidas.
- Ignora los programas que solo muestran texto (`echo`, `grep`, `gh`, y `git` con subcomandos como `commit`, `log` o `push` sin `-c`), salvo lo que vaya dentro de `$(…)` o de comillas invertidas fuera de comillas simples, igual que hace bash.
- Descarta el cuerpo de los heredocs (`<<'EOF' … EOF`), salvo que los reciba una shell (`bash <<EOF`, `ssh host <<EOF`).
- Así, los commits y PR que **mencionan** estos comandos no se bloquean: `git commit -m "$(cat <<'EOF' … make fuses … EOF)"`, `git commit -m '… `espefuse burn_efuse` …'`, `gh pr create --body '…'`.

**Límites:**
- Analiza el texto del comando. Un script propio (`./grabar.sh`), un `Makefile` con un nombre de objetivo raro o un programa que llame a estas herramientas por dentro **no se detecta**. Por eso la regla también está escrita en el CLAUDE.md global.
- `cargo run` con un runner de `probe-rs` o `espflash` en `.cargo/config.toml` graba la placa y **no se detecta**.
- Puede pedir confirmación de más (y en modo automático, bloquear de más): con `make flash_test` o `make lock` (en Python también es un objetivo común), con un `python -c` o `curl -d` cuyo texto incluya "make fuses", o con más de 4 niveles de comandos anidados.

Código y pruebas: `plugins/arnes/hooks/`.

## Estructura y pruebas
```
.claude-plugin/marketplace.json   # lista los plugins del arnés
plugins/<plugin>/                 # cada plugin: .claude-plugin/plugin.json, agents/, hooks/, reglas.md
global/CLAUDE.md                  # reglas generales (enlazado a ~/.claude/CLAUDE.md)
herramientas/validar.py           # valida marketplace, manifiestos, hooks y copias compartidas
ruff.toml                         # reglas de lint y formato (solo desarrollo)
pruebas.sh                        # corre todas las verificaciones
CLAUDE.md                         # reglas de trabajo en este repo
Docs/                             # documentación del arnés (ver abajo)
```
Antes de cada commit: `./pruebas.sh`. Para el lint y el formato necesita [`uv`](https://docs.astral.sh/uv/), que baja `ruff` la primera vez; el arnés instalado no lo usa.

## Actualizar
El CLAUDE.md global y los plugins se leen en vivo de la carpeta clonada, así que actualizar es traer `main`:
```bash
git -C ~/Escritorio/proyectos/claude-arnes pull --ff-only
```
Después abre una conversación nueva (o escribe `/reload-plugins`) para que carguen los cambios.

## Desarrollar el arnés
La carpeta clonada (`claude-arnes`) es la **instalación estable**: se queda en `main` y no se edita. Se desarrolla en un worktree aparte, para que una rama a medio hacer no llegue a los demás proyectos:
```bash
git -C ~/Escritorio/proyectos/claude-arnes worktree add ~/Escritorio/proyectos/claude-arnes-dev <rama>
code ~/Escritorio/proyectos/claude-arnes-dev
```
Cuando el responsable hace el merge en GitHub, se actualiza la instalación estable (sección anterior). Cada cambio de un plugin sube la `version` de su `plugin.json`.

## Documentación
El arnés usa el mismo esqueleto que exige a los proyectos:

| Documento | Qué tiene |
|---|---|
| [Docs/contexto.md](Docs/contexto.md) | El Norte: qué es el arnés, para quién, qué no es y cuándo sale bien |
| [Docs/requisitos.md](Docs/requisitos.md) | Requisitos R-01…, con cómo se verifica cada uno |
| [Docs/plan.md](Docs/plan.md) | Fases, tareas (índice), riesgos y propuestas |
| [Docs/tareas.md](Docs/tareas.md) | Todas las tareas en un archivo: qué se construye, verificación prevista y cierre |
| [Docs/pruebas.md](Docs/pruebas.md) | Niveles de prueba, convenciones y la tabla requisito → prueba |
| [Docs/decisiones.md](Docs/decisiones.md) | Decisiones con fecha y motivo |
| [Docs/investigacion.md](Docs/investigacion.md) | Fuentes de los datos técnicos y preguntas abiertas |
| [Docs/arquitectura.md](Docs/arquitectura.md) | Cómo está hecho el arnés y cómo llegan las reglas a Claude |
