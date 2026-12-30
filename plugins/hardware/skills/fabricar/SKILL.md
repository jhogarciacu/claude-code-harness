---
name: fabricar
description: Genera las salidas de fabricación de la PCB de un proyecto de KiCad (Gerber, taladro, posiciones, BOM con MPN, .zip y sumas SHA-256, con la BOM y las posiciones en el formato de JLCPCB o PCBWay, o genéricas para cualquier otro fabricante) en fabricacion/<commit>/, solo desde una versión con commit y después de pasar ERC y DRC con las reglas del fabricante. Úsalo cuando el usuario escriba /hardware:fabricar o pida generar los Gerber, las salidas de fabricación o el .zip para pedir la placa.
---

# /hardware:fabricar: salidas de fabricación de la PCB

Responde siempre en español. `FAB` significa `python3 "<carpeta de este skill>/fabricacion.py"`. Ejecútalo desde la carpeta del proyecto de KiCad (la que tiene el `.kicad_pro`) o pasa `--proyecto <carpeta>` **antes** del subcomando.

**Las salidas solo las genera el script.** No exportes Gerber con `kicad-cli` por tu cuenta ni edites archivos de `fabricacion/`. Si el script termina con error (`✗`), muestra el mensaje tal cual y **detente**: no lo rodees.

1. Ejecuta `FAB fabricar`. Si el proyecto guarda el número de parte o el fabricante del componente en campos con otro nombre, agrega `--campo-mpn "<campo>"` y `--campo-fabricante "<campo>"` (por defecto, `MPN` y `Manufacturer`); si no sabes cuáles son, pregunta. El fabricante de la placa sale del `.kicad_dru`:
   - **JLCPCB o PCBWay:** además de `bom.csv` y `posiciones.csv` (genéricos), deja en `ensamblaje/` los dos archivos con las columnas de su plantilla. Para JLCPCB, el número de LCSC (opcional) sale del campo `LCSC`, o del que diga `--campo-lcsc`.
   - **Otro fabricante:** `FAB fabricar --otro-fabricante "<nombre>"`. No pide reglas del arnés y saca solo los archivos genéricos. Siempre avisa que los mínimos de ese fabricante no se comprobaron: antes de pedir el OK, recuerda poner sus capacidades, con la fuente, como reglas propias en el `.kicad_dru`. No las escribas de memoria.

   El script se detiene solo si:
   - **hay cambios sin commit:** muéstralos. El commit lo hace el responsable (o tú, si te lo pide); no lo hagas por tu cuenta;
   - **no hay reglas del fabricante, o no corresponden a la placa:** propone `/hardware:reglas`, o `--otro-fabricante` si no es JLCPCB ni PCBWay;
   - **ERC o DRC tienen errores:** resume los conteos y los tipos de violación, e indica la carpeta de informes (`fabricacion/<commit>.parcial/informes/`). No las arregles sin una tarea aprobada;
   - **ya existe la carpeta de ese commit:** pregunta si se regenera; con el OK, `FAB fabricar --rehacer`. La salida anterior solo se reemplaza si la nueva sale completa.
2. **Avisos.** Si se detiene porque hay avisos (advertencias de ERC/DRC, valores por debajo de lo recomendado, espesor fuera de lo publicado, componentes sin fabricante o MPN, BOM y posiciones que no cuadran), muéstralos todos y pregunta si los acepta. **`--aceptar-avisos` solo se pasa con el OK explícito del responsable en esta conversación**: queda anotado en `resumen.md` como aceptado por él, con la lista de lo aceptado. Si el responsable da el motivo, anótalo en `Docs/` del proyecto (las reglas de la capa piden justificar por escrito lo aceptado).
   - **BOM y posiciones:** se corrigen en KiCad, nunca en los `.csv`. Un punto de prueba o un logo se marca "exclude from BOM" o "exclude from position files"; una pieza que se compra pero no lleva huella (un tornillo), "exclude from board" en el esquemático; una pieza que no se monta, DNP en el esquemático **y** en el PCB. No propongas un MPN de memoria.
3. Cierre en pocas líneas: carpeta de salida, commit, fabricante, conteos de ERC y DRC, avisos que hubo, notas de ensamblaje y datos que el fabricante no publica. Recuerda:
   - si se va a ensamblar, revisar en la vista previa del fabricante la posición, el lado y sobre todo la **rotación** de cada pieza: salen como las da KiCad, y la orientación de referencia del fabricante puede ser otra;
   - revisar el `.zip` en un visor de Gerber antes de pedir la placa;
   - ERC y DRC en verde no prueban que la placa funcione: lo eléctrico queda "no verificado en placa";
   - el pedido al fabricante lo hace el responsable.
