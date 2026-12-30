---
name: cerrar
description: "Cierra la tarea en curso con la definición de terminado del proyecto: pasa los agentes del arnés en orden (probador, verificador, simplificador y revisor), vuelve a pasar el verificador si el simplificador cambió algo, anota qué se verificó y qué no, marca la tarea en el plan y pregunta por el commit. Úsalo cuando el usuario escriba /arnes:cerrar o pida cerrar o terminar la tarea actual."
argument-hint: "[ID de la tarea; por defecto, la de la rama actual]"
---

# /arnes:cerrar: cerrar la tarea en curso

Responde siempre en español. `ARNES` significa `python3 "<carpeta de este skill>/../capas/arnes.py"`: el script está en la carpeta hermana `capas`. Ejecútalo desde la carpeta raíz del proyecto.

**El estado del plan solo lo cambia `ARNES tarea … --estado`.** Si `arnes.py` termina con error (`✗`), muestra el mensaje tal cual y **detente**. **Nunca hagas commit ni push** sin que el usuario lo pida en este cierre.

## 1. Qué se cierra
- El ID viene en los argumentos (`$ARGUMENTS`). Si no viene, tómalo de la rama actual (`git branch --show-current`, la parte antes de `/`). Si tampoco así hay uno claro, o si la rama es de un sprint, pregunta cuál: un ítem o el sprint completo.
- Ejecuta `ARNES tarea <ID>` para tener la fila, los requisitos que cita y su sección.
- Lee la **definición de terminado** del `CLAUDE.md` del proyecto. Lo que diga ahí manda sobre los pasos de abajo.
- **Ítem de un sprint** (la fila salió de `Docs/tareas.md`, bajo la sección del sprint, o la definición de terminado habla de sprints): el cierre del ítem es solo el paso 2 (probador si hay lógica nueva), las pruebas del proyecto en verde y una línea de verificación en la sección del sprint; los pasos 3 a 5 se hacen una vez, al cerrar el sprint completo (`/arnes:cerrar <ID del sprint>`). Salta a 6.

## 2. Probador (si hay lógica nueva)
Si la tarea agregó o cambió lógica, lanza el agente `probador` con el ID de la tarea, los requisitos que cita y los archivos tocados (`git diff --stat` contra la rama principal). Si solo cambió documentación o configuración sin lógica, dilo y sáltalo.

## 3. Verificador
Lanza el agente `verificador`. Si informa algo en rojo, **detente**: muestra qué falló y propón cómo seguir. No pases al simplificador con la verificación en rojo.

## 4. Simplificador
1. Antes de lanzarlo, guarda la huella de los cambios:
   `{ git diff HEAD; git ls-files -o --exclude-standard -z | xargs -0 -r sha256sum; } | sha256sum`
2. Lanza el agente `simplificador` (por defecto propone). Muestra sus propuestas en pocas líneas y pregunta cuáles se aplican. Con el OK, vuelve a lanzarlo pidiéndole que aplique solo esas.
3. Calcula otra vez la huella. **Si cambió, vuelve a lanzar el `verificador`** y, si queda en rojo, detente como en el paso 3.

## 5. Revisor
Lanza el agente `revisor`. Muestra sus hallazgos por gravedad. Los que sean errores reales de esta tarea se corrigen ahora (y se vuelve al paso 3); los que están fuera de su alcance van a Propuestas del plan, sin arreglarlos aquí.

## 6. Anotar el cierre
- **Verificación:** escribe en la sección de la tarea en `Docs/tareas.md`, si el proyecto la usa, o en la celda `Verificación` del plan, si la tabla la tiene, **qué se verificó, cómo y qué no se pudo verificar** (por ejemplo, sin hardware o sin una sesión interactiva). Nunca digas que algo funciona sin haberlo ejecutado.
- **Requisitos y pruebas:** si la tarea cambió el estado de un requisito, actualízalo en `Docs/requisitos.md` y en la tabla requisito → prueba de `Docs/pruebas.md`.
- **Decisiones nuevas** en `Docs/decisiones.md`, con fecha y motivo.
- **Trazabilidad:** ejecuta `ARNES trazar`. Corrige lo que rompió esta tarea (un ID mal escrito, un requisito suyo que quedó sin prueba) y menciona el resto en el informe, sin arreglarlo aquí. No inventes una prueba ni una fila para que quede limpio.
- **Estado:** si la fila está en `Docs/plan.md`, ejecuta `ARNES tarea <ID> --estado "Hecha, falta el commit"`.
- **Cierre de fase:** si era la última tarea abierta de su fase en el plan, compara el hito de la fase y los criterios `E-xx` a los que sirven sus requisitos (columna Origen de `Docs/requisitos.md`) con lo que de verdad se midió. Anota una fila por criterio en «Cierre de fases» del plan (crea la sección si no está, con las columnas `Criterio | Fase | Meta | Resultado medido | ¿Se cumple? | Fecha`). Lo que no se midió se anota «sin medir», nunca como cumplido. Si algo no se cumple, la fase sigue abierta: dilo en el informe y pregunta cómo seguir.

## 7. Informe y commit
Resume en pocas líneas: qué se verificó y cómo, qué no se pudo verificar, qué cambió el simplificador y qué hallazgos quedaron en Propuestas. Termina con una pregunta de sí o no, en un párrafo propio: si se hace el commit de la tarea, con el mensaje `<ID>: <resumen>`. Solo con el OK: primero marca el estado (`ARNES tarea <ID> --estado "Hecha, falta el merge"`, o lo que use el proyecto), para que el plan quede bien en el mismo commit, y después haz el commit (sin push).
