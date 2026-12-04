*Capa software 0.2.0 (A-06). Cada regla dice su fuente: `[Fx]` es un documento de la lista del final y `[acordada]` es una regla del responsable (CLAUDE.md global o decisión de A-06). El primer proyecto real de software las confirma o ajusta (R-13).*

## Datos y bases de datos
- **SQL destructivo solo con OK:** `DROP`, `TRUNCATE`, `DELETE` o `UPDATE` sin `WHERE`, `FLUSHALL` y borrar colecciones. Antes de pedirlo, se dice **contra qué base y entorno** corre y cuántas filas toca (un `SELECT count(*)` con el mismo `WHERE`). [acordada]
- **Producción no es lugar de pruebas:** contra producción solo se consulta, salvo OK explícito. Las pruebas usan una base local, de contenedor o de pruebas. [acordada]
- **Respaldo antes de lo irreversible:** antes de migrar o borrar en producción, un respaldo reciente **probado** (se sabe restaurar) y el comando para restaurarlo. [acordada]
- **Esquema solo por migraciones** versionadas en el repo, nunca a mano en la base. Una migración **ya aplicada** en un entorno compartido no se edita: se escribe otra. [F1] [F2]
- **Migraciones con vuelta atrás:** cada una tiene su `downgrade`/`down`, o dice por qué no se puede deshacer. Borrar columnas o tablas va en dos pasos: primero dejar de usarlas y después borrarlas. [F1] [acordada]
- **Datos de prueba sintéticos:** no se copian datos reales de clientes o personas a desarrollo ni a fixtures; si hace falta, se anonimizan. [acordada]
- `EXPLAIN ANALYZE` **ejecuta** la sentencia: con `INSERT`, `UPDATE` o `DELETE` va dentro de `BEGIN; … ROLLBACK;`, y nunca contra producción. [F3]
- El hook de esta capa pide confirmación ante SQL destructivo, migraciones, despliegues y publicación de paquetes por Bash. No ve dentro de scripts propios (`./subir.sh`): la regla aplica igual. [acordada]

## Despliegue e infraestructura
- **Desplegar a producción, cambiar infraestructura o publicar un paquete solo con OK**, diciendo antes qué versión (commit o etiqueta), a qué entorno y cómo se deshace. [acordada]
- **Simulacro primero**, y se muestra antes de pedir el OK: `terraform plan` [F4], `kubectl diff` o `--dry-run=server` [F5], `helm upgrade --dry-run` (o `helm diff`, que es un plugin aparte) [F6], `ansible-playbook --check` [F7], `npm publish --dry-run` [F8].
- **Lo que se despliega sale de git:** de un commit con las pruebas en verde, nunca de cambios sin commit. La infraestructura también va como código en el repo. [acordada]
- **Configuración por entorno con variables:** el mismo artefacto en pruebas y en producción, cambia solo la configuración. [F9]
- Cada servicio tiene un chequeo de salud y un comando de vuelta atrás documentados en el `CLAUDE.md` del proyecto. [acordada]

## Secretos
- **Nunca en el código, el repo, los logs ni los errores:** variables de entorno, un `.env` ignorado por git o un gestor de secretos. Se versiona un `.env.example` sin valores. [F9] [F10]
- No se imprime un secreto para "verificarlo": se comprueba que exista (`test -n "$VAR"`) o se muestra enmascarado. [F10]
- Si un secreto llegó a git, no basta con borrarlo: se avisa al responsable para rotarlo. [F11]
- Credenciales de base de datos y nube con el **mínimo permiso**: la app no usa el usuario administrador. [F10]

## Automatización de procesos de la empresa
- Scripts que tocan sistemas de la empresa (ERP, correo, archivos compartidos, hojas de cálculo, APIs de terceros): **simulacro primero** (`--dry-run` que muestra qué haría) y después la ejecución real, con OK. [acordada]
- **Idempotentes:** correrlos dos veces deja el mismo resultado; nada de duplicar registros, correos o pagos. [acordada]
- Cada ejecución deja un registro (qué, cuándo, sobre qué datos) y falla con un mensaje claro; si no puede ser atómica, dice hasta dónde llegó. [acordada]
- Límites de las APIs (tasa, cuotas) respetados, con reintentos y espera. [acordada]

## Código y dependencias
- **Dependencias justificadas:** mantenidas, con licencia compatible y portables (Linux x86 y ARM64), con archivo de bloqueo versionado (`uv.lock`, `poetry.lock`, `package-lock.json`, `Cargo.lock`…). [acordada]
- Archivos de bloqueo y código generado (clientes de OpenAPI, Prisma, protobuf) no se editan a mano: se cambia la fuente y se regenera. [acordada]
- Entradas externas se validan en el borde. SQL siempre con parámetros, nunca armado con texto del usuario. [F12]
- Errores manejados donde se pueden resolver; no se tragan excepciones en silencio. [acordada]

## Optimización
- **Sin medición no hay optimización:** medir antes y después, en las mismas condiciones y el mismo hardware, y reportar los números (tiempo, memoria, consultas por petición). [acordada]
- **Benchmarks reproducibles:** varias corridas, se reporta la variación y el comando exacto. [acordada]
- En bases de datos, el plan de la consulta (`EXPLAIN`, con la advertencia de arriba) antes de agregar un índice o reescribir una consulta. [F3]
- **Portabilidad:** funciona en Linux x86 y ARM64, salvo que el proyecto diga otra cosa. [acordada]

## Verificar
- Pruebas, lint, formato y tipos con los comandos del `CLAUDE.md` del proyecto. Si no dice, la herramienta del lenguaje (por ejemplo `pytest` y `ruff`, `npm test` y `tsc --noEmit`, `cargo test` y `cargo clippy`, `go test ./...` y `go vet ./...`), con el comando confirmado en su ayuda (`--help`) antes de escribirlo en el `CLAUDE.md`. [acordada]
- Las pruebas con base de datos corren contra una base desechable (contenedor, SQLite en memoria o una base de pruebas que se crea y se borra). [acordada]
- Una migración nueva se prueba subiendo, bajando y volviendo a subir en una base de pruebas. [F1]
- **Sin entorno real no hay ✅:** lo que no se probó contra el servicio real se reporta como "no verificado en <entorno>". [acordada]

## Fuentes
Citadas de la documentación oficial; el proyecto real confirma que sigan vigentes.
- F1: Alembic, *Tutorial* (upgrade/downgrade) · Django, *Migrations* · Prisma, *Prisma Migrate*
- F2: Django, *Migrations* («squashing» y migraciones aplicadas) · Rails Guides, *Active Record Migrations*
- F3: PostgreSQL, *SQL Commands: EXPLAIN* (ANALYZE ejecuta la sentencia; usar transacción con ROLLBACK)
- F4: Terraform, *Command: plan*
- F5: Kubernetes, *kubectl diff* y *kubectl apply* (`--dry-run=server`)
- F6: Helm, *helm upgrade* (`--dry-run`); plugin `databus23/helm-diff`
- F7: Ansible, *Validating tasks: check mode and diff mode*
- F8: npm Docs, *npm publish* (`--dry-run`)
- F9: The Twelve-Factor App, *III. Config*
- F10: OWASP, *Secrets Management Cheat Sheet*
- F11: GitHub Docs, *Removing sensitive data from a repository*
- F12: OWASP, *SQL Injection Prevention Cheat Sheet* (consultas parametrizadas)
