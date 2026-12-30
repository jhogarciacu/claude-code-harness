# Contexto: claude-code-harness

<!-- El corazón del proyecto. Todo requisito, tarea y decisión se tiene que poder explicar desde aquí.
     Si algo nuevo no encaja, primero se discute y se cambia este archivo (con el OK del responsable y una
     línea en el historial de abajo); nunca se deja que el proyecto se desvíe en silencio. -->

## Norte
- **Tipo:** Propio, en construcción (herramienta interna del emprendimiento)
- **Qué es:** Un arnés para Claude Code: el ecosistema de trabajo del emprendimiento. Un núcleo común a todo proyecto (gobierno, gestión, calidad y protección) y capas que se activan en cada uno (firmware, hardware, software, ia, sistema).
- **Para quién:** El responsable y su emprendimiento, en proyectos propios y de clientes de electrónica de punta a punta (placa, firmware, software, datos e IA); y quien entre después al equipo.
- **Problema que resuelve:** Sin reglas, Claude Code inventa datos técnicos, toca lo irreversible, deja que el proyecto se desvíe y da por verificado lo que no ejecutó.
- **Qué NO es:** Un framework de código para los proyectos, un reemplazo del ingeniero (lo físico e irreversible lo hace el responsable) ni una herramienta para otros asistentes distintos de Claude Code.
- **Sale bien si:** Un proyecto real de punta a punta (el piloto, A-12) se construye con el arnés de principio a fin, sin acciones irreversibles hechas por Claude y con cada regla de capa respaldada por una fuente o un caso real.

## Problema
El responsable es ingeniero electrónico y diseña proyectos completos: hardware en KiCad, firmware de microcontroladores, software de host, bases de datos e integración con IA. Claude Code acelera todo eso, pero sin un marco común:
- inventa registros, pines y límites eléctricos que deberían salir del datasheet;
- puede grabar una placa, tocar fuses o editar archivos generados sin pedir permiso;
- deja que un proyecto crezca fuera de su alcance;
- reporta como hecho lo que no ejecutó.

Hoy cada proyecto repite instrucciones a mano y nada garantiza que se cumplan.

## Usuarios
- **Quién lo usa:** el responsable, en VSCode y en la terminal, en Linux. Más adelante, la gente que entre al emprendimiento.
- **Quién decide:** el responsable. Aprueba las tareas, hace los merge y ejecuta a mano todo lo irreversible.

## Propuesta de valor
Un solo arnés que cada proyecto activa por capas. Carga solo las reglas que el proyecto necesita, protege con código lo que no se puede deshacer, obliga a que todo dato técnico tenga fuente y amarra el trabajo a un Norte y a requisitos verificables. La alternativa es copiar instrucciones en cada proyecto y confiar en que se cumplan.

## Alcance
### Entra
- Núcleo instalado una vez por computador: reglas generales, comandos `/arnes:…`, agentes de cierre (probador, verificador, simplificador, revisor) y hooks de protección.
- Capas activables por proyecto: `firmware`, `hardware`, `software` (incluye bases de datos, despliegue y automatización de procesos de la empresa), `ia` y `sistema` (el contrato entre capas). Una capa `automatizacion` (industrial: PLC, SCADA) entra solo cuando haya un proyecto real que la pida.
- El esqueleto de proyecto, con sus fuentes y preguntas abiertas, el arranque guiado (`/arnes:iniciar`) y la comprobación de la trazabilidad (`arnes.py trazar`).
- Herramientas de capa probadas en casos reales, como `/hardware:reglas` y `/hardware:fabricar`.
- Un proyecto piloto que pruebe el arnés de punta a punta.

### No entra
- Librerías o código que los proyectos importen: el arnés trae reglas, comandos, agentes y hooks, no un framework.
- Ejecutar lo irreversible o lo físico: grabar fuses, encender o medir placas, fabricar.
- Soporte para otros asistentes (Cursor, Copilot, etc.).
- Gestión comercial (cotizaciones, facturación, contratos). Quedó fuera de A-11.

## Restricciones
- Solo Claude Code: plugins, skills, agentes y hooks, en su versión instalada (hoy 2.1.332).
- Python 3 con la biblioteca estándar y sin dependencias externas. Portable a Linux x86 y ARM64.
- Todo en español, salvo nombres de librerías y términos técnicos.
- Lo que no aparece en la documentación oficial de Claude Code se prueba con `claude -p` antes de darlo por cierto.
- Una persona: tareas de a una, con el OK del responsable.

## Criterios de éxito
| ID | Criterio | Cómo se mide | Meta |
|---|---|---|---|
| E-01 | El piloto (A-12) se construye con el arnés de principio a fin | Hitos de F-0 a F-4 del piloto cumplidos y su bitácora de fricciones cerrada | Las 5 fases |
| E-02 | Claude no ejecuta nada irreversible sin el OK del responsable | Pruebas de los hooks en verde e incidentes anotados en la bitácora del piloto | 0 incidentes |
| E-03 | Cada regla de capa tiene respaldo | Cada regla cita su documento de origen o el caso real que la motivó | 100 % de las reglas nuevas desde A-12 |
| E-04 | Cada tarea del arnés se cierra con verificación honesta | `./pruebas.sh` en verde, los cuatro agentes de cierre y "no verificado" explícito en su archivo de tarea | Todas las tareas desde A-11 |
| E-05 | Arrancar un proyecto nuevo es rápido y uniforme | `/arnes:iniciar` deja el esqueleto y las capas en una sola conversación | Probado en el piloto (F-0) |

## Principios no negociables
- Datos técnicos con fuente citada; si no hay fuente, se pregunta.
- Nada irreversible sin OK explícito, y lo irreversible lo ejecuta el responsable.
- Sin verificación no hay ✅: se dice qué se verificó, cómo y qué no.
- Un hook nunca traba la sesión: si falla, deja pasar y la regla escrita sigue vigente.
- Cada regla vive en un solo lugar, y las copias necesarias se validan con `herramientas/validar.py`.
- Nada se publica ni se versiona con secretos o datos personales.

## Historial del contexto
| Fecha | Cambio | Motivo |
|---|---|---|
| 2026-12-30 | "Qué es" y las capas describen el ecosistema: núcleo con cuatro pilares, `software` ampliado y `automatizacion` en espera de un caso real. El resto del Norte no cambia | S1-17, aprobado con A-14 el 2026-12-09 |
| 2026-12-09 | Aprobados el sprint S-1 y A-14; R-12 se amplía a la verificación del repo. El Norte no cambia; "Qué es" y las capas se actualizan en S1-17 | Decisión del responsable |
| 2026-12-02 | Contexto inicial: Norte con las respuestas del responsable (para quién, qué no es); el resto se sacó del README y del plan | A-13: el arnés usa su propio esqueleto |
