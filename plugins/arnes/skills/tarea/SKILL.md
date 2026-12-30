---
name: tarea
description: "Arranca una tarea del plan del proyecto: la busca en Docs/plan.md (y su detalle en Docs/tareas.md), explica qué se va a hacer (archivos, enfoque, dependencias nuevas y riesgos), espera el OK y entonces crea la rama <ID>/<descripción> y marca la tarea En curso. Úsalo cuando el usuario escriba /arnes:tarea <ID> o pida arrancar o empezar una tarea del plan por su ID."
argument-hint: "<ID de la tarea, por ejemplo T-03>"
---

# /arnes:tarea: arrancar una tarea del plan

Responde siempre en español. `ARNES` significa `python3 "<carpeta de este skill>/../capas/arnes.py"`: el script está en la carpeta hermana `capas`. Ejecútalo desde la carpeta raíz del proyecto.

**El estado del plan solo lo cambia `ARNES tarea … --estado`.** No edites a mano la tabla de `Docs/plan.md`. Si `arnes.py` termina con error (`✗`), muestra el mensaje tal cual y **detente**.

## 1. Buscar la tarea
- El ID viene en los argumentos (`$ARGUMENTS`). Si no hay ID, pide uno en una línea y detente.
- Ejecuta `ARNES tarea <ID>`. Muestra la fila de la tarea y, si existe, su sección de `Docs/tareas.md`.
- Si la tarea ya está terminada, o en curso en otra rama, dilo y pregunta qué quiere hacer antes de seguir.
- Si la tarea no cita un requisito (columna `Requisito` vacía, `...` o `—`), avísalo: según las reglas del proyecto, una tarea sin requisito va a Propuestas, no se construye. Detente hasta que el usuario decida.
- Si el estado dice que falta aprobarla, recuérdalo: sin aprobación no se construye.

## 2. Explicar antes de hacer
Lee lo necesario (el `CLAUDE.md` del proyecto, `Docs/contexto.md` si la tarea toca el Norte y los archivos que la tarea nombra) y explica en pocas líneas:
- **Qué se va a construir**, en palabras simples.
- **Archivos** que se crean o cambian.
- **Enfoque** y cómo se va a verificar (pruebas, `claude -p`, banco).
- **Dependencias nuevas**, justificadas, o "ninguna".
- **Riesgos**, sobre todo lo irreversible o lo que dependa del mundo físico.

Termina con una pregunta de sí o no, en un párrafo propio, que nombre la rama que se va a crear. **No crees la rama, no cambies el estado ni escribas código hasta tener el OK.**

## 3. Con el OK
1. **Rama.** Mira la rama actual con `git branch --show-current`.
   - Si ya es `<ID>/…`, quédate en ella.
   - Si la tarea es un ítem de un sprint (la fila salió de `Docs/tareas.md`, bajo la sección del sprint) y la rama actual es la del sprint, quédate en ella: un sprint usa una sola rama.
   - Si no, y el árbol de trabajo tiene cambios sin commit, muéstralos y pregunta qué hacer con ellos: no los arrastres a la rama nueva sin decirlo.
   - Si no, crea la rama con `git switch -c <ID>/<descripcion-corta-en-minusculas-con-guiones>` desde la rama actual, y dilo. Si la rama ya existe, cámbiate a ella con `git switch <rama>`.
   - Si la carpeta no es un repo de git, dilo y sigue sin rama.
2. **Estado.** Si la fila está en `Docs/plan.md`, ejecuta `ARNES tarea <ID> --estado "En curso"`. Si está en `Docs/tareas.md` (ítem de sprint), no hay celda que cambiar: lo que se anota es la línea de verificación al cerrarla.
3. Empieza la tarea. Al terminarla, el cierre es `/arnes:cerrar <ID>`, con el ID de esta tarea: en la rama de un sprint, sin él se cerraría el sprint completo.

Una tarea a la vez: si aparece algo fuera de su alcance, se anota en Propuestas del plan y no entra en esta tarea.
