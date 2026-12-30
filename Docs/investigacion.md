# Investigación: claude-code-harness

<!-- De dónde salen los datos técnicos del arnés y qué falta por averiguar. Lo que no se sabe se pregunta aquí. -->

## Fuentes
<!-- Los IDs llevan dos cifras (F-01). Las fases del plan llevan una (F-1). -->
| ID | Documento | Versión o fecha | Sección o enlace | Para qué se usa |
|---|---|---|---|---|
| F-01 | Claude Code, documentación oficial: *Plugins* | Consultada el 2026-12-22 | *plugins/loading* («In-place and copied plugins») y *plugins/cli-reference* («plugin marketplace add» y «remove») | Instalación estable y desarrollo en carpetas distintas (S1-01) |
| F-02 | Claude Code, documentación oficial: *Hooks reference* | Consultada el 2026-12-30 | Campo `permission_mode` de la entrada de los hooks | Bloquear la grabación en modo automático (S1-05) |
| F-03 | KiCad, documentación de `kicad-cli` | 9.0 y 10.0 | ERC, DRC y BOM; las opciones se confirmaron con `-h` en 10.0.8 (S1-10) | Reglas y comandos de la capa `hardware` |
| F-04 | JLCPCB, *PCB capabilities* | Consultada el 2026-11-26 | jlcpcb.com/capabilities/pcb-capabilities | Reglas mínimas de `/hardware:reglas` |
| F-05 | PCBWay, *Capabilities* | Consultada el 2026-11-26 | pcbway.com/capabilities.html | Reglas mínimas de `/hardware:reglas` |
| F-06 | IPC, tabla de revisiones de documentos | Consultada el 2026-12-30 | electronics.org/ipc-document-revision-table | Vigencia de las normas en `/hardware:revisar` (`normas.md`) |
| F-07 | IEC, *Webstore* | Consultada el 2026-12-30 | webstore.iec.ch, búsqueda por norma | Ediciones de las normas de seguridad y EMC en `normas.md` |

Las fuentes de la capa `software` están al final de `plugins/software/reglas.md`, junto a las reglas que las citan.

## Preguntas abiertas
| ID | Pregunta | Qué bloquea | Cómo se resuelve | Estado |
|---|---|---|---|---|
| P-01 | ¿El arnés pasa `./pruebas.sh` en ARM64? | R-09 | Correrlo en un equipo ARM64, por ejemplo una Raspberry Pi | Abierta |
| P-02 | ¿Se instala siguiendo el README en un segundo computador? | R-14 | Instalarlo ahí | Abierta |
| P-03 | ¿Los hooks reciben `permission_mode` como dice F-02 en `bypassPermissions` y `dontAsk`? En `auto` y en el modo normal ya se probó | R-02 | Una sesión real en cada modo, en una carpeta de prueba | Abierta |
| P-04 | ¿Los comandos de la capa `hardware` funcionan con KiCad 9? Solo se han corrido con la 10 | R-08 | Correr las pruebas con `kicad-cli` 9 | Abierta |

## Alternativas evaluadas
Están en `Docs/decisiones.md`, cada una con su motivo.
