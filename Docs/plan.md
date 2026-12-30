# Plan: claude-code-harness

<!-- Índice del trabajo. El detalle de cada tarea (qué se construye, verificación prevista y cierre) está en
     Docs/tareas.md. Toda tarea cita el requisito de Docs/requisitos.md al que sirve; una idea que no sirve
     a ninguno va a "Propuestas" y se discute contra el Norte de Docs/contexto.md antes de entrar. -->

**Documentos:** [contexto](contexto.md) (Norte) · [requisitos](requisitos.md) · [pruebas](pruebas.md) · [decisiones](decisiones.md) · [investigacion](investigacion.md) · [arquitectura](arquitectura.md) · [tareas](tareas.md)

## Fases
| Fase | Objetivo | Hito (cómo se sabe que terminó) | Requisitos | Estado |
|---|---|---|---|---|
| F-1 | Núcleo y capas de bajo nivel: capas por proyecto, protección del hardware, `firmware` y `hardware` completas | A-01 a A-05 y A-10 fusionadas en `main` | R-01 a R-04, R-08 a R-12 | Terminada (PR #4). A-16 (saneamiento) y A-17 (estándar de PCB) son posteriores, fuera del hito |
| F-2 | Esqueleto de proyecto: todo proyecto (y el propio arnés) arranca con contexto, requisitos, plan y pruebas | A-11 y A-13 fusionadas; el arnés usa su propio esqueleto | R-05 a R-07 | En curso |
| F-3 | Piloto y capas restantes: `software`, `ia` y `sistema` salen de un proyecto real | Piloto (A-12) cerrado y A-06 a A-08 terminadas | R-13, E-01 | En curso: A-06 adelantada (2026-12-04) |
| F-4 | Robustez: lo que salga de las propuestas aprobadas (modo automático, lint, instalación estable, evals) | Se define al aprobar las propuestas | R-02, R-09, R-14 | En curso: lint, instalación estable y modo automático, en S-1. Faltan las evals |

## Tareas
| ID | Tarea | Fase | Requisito | Estado |
|---|---|---|---|---|
| A-01 | [Reglas de hardware y optimización en el CLAUDE.md global + hook que protege el hardware al grabar](tareas.md#a-01) | F-1 | R-02, R-03 | Terminada (PR #1) |
| A-02 | [Estructura por áreas y plugin `nucleo`](tareas.md#a-02) | F-1 | R-01, R-09, R-12 | Terminada (PR #2) |
| A-03 | [Capa `firmware` completa y hook de archivos generados](tareas.md#a-03) | F-1 | R-03, R-04 | Terminada (PR #4) |
| A-04 | [Comandos `/arnes:capas` y atajos por capa, y esqueleto de las cinco capas (va antes que A-03)](tareas.md#a-04) | F-1 | R-01, R-10 | Terminada (PR #3) |
| A-05 | [Capa `hardware` completa y hook de archivos de KiCad](tareas.md#a-05) | F-1 | R-03, R-04 | Terminada (PR #4) |
| A-06 | [Capa `software` completa y hook de datos y despliegue](tareas.md#a-06) | F-3 | R-13 | Terminada (PR #5) |
| A-07 | [Plugin `ia`](tareas.md#a-07) | F-3 | R-13 | Pendiente |
| A-08 | [Plugin `sistema` (todas las áreas + contrato entre capas)](tareas.md#a-08) | F-3 | R-13 | Pendiente |
| A-10 | [Capa `hardware` robusta](tareas.md#a-10) | F-1 | R-08 | Terminada (PR #4) |
| A-11 | [Esqueleto de proyecto y arranque guiado (`/arnes:iniciar`) y agente probador](tareas.md#a-11) | F-2 | R-05, R-06, R-07 | Terminada (PR #4) |
| A-12 | [Proyecto piloto de punta a punta (monitor ambiental)](tareas.md#a-12) | F-3 | R-13 | Plan escrito, falta aprobarlo |
| A-13 | [Documentación del arnés con su propio esqueleto](tareas.md#a-13) | F-2 | R-05, R-06 | Terminada (PR #5) |
| A-14 | [Ecosistema: núcleo con cuatro pilares, investigación, trazabilidad y mapa de capas](tareas.md#a-14) | F-2 | R-03, R-05, R-06, R-13 | Hecha en S-1, falta el merge |
| S-1 | [Sprint "núcleo listo para el piloto": A-14 y las propuestas que no dependen del piloto, en 17 ítems ordenados](tareas.md#s-1) | F-2, F-4 | Ver el sprint | En curso (aprobado el 2026-12-09) |
| A-15 | [Capa `automatizacion`: PLC, SCADA y HMI](tareas.md#a-14) | F-3 | R-13 | Sin aprobar: espera un proyecto real de PLC |
| A-16 | [Saneamiento: `main` en verde y el plan al día](tareas.md#a-16) | F-1 | R-08, R-12 | Terminada (PR #6) |
| A-17 | [Estándar de diseño y fabricación de PCB en la capa `hardware`](tareas.md#a-17): A-17a paquete de fabricación, A-17b criterio de revisión | F-1 | R-03, R-08 | Terminada (PR #7) |

- El ID A-09 quedó sin usar: lo absorbió A-11.
- **Orden actualizado (decisión del responsable):** A-04 va primero. Crea `/arnes:capas` y el esqueleto de las cinco capas, y después A-03, A-05, A-06, A-07 y A-08 completan el contenido de cada capa sin cambiar cómo se activan.
- **Orden de ahora:** ~~cerrar lo hecho con un solo PR desde A-13 (fusiona A-03, A-05, A-10, A-11 y A-13)~~ hecho con los PR #4 y #5 → sprint [S-1](tareas.md#s-1) (A-14 y las propuestas que no dependen del piloto) → S-2: piloto (A-12) con A-07. **Cambio (2026-12-04, responsable):** A-06 se adelanta porque el responsable empieza un proyecto de software, que hace de caso real para confirmar sus reglas.
- **Una tarea a la vez:** cada tarea tiene su rama `A-xx/<descripción>`, un commit con su ID y se cierra con probador → verificador → simplificador → revisor. Al cerrarla se actualizan aquí su estado y en su archivo la verificación.

## Riesgos
- **Cambio de nombre.** En A-02 el plugin pasó de `arnes` a `nucleo`, y en A-04 volvió a `arnes` para que los comandos se lean `/arnes:…`. En cada computador donde estuviera `nucleo` hay que ejecutar `claude plugin uninstall nucleo@claude-code-harness` y `claude plugin install arnes@claude-code-harness`. En este equipo ya está hecho.
- **Activar no es instalar.** `enabledPlugins` no instala nada. En cada computador hay que agregar el marketplace una vez. Además, Claude Code solo respeta el `.claude/settings.json` de un proyecto después de aceptar el diálogo de confianza de la carpeta.
- **Prueba real.** Desde A-10, `claude` está en el PATH y las pruebas con `claude -p` se hacen en cada tarea. El selector de preguntas (AskUserQuestion) solo se prueba en una sesión interactiva: lo prueba el responsable.
- **Listas copiadas.** Las listas de revisión se copian al proyecto (ver `arquitectura.md`, «Cómo llegan las reglas a Claude»). Si después cambian en el arnés, hará falta un comando para sincronizarlas (queda como propuesta).
- **Fuente del marketplace (A-04, posible).** En este computador el marketplace se agregó desde la carpeta local. Si el `extraKnownMarketplaces` que escribe `/arnes:capas` lo declara desde GitHub con el mismo nombre, la documentación dice que Claude Code "lo vuelve a traer desde la nueva fuente", y podría reemplazar el marketplace local por un clon. Hay que probarlo en A-04 antes de elegir qué declarar.
- **`/plugin install … --scope project` dentro de la sesión.** La documentación no respalda la bandera `--scope` ahí. Por eso el README usa el panel `/plugin` o la CLI `claude plugin install`.
- **`systemMessage` en `SessionStart`.** La documentación dice que `systemMessage` se muestra al usuario, pero no confirma que funcione en `SessionStart`. Si no aparece, la línea igual llega a Claude por `additionalContext`, y basta con preguntarle qué arnés está activo.

## Propuestas (sin aprobar)
> **Agrupadas en el sprint [S-1](tareas.md#s-1) (2026-12-03):** las que no dependen del piloto. Si se aprueba S-1, se tachan aquí al cerrar cada ítem.

- ~~**Ecosistema del arnés (pedida por el responsable, 2026-12-02):** núcleo con cuatro pilares (gobierno, gestión, calidad y protección), investigación y trazabilidad en el esqueleto, `software` ampliado con bases de datos y despliegue, capa nueva `automatizacion` y `sistema` solo como contrato. Diseño completo en [A-14](tareas.md#a-14).~~ Hecha en S-1 (S1-13 a S1-17); las capas, en sus tareas.
- ~~**Estrategia de pruebas estandarizada (pedida por el responsable, 2026-11-26):** un agente `probador` que diseña y escribe las pruebas de cada tarea; una plantilla `Docs/pruebas.md` con los niveles, los comandos, las convenciones de pruebas robustas y la matriz requisito → prueba; y una sección de pruebas por capa. Propuesta detallada en la conversación; pendiente de aprobar como A-09.~~ Absorbida por A-11 (2026-11-27).
- **Preguntas y bloqueos de más en los hooks (revisor de S-1, 2026-12-30):** el de hardware se activa con solo nombrar la herramienta (`cd jlink`, `JLinkExe --version`, `apt install iceprog`), y en modo automático eso ahora bloquea. El de firmware pregunta al respaldar en una carpeta (`cp sdkconfig backup/`). Opción: no contar `cd`, `mkdir`, `command -v`, los instaladores ni `--version`.
- **R-03 no describe `/hardware:revisar` (revisor de A-17b, 2026-12-30):** habla de citar fuentes, no de revisar una placa. Opción: un requisito nuevo, "La capa hardware revisa una placa por riesgo, con evidencia por punto y un dictamen que no la aprueba". El ID se asigna al aprobarlo.
- ~~**Modo automático y grabación:** en modo automático, la confirmación del hook al grabar firmware se resuelve sola. Opción: que el hook detecte el modo (`permission_mode` en la entrada del hook) y, en modo automático, bloquee la grabación en vez de pedir confirmación. Lo decide el responsable.~~ Hecha en S1-05.
- ~~**Hook de firmware frente a entradas raras (encontrado en A-05):** `proteger_generados.py` sale con traceback si `tool_name` no es texto (`herramienta not in HERRAMIENTAS` con una lista) o si la ruta trae un byte nulo. No deja pasar nada (Claude Code toma la salida 1 como error no bloqueante), pero no cumple su docstring. Arreglo de 2 líneas más pruebas, como en `proteger_kicad.py`.~~ Hecha en S1-06.
- ~~**Archivos generados por Bash:** el hook de la capa firmware no ve un `sed -i sdkconfig` ni un `echo > x.pb.c`. Se podría extender el hook de hardware del núcleo para pedir confirmación en esos casos.~~ Hecha en S1-07, en el hook de la capa `firmware`.
- ~~Hook global: bloquear `git push` a la rama principal y el commit de `.env` o llaves.~~ Hecha en S1-08.
- ~~Simplificador: revertir solo sus propias ediciones (nunca `git checkout`/`restore`/`stash`) y no tocar drivers, interrupciones ni secciones críticas sin OK.~~ Hecha en S1-11.
- ~~Revisor: detectar la rama principal con `git symbolic-ref refs/remotes/origin/HEAD`.~~ Hecha en S1-12.
- ~~Volver a pasar el verificador si el simplificador aplicó cambios.~~ Hecha en S1-02 (`/arnes:cerrar`).
- ~~Comandos `/tarea <ID>`, `/cerrar-tarea`~~ hechos en S1-02 como `/arnes:tarea` y `/arnes:cerrar`. Queda `/sincronizar` (ver Riesgos, "Listas copiadas").
- ~~**Validar los `SKILL.md` (encontrado en A-10):** `herramientas/validar.py` no revisa su frontmatter (que tengan `name` y `description`, y que `name` coincida con la carpeta). Se podría agregar, o correr `claude plugin validate` en `pruebas.sh`.~~ Hecha en S1-04.
- ~~**YAML de los atajos de capa (encontrado en A-10):** el `description` de `plugins/arnes/skills/{firmware,hardware,ia,sistema,software}/SKILL.md` lleva un `: ` sin comillas y un parser YAML estricto lo rechaza. Claude Code lo acepta (`claude plugin validate` pasa). El arreglo es ponerlo entre comillas.~~ Hecha en S1-04.
- ~~**`.gitignore` de proyectos ya preparados (encontrado en A-10):** los proyectos con la capa `hardware` preparados antes del núcleo 0.5.3 no tienen `fabricacion/` en su `.gitignore` (`preparar` no reescribe uno existente). `fabricar` no falla porque lo ignora igual, pero un `git add -A` versionaría las salidas. Opción: que `/arnes:capas` lo proponga como línea faltante, como hace con las secciones.~~ Hecha en S1-09.
- ~~**Opciones de `kicad-cli` de A-05:** confirmar con `kicad-cli sch erc -h` y `kicad-cli sch export bom -h` (ya hay KiCad 10.0.8 instalado) las opciones que A-05 tomó de la documentación.~~ Hecha en S1-10.
- ~~**Lint y formato de Python:** no hay ningún linter ni formateador instalado, así que "lint y formato en verde" no se puede verificar. Propuesta: elegir uno (por ejemplo `ruff`, que hace las dos cosas) y agregarlo a `pruebas.sh`.~~ Hecha en S1-03.

- ~~**`test_fabricar` en rojo (encontrado en A-06, 2026-12-04):** falla `assertIn("lib_footprint_issues", resumen)`: con `kicad-cli` 10.0.8, el DRC del demo `pic_programmer` ya no reporta huellas de librería faltantes (solo 13 `silk_over_copper`). Falla igual sobre el commit de A-13, así que es previa a A-06. Probablemente cambió la instalación de KiCad o sus librerías; hay que revisar la prueba, no el código. Mientras tanto, `./pruebas.sh` no queda en verde.~~ Resuelta en [A-16](tareas.md#a-16) (2026-12-06).
- ~~**Requisito para `pruebas.sh` (encontrado en A-16):** R-12 habla de la estructura del arnés, y `herramientas/test_pruebas_sh.py` prueba otra cosa: que `pruebas.sh` informe todos los fallos. Opción: ampliar R-12 o crear un requisito para la verificación misma. Cambia el contexto, así que necesita el OK del responsable.~~ Resuelta (2026-12-09): el responsable amplió R-12.
- ~~**Norte del propio arnés al abrir la sesión (encontrado en A-13):** `hooks/contexto.py` no actúa en el repo del arnés, así que aquí no inyecta el Norte, aunque el repo ya tiene `Docs/contexto.md`. Hoy lo cubre el `CLAUDE.md` del repo, que remite al contexto. Opción: excluir el repo solo de la oferta de `/arnes:iniciar` y sí inyectar su Norte.~~ Hecha en S1-16.

### Revisión del rumbo del arnés (2026-12-02)
Salen de una revisión completa del repo pedida por el responsable. Orden acordado: **primero se termina A-11** y después se decide cuáles de estas pasan a tarea. Van ordenadas por impacto.

- **Proyecto piloto de punta a punta antes de A-06 a A-08:** un proyecto chico pero completo (por ejemplo, ESP32 con un sensor → firmware → host en Python → base de datos → servidor MCP que consulta los datos), arrancado con `/arnes:iniciar` y `/arnes:sistema`. Las capas `software`, `ia` y `sistema` se escriben a partir de los problemas reales de ese proyecto y no de suposiciones. Además, prueba el esqueleto de A-11 en un caso real.
- **`sistema` como contrato que se genera:** una sola fuente versionada en `interfaces/` (por ejemplo, un `.proto` con nanopb). De ella salen los structs en C del firmware, los tipos del host, el esquema de la base de datos y las herramientas MCP. Un comando `/sistema:contrato` la prepara y comprueba la matriz de compatibilidad. Completa A-08.
- **Bases de datos:** ninguna capa cubre migraciones, esquemas, respaldos ni SQL destructivo. `DROP`, `TRUNCATE`, `DELETE` sin `WHERE` o una migración contra producción son el equivalente de los eFuses en software, y el patrón de hook actual (bloquear o pedir confirmación) les sirve. **Lo decide el responsable:** capa propia `datos` o parte de `software`.
- **Listas de revisión como agentes de cada capa:** hoy se copian al `CLAUDE.md` del proyecto y pueden quedar desactualizadas (ver Riesgos, "Listas copiadas"). Un plugin puede traer sus propios agentes, por ejemplo un `revisor-firmware` que lleve la lista en su prompt, versionada con la capa. Antes de hacerlo, hay que confirmar en la documentación cómo conviven con los agentes del núcleo.
- **Evals de comportamiento del arnés:** las pruebas cubren los scripts, pero no que Claude obedezca las reglas. Faltan escenarios con `claude -p` (pide editar `sdkconfig`, pide un valor de registro sin datasheet, pide una tarea sin requisito) con el resultado esperado. Revisar si `claude plugin eval` sirve para esto.
- **Banco de pruebas como herramienta (HIL):** un servidor MCP **de solo lectura** sobre el banco (puerto serie, multímetro por SCPI, analizador lógico con sigrok) para que Claude verifique en la placa en vez de reportar "no verificado". Lo que mueva actuadores o fuentes sigue pidiendo OK. De paso, prueba la capa `ia` con el banco propio.
- ~~**Subir de prioridad "Modo automático y grabación"** (arriba): en modo automático, la confirmación al grabar se resuelve sola, y eso choca con la regla "nada irreversible sin OK" del CLAUDE.md global.~~ Hecha en S1-05.
- ~~**Subir de prioridad "Lint y formato de Python"** (arriba): sin linter, la definición de terminado no se puede cumplir.~~ Hecha en S1-03.
- ~~**Instalación estable separada del desarrollo:** el marketplace se lee de esta carpeta, así que mientras se trabaja en una rama del arnés todos los proyectos cargan esa versión a medio hacer. Opción: un clon o worktree estable (en `main` o en una etiqueta) para el marketplace instalado y otro para desarrollar.~~ Hecha en S1-01 (2026-12-22).
- **Aviso si la instalación estable no está en `main` (encontrado en S1-01):** nada impide hacer checkout o commit en `claude-arnes`, y entonces todos los proyectos cargan esa rama sin que se note. Opción: que `anunciar.py` agregue un aviso cuando la carpeta del marketplace no esté en `main` o tenga cambios.
- ~~**Plan más liviano:** algunas celdas de "Verificación" son párrafos enteros. Opción: el detalle de cada tarea en `Docs/tareas/A-xx.md` (desde el 2026-12-03, todas en `Docs/tareas.md`) y este archivo como índice.~~ Absorbida por A-13 (2026-12-02).
