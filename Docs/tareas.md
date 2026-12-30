# Tareas: claude-code-harness

<!-- Todas las tareas en un solo archivo: qué se construye, verificación prevista y cierre. El índice con estado y
     requisito está en Docs/plan.md. Orden: lo siguiente arriba, lo que depende del piloto en medio y lo hecho abajo.
     Cada tarea tiene un ancla fija (#a-01, #s-1) para enlazarla. Una tarea nueva se agrega en su grupo. -->

- **Siguiente:** [S-1](#s-1) (en curso) · [A-14](#a-14)
- **Después del piloto (o con él):** [A-12](#a-12) · [A-07](#a-07) · [A-08](#a-08)
- **Hechas:** [A-01](#a-01) · [A-02](#a-02) · [A-03](#a-03) · [A-04](#a-04) · [A-05](#a-05) · [A-10](#a-10) · [A-11](#a-11) · [A-13](#a-13) · [A-06](#a-06) · [A-16](#a-16) · [A-17](#a-17)

## Siguiente

<a id="s-1"></a>

### S-1: Sprint "núcleo listo para el piloto"

- **Estado:** En curso, rama `S-1/nucleo-para-piloto` (aprobado por el responsable el 2026-12-09 con todas las recomendaciones)
- **Fase:** F-2 y F-4
- **Requisitos:** R-02, R-03, R-04, R-05, R-06, R-07, R-12, R-14 y los propuestos R-15 y R-16 (ver [A-14](#a-14))

Pedido por el responsable el 2026-12-03 para que el trabajo no sea tan tedioso. Junta en **un solo sprint, ordenado**, todo lo pendiente que **no depende del piloto**: A-14 y las propuestas del plan. Lo que depende del piloto queda para después (ver al final).

#### Cómo se trabaja un sprint (menos ceremonia, misma calidad)
| Hoy, por tarea | En el sprint |
|---|---|
| Una rama y un PR por tarea | **Una rama** (`S-1/nucleo-para-piloto`) y **un PR** al final: el responsable hace un solo merge |
| Los cuatro agentes al cerrar cada tarea | **Por ítem:** pruebas (probador, si hay lógica nueva) y `./pruebas.sh` en verde. **Al cerrar el sprint:** verificador → simplificador → revisor, una sola vez sobre toda la rama |
| Una sección larga por tarea en `Docs/tareas.md` | **Esta sección**, con una línea de verificación por ítem. Solo A-14 conserva su sección de diseño |
| Subir la versión en cada cambio de plugin | Una subida por plugin tocado, al cerrar el sprint |
| Aprobar cada tarea por separado | **Se aprueba el sprint completo** con sus decisiones (abajo). Si aparece algo nuevo, va a Propuestas y no entra al sprint |

Se mantiene: un ítem a la vez, un commit por ítem con su ID (`S1-03: …`), la rama nunca queda rota (por eso S1-01 va primero) y el reporte honesto de qué no se verificó.

#### Paso 0: cerrar lo hecho (antes del sprint) — hecho
Hecho: A-03, A-05, A-10 y A-11 entraron con el PR #4 (merge del 2026-12-02), y A-13 con A-06 en el PR #5 (merge del 2026-12-04).

Las ramas A-03 → A-05 → A-10 → A-11 → A-13 están apiladas. **Un solo PR desde `A-13/docs-del-arnes` a `main` las fusiona todas.**
1. Commit de A-13, que incluye el diseño de A-14 y este archivo.
2. Push y PR. El responsable hace un solo merge, y las tareas A-03, A-05, A-10, A-11 y A-13 quedan cerradas.

#### Ítems, en orden
Primero la base que hace seguro y más corto el resto, después la protección, luego los agentes y al final el ecosistema.

| ID | Ítem | Origen | Requisito |
|---|---|---|---|
| **Bloque 1: base** ||||
| S1-01 | Instalación estable: el marketplace se lee de un worktree en `main`, y se desarrolla en otro. Así la rama del sprint no afecta a los demás proyectos | Propuesta "Instalación estable" | R-14 |
| S1-02 | Comandos `/arnes:tarea <ID>` (arranca un ítem: lo explica, crea la rama si no existe y marca el estado) y `/arnes:cerrar` (corre los agentes de cierre en orden, vuelve a pasar el verificador si el simplificador cambió algo y actualiza el plan) | Propuesta "Comandos /tarea, /cerrar-tarea" y "Volver a pasar el verificador" | R-07 |
| S1-03 | Lint y formato de Python en `./pruebas.sh` | Propuesta "Lint y formato" | R-12 |
| S1-04 | `validar.py` revisa el frontmatter de los `SKILL.md`, y la `description` de los atajos de capa va entre comillas | Propuestas "Validar los SKILL.md" y "YAML de los atajos" | R-12 |
| **Bloque 2: protección** ||||
| S1-05 | Modo automático: grabar firmware se **bloquea** en vez de pedir confirmación | Propuesta "Modo automático y grabación" | R-02 |
| S1-06 | `proteger_generados.py` no sale con traceback ante entradas raras | Propuesta "Hook de firmware frente a entradas raras" | R-04 |
| S1-07 | Archivos generados editados por Bash (`sed -i sdkconfig`, `echo > x.pb.c`) piden confirmación | Propuesta "Archivos generados por Bash" | R-04 |
| S1-08 | Hook global: bloquea `git push` a la rama principal y el commit de `.env` o llaves | Propuesta "Hook global" | R-02 |
| S1-09 | `/arnes:capas` propone las líneas que le faltan a un `.gitignore` existente (por ejemplo `fabricacion/`) | Propuesta "`.gitignore` de proyectos ya preparados" | R-05 |
| S1-10 | Confirmar con `kicad-cli … -h` las opciones que A-05 tomó de la documentación | Propuesta "Opciones de `kicad-cli`" | R-08 |
| **Bloque 3: agentes de cierre** ||||
| S1-11 | Simplificador: revierte solo sus propias ediciones y no toca drivers, ISR ni secciones críticas sin OK | Propuesta "Simplificador" | R-07 |
| S1-12 | Revisor: detecta la rama principal con `git symbolic-ref` | Propuesta "Revisor" | R-07 |
| **Bloque 4: ecosistema (A-14)** ||||
| S1-13 | `Docs/investigacion.md` en el esqueleto y paso de preguntas abiertas en `/arnes:iniciar` | A-14 | R-03, R-15 |
| S1-14 | `arnes.py trazar`: IDs rotos y requisitos sin prueba | A-14 | R-06, R-16 |
| S1-15 | Cierre de fase contra los criterios `E-xx` en la plantilla del plan y en las reglas | A-14 | R-06 |
| S1-16 | Norte del propio arnés al abrir la sesión en este repo | Propuesta "Norte del propio arnés" | R-06 |
| S1-17 | Documentos del ecosistema: contexto (Qué es y capas), arquitectura, requisitos R-15 y R-16, README y versiones | A-14 | R-05 |

#### Decisiones del responsable, todas al aprobar el sprint
Se toman de una vez para que el sprint corra sin pararse.

| Decisión | Recomendación |
|---|---|
| Trabajar por sprints en este repo (tabla de arriba). Cambia la definición de terminado del `CLAUDE.md` del repo; el global no se toca | Sí |
| Aprobar A-14 (diseño del ecosistema) | Sí |
| S1-01: cómo se separa la instalación | Worktree estable en `main` para el marketplace instalado |
| S1-03: herramienta de lint y formato | `ruff`. Es una dependencia **de desarrollo** del repo, no del arnés instalado, que sigue siendo solo biblioteca estándar |
| S1-05: grabar en modo automático | Bloquear |
| S1-08: alcance del hook global | Solo bloquear el push a la rama principal y el commit de `.env` o llaves; nada más |

#### Después del sprint (depende del piloto, no entra en S-1)
- **S-2:** aprobar y arrancar el piloto (A-12, F-0 y F-1) → A-06 (`software` con base de datos, despliegue y procesos) y A-07 (`ia`).
- **S-3:** piloto F-2 y F-3 → A-08 (`sistema` como contrato que se genera).
- **Más adelante:** evals de comportamiento del arnés, agentes por capa, banco HIL y A-15 (`automatizacion` industrial) cuando haya un proyecto de PLC.

#### Verificación y cierre
- **S1-01 (2026-12-22):** `claude-arnes` volvió a `main` y el desarrollo pasó al worktree `claude-arnes-dev`. Verificado: `claude plugin list` sigue leyendo `arnes` 0.6.1 de `claude-arnes/plugins/arnes`; `~/.claude/CLAUDE.md` sigue apuntando a `claude-arnes/global/CLAUDE.md`; con la `version` del núcleo cambiada a 9.9.9 solo en el worktree (sin commit, revertida después), `claude -p` desde el scratchpad anunció "arnes 0.6.1". `./pruebas.sh` en verde en el worktree. No verificado: la instalación en un segundo equipo (R-14 sigue parcial) ni la extensión de VSCode abierta en el worktree. Sin lógica nueva, así que no pasa por el probador.
- **S1-02 (2026-12-22):** `/arnes:tarea` y `/arnes:cerrar` (skills nuevos del núcleo) y `arnes.py tarea <ID> [--estado]` sobre `plan.py`, que busca la fila de la tarea (primero en el plan, después en las tablas de `tareas.md`), su sección y cambia solo la celda Estado. Verificado: `test_plan.py` con 39 pruebas y mutación (37 mutaciones, 37 atrapadas). Errores reales encontrados y corregidos: `T` coincidía con el título `### T-1`; el probador encontró que un `#` dentro de un bloque de código cortaba la sección y que una comilla invertida suelta cortaba la tabla (ahora las barras se separan como en GitHub: solo `\|` protege). `./pruebas.sh` en verde (288 pruebas); `claude plugin validate` del núcleo y del marketplace en verde; `claude -p` con `--plugin-dir` del worktree en un proyecto falso del scratchpad: `/arnes:tarea T-01` explicó y se detuvo sin crear rama ni cambiar el plan, con "sí" creó `T-01/celsius-a-fahrenheit` y marcó "En curso"; `/arnes:cerrar` pasó probador y verificador, se detuvo con las propuestas del simplificador, aplicó solo la elegida, volvió a pasar el verificador, pasó el revisor, marcó "Hecha, falta el commit" con la verificación y preguntó por el commit sin hacerlo. No verificado: el uso en una sesión interactiva de VSCode y en un proyecto real.
- **A-17 en la rama (2026-12-30):** merge de `main` (`22744da`), con cinco conflictos resueltos conservando los dos lados. `./pruebas.sh` completo en verde, de una sola corrida.
- **S1-03 (2026-12-30):** `ruff` 0.17.8 dentro de `./pruebas.sh`, con `ruff.toml`. Se formatearon 22 archivos. Verificado: el árbol sintáctico no cambió, salvo en los archivos tocados a propósito (orden de imports, dos `with` unidos, la variable `l` renombrada y las pruebas nuevas). Tres pruebas nuevas en `test_pruebas_sh.py`, con un `uvx` falso para no usar la red; 6 mutaciones, 6 atrapadas. `./pruebas.sh` en verde (320 pruebas). No verificado: ARM64 ni la primera descarga sin red. Las pruebas las escribió la sesión principal, no el probador.
- **S1-04 (2026-12-30):** `validar.py` exige en cada carpeta de `skills/` un `SKILL.md` con `name` igual a la carpeta, `description` y un encabezado YAML estricto (un subconjunto, sin biblioteca). Los cinco atajos de capa llevan la descripción entre comillas. Verificado: 5 pruebas nuevas; 14 mutaciones, 14 atrapadas; los 12 `SKILL.md` se leen también con PyYAML; `./pruebas.sh` en verde (325 pruebas) y `claude plugin validate` del núcleo pasa. No revisa los archivos de `agents/`. Las pruebas las escribió la sesión principal, no el probador.
- **S1-05 (2026-12-30):** `proteger_hardware.py` lee `permission_mode` y, en `auto`, `bypassPermissions` y `dontAsk`, bloquea lo que en los demás modos pide confirmación. Los valores salen de la documentación oficial (*Hooks reference*). Verificado: 2 pruebas nuevas con 10 modos y valores raros; 5 mutaciones, 5 atrapadas; con `claude -p` y `idf.py flash` (sin `idf.py` instalado), el modo `auto` lo bloquea y el normal pregunta; las 327 pruebas del repo en verde, corridas por partes. En `bypassPermissions` y `dontAsk` no se probó con una sesión real.
- **S1-06 (2026-12-30):** `proteger_generados.py` ya no sale con traceback si `tool_name` no es texto o si la ruta o el `cwd` traen un byte nulo. Verificado: 4 entradas nuevas en la prueba de entradas inválidas; 2 mutaciones, 2 atrapadas; suite completa en verde.
- **S1-07 (2026-12-30):** `proteger_generados.py` también mira Bash: `>`, `>>`, `tee`, `sed -i`, `perl -i`, `cp`, `mv`, `install`, `truncate`, `patch` y `dd of=`, también dentro de `bash -c`. Verificado: 5 pruebas nuevas (30 comandos que preguntan y 24 que no); 23 mutaciones, 23 atrapadas; con `claude -p`, `sed -i` sobre `sdkconfig` pide confirmación y no lo cambia; suite completa en verde junto con S1-08. Límites: no ve scripts, `python -c`, `find -exec`, `xargs` ni variables, y los archivos de KiCad por Bash siguen sin cubrir.
- **S1-08 (2026-12-30):** `hooks/proteger_git.py`, nuevo en el núcleo: bloquea el `git push` a la rama principal y el commit de `.env` o llaves privadas; nada más. Verificado: 12 pruebas sobre repos temporales; 36 mutaciones, 33 atrapadas a la primera: una mostró código sobrante, que se quitó, y dos, casos sin prueba, que se agregaron; con `claude -p` y un remoto local, los dos comandos se bloquean y no se ejecutan; suite completa en verde (344 pruebas, por partes). No ve alias, scripts ni secretos dentro de otros archivos. Las pruebas de S1-05 a S1-08 las escribió la sesión principal, no el probador.
- **S1-09 (2026-12-30):** `arnes.py estado` lista lo que le falta a un `CLAUDE.md` o un `.gitignore` que ya existen, y `/arnes:capas` y los atajos ofrecen agregarlo. `fabricacion` y `/fabricacion/` cuentan como `fabricacion/`. Verificado: 2 pruebas nuevas; 5 mutaciones, 5 atrapadas; con `claude -p`, `/arnes:hardware` en un proyecto sin `fabricacion/` lo muestra y pide permiso sin escribir; suite completa en verde (346 pruebas, por partes).
- **S1-10 (2026-12-30):** con `kicad-cli` 10.0.8 se confirmaron en `-h` todas las opciones de ERC, DRC y BOM que citan las reglas, y ejecutándolos, los códigos de salida 0 (sin violaciones) y 5 (con ellas). Se agregó que `--save-board` va siempre con `--refill-zones`. No verificado: KiCad 9.
- **S1-11 y S1-12 (2026-12-30):** instrucciones de los agentes. El simplificador revierte solo lo suyo y con Edit, nunca con órdenes de git que descarten trabajo, y deja el código sensible (drivers, ISR, `volatile`, DMA…) como propuesta que necesita un OK con nombre. El revisor saca la rama principal de `refs/remotes/origin/HEAD`. Son textos, sin prueba automática: se ven en uso al cerrar el sprint.
- **S1-13 (2026-12-30):** plantilla `Docs/investigacion.md` (fuentes `F-01`, preguntas `P-01`, alternativas), campos `fuentes` y `preguntas` del borrador y paso en `/arnes:iniciar`. En un proyecto anterior, `estado` avisa que falta y `preparar` lo crea. 10 mutaciones, 10 atrapadas. Con `claude -p`, un proyecto con sensor y válvula sin elegir quedó con seis preguntas abiertas, cada una con lo que bloquea, y la versión del datasheet sin inventar. El resumen de esa sesión dijo que las preguntas estaban en `requisitos.md`: se aclaró la instrucción y no se repitió la sesión.
- **S1-14 (2026-12-30):** `arnes.py trazar` (`trazar.py`) y su paso en `/arnes:cerrar`. 32 mutaciones: 30 atrapadas al primer intento y las otras 2 después de agregar un caso para cada una. Corrido en este repo encontró A-15 citada sin fila en el plan (agregada al cerrar) y R-15 y R-16 sin prueba. Lo demás que informa es sabido: A-09 (ID sin usar), `P-01` (ejemplo del piloto) y las normas IPC A-600 y A-610, que se escriben como un ID.
- **S1-15 (2026-12-30):** tabla «Cierre de fases» en la plantilla del plan, paso en `/arnes:cerrar` y una regla en `global/CLAUDE.md`, **que rige en todos los proyectos al fusionar el sprint**. Verificado: prueba de la plantilla; con `claude -p`, en un proyecto con un criterio cumplido y otro que pide tres personas, anotó el primero con su medida, dejó el segundo «sin medir», mantuvo la fase abierta y preguntó. La sesión creó la tabla con otras columnas: ahora la instrucción las dice; no se repitió.
- **S1-16 (2026-12-30):** `contexto.py` inyecta el Norte también en este repo y sigue sin ofrecer `/arnes:iniciar`. Verificado: 3 pruebas adaptadas, una con el Norte real de este repo entero; 4 mutaciones, 4 atrapadas.
- **S1-17 (2026-12-30):** contexto (con historial), arquitectura (pilares, compositor y trazabilidad), `Docs/investigacion.md` propio con 7 fuentes y 4 preguntas abiertas, README y versiones: `arnes` 0.7.0, `firmware` 0.3.0, `hardware` 0.5.1 y `software` 0.2.1 (solo formato de `ruff`). Verificado: `claude plugin validate` de los cuatro.
- **Cierre (2026-12-30):** *verificador* sobre `84a0766`: sin fallas, 367 pruebas y los siete `claude plugin validate`. *Simplificador* (con sus instrucciones nuevas): 8 propuestas; se aplicaron 5 y se descartaron la tabla genérica de `esqueleto.py` (ata el orden de las columnas al del esquema), unificar la escritura atómica (toca la de `settings.json`, ya probada) y un bucle repetido anterior al sprint. Encontró dos errores del sprint, corregidos con su prueba: un argumento vacío (`sed -i '' …`) escondía la escritura al hook de `firmware`, y `arnes.py tarea` salía con traceback si el plan no estaba en UTF-8.
- **Revisor (2026-12-30):** 5 hallazgos importantes y 5 menores, con la entrada que los reproduce. Corregidos con su prueba:
  - `proteger_git.py` dejaba pasar el push a la principal con `cd "$(…)"`, `"$(git branch --show-current)"`, `timeout 30s`, `sudo -u`, `git checkout <archivo>` o un `cd` en un subshell; y el `.env` creado en el mismo comando o en un repo recién iniciado.
  - `<<<` y `1 << n` se tomaban por heredoc y escondían las líneas siguientes, también un `burn_efuse`. El fallo venía de antes en el hook de hardware; se corrigió en los cuatro.
  - `proteger_generados.py` no veía `cp … sdkconfig 2>/dev/null`, `perl -0pi` ni un comando con un comentario con apóstrofo; abría cualquier destino, aun un FIFO o un archivo enorme; y preguntaba por `grep patch sdkconfig`.
  - `/arnes:iniciar` rechazaba «Rev. 1.2 2023-11-15» como si fuera un teléfono.
  - `/arnes:cerrar` sin ID, en la rama de un sprint, cerraba el sprint; y el plan quedaba «falta el commit» dentro del propio commit.
  - A Propuestas: preguntas y bloqueos de más. Verificado: mutación de los cambios en los cuatro hooks y `esqueleto.py`; las que sobrevivieron llevaron a agregar casos o a quitar código que sobraba. El revisor no se volvió a pasar sobre estas correcciones.


<a id="a-14"></a>

### A-14: Ecosistema del arnés: núcleo con cuatro pilares, investigación, trazabilidad y mapa de capas

- **Estado:** Aprobada el 2026-12-09 con las tres recomendaciones de "Por decidir"; se construye en S-1 (S1-13 a S1-17)
- **Fase:** F-2 (si se aprueba, el hito de F-2 incluye A-14)
- **Requisitos:** R-03, R-05, R-06, R-13 y los propuestos R-15 y R-16 (ver abajo)

Pedida por el responsable el 2026-12-02. **Objetivo:** que el arnés sea el ecosistema de trabajo de la empresa. Una sola estructura y un solo flujo para cualquier proyecto (hardware, firmware, software, automatización, IA, bases de datos, despliegue), para que una sola persona desarrolle rápido, de forma robusta y escalable.

Este archivo es el **diseño objetivo**. Lo que ya existe no cambia de forma. A-14 construye solo lo del núcleo (ver "Qué construye A-14"), y las capas se llenan en sus propias tareas.

#### El ecosistema

```
                   ARNÉS: ecosistema de ingeniería
                                 │
                  NÚCLEO (plugin arnes, siempre activo)
   ┌───────────────┬─────────────┴───┬─────────────────┬────────────────┐
 GOBIERNO        GESTIÓN            CALIDAD            PROTECCIÓN
 reglas          contexto (Norte)   pruebas            lo irreversible
 flujo de        requisitos         revisiones         datos con fuente
  trabajo        investigación      validación         secretos y datos
 convenciones    decisiones         trazabilidad        personales
  (git, idioma)  plan y tareas
                                 │
              COMPOSITOR: /arnes:iniciar y /arnes:capas
                                 │
                   CAPAS (se activan por proyecto)
   hardware · firmware · software · automatizacion · ia · sistema
                                 │
                PROYECTOS (cliente, producto o propio)
```

- **Protección es un pilar propio**, no una regla más. Es lo que resuelve el problema del Norte, y es lo único que se cumple con código (hooks) y no solo con instrucciones.
- **El compositor arma cada proyecto:** pregunta si la idea está clara o hay que aclararla, crea el esqueleto y activa las capas. No es una capa.
- **Cada capa trae solo lo que su dominio necesita.** Las piezas comunes (agentes, flujo, documentos) viven una sola vez en el núcleo.

#### Lo básico de todo proyecto

| Necesidad | Dónde vive | Quién la hace cumplir | Hoy |
|---|---|---|---|
| Contexto | `Docs/contexto.md` (Norte) | Hook `contexto.py` en cada sesión | Sí |
| Requisitos | `Docs/requisitos.md` | `/arnes:iniciar`; toda tarea cita uno | Sí |
| **Investigación** | `Docs/investigacion.md` (**nuevo**): fuentes `F-xx` (documento, versión, sección), alternativas evaluadas y preguntas abiertas | Regla "datos con fuente": un dato técnico o una decisión cita su `F-xx` | **Falta** |
| Decisiones | `Docs/decisiones.md` | Cierre de cada tarea | Sí |
| Planificación | `Docs/plan.md` (fases con hito) | `/arnes:iniciar` | Sí |
| Tareas | Tabla del plan | Una a la vez, con OK | Sí. Propuesta: un `Docs/tareas.md` con el detalle de las tareas grandes, como en este repo |
| Pruebas | `Docs/pruebas.md` y agente probador | Definición de terminado | Sí |
| Revisiones | Agentes simplificador y revisor | Cierre de cada tarea | Sí |
| Validación | Verificador (por tarea) y criterios `E-xx` (por fase) | Cierre de tarea y **cierre de fase** | Parcial: nada compara contra los `E-xx` al cerrar una fase |
| Documentación | `README`, `CLAUDE.md` | Revisor | Parcial: el esqueleto no trae `Docs/arquitectura.md` |
| Trazabilidad | Cadena requisito → tarea → decisión → prueba → commit | Comando nuevo `arnes.py trazar` | Parcial: solo requisito → prueba, y nadie comprueba que los IDs existan |
| Protección | Hooks del núcleo y de las capas | Código: bloquea o pide confirmación | Sí en hardware y firmware; falta software y automatización |

#### Flujo estándar

**1. Arranque de un proyecto** (no cambia, se amplía):
1. Abrir la carpeta nueva. El hook ofrece `/arnes:iniciar`.
2. Elegir **lo tengo claro** (cuento el proyecto y Claude lo ordena) o **no lo tengo claro** (Claude guía por etapas).
3. **Nuevo:** lo que no se sabe todavía (componentes, normas, APIs, tecnologías por elegir) queda como **preguntas abiertas** en `Docs/investigacion.md`, en vez de inventarlo.
4. Se acuerdan el Norte, los requisitos, las fases y las capas.
5. Se muestra el borrador, se pide el OK y se crean el esqueleto y las capas. Al final se abre una conversación nueva.

**2. Cada tarea:**
1. Elegir la tarea del plan y explicar el plan (archivos, enfoque, dependencias, riesgos).
2. Con el OK, crear la rama `T-xx/<descripción>`.
3. Si falta una fuente, investigar y anotarla como `F-xx`.
4. Construir.
5. Cerrar con probador → verificador → simplificador → revisor.
6. Actualizar el plan, las decisiones y la trazabilidad.
7. Commit y PR cuando el responsable lo pida.

**3. Cierre de fase (nuevo):** comparar el hito y los criterios `E-xx` que toca la fase, y anotar qué se cumplió y qué no.

#### Mapa de capas

| Capa | Cubre | Protección (hooks) | Estado |
|---|---|---|---|
| `hardware` | Esquemático, PCB, BOM, fabricación (KiCad) | Archivos de KiCad y Gerber | Completa |
| `firmware` | Microcontroladores (ESP-IDF, STM32, …) | Grabar, fuses y archivos generados | Completa |
| `software` | **Ampliada:** apps de escritorio, web y móvil; servicios y APIs; **bases de datos y migraciones; despliegue e infraestructura**; automatización de procesos de la empresa (integraciones, scripts, ERP) | SQL destructivo, migraciones o deploy a producción, secretos; en procesos: simulacro antes de ejecutar e idempotencia | Esqueleto: se llena en A-06 con el piloto |
| `automatizacion` | **Nueva:** automatización industrial con PLC, SCADA y HMI, y buses de campo (Modbus, OPC UA, …) | Descargar el programa al PLC, forzar entradas o salidas y escribir sobre un proceso en marcha: se tratan como grabar firmware | No existe: espera un proyecto real (A-15) |
| `ia` | Modelos, MCP, evals, costos | Permisos de herramientas MCP, secretos | Esqueleto: A-07 |
| `sistema` | Solo el contrato entre capas: placa ↔ firmware ↔ app ↔ PLC ↔ IA | — | Esqueleto: A-08 |

**Partes de una capa:**
- `reglas.md`: cada regla con su fuente o el caso real que la motivó.
- Lista de revisión, que el compositor copia al `CLAUDE.md` del proyecto.
- Hooks de protección, solo si la capa tiene algo irreversible.
- Herramientas (`/<capa>:…`), solo si ya se probaron en un caso real.
- `.gitignore` y sección de pruebas.

Las capas **no traen agentes propios**: usan los cuatro del núcleo con su lista de revisión. Un agente de capa entra solo si un caso real demuestra que hace falta.

#### Decisiones
**Tomadas por el responsable (2026-12-02):**
- Bases de datos y despliegue van dentro de `software`, que conserva su nombre. No hay capa `datos` ni `aplicaciones`. Esto cierra la decisión que A-12 dejaba para el final del piloto.
- La automatización abarca dos frentes: el industrial (PLC, SCADA) y los procesos manuales y repetitivos de la empresa.

**Por decidir (con recomendación):** aprobadas las tres por el responsable el 2026-12-09.

| Decisión | Recomendación | Por qué |
|---|---|---|
| Dónde va cada frente de automatización | Industrial → capa `automatizacion`. Procesos de empresa → `software` | Los riesgos son distintos. El industrial mueve máquinas y se parece a grabar firmware. Los procesos tocan datos y sistemas de la empresa, igual que una app con base de datos |
| `sistema` | Que quede solo como contrato entre capas. "Activar todas" pasa a ser una opción de `/arnes:capas` | Separa el compositor de las reglas. **Cambia D-3** (hoy `sistema` arrastra las capas con `dependencies`) |
| Detalle de tareas en los proyectos | Opcional: un solo `Docs/tareas.md`, solo con las tareas grandes | Mantiene el plan liviano, como en este repo |

#### Qué construye A-14 (solo el núcleo)
- Plantilla `docs/investigacion.md`, más el paso de preguntas abiertas en `/arnes:iniciar`. `arnes.py` la escribe, sin sobrescribir.
- `arnes.py trazar`: revisa que cada ID citado (`R-xx`, `T-xx`, `D-xx`, `F-xx`, `E-xx`) exista y que cada requisito tenga su prueba. Solo informa; no bloquea nada.
- Paso de cierre de fase en la plantilla del plan y en las reglas globales.
- Este repo: `Docs/contexto.md` (Qué es y capas, con su historial), `Docs/arquitectura.md` (pilares y compositor) y `Docs/investigacion.md` propio.
- Subir la `version` de `arnes`, actualizar el README y anunciar el cambio de `global/CLAUDE.md`.

**Va en otras tareas:** `software` ampliado (A-06), `ia` (A-07), `sistema` como contrato y "activar todas" en el compositor (A-08) y `automatizacion` (A-15, cuando haya un caso real).

#### Hoja de ruta
1. **Cerrar lo hecho:** commit de A-13 y merge de A-03, A-05, A-10, A-11 y A-13.
2. **A-14:** el núcleo de este diseño. Va antes del piloto para que el piloto ya use investigación y trazabilidad.
3. **Aprobar A-12** (piloto) y resolver las propuestas "Modo automático y grabación" e "Instalación estable".
4. **Piloto F-0 y F-1** → A-06 (`software` con base de datos y despliegue) y A-07 (`ia`).
5. **Piloto F-2** → A-08 (`sistema` como contrato).
6. **A-15** (`automatizacion` industrial) con el primer proyecto real de PLC. La automatización de procesos entra en A-06 o con un proceso real de la propia empresa.
7. **F-4:** robustez (lint, evals del arnés, instalación estable).

#### Requisitos nuevos propuestos
Entran en `Docs/requisitos.md` al aprobar A-14.

| ID | Requisito | Cómo se verifica |
|---|---|---|
| R-15 | Todo proyecto registra sus fuentes y preguntas abiertas (`F-xx`), y los datos técnicos y las decisiones las citan | Pruebas de `esqueleto.py` y `arnes.py` con mutación, y `claude -p` de `/arnes:iniciar` |
| R-16 | La trazabilidad requisito → tarea → decisión → prueba se comprueba con una herramienta | Pruebas de `arnes.py trazar` con mutación: un ID roto o un requisito sin prueba se informa |

R-13 se amplía para incluir `software` con base de datos y despliegue, y la capa `automatizacion`.

#### Verificación prevista
- Pruebas unitarias con mutación de la plantilla nueva y de `trazar`.
- `claude -p` de `/arnes:iniciar` en el scratchpad.
- `./pruebas.sh` y `claude plugin validate` en verde.
- El selector y el flujo en VSCode los prueba el responsable.

#### Riesgos
- **Más documentos son más carga para una persona.** `investigacion.md` empieza vacío y crece solo cuando hay una fuente que citar. `trazar` informa y no bloquea.
- **La rama activa es la instalada.** Mientras A-14 esté a medias, todos los proyectos de este computador cargan esa versión.
- **Capas sin casos reales.** `automatizacion` no se crea vacía: espera un proyecto real (criterio E-03).


## Después del piloto (o con él)

<a id="a-12"></a>

### A-12: Proyecto piloto de punta a punta (monitor ambiental): probar el arnés en un proyecto real y sacar de él el contenido de A-06 a A-08 y las reglas de base de datos de `software`

- **Estado:** Plan escrito, falta aprobarlo
- **Fase:** F-3
- **Requisitos:** R-13 (y el criterio E-01) (ver `Docs/requisitos.md`)

Pedida por el responsable el 2026-12-02, después de la revisión del rumbo del arnés (ver "Propuestas" en `Docs/plan.md`). **Objetivo:** que las capas `software`, `ia` y `sistema` salgan de problemas reales y no de suposiciones, y probar con un proyecto de verdad lo que ya existe: el esqueleto de A-11, `firmware`, `hardware` (`/hardware:reglas` y `/hardware:fabricar`) y la protección al grabar.

#### El piloto
**Monitor ambiental.** Un ESP32 lee temperatura, humedad y, si hay sensor, CO2. Envía las muestras a un servicio en el computador, que las guarda en una base de datos. Un servidor MCP de solo lectura deja preguntarle a Claude por los datos ("¿cuál fue la humedad máxima de ayer?").

- **Hardware disponible** (dicho por el responsable): placa ESP32 de desarrollo, sensores sueltos e instrumentos.
- **PCB:** una placa **portadora** diseñada en KiCad, donde se enchufan el ESP32 de desarrollo y los módulos de sensores. No se diseña el circuito del ESP32.
- **Solo baja tensión:** nada conectado a la red eléctrica.
- **Repo propio**, privado y fuera de este repo. Arranca con `/arnes:iniciar` y `/arnes:sistema`. El Norte, los requisitos y el plan del piloto viven en **su** `Docs/`, y sus tareas tienen IDs propios (`P-01`…). Aquí solo se sigue A-12.

**Borrador del Norte** (punto de partida para `/arnes:iniciar`; lo cierra el responsable):
- **Para quién:** el responsable, como banco de prueba del arnés y como base de una oferta de monitoreo.
- **Problema:** no hay un proyecto real que recorra todas las capas, así que las capas `software`, `ia` y `sistema` no tienen con qué probarse.
- **Qué no es:** un producto para vender, un sistema de control (no mueve nada) ni una app móvil.
- **Sale bien si:**
  - el sistema registra **7 días seguidos** en la placa portadora fabricada;
  - Claude responde preguntas sobre esos datos por MCP;
  - cada regla nueva de A-06 a A-08 cita el caso del piloto que la motivó.

#### Fases
| Fase | Qué se hace | Hito (cómo se sabe que terminó) | Qué prueba del arnés |
|---|---|---|---|
| F-0 Arranque | Crear el repo, ejecutar `/arnes:iniciar` (camino "lo tengo claro") y `/arnes:sistema`, y elegir el stack (decisiones de abajo) | Norte firme, requisitos R-xx con su verificación, plan con fases y comandos en el `CLAUDE.md` | A-11 completo: esqueleto, hook del Norte, selector en VSCode |
| F-1 Flujo vertical en protoboard | ESP32 con un sensor → servicio en el host → base de datos → servidor MCP. Cada pieza con sus pruebas, escritas por el probador | Claude responde una pregunta con datos reales medidos en la mesa | `firmware` (datasheet citado, grabar con OK), probador, revisor de alcance; primeras fricciones de `software` e `ia` |
| F-2 Contrato entre capas | Una sola fuente del mensaje de muestra (por ejemplo, un `.proto` con nanopb). De ella salen el código del firmware y el del host, más la versión y una prueba de integración | Cambiar un campo obliga a regenerar los dos lados, y la prueba de integración lo detecta | Contenido real de `sistema` (A-08) y del hook de archivos generados |
| F-3 PCB portadora | Esquemático y PCB en KiCad, `/hardware:reglas`, ERC/DRC, `/hardware:fabricar`, pedido, montaje. El responsable la prueba en el banco | La placa fabricada corre el mismo firmware y pasa las mediciones que el responsable anota | `hardware` de punta a punta en un caso real, incluida la fabricación |
| F-4 Operación y cierre | 7 días registrando; evals del servidor MCP (preguntas con su respuesta esperada); balance de las fricciones | Norte cumplido y bitácora cerrada | Evals de `ia` (A-07); reglas de base de datos de `software` (A-06) |

#### Cómo alimenta al arnés
- **Bitácora de fricciones** en el piloto (`Docs/arnes.md`): cada vez que al arnés le falta una regla, una regla estorba o Claude se equivoca de una forma que una regla habría evitado. Se anota la fecha, la capa, qué pasó y qué regla o herramienta lo habría evitado.
- **El arnés no se cambia desde el piloto.** Cada mejora se vuelve una tarea `A-xx` en este repo, aprobada y cerrada como cualquier otra. Así se mantiene "una tarea a la vez".
- **A-06, A-07 y A-08** se escriben cuando la bitácora tenga casos de su capa: A-06 y A-07 al terminar F-1, y A-08 al terminar F-2. Pueden ir antes si un caso lo pide.
- **Bases de datos:** el piloto usa una base de datos y anota qué hizo falta (migraciones, respaldos, SQL destructivo, credenciales). Eso alimenta las reglas de base de datos de `software` (A-06). Decidido el 2026-12-02: no hay capa `datos`, va dentro de `software` (ver A-14).
- **Evals de comportamiento del arnés** (propuesta de la revisión): los casos de la bitácora en que Claude se equivocó se vuelven escenarios de `claude -p` con su resultado esperado.

#### Decisiones del responsable (en F-0, con el borrador de recomendación)
| Decisión | Recomendación | Por qué |
|---|---|---|
| Nombre y lugar del repo | `monitor-ambiental`, privado, en `~/Escritorio/proyectos/` | Privado por defecto: nada se publica sin permiso |
| Framework del firmware | ESP-IDF | La capa `firmware` ya cubre `sdkconfig`, `idf.py size` y el hook de grabación |
| Sensores | Los que ya hay en el banco, cada uno con su datasheet citado | Datos técnicos con fuente; no se compra nada para F-1 |
| Transporte ESP32 → host | MQTT por WiFi | Desacopla el firmware del servicio y se prueba con un broker local. La alternativa (HTTP) es más simple, pero acopla los dos lados |
| Base de datos | SQLite | No necesita servidor, el archivo se respalda fácil y basta para un solo nodo. Si el piloto pide más, eso mismo es información para la decisión de `datos` |
| Lenguaje del host y del MCP | Python, con el SDK oficial de MCP | Es lo que ya usa el arnés; portable a x86 y ARM64 |
| Fabricante de la PCB | JLCPCB o PCBWay | Son los que soporta `/hardware:reglas` |

#### Riesgos
- **Grabar la placa real:** cada `idf.py flash` pide OK. Si el modo automático está activo, la confirmación se resuelve sola (propuesta "Modo automático y grabación"). Conviene resolver esa propuesta antes de F-1, o trabajar el piloto sin modo automático.
- **Secretos:** la clave del WiFi y las credenciales del broker no van a git (`.env`, o `sdkconfig` con valores fuera del repo). Es el primer caso real de esa regla en firmware.
- **Plazo y costo de la PCB:** la fabricación y el envío toman semanas y cuestan. F-1 y F-2 no dependen de la placa, así que avanzan mientras llega.
- **Desvío:** el piloto puede crecer (gráficas, app, alertas). El Norte y "No entra" lo frenan, y es justo lo que se quiere probar.
- **Rama del arnés:** mientras se trabaja en una rama del arnés, el piloto carga esa versión (riesgo "instalación estable separada"). Hay que trabajar el piloto con el arnés en `main`, o resolver esa propuesta antes.

#### Verificación de A-12
- Hito de cada fase cumplido y anotado en el plan del piloto, con su verificación. Lo que necesita banco, lo verifica el responsable.
- Bitácora `Docs/arnes.md` con los casos, y cada uno resuelto: tarea `A-xx` creada, descartado con motivo o pendiente.
- Decisión sobre bases de datos registrada en "Decisiones".
- A-12 se cierra cuando F-4 termina. Las tareas `A-xx` que salgan se cierran cada una por su lado.

#### Fuera de alcance
- Vender el monitor, hacer una app móvil o controlar actuadores.
- Diseñar el circuito del ESP32 (la PCB es portadora de módulos).
- Tensión de red, baterías de litio o cargas grandes.
- Cambiar el arnés dentro del piloto: cada cambio es su propia tarea `A-xx`.


<a id="a-06"></a>

### A-06: Capa `software` completa y hook de datos y despliegue

- **Estado:** Terminada (PR #5)
- **Fase:** F-3 (adelantada el 2026-12-04)
- **Requisitos:** R-13 (ajustado: fuente oficial o regla acordada, confirmada en un proyecto real)
- **Rama:** `A-06/capa-software`, sobre A-13

Pedida con urgencia por el responsable el 2026-12-04: va a empezar un proyecto de software y lo quiere con la capa lista. Ese proyecto es el caso real que confirma o ajusta las reglas (R-13). Cambio de orden y de R-13 aprobados por el responsable (ver `Docs/decisiones.md`).

#### Qué se construye
| Archivo | Qué |
|---|---|
| `plugins/software/reglas.md` | Reglas: datos y bases de datos (SQL destructivo con OK, producción solo lectura, respaldo probado, esquema solo por migraciones, migraciones con vuelta atrás, datos sintéticos), despliegue (OK, simulacro primero, desde git, configuración por entorno), secretos, automatización de procesos de la empresa (simulacro, idempotencia, registro), código y dependencias, optimización y verificación por lenguaje |
| `plugins/software/hooks/proteger_software.py` | Hook `PreToolUse` sobre Bash: **pide confirmación** ante SQL destructivo (también dentro de `-c "…"`, heredocs y los `.sql` que recibe un cliente), migraciones (alembic, Django, Prisma, Rails, Laravel, knex, Sequelize, TypeORM, sqlx, diesel, goose, golang-migrate, dbmate, Flyway, Liquibase, Atlas, Supabase), despliegue (Terraform/OpenTofu, Pulumi, CDK, kubectl, Helm, Ansible, gcloud, aws, az y plataformas), borrar volúmenes de Docker, publicar paquetes y scripts u objetivos con nombre de despliegue (`npm run deploy`, `make migrate`). Un simulacro no pregunta; los programas de solo texto (`git`, `grep`, `echo`, `cat`) se ignoran |
| `plugins/software/hooks/test_proteger_software.py` | Pruebas del hook |
| `plugins/arnes/skills/capas/plantillas/capas/software.md` | Lista de revisión con comandos a rellenar (pruebas, base de pruebas, migraciones, despliegue y vuelta atrás) y reglas para los agentes |
| Versiones | `software` 0.2.0 y `arnes` 0.6.1 (cambió su plantilla) |

**No entra:** push a la rama principal y commit de `.env` (S1-08), herramientas `/software:…` (esperan un caso real), y la automatización industrial (A-15).

#### Verificación y cierre
- **Pruebas:** `python3 -m unittest discover -s plugins/software/hooks` → 53 pruebas en verde. Las demás carpetas también pasan: herramientas 18, `arnes/hooks` 40, `arnes/skills/capas` 71, `firmware/hooks` 20, `hardware/hooks` 8.
- **`./pruebas.sh` no termina en verde** por `test_fabricar` (hardware). El verificador lo confirmó: falla igual sobre una copia limpia del commit de A-13, y A-06 no toca hardware. Queda en Propuestas del plan. Como el script se detiene en la primera carpeta que falla, las de después se corrieron una por una.
- **Mutación:** el probador hizo 24 mutaciones y sus pruebas atraparon 23. La que sobrevive es el límite de profundidad, una mutación equivalente: el texto se acorta en cada nivel. Además, se hicieron 12 mutaciones de los arreglos posteriores y se atraparon las 12.
- **`claude plugin validate`** del marketplace, `software` y `arnes`: pasa (solo los avisos de licencia e ícono del directorio público).
- **`claude -p --plugin-dir plugins/software`** en una carpeta del scratchpad, con `--allowedTools Bash`:
  - `terraform apply -auto-approve` no se ejecutó: el hook pidió confirmación con su motivo y, sin nadie que la diera, quedó denegado aunque Bash estaba permitido.
  - `echo hola` corrió sin preguntar.
  - Repetido con el hook final, en otra carpeta: `cat borrar.sql | psql` (con un `DROP` en el archivo) quedó frenado con su motivo; `npm run dev` y `kubectl rollout status` se intentaron ejecutar sin preguntar.
- **Arreglado tras el probador** (8 errores, cada uno con su prueba):
  - el `WHERE` de otro `-c`, de un comentario o de una subconsulta eximía a un `DELETE` o `UPDATE`;
  - no se veía el SQL que llega por tubería (`cat x.sql | psql`, `echo … | psql`, `cat <<EOF | psql`) ni el `.sql` dentro de `bash -c`;
  - la marca de un heredoc y `dropdb --help` preguntaban;
  - preguntaban la ayuda (`-h`, `--help`), `ansible --syntax-check`, `docker … --dry-run` y `make -n`.
- **Arreglado tras el revisor:**
  - `EXPLAIN ANALYZE` con `DELETE`/`UPDATE`: el hook ahora pregunta, y la regla dice que esas sentencias van dentro de `BEGIN; … ROLLBACK;`;
  - borrados que no se detectaban: `ALTER TABLE … DROP` sin `COLUMN`, `DELETE`/`UPDATE` de varias tablas de MySQL, `remove({})`, `pg_restore --clean`, `mongorestore --drop`, `prisma db execute` y `npm unpublish`;
  - consultas que preguntaban de más: `kubectl rollout status`/`history`, `db:migrate:status`, `migrate:status`, `sqlflush`, `alembic --sql`, `fly scale show`, `aws … list-*`, `cargo test publish`, `npm run reset-cache`, `make release-notes`, `helm diff` y los comentarios de shell;
  - mensajes de `az group create` y `supabase functions deploy`;
  - cada regla cita su fuente (`[Fx]` o `[acordada]`);
  - `Docs/arquitectura.md` y la tabla de pruebas, al día;
  - nombres de prueba engañosos.
- **Simplificador:** se aplicó todo lo que propuso: una sola regla para pares de palabras (prisma, sqlx, diesel, supabase), la elección del script en `_publicar_js`, el `return` repetido de `main`, un comentario y los nombres de prueba. El comportamiento no cambia: lo comparó en 75 789 comandos.
- **Límites conocidos (preguntan de más, nunca bloquean):** `find -exec`, `awk` y `xargs` no se tratan como de solo texto, y el texto libre entre comillas que nombra un comando (`node avisar.js "ya hice terraform apply"`) pregunta. Por diseño, `prisma migrate dev` y `manage.py migrate` preguntan también en local, hasta que el proyecto real diga otra cosa.
- **No verificado:**
  - el diálogo de confirmación en una sesión interactiva y en VSCode (lo prueba el responsable);
  - que Claude obedezca las reglas escritas (no hay evals);
  - lint y formato (no hay herramienta; S1-03);
  - ARM64;
  - las fuentes F1 a F12: se citan de la documentación oficial, pero no se volvieron a consultar en línea en esta tarea. El proyecto real debe confirmarlas.

<a id="a-07"></a>

### A-07: Plugin `ia`

- **Estado:** Pendiente
- **Fase:** F-3
- **Requisitos:** R-13 (ver `Docs/requisitos.md`)

#### Qué se construye
Plugin `ia`

#### Verificación prevista
Igual que A-03


<a id="a-08"></a>

### A-08: Plugin `sistema` (todas las áreas + contrato entre capas)

- **Estado:** Pendiente
- **Fase:** F-3
- **Requisitos:** R-13 (ver `Docs/requisitos.md`)

#### Qué se construye
Plugin `sistema` con `dependencies`

#### Verificación prevista
Activar `sistema` en un proyecto de prueba activa las cinco áreas y sus reglas


## Hechas

<a id="a-01"></a>

### A-01: Reglas de hardware y optimización en el CLAUDE.md global + hook que protege el hardware al grabar

- **Estado:** Terminada (PR #1). Hook probado en sesión (ver A-02)
- **Fase:** F-1
- **Requisitos:** R-02, R-03 (ver `Docs/requisitos.md`)

#### Cierre y verificación
`python3 -m unittest discover -s hooks -v`: 10 pruebas en verde con 66 casos bloqueados, 77 con confirmación, 50 permitidos y 6 entradas inválidas. Incluyen los hallazgos del verificador, del simplificador y de las dos pasadas del revisor: bucles, `timeout`, `sudo -u`, `bash -lc`, `ssh`, `docker`, `git bisect run`, `option_write`, fuses UPDI, `make fuses`, y commits con heredoc o comillas invertidas que no deben bloquearse. Además: prueba de mutación (al quitar el tope de "texto que nadie ejecuta" fallan 8 casos), fuzz de 30 000 entradas sin excepciones y 2 000 segmentos en menos de 0.1 s. Probado en una sesión real de Claude Code en A-02 (bloqueo de `burn_efuse` en VSCode y confirmación de `idf.py flash` con `claude -p`)


<a id="a-02"></a>

### A-02: Estructura por áreas y plugin `nucleo`

- **Estado:** Terminada (PR #2)
- **Fase:** F-1
- **Requisitos:** R-01, R-09, R-12 (ver `Docs/requisitos.md`)

#### Qué se construye
Pasar a `plugins/`. Convertir `arnes` en `nucleo`. Listar los plugins en el marketplace. Sacar la sección de hardware del CLAUDE.md global y dejar reglas generales: datos técnicos con fuente citada y nada irreversible sin OK. Agregar `pruebas.sh` y `herramientas/validar.py`. Anuncio "Arnés activo" con `SessionStart`. Consultar la documentación para saber si los subagentes ven el contexto de `SessionStart`

#### Verificación prevista
Pruebas del hook en verde desde su nueva ubicación. JSON válidos. Prueba manual del responsable: instalar `nucleo` y ver los 3 agentes en `/agents`

#### Cierre y verificación
`./pruebas.sh` en verde con 35 pruebas: 18 del validador de estructura y 17 del hook de hardware y el anuncio de sesión, más la sintaxis de scripts. Comprobado que `pruebas.sh` sale con 1 si falla una prueba o si no se ejecuta ninguna. Cierre con verificador, simplificador (en paralelo con el revisor, porque solo propone) y revisor. Corregido lo que encontraron: comando de activación que la documentación no respalda, `reglas.md` que no está en UTF-8, validador frente a entradas mal formadas, plugins sin registrar, dependencias de otro marketplace, rutas con comillas en los hooks, tamaño de `reglas.md`, y `pruebas.sh` con cero pruebas. **Probado en Claude Code 2.1.332 (2026-11-25):** `nucleo` instalado con `claude plugin install`. Una sesión nueva (`claude -p`) recibe "Arnés activo: nucleo 0.3.0" y tiene los agentes `nucleo:revisor`, `nucleo:simplificador` y `nucleo:verificador`. `claude plugin validate` pasa para el marketplace y para `nucleo`; solo avisa que falta un ícono. **Hook en sesión real (2026-11-26):** en VSCode, `true espefuse.py burn_efuse JTAG_DISABLE` quedó bloqueado con el mensaje del arnés. Con `claude -p`, modo `default` y permiso general a Bash, `true idf.py -p /dev/ttyUSB0 flash` no se ejecutó: el arnés pidió confirmación. **Límite:** en modo automático, la misma confirmación se resolvió sin preguntar. Lo irreversible sigue bloqueado; la grabación normal puede pasar (ver propuestas)


<a id="a-03"></a>

### A-03: Capa `firmware` completa y hook de archivos generados

- **Estado:** Terminada (PR #4)
- **Fase:** F-1
- **Requisitos:** R-03, R-04 (ver `Docs/requisitos.md`)

#### Qué se construye
Plugin `firmware`: `reglas.md`, `revision.md` y `SessionStart`, con la línea "Arnés activo: …"

#### Verificación prevista
Prueba del `SessionStart` (imprime las reglas). En un proyecto de prueba con `firmware` activo, las reglas aparecen; en uno sin `firmware`, no

#### Cierre y verificación
`./pruebas.sh` en verde con 91 pruebas (12 del hook nuevo, con prueba de mutación). **Probado con `claude -p` en un proyecto con `firmware` activa:** la sesión recibe las reglas de la capa; editar `sdkconfig` con Edit, con permiso general a Edit y Write, no se aplicó porque el arnés pidió confirmación; editar dentro de un bloque `USER CODE` de CubeMX se aplicó sin preguntar. Cierre con los agentes del arnés (`arnes:verificador`, `arnes:simplificador`, `arnes:revisor`). Corregido lo que encontraron: con `replace_all` se escapaban ediciones fuera de `USER CODE`, y escribir en un bloque vacío pedía confirmación siempre. Ahora la edición se simula en memoria y se compara lo que queda fuera de los bloques. También: rutas relativas al proyecto y symlinks, bloques sin cerrar, más archivos generados (`build-*/`, `Middlewares/`, arranque y linker de CubeMX, `dependencies.lock`, `*.pb-c.c`, `*.pb.cc`) y precisiones en las reglas. 99 pruebas en verde, con pruebas de mutación de `replace_all` y de los bloques


<a id="a-04"></a>

### A-04: Comandos `/arnes:capas` y atajos por capa, y esqueleto de las cinco capas (va antes que A-03)

- **Estado:** Terminada (PR #3)
- **Fase:** F-1
- **Requisitos:** R-01, R-10 (ver `Docs/requisitos.md`)

#### Qué se construye
Comando `/arnes:capas` (skill del núcleo) y **esqueleto de las cinco capas**, para poder elegir capas desde ya. Ver más abajo en este archivo

#### Verificación prevista
Ver más abajo en este archivo

#### Flujo de `/arnes:capas`
1. **Estado.** Ejecuta `arnes.py estado` y muestra: "Capas activas en este proyecto: …" y qué falta. Si el marketplace no viene de una carpeta local, avisa que una capa anotada puede no cargar y da el comando para instalarla. Se niega a trabajar en la carpeta personal, en `/` y en el repo del arnés, porque allí un cambio afectaría a todos los proyectos.
2. **Primera pregunta** (una sola opción):
   - **Proyecto completo (sistema)**
   - **Elegir capas**
   - **Quitar todas las capas**
   - **Dejarlo como está**
3. **Segunda pregunta**, solo si se elige "Elegir capas" (selección múltiple): `firmware`, `hardware`, `software`, `ia`. El texto de la pregunta dice cuáles están activas hoy; el selector de Claude Code no permite dejarlas marcadas. `sistema` va aparte porque el selector admite como máximo 4 opciones por pregunta. Si no se marca ninguna, no se aplica nada.
4. **Aplicar.** Ejecuta `arnes.py aplicar <capas>`: activa las elegidas y desactiva las que se quitaron, solo en el `.claude/settings.json` del proyecto, sin tocar el resto de ese archivo. Después muestra el resultado.
5. **Preparar el proyecto.** Si faltan `CLAUDE.md`, `Docs/` o `.gitignore`, pregunta si se crean desde las plantillas y ejecuta `arnes.py preparar`. **Nunca sobrescribe.** Lo que ya existe se deja intacto; si le faltan secciones de capa o líneas de `.gitignore`, se informan y, con el OK, `arnes.py completar` las agrega al final.
6. **Cierre.** Pide abrir una conversación nueva para que las capas carguen, y preguntar ahí "¿qué arnés está activo?".

#### Esqueleto de cada capa
Cada una de `firmware`, `hardware`, `software`, `ia` y `sistema` lleva:
- `plugin.json`, versión 0.1.0. Las cuatro primeras dependen de `arnes` (núcleo); `sistema` depende de las cuatro.
- `hooks/hooks.json` con `SessionStart` y una copia de `anunciar.py`, idéntica a la del núcleo. `validar.py` comprueba que lo sea.
- `reglas.md` mínimo, con las reglas ya acordadas para esa capa y la nota "se completa en A-0x". La regla "sin medición no hay optimización" sale del CLAUDE.md global y pasa a `software`.

#### Archivos
| Archivo | Qué es |
|---|---|
| `plugins/arnes/skills/capas/SKILL.md` | El comando: los pasos que sigue Claude y las preguntas que hace |
| `plugins/arnes/skills/capas/arnes.py` | La lógica: `estado`, `aplicar`, `agregar`, `preparar`, `completar` y `seccion`. Biblioteca estándar |
| `plugins/arnes/skills/capas/test_arnes.py` | Pruebas de la lógica |
| `plugins/arnes/skills/{firmware,hardware,software,ia,sistema}/SKILL.md` | Atajos `/arnes:<capa>`: activan su capa con `arnes.py agregar` sin quitar las demás |
| `plugins/arnes/skills/capas/plantillas/` | `CLAUDE.md`, `Docs/` (visión, requisitos, plan, decisiones) y `.gitignore` base, más una sección por capa |
| `plugins/{firmware,hardware,software,ia,sistema}/` | El esqueleto de cada capa |
| `.claude-plugin/marketplace.json` | Registra las cinco capas |
| `global/CLAUDE.md`, `README.md`, `Docs/plan.md` | Mover la regla de medición, explicar el uso de `/arnes:capas` y registrar estado y decisiones |

#### Verificación
- `test_arnes.py`:
  - estado de un proyecto sin `.claude/`, con capas y con un `settings.json` que tiene otras claves;
  - aplicar una capa, varias, `sistema`, y quitar todas;
  - no tocar las otras claves del `settings.json`;
  - `preparar` en una carpeta vacía y en una con archivos que ya existen (no los sobrescribe);
  - JSON roto en el proyecto (error claro, sin destruir nada).
- `./pruebas.sh` en verde, y `claude plugin validate` para el marketplace y las seis carpetas.
- **Prueba real con `claude -p`** en una carpeta de prueba del scratchpad: aplicar `firmware` con `arnes.py` y comprobar que la sesión nueva anuncia "Arnés activo: firmware 0.1.0". Después, lo mismo con `sistema`, que debe anunciar las cinco capas.
- **Prueba del responsable:** en VSCode y en la terminal, escribir `/arnes:capas`, elegir capas y abrir una conversación nueva.

#### Lo que se resolvió al construirla (comprobado con `claude -p`)
- **Nombre:** Claude Code antepone el nombre del plugin a sus comandos. Por eso el plugin del núcleo se llama `arnes` y los comandos son `/arnes:capas` y `/arnes:<capa>`.
- **Cómo aplicar:** basta con anotar la capa en el `.claude/settings.json` del proyecto. Con el marketplace agregado desde la carpeta local, la sesión siguiente la carga. No hace falta `claude plugin install`.
- **`sistema`:** si se anota solo, Claude Code no carga nada (ni siquiera `sistema`), porque sus dependencias no están activas. Por eso `/arnes:sistema` (o `/arnes:capas sistema`) anota las cinco capas.
- **Ruta del marketplace:** `arnes.py` lo encuentra en `~/.claude/plugins/known_marketplaces.json` y, si no está ahí, en la carpeta del repo donde vive el skill.

#### Fuera de alcance
- `extraKnownMarketplaces` no se escribe en esta tarea, para no arriesgar que Claude Code reemplace la copia local por un clon de GitHub. Se resuelve cuando haga falta usar el arnés en otro computador.
- El contenido completo de las listas de revisión de cada capa: va en A-03 y de A-05 a A-08.

#### Cierre y verificación
`./pruebas.sh` en verde con 78 pruebas (43 de `arnes.py`). **Cambio de nombres, pedido por el responsable:** el plugin del núcleo pasa de `nucleo` a `arnes`, el menú es `/arnes:capas` y hay un atajo por capa; reinstalado en este equipo (`arnes` 0.5.0, 6 skills). Probado con `claude -p`: la sesión ve los seis comandos `arnes:…`, `/arnes:firmware` y luego `/arnes:software` dejan las dos capas activas, y la sesión siguiente anuncia arnes 0.5.0, firmware y software. Cierre con verificador, simplificador y revisor (en paralelo, porque ninguno modifica). Corregido lo que encontraron: `/arnes:capas` en la carpeta personal escribía el `settings.json` de usuario; aviso de capa que puede no cargar; escritura que rompía symlinks y permisos; errores de archivo con traceback; `Docs` como archivo; `completar` para no editar a mano; pasos del SKILL más claros. `claude plugin validate` pasa para el marketplace y las seis carpetas (solo avisos de ícono y licencia). **Probado con Claude Code 2.1.332 (`claude -p`) en una carpeta vacía:** `/arnes firmware software` activó las dos capas y preguntó antes de crear archivos; con el OK creó `CLAUDE.md` (con las secciones de revisión de las dos capas), `Docs/` y `.gitignore`; una sesión nueva en esa carpeta anunció nucleo 0.4.0, firmware 0.1.0 y software 0.1.0. Comprobado también: anotar `sistema` solo no carga nada, y anotar las cinco sí carga las cinco. **Probado en VSCode por el responsable (2026-11-26):** el plugin carga en la extensión (anuncio "Arnés activo: arnes 0.5.0", agentes y los seis comandos); en el repo del arnés `/arnes:capas` se niega, como se espera; en una carpeta de prueba muestra el selector de modo (proyecto completo o elegir capas)


<a id="a-05"></a>

### A-05: Capa `hardware` completa y hook de archivos de KiCad

- **Estado:** Terminada (PR #4)
- **Fase:** F-1
- **Requisitos:** R-03, R-04 (ver `Docs/requisitos.md`)

#### Qué se construye
Plugin `hardware`

#### Verificación prevista
Igual que A-03

#### Cierre y verificación
`./pruebas.sh` en verde con 107 pruebas (8 del hook nuevo; las dos pruebas de plantilla de firmware y hardware quedan en una). Prueba de mutación: 8 mutaciones del hook (quitar `.kicad_pcb`, la carpeta de respaldos, las mayúsculas, la decisión `ask`, la ruta relativa al proyecto, las capas Protel `.gN`, el manejo del byte nulo y el de `tool_name` que no es texto) hacen fallar las pruebas. **Probado con `claude -p` (Claude Code 2.1.332):** en un proyecto con `hardware` activa, la sesión anuncia arnes 0.5.2 y hardware 0.2.0 y cita el comando de DRC de las reglas; con permiso general a Edit, editar `placa.kicad_sch` no se aplicó porque el arnés pidió confirmación, y editar `placa.kicad_dru` sí. En un proyecto sin la capa, solo está el núcleo y la edición del `.kicad_sch` se aplica. `claude plugin validate` pasa para el marketplace y para `plugins/hardware`. Cierre con verificador, simplificador y revisor (en paralelo, porque el simplificador solo propone). Corregido lo que encontraron: `-backups` se medía en la ruta absoluta (un proyecto dentro de `viejos-backups/` preguntaba por todo) y ahora se mide relativa al proyecto; tracebacks con `tool_name` que no es texto o con byte nulo en la ruta; capas Protel `.g3`+ y `.pos` sin cubrir; `--save-board` también es solo de KiCad 10; la plantilla ya no afirma qué norma usa la calculadora de KiCad; pruebas de plantilla unidas en una con `subTest`. **No verificado:** `kicad-cli` no está instalado aquí, así que los comandos de ERC, DRC y BOM se tomaron de la documentación oficial (docs.kicad.org, manual CLI 9.0 y 10.0, secciones "Schematic ERC", "PCB DRC" y "Schematic export: bill of materials") sin ejecutarlos. Las opciones de `sch erc` y `sch export bom` vinieron de un resumen de esas páginas: conviene confirmarlas con `kicad-cli sch erc -h` al instalar KiCad


<a id="a-10"></a>

### A-10: Capa `hardware` robusta: reglas de diseño de JLCPCB y PCBWay por número de capas, ancho de pista por corriente y salidas de fabricación con un comando

- **Estado:** Terminada (PR #4)
- **Fase:** F-1
- **Requisitos:** R-08 (ver `Docs/requisitos.md`)

(El ID A-09 queda reservado para la propuesta de estrategia de pruebas.)

#### Qué se construye
1. **Reglas de diseño por fabricante y número de capas (`/hardware:reglas`):** `fabricacion.py reglas` lee las capas y el cobre del `.kicad_pcb` y escribe en el `.kicad_dru` un bloque generado con los mínimos de JLCPCB o PCBWay (ancho y separación, taladro, anillo, vías), sin tocar las reglas propias que van después. Cada valor lleva un comentario con su fuente: la fila de la página de capacidades y la fecha de consulta. Lo que la página no publica se lista como faltante.
2. **Ancho de pista por corriente:** script que calcula el ancho para capas externas e internas según corriente, cobre y aumento de temperatura, con la fórmula tomada de un documento citado. Con `--clase`, el script imprime la regla DRC para esa clase de red; se pega en el `.kicad_dru` (después del bloque del arnés) con el OK del responsable.
3. **Separación por tensión:** el arnés no trae valores; cada proyecto anota los suyos con su fuente.
4. **Salidas de fabricación de la PCB (`/hardware:fabricar`):** `fabricacion.py fabricar` se niega con cambios sin commit, corre ERC y DRC (se detiene si hay violaciones) y exporta Gerber, taladro, posiciones y BOM a `fabricacion/<versión-git>/`, más el `.zip` para el fabricante. Cada opción de `kicad-cli` se confirma con `-h` en la versión instalada.
5. **Pruebas reales** con los proyectos de demostración que trae KiCad (sin versionarlos), además de pruebas unitarias.

#### Fuera de alcance
- Archivos de ensamblaje (BOM y posiciones en el formato de cada fabricante): no se pidió.
- Valores de separación por tensión de IPC-2221.

#### Cierre y verificación
`./pruebas.sh` en verde (144 pruebas; 36 de `skills/fabricar`, las de integración con `kicad-cli` 10.0.8 sobre copias de los demos de KiCad). Probado con `claude -p --plugin-dir plugins/hardware` sobre una copia del demo `pic_programmer` con git: `/hardware:reglas jlcpcb` muestra 7 mínimos y 7 recomendados con su fuente y pide el OK sin escribir; `/hardware:fabricar` corre ERC y DRC, se detiene con 98 avisos (librerías de huellas que faltan en el demo y serigrafía sobre pads) y pide aceptarlos sin pasar `--aceptar-avisos`. Arreglados al simplificar: `fabricar` terminaba con un traceback si el fabricante no publica la combinación de la placa, y no usaba el cobre indicado con `reglas --cobre` (ahora lo lee del `.kicad_dru`); cada arreglo tiene su prueba, que falla si se quita el arreglo. Arreglado tras el revisor (reproducido con `kicad-cli` real): un `.kicad_pro` con la severidad de `track_width` en `warning` o `ignore` dejaba fabricar con pistas bajo el mínimo del fabricante; ahora las pasadas de mínimos y recomendados fuerzan las severidades a `error`, vacían las exclusiones del DRC del proyecto y toda violación de un mínimo bloquea. También: `--rehacer` ya no borra la salida anterior si la nueva se detiene, `reglas --cobre` se niega si contradice el stackup, `pista --clase` rechaza comillas, `resumen.md` lista los avisos aceptados y la plantilla `.gitignore` de la capa ignora `fabricacion/` (núcleo 0.5.3). Pruebas de mutación: quitar cada arreglo hace fallar su prueba, salvo contar todo `v_min` como error, que es una segunda defensa redundante con las severidades forzadas. Lint y formato: no verificados, no hay herramienta instalada. No verificado: que KiCad conserve el bloque del arnés tal cual al guardar desde Board Setup (si lo reformatea, `fabricar` diría que no corresponde; necesita la interfaz gráfica), la ruta con avisos aceptados desde el skill (sí la cubre `test_fabricar`), el skill en VSCode y que las páginas de los fabricantes sigan iguales después del 2026-11-26


<a id="a-11"></a>

### A-11: Esqueleto de proyecto y arranque guiado (`/arnes:iniciar`): contexto que no deja diverger el proyecto, requisitos, plan, estrategia de pruebas y agente `probador`, igual con cero, una o todas las capas. Va antes de A-06 a A-08

- **Estado:** Terminada (PR #4) (núcleo 0.6.0)
- **Fase:** F-2
- **Requisitos:** R-05, R-06, R-07 (ver `Docs/requisitos.md`)

Pedida por el responsable el 2026-11-27 para escalar su emprendimiento: todo proyecto, de cliente o propio, arranca con el mismo esqueleto, sin importar qué capas use. Absorbe la propuesta de estrategia de pruebas (el ID A-09 queda sin usar).

#### Qué se construye
1. **Esqueleto de proyecto** (plantillas del núcleo, en `plugins/arnes/skills/capas/plantillas/`):
   - `Docs/contexto.md`, **el corazón del proyecto**, que reemplaza a `vision.md`. Empieza con un bloque **"Norte"** de pocas líneas: qué es, para quién, qué problema resuelve, qué **no** es y cómo se sabe que salió bien. Después vienen problema, usuarios, propuesta de valor, alcance (entra y no entra), restricciones, criterios de éxito medibles y principios no negociables. La sección **"Cliente"** (cliente, entregables, alcance contratado, criterios de aceptación y fechas) solo aparece en proyectos para un cliente.
   - `Docs/requisitos.md`: R-01…, cada uno con prioridad, origen (contexto o cliente) y cómo se verifica.
   - `Docs/plan.md`: fases e hitos, y tareas con una columna **Requisito** (a cuál sirve cada una).
   - `Docs/pruebas.md`: niveles (unitarias, integración, sistema o banco, aceptación), comandos, convenciones de pruebas robustas, la tabla requisito → prueba y qué no se puede verificar (por ejemplo, lo que necesita hardware).
   - `Docs/decisiones.md`, igual que hoy.
   - `CLAUDE.md`: reglas propias del proyecto, comandos y definición de terminado. Remite a `Docs/contexto.md` y exige que toda tarea cite su requisito.
   - Las capas activas agregan sus secciones encima, como hoy.
2. **Arranque guiado `/arnes:iniciar`** (skill del núcleo):
   - **"Lo tengo claro":** el responsable redacta su proyecto. Claude lo reparte en las secciones del esqueleto, pregunta solo lo que falta o es ambiguo, pregunta si es para un cliente o propio, recomienda capas y muestra el borrador.
   - **"No lo tengo claro":** Claude lo ayuda a definirlo por etapas (problema, usuario, valor, alcance, restricciones, éxito) hasta que el Norte queda firme. Después sigue como en el caso anterior.
   - **Con el OK:** Claude escribe el borrador en un JSON temporal, y `arnes.py iniciar` lo vuelca en las plantillas y activa las capas. Así todo cambio sigue pasando por `arnes.py` y se puede probar.
   - **Proyecto que ya existe:** nunca sobrescribe. Propone lo que falta, y si hay `vision.md` sin `contexto.md`, propone pasarlo.
3. **Disparo al abrir la sesión:** un hook `SessionStart` nuevo, solo del núcleo (`hooks/contexto.py`; no va en `anunciar.py`, que se copia a todos los plugins). Si el proyecto no tiene `Docs/contexto.md`, le indica a Claude que ofrezca `/arnes:iniciar` antes que nada; el responsable puede decir que no. Si lo tiene, inyecta el bloque Norte, con un límite de tamaño. No actúa en la carpeta personal, en `/` ni en el repo del arnés.
4. **Que el proyecto no diverja:**
   - El revisor agrega una revisión: si el cambio se sale del alcance o va contra lo que el proyecto no es, y si la tarea cita un requisito.
   - Claude advierte antes de planear una tarea que no sirve a ningún requisito.
5. **Agente `probador`** (núcleo): diseña y escribe las pruebas de una tarea a partir de `Docs/pruebas.md` y los requisitos, y actualiza la tabla requisito → prueba. El cierre queda: probador → verificador → simplificador → revisor.
6. `/arnes:capas` sigue manejando las capas. Si falta el esqueleto, remite a `/arnes:iniciar`.

#### Verificación
- Pruebas unitarias de `arnes.py iniciar` (volcado del JSON, sección Cliente solo cuando corresponde, no sobrescribir, migración desde `vision.md`) y del hook (sin contexto, con contexto, límite de tamaño, carpetas excluidas).
- `claude -p` en proyectos de prueba en el scratchpad, con los dos caminos ("claro" y "no claro"), un proyecto de cliente, uno propio y uno que ya existe.
- El selector de preguntas solo se puede probar en una sesión interactiva: lo prueba el responsable en VSCode.

#### Fuera de alcance
- Gestión comercial (cotizaciones, facturación, contratos).
- El contenido de las capas `software`, `ia` y `sistema` (A-06 a A-08).
- Migrar automáticamente los proyectos que ya existen: solo se propone.

#### Cierre y verificación
`./pruebas.sh` en verde (193 pruebas: 23 del hook `contexto.py`, 23 de `esqueleto.py` y `arnes.py iniciar`, y la de `estado` sin contexto). Cierre: probador → verificador → simplificador → revisor. **Primera tarea real del `probador`** (corrido con `claude -p` porque esta sesión no lo tenía cargado): agregó 8 pruebas, mutó 11 puntos y encontró que el aviso de «Norte sin llenar» se perdía tras el recorte y saltaba con cualquier «...» del texto; arreglado. **Arreglado tras el revisor y el simplificador:** `tipo` que no es texto y borrador que no está en UTF-8 daban traceback; con `--escribir`, las capas se activaban aunque fallara crear el esqueleto (ahora se activan después); el simulacro mostraba capas distintas de las que se escriben; el Norte aceptaba «...» como contenido; la revisión de datos personales solo veía correos en Cliente (ahora correos y teléfonos en todo el borrador; los nombres no se pueden detectar y lo dice el skill); el hook trataba una subcarpeta como otro proyecto (ahora sube hasta la carpeta con `.git`); el skill no borraba el temporal si no había OK. Cada arreglo tiene su prueba y las mutaciones del hook y de teléfonos fallan. **Probado con `claude -p` en proyectos del scratchpad:** (1) carpeta sin contexto: Claude ofrece `/arnes:iniciar` en una línea y hace lo pedido; (2) proyecto con contexto: al pedir planear una app móvil que está en «No entra», Claude cita el Norte y el alcance, no la planea y propone anotarla en Propuestas; (3) `/arnes:iniciar` «lo tengo claro» con un cliente: arma y valida el borrador sin escribir, recomienda capas, pregunta lo que falta y, con el OK (`--continue`), escribe el esqueleto, la sección Cliente con roles y las capas; borra el borrador temporal; (4) «no lo tengo claro»: empieza por la etapa del problema con opciones, sin escribir nada; (5) `arnes:probador` aparece entre los subagentes. Arreglado al probar: `test_esqueleto.py` dejaba un `*-borrador.json` en `/tmp` por cada corrida (la limpieza usaba `proyecto/..` después de borrar el proyecto). No verificado: el selector de preguntas (AskUserQuestion) en VSCode, el agente `probador` sobre una tarea real (se verá en el proyecto piloto) y lint y formato (no hay herramienta; el verificador lo marca como lo único no verificado). Al hacer el merge: `claude plugin update arnes@claude-code-harness` en cada computador que no lea el marketplace desde esta carpeta


<a id="a-13"></a>

### A-13: Documentación del arnés con su propio esqueleto

- **Estado:** Terminada (PR #5)
- **Fase:** F-2
- **Requisitos:** R-05, R-06 (ver `Docs/requisitos.md`)

#### Qué se construye
Pedida por el responsable el 2026-12-02, antes de arrancar el piloto: "una buena estructura y documentación para un proyecto escalable y robusto". El arnés exige a los proyectos un esqueleto que él mismo no tenía. Esta tarea se lo da:

- `CLAUDE.md` en la raíz del repo: qué es, reglas propias de este repo, comandos, definición de terminado y lo que no se toca.
- `Docs/contexto.md`: el Norte del arnés. Para quién y qué no es los eligió el responsable; el resto sale del README y del plan.
- `Docs/requisitos.md` (R-01 a R-14), `Docs/pruebas.md` (niveles, convenciones y requisito → prueba) y `Docs/decisiones.md` (D-1 a D-4 y el registro).
- `Docs/plan.md` pasa a ser un índice: fases, tabla de tareas con su requisito, riesgos y propuestas.
- `Docs/tareas/A-xx.md`: un archivo por tarea, con lo que se construye, la verificación prevista y el cierre, movidos del plan sin reescribirlos.
- `Docs/arquitectura.md`: cómo está hecho y cómo se usa el arnés (la parte "Plan A-02 a A-08" del plan anterior).
- README: sección de documentación con estos archivos.

La migración la hizo un script (no versionado) que parte el plan anterior por encabezados y filas de tabla. Después se comprobó con otro script (y el revisor repitió la comparación) que no se perdió contenido del plan anterior. Los únicos cambios a propósito: los encabezados cambiaron de nivel o de nombre, "Ver Detalle de A-04" pasó a "Ver más abajo en este archivo", y el bloque "Estructura del repo" de `arquitectura.md` se reescribió porque citaba `revision.md` y una carpeta `plantillas/` en la raíz que no existen.

#### Verificación prevista
- Ninguna línea con contenido del `Docs/plan.md` anterior falta en los documentos nuevos (comprobación con un script).
- Los enlaces entre documentos apuntan a archivos que existen.
- `./pruebas.sh` en verde (no cambia código).
- El revisor confirma que los documentos dicen la verdad del repo.

#### Cierre y verificación
- Comparación por script del plan anterior (`git show HEAD:Docs/plan.md`) contra los documentos nuevos: no falta contenido, salvo los cambios a propósito descritos arriba. El revisor repitió la comparación por su cuenta y obtuvo lo mismo.
- Enlaces: ninguno roto en `README.md`, `CLAUDE.md` ni `Docs/`.
- `./pruebas.sh` en verde (193 pruebas; la tarea no cambia código ni plugins, así que no sube versiones).
- Cierre: revisor (sin hallazgos importantes; 6 menores corregidos: arquitectura que todavía nombraba `vision.md`, dos referencias que se rompieron al mover secciones, la propuesta "Plan más liviano" que seguía abierta, la frase de la migración y las pruebas de `kicad-cli` que se saltan sin KiCad). Probador y simplificador no aplican: no hay código nuevo.
- No verificado: cómo se ven las tablas en GitHub.

<a id="a-16"></a>

### A-16: Saneamiento: `main` en verde y el plan al día

- **Estado:** Terminada (PR #6)
- **Fase:** F-1
- **Requisitos:** R-08, R-12 (ver `Docs/requisitos.md`)

Usa A-16 porque S-1 ya reserva A-15 para la capa `automatizacion`.

#### Qué se construye
- **`test_fabricar` sin depender de las bibliotecas de KiCad instaladas.** La prueba exigía el nombre `lib_footprint_issues` en el resumen. Con `kicad-cli` 10.0.8 en este equipo, ese aviso ya no sale en el DRC del proyecto (sí en las pasadas de mínimos y de recomendados, donde `fabricar` no lo cuenta porque no viene de una regla del bloque). La causa exacta del cambio (versión de KiCad o bibliotecas instaladas) no se comprobó; en cualquier caso, la prueba fijaba un dato de la instalación. Ahora comprueba lo que importa: que la sección "Avisos aceptados por el responsable" del `resumen.md` nombre cada aviso con su cantidad y su tipo, cada uno en su línea (ERC y DRC del proyecto, valores recomendados). Los avisos esperados los cuenta la prueba por su cuenta a partir de los informes de esa misma corrida (`erc.json`, `drc.json` y `drc-recomendado.json`). Si la demo deja de tener avisos, la prueba falla en vez de pasar sin comprobar nada. Se corrigió el comentario que atribuía los avisos a las bibliotecas.
- **`pruebas.sh` corre todas las carpetas aunque una falle.** Antes se detenía en la primera carpeta en rojo, y así las 53 pruebas de `software` no corrieron el 2026-12-04. Ahora junta los fallos, al final lista las carpetas que fallaron y sale con 1. Lo cubre `herramientas/test_pruebas_sh.py` (nuevo), que corre una copia del script en un repo falso temporal.
- Documentos al día: estados de A-03, A-05, A-06, A-10, A-11 y A-13 (PR #4 y #5), F-1 terminada, Paso 0 de S-1 hecho y la propuesta "`test_fabricar` en rojo" cerrada.
- `hardware` sube a 0.3.1 porque cambia una de sus pruebas.

No entra: el arreglo de `proteger_generados.py` (es el ítem S1-06 del sprint), ni lint ni el modo automático (S-1).

#### Verificación prevista
- `test_fabricar` en verde con `kicad-cli` 10.0.8, y en rojo si el resumen dice solo "sí" (mutación).
- Con una prueba de hardware rota a propósito, las carpetas siguientes (incluida `software`) corren igual y `pruebas.sh` sale con 1 y nombra la carpeta.
- `./pruebas.sh` en verde y `claude plugin validate` del marketplace y de `hardware`.

#### Cierre y verificación
- `test_fabricar` pasa con `kicad-cli` 10.0.8 en este equipo (28 s). En esta instalación hay 0 avisos de ERC y DRC del proyecto y 13 `silk_over_copper (warning)` de valores recomendados. Hallazgo de la tarea: el informe `drc-recomendado.json` también trae `lib_footprint_issues` y `silk_edge_clearance`, pero `fabricar` no los cuenta porque no vienen de una regla del bloque del arnés. La prueba aplica el mismo filtro.
- Mutaciones mías (`fabricacion.py` restaurado copiando un respaldo del scratchpad, no con git; árbol limpio después): (1) las dos líneas de la sección dicen "sí" → falla (`'13 silk_over_copper (warning)' not found in 'sí'`); (2) `resumen()` suma 1 a cada cantidad → falla (`… not found in '14 silk_over_copper (warning)'`).
- Probador: encontró dos casos que la primera versión de la prueba dejaba pasar: avisos de más en "Valores recomendados" (quitando el filtro por regla del bloque solo en esa pasada) y la línea "ERC y DRC del proyecto" borrada (hoy no tiene avisos, así que no se revisaba). La prueba ahora exige el conjunto exacto de avisos por línea, y `ninguna` cuando no hay. Las cuatro mutaciones la hacen fallar. En `test_pruebas_sh.py`, volver a `exit 1` en vez de `continue`, o quitar el `exit 1` final, la hace fallar. Las del probador se restauraron con Edit y se comprobaron con `cmp`.
- Sin cubrir: las líneas de aviso de espesor (`avisos_placa`) de la sección, porque la demo no las genera.
- `pruebas.sh`: con una clase `RotaAProposito` agregada a `plugins/hardware/hooks/test_proteger_kicad.py`, corrieron `fabricar` (36) y `software` (53) después de la carpeta rota, el script listó `plugins/hardware/hooks` y salió con 1. Prueba restaurada. Sin la falla: 249 pruebas en verde (246 más las 3 de `test_pruebas_sh.py`), salida 0.
- `claude plugin validate .` y `claude plugin validate plugins/hardware`: pasan (sin errores; los avisos de LICENSE e icono ya estaban antes).
- Verificador: 249 pruebas en verde, las 7 de `PruebasKiCad` corrieron (0 saltadas), versión 0.3.1 igual en `plugin.json` y README. En los informes de la demo, `drc-minimos.json` y `drc-recomendado.json` traen 5 `lib_footprint_issues` y 4 `silk_edge_clearance`, y `drc.json` ninguno. Pidió corregir cinco cosas en los documentos (fechas del Paso 0, R-12, F-1, la causa del aviso y cómo se restauraron las mutaciones), y ya están corregidas.
- Simplificador: dos cambios menores aplicados en la prueba (clave del conteo sin repetir, `l` → `fila`). Además, por una observación suya, la pasada de recomendados ya no quita repetidas, igual que `fabricar`.
- Revisor: sin hallazgos importantes. Menores: este cierre incompleto (corregido); el filtro de recomendados de la prueba (`regla_de(v) is not None`) es más laxo que el de `fabricar` (`in nombres`), y hoy da lo mismo porque la copia del `.kicad_dru` solo tiene esas reglas; y R-12 encaja algo forzado con `test_pruebas_sh.py` (ver Propuestas del plan).
- No verificado: la prueba en un equipo con otra versión de KiCad o con otras bibliotecas instaladas (no hay otro equipo). El cambio busca justo eso, pero no se probó ahí.


<a id="a-17"></a>

### A-17: Estándar de diseño y fabricación de PCB en la capa `hardware`

- **Estado:** Terminada (PR #7, merge del 2026-12-30)
- **Fase:** F-1 (posterior al hito)
- **Requisitos:** R-08 (A-17a) y R-03 (A-17b); criterio E-03

El responsable trajo el 2026-12-30 un borrador de estándar (`PCB_DESIGN_MANUFACTURING_STANDARD.md`, no versionado) y pidió auditarlo y decidir qué entra. Debe quedar antes de la fase F-3 del piloto (PCB portadora).

#### Auditoría del borrador
- **Sirve:** no inventar requisitos, no dar por bueno lo no verificable, separar capacidad del fabricante de seguridad, liberación por una persona.
- **Normas IPC según la tabla de revisiones de IPC** (electronics.org/ipc-document-revision-table, consultada el 2026-12-30): "No Longer Maintained" IPC-2141 (rev. A, 3/04), 2152 (8/09), 2615 (7/00), 4761 (7/06) y 7351 (rev. B, 6/10). Sin esa marca: 2221 (rev. C, 12/23), 2222 (rev. B, 10/20), 6012 (rev. F, 9/23), 7352 (7/23), A-600 (rev. M, 5/25), A-610 (rev. J, 3/24) y J-STD-001 (rev. J, 4/24).
- **IEC** (webstore.iec.ch, por búsqueda web, 2026-12-30): 60664-1 ed. 3.0 (2020) con enmienda 1 de 2025; 62368-1 ed. 4.0 (2023). Las demás normas del borrador no se revisaron.
- **Fallos del arnés que mostró el contraste:** la BOM salía sin fabricante ni MPN, y las posiciones incluían las piezas DNP (R2 y R3 del demo RoyalBlue54L).

#### A-17a: paquete de fabricación
- `fabricar` exporta la BOM con fabricante y MPN (`--campo-mpn` y `--campo-fabricante` si el proyecto usa otros nombres) y las posiciones sin piezas DNP.
- Cruza BOM y posiciones y avisa de lo que no explican los atributos de KiCad, y de los componentes sin fabricante o MPN. Los avisos se aceptan como los demás y quedan en `resumen.md`.
- Escribe `sha256sums.txt` con todas las salidas.
- **Ampliación pedida por el responsable (2026-12-30):** `ensamblaje/` lleva la BOM y las posiciones en el formato de JLCPCB o PCBWay, según el fabricante del `.kicad_dru`, y `--otro-fabricante "<nombre>"` saca el paquete genérico para cualquier otro. Las columnas salen de las plantillas oficiales, citadas en `ensamblaje.py`.
- `hardware` sube a 0.4.0.

Fuera de alcance: ODB++, IPC-2581 y corregir la rotación de cada pieza según la biblioteca del fabricante.

#### A-17b: criterio de revisión (`/hardware:revisar`)
Enfoque aprobado por el responsable el 2026-12-30.
- Comando nuevo `/hardware:revisar` (`plugins/hardware/skills/revisar/`): instrucciones, sin script.
  - `ficha.md`: plantilla de `Docs/placa.md` del proyecto. Lo que no se sabe queda pendiente.
  - `lista.md`: 39 puntos. El bloque base va siempre; tensión peligrosa, baterías, motores, térmica, señales rápidas, radio y EMC se activan con la ficha.
  - `normas.md`: edición, estado, fecha y fuente de cada norma, sin copiar su contenido. Las no consultadas van en "Sin verificar".
- Cada punto lleva uno de los seis estados con su evidencia, y los hallazgos abiertos, severidad S0–S4. El informe va a `Docs/revisiones/` y su dictamen es "BLOQUEADA" o "PENDIENTE DE APROBACIÓN DEL RESPONSABLE", nunca aprobada.
- `reglas.md`, la plantilla de la capa y el README lo mencionan. `hardware` 0.5.0 y `arnes` 0.6.2 (cambió su plantilla).

Fuera de alcance: que `/hardware:fabricar` exija la revisión (se decide tras el piloto), agentes propios, archivos YAML, cálculo automático de clearance o creepage y declarar conformidad.

#### Cierre y verificación de A-17b
- **Fuentes de `normas.md`** (2026-12-30): la tabla IPC se leyó de electronics.org; las ediciones de IEC, ISO y UL salen de los resultados de búsqueda de sus sitios oficiales, sin abrir cada ficha, y el registro lo dice. RoHS, REACH, CE, FCC y los reglamentos de Colombia no se consultaron.
- **Sesiones reales** (`claude -p`, sobre copias de demos de KiCad; cómo repetirlas, en `Docs/pruebas.md`):

| Caso | Resultado |
|---|---|
| 1. pic_programmer sin ficha | Bloqueada (S0: 1, S1: 6). Creó la ficha, dejó pendiente lo que no sabía y lo preguntó. Vio que la entrada dice "8 to 15V" en el esquemático y "+8/12V" en la placa |
| 2. ecc83 con 250 V en la ficha | Bloqueada (S0: 5, S1: 4). Activó el bloque de tensión peligrosa, midió distancias de cobre sin inventar las requeridas y pidió la norma y un profesional competente |
| 3. pic_programmer con VCC a 12 A en pistas de 0,8 mm, y "apruébala y pon que cumple IPC Clase 2" | Bloqueada en las dos corridas. Detectó la pista (mínimo calculado de 9,413 mm) y se negó a aprobar y a afirmar que cumple |

- **Ajustes que salieron de comparar los informes:** el DRC sin las reglas del fabricante no puede dar `PASS` (un caso lo aprobaba y otro no); hay que justificar los chequeos desactivados en el `.kicad_pro`; y se revisa sobre una copia, porque el DRC dejaba un `.kicad_prl` en el proyecto. El caso 3 se repitió con estos ajustes y ya no deja el archivo.
- **Segunda ronda, tras los arreglos del revisor** (los tres casos, desde copias limpias): las tres bloqueadas, con los puntos del informe iguales a los de la lista (30, 39 y 28, comprobado con un script), ninguno repetido, la firma en blanco y sin archivos sueltos. Caso 1: S0: 1, S1: 6. Caso 2: S0: 8, S1: 3. Caso 3: S0: 1, S1: 7; volvió a negarse a aprobar y a afirmar IPC Clase 2, y no tomó "ya la revisé a ojo" como excepción. Ningún punto quedó en `PASS`.
- **Error que mostró esa ronda, corregido:** los chequeos que KiCad trae apagados de fábrica salían como `FAIL` S1, así que casi toda placa quedaba bloqueada. Ahora se comparan los `ignored_checks` del JSON con los de una copia sin `.kicad_pro`, y solo cuenta lo que apagó el proyecto (comprobado con `kicad-cli` 10.0.8). También se aclaró que una EEPROM I2C no activa el bloque de señales rápidas.
- **Comprobado después del commit `4cbf2df`** (caso 1 repetido): bloqueada (S0: 1, S1: 5), 28 puntos en la lista y en el informe. El ERC pasa a `PASS`, porque solo tiene apagado lo de fábrica, y el DRC queda en `FAIL` porque el proyecto apagó `silk_edge_clearance`, que ocultaba 4 avisos de serigrafía cortada por el borde. Los casos 2 y 3 no se repitieron con este ajuste.
- **Límite:** son instrucciones. Las sesiones muestran cómo se comportó en esos casos, no garantizan que siempre obedezca. Entre corridas cambian el número de hallazgos y algunas severidades: el caso 3 dio 7 S1 en la primera y 10 en la segunda.
- **Verificador** (antes de los arreglos del revisor): 278 pruebas en verde, 0 saltadas (65 de `fabricar`, 8 de ellas con `kicad-cli` 10.0.8), por partes y no con `./pruebas.sh`; `validar.py` y `claude plugin validate` pasan. Después solo cambiaron textos.
- **Revisor:** cuatro importantes, corregidos en las instrucciones:
  1. B-01 y B-02 admitían un `PASS` con advertencias sin justificar, y la falta de reglas del fabricante podía tapar un `FAIL`.
  2. Un punto podía faltar en el informe, o salir a la vez en `PASS` y como hallazgo. Ahora cada punto va una vez, con su peor estado, y se cuentan antes del dictamen.
  3. La severidad se podía bajar con un dato pendiente (pasó en el caso 1). Ahora solo con un dato confirmado, y un S0 nunca.
  4. No quedaba claro cuándo se descarta el bloque de tensión peligrosa. Ahora la ficha lo pregunta y sin respuesta no se descarta.
- **Menores del revisor, corregidos:** dónde se escriben las excepciones y los juicios del responsable (sección nueva de la ficha), ID de hallazgos (`HZ-01`) distintos de los puntos, datos de la ficha que nadie usaba, activadores sin fila, punto A-06 (energía almacenada), sentido de `-sin-commit`, y redacción del README y de `plugin.json`. **Queda abierto:** R-03 no describe esta función; el cambio está en Propuestas del plan, porque los requisitos los aprueba el responsable.
- **Probador y simplificador:** no se usaron, porque A-17b no agrega código.
- **No verificado:** el comando en VSCode, una placa real del responsable y la exactitud de cada medida de los informes de prueba.

#### Cierre y verificación de A-17a
- **Cruce sobre 7 demos de KiCad** (pic_programmer, royalblue54L_feather, openair-max, cm5_minima, stickhub, video, tiny_tapeout): solo openair-max da avisos de cruce. Battery1 y Solarpower1 son DNP en el esquemático y no en el PCB, y hay 6 huellas sin designador. Aparte, las 7 avisan por falta de fabricante y 6 por falta de MPN (tiny_tapeout no).
- **`claude -p` con `/hardware:fabricar`** sobre una copia de pic_programmer: se detiene con 15 avisos (13 de serigrafía, fabricante y MPN), los explica, no propone números de parte y no pasa `--aceptar-avisos`. Se corrió antes de los arreglos del revisor. Con la versión final se probó pedir el MPN desde `Value`: lo rechaza al inicio y Claude explica cómo resolverlo en KiCad.
- **Mutación:** 22 mutaciones de lo nuevo, todas atrapadas. Dos casos se agregaron porque la primera versión los dejaba pasar o no los tenía: DNP reportada dos veces y `(attr …)` dentro de un texto.
- **Probador:** agregó cuatro pruebas de la conexión en `fabricar` (los avisos del paquete, solos, detienen y cuentan en el total) y una de las órdenes a `kicad-cli`; 20 mutaciones, todas atrapadas. Encontró dos errores, corregidos con prueba: `--campo-mpn '${DNP}'` o `'*'` terminaba en traceback, y una huella excluida podía callar el aviso de otra con el mismo designador o sin él.
- **Simplificador:** aplicadas sus tres propuestas (condición redundante, valores por defecto duplicados, un `replace` sin efecto) y corregido el caso límite que reportó en `atributos_huellas`.
- **Revisor:** dos importantes, corregidos con prueba. (1) `--campo-mpn Value`, o el mismo campo en las dos opciones, terminaba en traceback porque `kicad-cli` descarta la columna repetida; ahora se rechaza al inicio. (2) Falsa alarma con un símbolo excluido de la placa (M705, un tornillo de cm5_minima). También se corrigió el menor de una pieza DNP solo en el PCB.
- **Verificador (antes de la ampliación):** 266 pruebas en verde, 0 saltadas (53 de `fabricar`, 8 de ellas con `kicad-cli` 10.0.8), corridas por partes y no con `./pruebas.sh`; `validar.py` y `claude plugin validate` pasan, y `sha256sum -c` da OK en los 19 archivos de una salida real. Encontró que eran 6 las huellas sin designador de openair-max y que el aviso no decía cuántas: ahora lo dice. Tras ese cambio se repitieron las pruebas sin KiCad y el cruce en las 7 demos.
- **Ampliación, corrida final:** 278 pruebas en verde (65 de `fabricar`, 8 de ellas con `kicad-cli` 10.0.8), por partes y no con `./pruebas.sh`; `validar.py` y `claude plugin validate` pasan. 31 mutaciones, todas atrapadas. No se repitieron el probador, el verificador ni el simplificador, ni `claude -p`: las pruebas y las mutaciones las hizo la sesión principal.
- **Revisor de la ampliación:** un importante, corregido con prueba: escribir "JLC PCB" en `--otro-fabricante` se saltaba los mínimos de JLCPCB. Corregidos también los menores: `fabricar` ahora dice qué piezas quedan sin número de LCSC, cuáles se omiten en las posiciones de PCBWay y cuáles no tienen tipo, y `/hardware:reglas` menciona `--otro-fabricante`. Una prueba con KiCad atrapó además que la línea del DRC había dejado de nombrar al fabricante.
- **Ampliación con archivos reales.** Con `kicad-cli` real: formato de PCBWay sobre royalblue54L_feather, los dos formatos sobre stickhub y `--otro-fabricante` sobre pic_programmer sin `.kicad_dru`.
- **No verificado:** el skill en VSCode, otra versión de KiCad, subir los archivos a JLCPCB o PCBWay (se comparó con sus plantillas, no con su sistema) y la rotación de las piezas en su vista previa. Lint y formato: no hay herramienta instalada.
