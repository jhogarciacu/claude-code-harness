# Requisitos: claude-code-harness

<!-- Cada requisito sale del contexto (criterio E-xx o alcance) y dice cómo se verifica. Un requisito sin
     verificación no está listo. Las pruebas concretas de cada uno están en Docs/pruebas.md. -->

| ID | Requisito | Tipo | Prioridad | Origen | Cómo se verifica | Estado |
|---|---|---|---|---|---|---|
| R-01 | El núcleo vale en todos los proyectos y cada capa se activa solo en el proyecto que la elige; un proyecto carga solo las reglas de sus capas | Funcional | Debe | Alcance | Pruebas de `arnes.py` (aplicar, agregar, quitar) y `claude -p`: la sesión anuncia solo las capas activas | Verificado (A-04) |
| R-02 | Lo irreversible del hardware (eFuses, fuses, lock bits, option bytes, protección de lectura, OTP) se bloquea; grabar o borrar firmware pide confirmación | Funcional | Debe | E-02 | `test_proteger_hardware.py`: casos bloqueados, con confirmación y permitidos, más mutación | Verificado (A-01) |
| R-03 | Las reglas obligan a citar la fuente de todo dato técnico (registros, pines, límites, capacidades del fabricante) y a preguntar si no hay | Funcional | Debe | E-03 | Reglas en el CLAUDE.md global y en `reglas.md` de `firmware` y `hardware`. Que Claude las obedezca no tiene prueba automática (ver Docs/pruebas.md) | Parcial: reglas escritas, obediencia sin eval |
| R-04 | Editar archivos generados o de diseño (`sdkconfig`, `.ioc` fuera de `USER CODE`, `*.pb.c`, HAL, KiCad, Gerber) pide confirmación | Funcional | Debe | E-02 | `test_proteger_generados.py` y `test_proteger_kicad.py`, con mutación, y `claude -p` | Verificado (A-03, A-05). No cubre ediciones por Bash |
| R-05 | Todo proyecto arranca con el mismo esqueleto (contexto con Norte, requisitos, plan, pruebas, decisiones) y nunca se sobrescribe lo que existe | Funcional | Debe | E-05 | `test_esqueleto.py`, `test_arnes.py` y `claude -p` de `/arnes:iniciar` | Verificado (A-11); falta el selector en VSCode |
| R-06 | El proyecto no se desvía: el Norte llega a cada sesión, toda tarea cita un requisito y el revisor marca lo que sale del alcance | Funcional | Debe | Problema | `test_contexto.py` y `claude -p` con una tarea fuera de alcance | Verificado (A-11) |
| R-07 | Cada tarea se cierra con probador → verificador → simplificador → revisor, y el informe dice qué no se pudo verificar | Funcional | Debe | E-04 | Uso en cada tarea, anotado en su sección de `Docs/tareas.md` | Verificado (A-11) |
| R-08 | Las salidas de fabricación de una PCB se generan desde un commit, tras ERC y DRC con las reglas del fabricante citadas | Funcional | Debe | Alcance | `test_fabricacion.py` con `kicad-cli` 10 sobre los demos de KiCad | Verificado (A-10; prueba independiente de la instalación desde A-16) |
| R-09 | Python 3 con biblioteca estándar, sin dependencias externas, portable a Linux x86 y ARM64 | Restricción | Debe | Restricciones | Revisión de imports en cada tarea; ARM64 sin probar | Parcial: ARM64 no verificado |
| R-10 | Funciona en la terminal y en la extensión de VSCode | Restricción | Debe | Usuarios | `claude -p` en la terminal; el responsable prueba en VSCode | Parcial: se prueba por tarea |
| R-11 | Respuestas, documentación, comentarios y logs en español | Restricción | Debe | Restricciones | Revisor en cada tarea | Verificado por revisión |
| R-12 | La estructura del arnés es válida (marketplace, manifiestos, hooks y copias compartidas iguales) y su verificación es confiable: `./pruebas.sh` corre todo y reporta cada fallo | No funcional | Debe | Principios | `herramientas/validar.py` dentro de `./pruebas.sh`, y `claude plugin validate`; desde A-16, `herramientas/test_pruebas_sh.py` prueba que `./pruebas.sh` reporte todos los fallos | Verificado (A-02, A-16) |
| R-13 | Las capas `software`, `ia` y `sistema` tienen reglas, revisión y protección con fuente (documentación oficial o regla acordada), y un proyecto real las confirma o ajusta | Funcional | Debe | E-01, E-03 | `software`: `test_proteger_software.py` con mutación y `claude -p`; cada regla de `reglas.md` dice su fuente, y el primer proyecto de software anota qué se confirmó o cambió. `ia` y `sistema`: igual, con el piloto | Parcial: `software` construida (A-06), falta confirmarla en un proyecto real; `ia` y `sistema` pendientes (A-07, A-08) |
| R-14 | Instalar y actualizar el arnés en otro computador es reproducible, y lo instalado no cambia al trabajar en una rama del arnés | No funcional | Debería | Riesgos | Instalación en un segundo equipo siguiendo el README; `claude -p` con otra versión en el worktree de desarrollo | Parcial: la separación está verificada (S1-01); falta instalar en un segundo equipo |
| R-15 | Todo proyecto registra sus fuentes y preguntas abiertas (`F-xx`), y los datos técnicos y las decisiones las citan | Funcional | Debe | E-03 | Pruebas de `esqueleto.py` y `arnes.py` con mutación, y `claude -p` de `/arnes:iniciar` | Pendiente (S1-13) |
| R-16 | La trazabilidad requisito → tarea → decisión → prueba se comprueba con una herramienta | Funcional | Debería | Problema | Pruebas de `arnes.py trazar` con mutación: un ID roto o un requisito sin prueba se informa | Pendiente (S1-14) |

- **Tipo:** Funcional, No funcional (rendimiento, seguridad, consumo…) o Restricción.
- **Prioridad:** Debe (sin esto no sale), Debería, Puede.
- **Estado:** Pendiente, Parcial, Verificado (con su prueba en `Docs/pruebas.md`).
