## Revisión: software

### Comandos de software
<!-- Rellenar: los usa el agente verificador. Migrar o desplegar solo con OK del responsable. -->
- Pruebas: `...`
- Lint y formato: `...`
- Tipos (si aplica): `...`
- Base de datos de pruebas (cómo se levanta y se borra): `...`
- Migraciones (subir / bajar, solo con OK fuera de pruebas): `...`
- Desplegar (solo con OK): `...` · Vuelta atrás: `...` · Chequeo de salud: `...`
- Entornos y a qué base apunta cada uno: `...`

### Lista de revisión
- **Datos:** el SQL destructivo tiene `WHERE` y se dijo contra qué base corre; los cambios de esquema van en una migración nueva, con su vuelta atrás; ninguna migración ya aplicada se editó.
- **Secretos:** nada de claves, tokens ni contraseñas en el código, el repo, los logs ni los errores; `.env.example` al día y sin valores.
- **Entradas:** lo que llega de afuera se valida en el borde; SQL con parámetros, nunca armado con texto.
- **Errores:** manejados donde se pueden resolver, sin excepciones tragadas en silencio; los procesos fallan sin quedar a medias.
- **Procesos de empresa:** tienen simulacro (`--dry-run`) y son idempotentes; registran qué hicieron.
- **Concurrencia:** condiciones de carrera, transacciones y bloqueos, recursos (conexiones, archivos) cerrados.
- **Dependencias:** justificadas, con versión fijada y archivo de bloqueo versionado; lo generado no se editó a mano.
- **Rendimiento:** optimizaciones con medición antes y después y el comando para repetirla; consultas N+1 y planes de consulta en los caminos calientes.
- **Portabilidad:** funciona en Linux x86 y ARM64, salvo que el proyecto diga otra cosa.

### Reglas para los agentes
- **Verificador:** corre pruebas, lint, formato y tipos con los comandos de arriba, con la base de pruebas. Nunca migra fuera de pruebas ni despliega. Lo que no se probó contra el entorno real se reporta como "no verificado en <entorno>".
- **Simplificador:** no toca migraciones ya aplicadas, archivos de bloqueo, código generado ni configuración de despliegue sin OK del responsable.
- **Revisor:** los puntos *Datos* y *Secretos* de la lista se marcan como importantes.
