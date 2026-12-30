# $nombre

$descripcion

**Capas del arnés activas:** $capas. Las reglas generales están en `~/.claude/CLAUDE.md` y las de cada capa llegan al empezar la sesión. **Lo que diga este archivo manda** sobre las reglas generales. Para cambiar las capas: `/arnes:capas`.

## Contexto del proyecto
- El corazón del proyecto está en `Docs/contexto.md`; su bloque **Norte** dice qué es, para quién y qué **no** es. Se lee antes de planear o proponer algo.
- Toda tarea de `Docs/plan.md` cita el requisito de `Docs/requisitos.md` al que sirve. Si una idea no sirve a ninguno, o choca con el Norte o con lo que no entra en el alcance, se avisa y va a "Propuestas"; no se hace.
- Un dato técnico o una decisión cita su fuente (`F-01`) de `Docs/investigacion.md`. Lo que no se sabe va ahí como pregunta abierta: no se inventa.
- El contexto solo cambia con el OK del responsable, y el cambio se anota en su historial y en `Docs/decisiones.md`.

## Reglas propias del proyecto
<!-- Lo que vale solo aquí: estilo, librerías permitidas o prohibidas, límites, convenciones. -->
- ...

## Comandos
<!-- Rellenar con los comandos reales del proyecto: los usa el agente verificador. -->
- Compilar: `...`
- Pruebas: `...`
- Lint y formato: `...`

## Definición de terminado
- Pruebas según `Docs/pruebas.md`, con la tabla requisito → prueba al día; lint y formato en verde.
- Estado y verificación de la tarea actualizados en `Docs/plan.md`; requisitos cubiertos marcados en `Docs/requisitos.md`; decisiones nuevas en `Docs/decisiones.md`.
- Cierre con los agentes del arnés: probador → verificador → simplificador → revisor.

## Carpetas que no se tocan
<!-- Por ejemplo: código de terceros, archivos generados, drivers del fabricante. -->
- ...
