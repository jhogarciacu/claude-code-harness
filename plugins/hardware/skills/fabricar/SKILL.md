---
name: fabricar
description: Genera las salidas de fabricación de la PCB de un proyecto de KiCad (Gerber, taladro, posiciones, BOM y .zip para el fabricante) en fabricacion/<commit>/, solo desde una versión con commit y después de pasar ERC y DRC con las reglas del fabricante. Úsalo cuando el usuario escriba /hardware:fabricar o pida generar los Gerber, las salidas de fabricación o el .zip para pedir la placa.
---

# /hardware:fabricar: salidas de fabricación de la PCB

Responde siempre en español. `FAB` significa `python3 "<carpeta de este skill>/fabricacion.py"`. Ejecútalo desde la carpeta del proyecto de KiCad (la que tiene el `.kicad_pro`) o pasa `--proyecto <carpeta>` **antes** del subcomando.

**Las salidas solo las genera el script.** No exportes Gerber con `kicad-cli` por tu cuenta ni edites archivos de `fabricacion/`. Si el script termina con error (`✗`), muestra el mensaje tal cual y **detente**: no lo rodees.

1. Ejecuta `FAB fabricar`. El script se detiene solo si:
   - **hay cambios sin commit:** muéstralos. El commit lo hace el responsable (o tú, si te lo pide); no lo hagas por tu cuenta;
   - **no hay reglas del fabricante, o no corresponden a la placa:** propone `/hardware:reglas`;
   - **ERC o DRC tienen errores:** resume los conteos y los tipos de violación, e indica la carpeta de informes (`fabricacion/<commit>.parcial/informes/`). No las arregles sin una tarea aprobada;
   - **ya existe la carpeta de ese commit:** pregunta si se regenera; con el OK, `FAB fabricar --rehacer`. La salida anterior solo se reemplaza si la nueva sale completa.
2. **Avisos.** Si se detiene porque hay avisos (advertencias de ERC/DRC, valores por debajo de lo recomendado, espesor fuera de lo publicado), muéstralos todos y pregunta si los acepta. **`--aceptar-avisos` solo se pasa con el OK explícito del responsable en esta conversación**: queda anotado en `resumen.md` como aceptado por él, con la lista de lo aceptado. Si el responsable da el motivo, anótalo en `Docs/` del proyecto (las reglas de la capa piden justificar por escrito lo aceptado).
3. Cierre en pocas líneas: carpeta de salida, commit, fabricante, conteos de ERC y DRC, avisos que hubo y datos que el fabricante no publica. Recuerda:
   - revisar el `.zip` en un visor de Gerber antes de pedir la placa;
   - ERC y DRC en verde no prueban que la placa funcione: lo eléctrico queda "no verificado en placa";
   - el pedido al fabricante lo hace el responsable.
