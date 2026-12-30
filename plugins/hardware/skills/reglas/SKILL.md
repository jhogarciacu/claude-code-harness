---
name: reglas
description: Carga en el .kicad_dru del proyecto de KiCad las reglas de diseño mínimas de JLCPCB o PCBWay según las capas y el cobre de la placa, cada una con su fuente, y calcula el ancho de pista para una corriente (calculadora de KiCad, IPC-2221). Úsalo cuando el usuario escriba /hardware:reglas o pida cargar las reglas del fabricante, preparar el DRC para JLCPCB o PCBWay, o calcular el ancho de una pista por corriente.
---

# /hardware:reglas: reglas del fabricante y ancho de pista

Responde siempre en español. `FAB` significa `python3 "<carpeta de este skill>/../fabricar/fabricacion.py"`: el script está en la carpeta hermana `fabricar`. Ejecútalo desde la carpeta del proyecto de KiCad (la que tiene el `.kicad_pro`) o pasa `--proyecto <carpeta>` **antes** del subcomando.

**Los valores salen del script, no de memoria.** No escribas ni corrijas a mano reglas del bloque del arnés en el `.kicad_dru`. Si el script termina con error (`✗`), muestra el mensaje tal cual y **detente**.

## Reglas del fabricante
1. Ejecuta `FAB placa` y resume en una línea las capas de cobre, el cobre y el espesor. Si el cobre exterior sale "no reconocido", pregunta el grosor al responsable: en el paso 3 va con `--cobre <1oz|35um…>`. `--cobre` solo completa un stackup que no lo dice; si contradice el stackup, el script se niega.
2. Si el usuario no dijo el fabricante, pregunta (AskUserQuestion): **JLCPCB** o **PCBWay**. Si es otro, el arnés no tiene sus valores: se ponen como reglas propias en el `.kicad_dru`, con la fuente que dé el responsable, y se fabrica con `/hardware:fabricar` y `--otro-fabricante`.
3. Ejecuta `FAB reglas --fabricante <jlcpcb|pcbway>` (sin `--escribir`; con `--cobre` si salió del paso 1). Muestra:
   - cuántas reglas mínimas hay y de qué página salen (fecha de consulta incluida);
   - **todas** las líneas `⚠` y los datos que el fabricante no publica, tal cual: son huecos que el DRC no va a revisar.
4. Pide el OK para escribirlo. Recuerda cerrar KiCad o el diálogo Board Setup antes, porque KiCad sobrescribe el archivo al guardar. Con el OK, repite el comando con `--escribir`.
5. Cierre: archivo creado o actualizado, y que las reglas propias del proyecto van **después** del bloque del arnés (el script las conserva al regenerar).

## Ancho de pista por corriente
`FAB pista --corriente <A> [--delta-t <°C>] [--cobre <1oz|2oz|35um…>] [--interna] [--clase <clase de red>]`

- La corriente y el aumento de temperatura los da el responsable. Si no dijo el ΔT, avisa que se usan 10 °C por defecto y pregunta si le sirve.
- Muestra el ancho y la fuente de la fórmula. Con `--clase`, el script imprime una regla por clase de red. **Agrégala al `.kicad_dru` después del bloque del arnés** (es texto, se puede editar) solo con el OK del responsable, y comprueba que la clase exista en el proyecto. Nombres de clase con comillas o barra invertida no se aceptan.
- Di siempre que es un mínimo térmico para cobre y no cubre caída de tensión, corrientes de pico ni vías.

## Separación por tensión
El arnés no trae valores (IPC-2221 es de pago y no hay copia citable). Si el proyecto tiene tensiones que lo piden, **pregunta el valor y su fuente** al responsable y escríbelo como regla propia después del bloque del arnés, con un comentario `#` que cite la fuente. No propongas un número.
