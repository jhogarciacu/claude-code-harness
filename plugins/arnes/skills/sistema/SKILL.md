---
name: sistema
description: "Activa el proyecto completo: las cinco capas del arnés (firmware, hardware, software, ia y sistema, que agrega el contrato entre capas). Proyecto completo: activa firmware, hardware, software e ia, y agrega el contrato entre capas. Úsalo cuando el usuario escriba /arnes:sistema o pida activar el proyecto completo del arnés."
---

# /arnes:sistema: activar el proyecto completo (las cinco capas)

Responde siempre en español. `ARNES` significa `python3 "<carpeta de este skill>/../capas/arnes.py"`: el script está en la carpeta hermana `capas`. Ejecútalo desde la carpeta raíz del proyecto.

**Todo cambio pasa por `arnes.py`.** No edites a mano `.claude/settings.json`, `CLAUDE.md` ni `.gitignore`. Si `arnes.py` termina con error (`✗`), muestra el mensaje tal cual y **detente**.

1. Ejecuta `ARNES agregar sistema` y muestra el resultado en una línea. Activa las cinco capas.
2. Ejecuta `ARNES estado`. Si dice **"Sin esqueleto de proyecto"**, ofrece primero el arranque guiado `/arnes:iniciar` (recomendado: si acepta, sigue el skill hermano `iniciar` desde su paso 1 y termina aquí) o, si prefiere, las plantillas vacías. Si faltan `CLAUDE.md`, `Docs` o `.gitignore` y no eligió el arranque guiado, pregunta si se crean desde las plantillas del arnés. Con el OK, pide en una línea el nombre y una descripción corta del proyecto (si no da nombre, omite `--nombre`) y ejecuta `ARNES preparar <capas activas> --nombre "<nombre>" --descripcion "<descripción>"`.
   - Si `estado` o `preparar` informan líneas "Falta:" (secciones o líneas que les faltan a archivos que ya existían), muéstralas y pregunta si se agregan. Solo con el OK ejecuta `ARNES completar <capas activas>`.
3. Cierre en dos o tres líneas: capas activas ahora, archivos creados si los hay y, si hubo cambio de capas, **"Abre una conversación nueva para que las capas carguen."**

Para quitar capas o elegir varias a la vez, el usuario tiene `/arnes:capas`.
