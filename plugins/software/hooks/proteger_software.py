#!/usr/bin/env python3
"""Hook PreToolUse de la capa software: pide confirmación antes de tocar datos o producción.

Lee del stdin el JSON que envía Claude Code antes de ejecutar `Bash` y, si el
comando hace algo difícil de deshacer, responde "ask" con el motivo:

- **SQL destructivo:** `DROP`, `TRUNCATE`, `DELETE` o `UPDATE` sin `WHERE`,
  `FLUSHALL`/`FLUSHDB` de Redis, `dropDatabase()`/`drop()`/`deleteMany({})` de
  MongoDB, `dropdb` y `mysqladmin drop`. Se busca en el texto que se ejecuta
  (argumentos, `-c "..."`, heredocs que recibe un programa) y en los `.sql` que
  se le pasan a un cliente de base de datos (`psql -f x.sql`, `mysql < x.sql`),
  también por tubería (`cat x.sql | psql`, `echo "..." | psql`). Un `WHERE` en
  un comentario o una subconsulta no cuenta.
- **Migraciones:** alembic, Django, Prisma, Rails, Laravel, knex, Sequelize,
  TypeORM, diesel, sqlx, goose, golang-migrate, dbmate, Flyway, Liquibase, Atlas
  y Supabase.
- **Despliegue e infraestructura:** Terraform/OpenTofu, Pulumi, CDK, kubectl,
  Helm, Docker (push y borrar volúmenes), Ansible, nubes (gcloud, aws, az) y
  plataformas (Vercel, Netlify, Fly, Firebase, Wrangler, Railway, Serverless,
  Heroku, Elastic Beanstalk).
- **Publicar paquetes:** npm/pnpm/yarn/bun publish, twine, cargo, poetry, uv, gem.
- **Scripts y objetivos con nombre de migración o despliegue:** `npm run
  deploy`, `make migrate`, `just release`… (no se ve qué hacen por dentro).

Nunca bloquea: pregunta. Un simulacro (`--dry-run`, salvo `=none`, `--check`
de Ansible, `make -n`) o pedir la ayuda (`-h`, `--help`) no pregunta. Los programas que solo muestran texto (`echo`, `grep`,
`git`, `cat`…) se ignoran, para que un mensaje de commit o una búsqueda no
pregunten.

Límite conocido: analiza el texto del comando. Un script propio que migre o
despliegue por dentro (por ejemplo `./subir.sh`) no se detecta; la regla está
escrita en `reglas.md` de la capa.

Ante cualquier error sale con 0 y no imprime nada: un hook no traba la sesión.
Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import sys

_PUNTUACION = "();<>|&\n"
_CONTROL = set(";&|()\n")
_PROFUNDIDAD_MAX = 4
_MAX_SQL = 2 * 1024 * 1024  # bytes que se leen de un .sql

# Programas que solo muestran, buscan o escriben texto: lo que reciben no se ejecuta.
_SOLO_TEXTO = {
    "echo",
    "printf",
    "grep",
    "egrep",
    "fgrep",
    "rg",
    "ag",
    "head",
    "tail",
    "more",
    "less",
    "ls",
    "wc",
    "diff",
    "which",
    "type",
    "whereis",
    "cat",
    "tee",
    "sed",
    "git",
    "gh",
    "man",
    "truncate",
}
# De los de solo texto, los que emiten lo que reciben: por tubería, eso le llega a un cliente.
_EMITEN = {"echo", "printf", "cat"}
_SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish"}
_HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\1")

# Clientes de base de datos: los .sql que reciben se leen.
_CLIENTES_SQL = {
    "prisma",
    "psql",
    "mysql",
    "mariadb",
    "sqlite3",
    "sqlcmd",
    "clickhouse-client",
    "clickhouse",
    "duckdb",
    "cockroach",
    "mongosh",
    "mongo",
    "redis-cli",
    "usql",
    "pgcli",
    "mycli",
    "litecli",
}


# ---------------------------------------------------------------------------
# Separar el comando


def _programa(nombre: str) -> str:
    base = os.path.basename(nombre).lower()
    for sufijo in (".py", ".exe", ".sh", ".cmd"):
        if base.endswith(sufijo):
            return base[: -len(sufijo)]
    return base


def _tokens(comando: str) -> list[str]:
    try:
        lex = shlex.shlex(comando, posix=True, punctuation_chars=_PUNTUACION)
        lex.whitespace = " \t\r"
        lex.whitespace_split = True
        lex.commenters = ""
        return list(lex)
    except ValueError:
        # Comillas sin cerrar: se analiza de forma aproximada, sin perder nada.
        return [t for t in re.split(r"[ \t\r]+|(?<=[;&|()\n])|(?=[;&|()\n])", comando) if t]


def _segmentos(comando: str) -> list[list[str]]:
    segmentos, actual, comentario = [], [], False
    for token in _tokens(comando):
        if set(token) <= _CONTROL:
            if actual:
                segmentos.append(actual)
            actual = []
            comentario = comentario and "\n" not in token
        elif comentario or token.startswith("#"):
            comentario = True  # comentario de shell: hasta el fin de la línea
        else:
            actual.append(token)
    if actual:
        segmentos.append(actual)
    return segmentos


def _separar_heredocs(comando: str) -> tuple[str, list[str], list[str], list[str]]:
    """Devuelve (comando sin cuerpos, cuerpos de una shell, cuerpos de otro programa, cuerpos de solo texto).

    El cuerpo que recibe un programa de solo texto (`cat <<EOF > x.sql`) es un archivo que se escribe:
    solo cuenta como SQL si el comando también tiene un cliente de base de datos (`cat <<EOF | psql`).
    """
    lineas, salida, de_shell, de_programa, de_texto, i = comando.split("\n"), [], [], [], [], 0
    while i < len(lineas):
        linea = lineas[i]
        salida.append(linea)
        i += 1
        for marca in _HEREDOC.finditer(linea):
            cierre = next((j for j in range(i, len(lineas)) if lineas[j].strip() == marca.group(2)), None)
            cuerpo = lineas[i:cierre]
            if cierre is not None:  # sin cierre puede ser `1 << n`: lo que sigue se analiza también como comandos
                i = cierre + 1
            antes = _segmentos(linea[: marca.start()])
            programa = _programa(antes[-1][0]) if antes and antes[-1] else ""
            texto = "\n".join(cuerpo)
            if programa in _SHELLS:
                de_shell.append(texto)
            elif programa and programa not in _SOLO_TEXTO:
                de_programa.append(texto)
            else:
                de_texto.append(texto)
    return "\n".join(salida), de_shell, de_programa, de_texto


# ---------------------------------------------------------------------------
# SQL destructivo

_SQL_SIEMPRE = [
    (
        re.compile(
            r"\bDROP\s+(TABLE|DATABASE|SCHEMA|VIEW|MATERIALIZED\s+VIEW|INDEX|COLUMN|CONSTRAINT|SEQUENCE|"
            r"TYPE|FUNCTION|PROCEDURE|TRIGGER|USER|ROLE|OWNED|EXTENSION|COLLECTION|KEYSPACE)\b",
            re.I,
        ),
        "`DROP` borra objetos de la base de datos con sus datos",
    ),
    (re.compile(r"\bTRUNCATE\s+(TABLE\s+)?[A-Za-z_\"`\[]", re.I), "`TRUNCATE` borra todas las filas de una tabla"),
    (re.compile(r"\bFLUSH(ALL|DB)\b", re.I), "`FLUSHALL`/`FLUSHDB` borra los datos de Redis"),
    (re.compile(r"\bALTER\s+TABLE\b[^;]*\bDROP\b", re.I), "`ALTER TABLE … DROP` borra columnas o restricciones"),
    (
        re.compile(r"\bEXPLAIN\b[^;]*\bANALY[SZ]E\b[^;]*\b(DELETE|UPDATE|INSERT|MERGE)\b", re.I),
        "`EXPLAIN ANALYZE` ejecuta de verdad la sentencia que mide (usa `BEGIN; … ROLLBACK;`)",
    ),
    (
        re.compile(r"\.dropDatabase\s*\(|\.drop\s*\(\s*\)|\.(deleteMany|remove)\s*\(\s*\{\s*\}\s*\)"),
        "borra una base, una colección o todos sus documentos en MongoDB",
    ),
]
_DELETE = re.compile(r"\bDELETE\s+([\w.`\"]+(\s*,\s*[\w.`\"]+)*\s+)?FROM\b", re.I)  # también `DELETE t FROM t JOIN u`
_UPDATE = re.compile(r"\bUPDATE\s+[\w.\"`\[][^;]*?\bSET\b", re.I)  # también `UPDATE t JOIN u … SET`
_WHERE = re.compile(r"\bWHERE\b", re.I)
_COMENTARIO = re.compile(r"--(\s[^\n]*)?$|/\*.*?\*/", re.M | re.S)
_PARENTESIS = re.compile(r"\([^()]*\)")


def _sin_anidado(sentencia: str) -> str:
    """La sentencia sin comentarios ni paréntesis: un `WHERE` de ahí no cuenta para la sentencia."""
    sentencia = _COMENTARIO.sub(" ", sentencia)
    anterior = None
    while anterior != sentencia:
        anterior, sentencia = sentencia, _PARENTESIS.sub(" ", sentencia)
    return sentencia


def motivos_sql(texto: str) -> list[str]:
    """Motivos por SQL destructivo en un texto (vacío si no hay)."""
    motivos = [motivo for patron, motivo in _SQL_SIEMPRE if patron.search(texto)]
    for sentencia in texto.split(";"):
        if _WHERE.search(_sin_anidado(sentencia)):
            continue
        if _DELETE.search(sentencia):
            motivos.append("`DELETE` sin `WHERE` borra todas las filas")
        if _UPDATE.search(sentencia):
            motivos.append("`UPDATE` sin `WHERE` cambia todas las filas")
    return motivos


def _archivos_sql(segmento: list[str], cwd: str | None) -> str:
    """Contenido de los .sql que recibe un cliente de base de datos."""
    textos = []
    for token in segmento:
        if not token.lower().endswith(".sql"):
            continue
        ruta = token.split("=", 1)[1] if token.startswith("--file=") else token
        if cwd and not os.path.isabs(ruta):
            ruta = os.path.join(cwd, ruta)
        try:
            with open(ruta, encoding="utf-8", errors="replace") as f:
                textos.append(f.read(_MAX_SQL))
        except OSError:
            continue
    return "\n;\n".join(textos)


# ---------------------------------------------------------------------------
# Reglas por herramienta. Cada una recibe los argumentos que siguen al programa
# y devuelve un motivo o None.


def _simulacro(args: list[str]) -> bool:
    return any(a.startswith("--dry-run") and a != "--dry-run=none" for a in args)


def _hay_opcion(args: list[str], larga: str, corta: str) -> bool:
    """La opción larga, o la corta sola o junto a otras (`-c`, `-cv`)."""
    return larga in args or any(a.startswith("-") and not a.startswith("--") and corta[1] in a[1:] for a in args)


def _palabras(args: list[str]) -> set[str]:
    return {a.lower() for a in args if not a.startswith("-")}


def _alguna(nombre: str, palabras: set[str], que: str):
    def regla(args):
        if _simulacro(args):
            return None
        hallada = next((a for a in args if a.lower() in palabras), None)
        return f"{nombre} `{hallada}` {que}" if hallada else None

    return regla


def _seguidas(args: list[str], *pares: tuple[str, str]) -> tuple[str, str] | None:
    bajos = [a.lower() for a in args if not a.startswith("-")]
    for a, b in zip(bajos, bajos[1:]):
        if (a, b) in pares:
            return a, b
    return None


_MIGRA = "cambia el esquema o los datos de la base de datos"
_DESPLIEGA = "despliega o cambia infraestructura"
_PUBLICA = "publica un paquete (no se puede retirar del todo)"


def _django(args):
    hallada = next((a for a in args if a in {"migrate", "flush", "reset_db"}), None)
    return f"Django `{hallada}` {_MIGRA}" if hallada else None


def _par(nombre: str, *pares: tuple[str, str], que: str = None):
    """Regla que pregunta si aparecen dos palabras seguidas (`migrate deploy`)."""

    def regla(args):
        par = _seguidas(args, *pares)
        return f"{nombre} `{' '.join(par)}` {que or _MIGRA}" if par else None

    return regla


_RAILS = re.compile(r"^db:(migrate|rollback|drop|reset|schema:load|setup|seed|purge|truncate_all)(:(up|down|redo))?$")


def _rails(args):
    hallada = next((a for a in args if _RAILS.match(a)), None)
    return f"`{hallada}` {_MIGRA}" if hallada else None


def _artisan(args):
    hallada = next(
        (a for a in args if (a.startswith("migrate") and a != "migrate:status") or a in {"db:wipe", "db:seed"}), None
    )
    return f"artisan `{hallada}` {_MIGRA}" if hallada else None


_MIGRA_DOS_PUNTOS = re.compile(
    r"^(migrate:(latest|up|down|rollback|run|undo|reset)|db:(migrate|drop|seed)(:undo(:all)?)?|"
    r"migration:(run|revert)|schema:(drop|sync)|seed:run)$"
)


def _migra_dos_puntos(nombre):
    def regla(args):
        hallada = next((a for a in args if _MIGRA_DOS_PUNTOS.match(a)), None)
        return f"{nombre} `{hallada}` {_MIGRA}" if hallada else None

    return regla


def _migrate_cli(args):
    # golang-migrate: la acción va como palabra suelta (`migrate -path db -database $DB up`).
    hallada = next(
        (a for a in args if a.lower() in {"up", "down", "drop", "force", "goto", "run", "revert", "redo"}), None
    )
    return f"`migrate {hallada}` {_MIGRA}" if hallada else None


def _atlas(args):
    if _simulacro(args):
        return None
    par = _seguidas(args, ("schema", "apply"), ("migrate", "apply"), ("schema", "clean"), ("migrate", "down"))
    return f"atlas `{' '.join(par)}` {_MIGRA}" if par else None


def _mysqladmin(args):
    return "mysqladmin `drop` borra una base de datos" if "drop" in _palabras(args) else None


def _kubectl(nombre):
    cambia = _alguna(
        nombre,
        {"apply", "delete", "create", "replace", "patch", "scale", "drain", "edit", "set", "cordon", "taint"},
        _DESPLIEGA,
    )

    def regla(args):
        par = _seguidas(args, ("rollout", "restart"), ("rollout", "undo"), ("rollout", "pause"), ("rollout", "resume"))
        if par and not _simulacro(args):
            return f"{nombre} `{' '.join(par)}` {_DESPLIEGA}"
        return cambia(args)

    return regla


def _terraform(args):
    if "apply" in args or "destroy" in args:
        return f"terraform `{'destroy' if 'destroy' in args else 'apply'}` {_DESPLIEGA}"
    par = _seguidas(args, ("state", "rm"), ("state", "mv"), ("state", "push"), ("workspace", "delete"))
    return f"terraform `{' '.join(par)}` cambia el estado de la infraestructura" if par else None


def _pulumi(args):
    if _simulacro(args):
        return None
    hallada = next((a for a in args if a in {"up", "update", "destroy"}), None)
    par = _seguidas(args, ("stack", "rm"))
    return f"pulumi `{hallada or ' '.join(par)}` {_DESPLIEGA}" if hallada or par else None


def _docker(args):
    if _simulacro(args):
        return None
    palabras = [a.lower() for a in args if not a.startswith("-")]
    if "push" in palabras[:2]:
        return "docker `push` publica una imagen en un registro"
    par = _seguidas(args, ("volume", "rm"), ("volume", "prune"))
    if par:
        return f"docker `{' '.join(par)}` borra volúmenes, y con ellos los datos de las bases de datos"
    if _seguidas(args, ("system", "prune")) and "--volumes" in args:
        return "docker `system prune --volumes` borra volúmenes con datos"
    if _seguidas(args, ("compose", "down")) and ("-v" in args or "--volumes" in args):
        return "docker `compose down -v` borra los volúmenes del proyecto, y con ellos sus datos"
    return None


def _docker_compose(args):
    if "down" in args and ("-v" in args or "--volumes" in args):
        return "docker-compose `down -v` borra los volúmenes del proyecto, y con ellos sus datos"
    return None


def _ansible(args):
    if set(args) & {"--check", "-C", "--syntax-check", "--list-tasks", "--list-hosts", "--list-tags"}:
        return None
    return f"ansible-playbook {_DESPLIEGA} en las máquinas del inventario"


def _aws(args):
    if (
        _simulacro(args)
        or "--dryrun" in args
        or any(a.startswith(("list-", "get-", "describe-", "batch-get-")) for a in args)
    ):
        return None
    for a in args:
        b = a.lower()
        if b == "deploy" or b.startswith(("delete-", "terminate-", "deregister-")):
            return f"aws `{a}` {_DESPLIEGA}"
    if _seguidas(args, ("s3", "rm"), ("s3", "rb")) or (_seguidas(args, ("s3", "sync")) and "--delete" in args):
        return "aws s3 borra objetos o buckets"
    return None


def _az(args):
    hallada = next((a for a in args if a.lower() in {"delete", "deploy", "purge"}), None)
    par = _seguidas(args, ("deployment", "create"), ("group", "create"))
    if not hallada and par:
        hallada = " ".join(par)
    return f"az `{hallada}` {_DESPLIEGA}" if hallada else None


def _vercel(args):
    if "--prod" in args or "--production" in args or _palabras(args) & {"promote", "rm", "remove", "rollback"}:
        return f"vercel {_DESPLIEGA} en producción"
    return None


def _netlify(args):
    if "deploy" in args and ("--prod" in args or "--production" in args):
        return f"netlify `deploy --prod` {_DESPLIEGA} en producción"
    return None


def _heroku(args):
    hallada = next(
        (
            a
            for a in args
            if a in {"releases:rollback", "pg:reset", "apps:destroy", "apps:delete", "container:release", "pg:push"}
        ),
        None,
    )
    return f"heroku `{hallada}` {_DESPLIEGA}" if hallada else None


def _primera(nombre: str, palabras: set[str]):
    def regla(args):
        primera = next((a for a in args if not a.startswith("-")), "")
        return f"{nombre} `{primera}` {_PUBLICA}" if primera in palabras and not _simulacro(args) else None

    return regla


def _publicar_js(nombre):
    def regla(args):
        if _simulacro(args):
            return None
        palabras = [a for a in args if not a.startswith("-")]
        if palabras[:1] in (["publish"], ["unpublish"]) or _seguidas(args, ("npm", "publish")):
            return f"{nombre} `{palabras[0] if palabras else 'publish'}` {_PUBLICA}"
        if palabras[:1] == ["run"]:
            palabras = palabras[1:]
        script = palabras[0] if palabras else ""
        if script and _script_riesgoso(script):
            return f"el script `{script}` parece migrar, desplegar o publicar; no se ve qué hace por dentro"
        return None

    return regla


_SCRIPT_RIESGOSO = re.compile(
    r"^((db|database|prisma|typeorm|knex|sequelize)[:\-_.])?"
    r"(migrat\w*|deploy\w*|release\w*|publish\w*|rollback\w*|drop\w*|wipe\w*|reset\w*|seed\w*|push)"
    r"([:\-_.].*)?$",
    re.I,
)
# `release-notes`, `reset-cache`, `migrate:status`: el nombre dice que solo consulta o prepara.
_SCRIPT_INOFENSIVO = re.compile(r"[:\-_.](notes|cache|status|check|list|lint|test|docs|help|dry\w*)$", re.I)


def _script_riesgoso(nombre: str) -> bool:
    return bool(_SCRIPT_RIESGOSO.match(nombre)) and not _SCRIPT_INOFENSIVO.search(nombre)


def _objetivo(nombre):
    def regla(args):
        hallado = next((a for a in args if not a.startswith("-") and "=" not in a and _script_riesgoso(a)), None)
        if hallado and not _simulacro(args) and not set(args) & {"-n", "--just-print", "--recon", "--dry-run"}:
            return f"{nombre} `{hallado}` parece migrar, desplegar o publicar; no se ve qué hace por dentro"
        return None

    return regla


REGLAS = {
    # SQL fuera de un cliente
    "dropdb": lambda args: "`dropdb` borra una base de datos de PostgreSQL" if _palabras(args) else None,
    "mysqladmin": _mysqladmin,
    "pg_restore": lambda args: (
        "`pg_restore --clean` borra los objetos antes de restaurarlos" if _hay_opcion(args, "--clean", "-c") else None
    ),
    "mongorestore": lambda args: (
        "`mongorestore --drop` borra las colecciones antes de restaurarlas" if "--drop" in args else None
    ),
    # migraciones
    "alembic": lambda args: (
        None if "--sql" in args else _alguna("alembic", {"upgrade", "downgrade", "stamp"}, _MIGRA)(args)
    ),
    "manage": _django,
    "django-admin": _django,
    "prisma": _par(
        "prisma", ("migrate", "deploy"), ("migrate", "reset"), ("migrate", "dev"), ("db", "push"), ("db", "execute")
    ),
    "rails": _rails,
    "rake": _rails,
    "artisan": _artisan,
    "knex": _migra_dos_puntos("knex"),
    "sequelize": _migra_dos_puntos("sequelize"),
    "sequelize-cli": _migra_dos_puntos("sequelize"),
    "typeorm": _migra_dos_puntos("typeorm"),
    "typeorm-ts-node-commonjs": _migra_dos_puntos("typeorm"),
    "typeorm-ts-node-esm": _migra_dos_puntos("typeorm"),
    "migrate": _migrate_cli,
    "sqlx": _par("sqlx", ("migrate", "run"), ("migrate", "revert"), ("database", "drop"), ("database", "reset")),
    "diesel": _par(
        "diesel", ("migration", "run"), ("migration", "redo"), ("migration", "revert"), ("database", "reset")
    ),
    "goose": _alguna("goose", {"up", "up-by-one", "up-to", "down", "down-to", "redo", "reset"}, _MIGRA),
    "dbmate": _alguna("dbmate", {"up", "migrate", "down", "rollback", "drop"}, _MIGRA),
    "flyway": _alguna("flyway", {"migrate", "clean", "undo", "repair", "baseline"}, _MIGRA),
    "liquibase": _alguna(
        "liquibase",
        {"update", "rollback", "drop-all", "dropall", "update-count", "rollback-count", "rollback-to-date"},
        _MIGRA,
    ),
    "atlas": _atlas,
    "supabase": lambda args: (
        _par("supabase", ("db", "push"), ("db", "reset"))(args)
        or _par("supabase", ("functions", "deploy"), que=_DESPLIEGA)(args)
    ),
    # despliegue e infraestructura
    "terraform": _terraform,
    "tofu": _terraform,
    "terragrunt": _terraform,
    "pulumi": _pulumi,
    "cdk": _alguna("cdk", {"deploy", "destroy"}, _DESPLIEGA),
    "kubectl": _kubectl("kubectl"),
    "oc": _kubectl("oc"),
    "helm": lambda args: (
        None
        if "diff" in args or "template" in args
        else _alguna("helm", {"install", "upgrade", "uninstall", "delete", "rollback"}, _DESPLIEGA)(args)
    ),
    "docker": _docker,
    "podman": _docker,
    "docker-compose": _docker_compose,
    "ansible-playbook": _ansible,
    "gcloud": _alguna("gcloud", {"deploy", "delete"}, _DESPLIEGA),
    "aws": _aws,
    "az": _az,
    "firebase": _alguna("firebase", {"deploy", "hosting:disable", "firestore:delete", "database:remove"}, _DESPLIEGA),
    "vercel": _vercel,
    "netlify": _netlify,
    "fly": lambda args: None if "show" in args else _alguna("fly", {"deploy", "destroy", "scale"}, _DESPLIEGA)(args),
    "flyctl": lambda args: (
        None if "show" in args else _alguna("flyctl", {"deploy", "destroy", "scale"}, _DESPLIEGA)(args)
    ),
    "wrangler": _alguna("wrangler", {"deploy", "publish", "delete", "rollback"}, _DESPLIEGA),
    "railway": _alguna("railway", {"up", "down", "redeploy"}, _DESPLIEGA),
    "serverless": _alguna("serverless", {"deploy", "remove"}, _DESPLIEGA),
    "sls": _alguna("sls", {"deploy", "remove"}, _DESPLIEGA),
    "eb": _alguna("eb", {"deploy", "terminate", "swap"}, _DESPLIEGA),
    "heroku": _heroku,
    # paquetes y scripts
    "npm": _publicar_js("npm"),
    "pnpm": _publicar_js("pnpm"),
    "yarn": _publicar_js("yarn"),
    "bun": _publicar_js("bun"),
    "twine": _primera("twine", {"upload"}),
    "cargo": _primera("cargo", {"publish", "yank"}),
    "poetry": _primera("poetry", {"publish"}),
    "uv": _primera("uv", {"publish"}),
    "gem": _primera("gem", {"push", "yank"}),
    "make": _objetivo("make"),
    "just": _objetivo("just"),
    "task": _objetivo("task"),
}


# ---------------------------------------------------------------------------
# Evaluar


_AYUDA = {"-h", "--help", "-help", "help"}


def _analizar(comando: str, cwd: str | None, motivos: list[str], textos_sql: list[str], profundidad: int) -> None:
    comando, de_shell, de_programa, de_texto = _separar_heredocs(comando)
    textos_sql.extend(de_programa)
    for cuerpo in de_shell:
        if profundidad < _PROFUNDIDAD_MAX:
            _analizar(cuerpo, cwd, motivos, textos_sql, profundidad + 1)
    segmentos = _segmentos(comando)
    # Con un cliente de base de datos en el comando, lo que muestran `echo`/`cat` puede llegarle por
    # tubería (`cat x.sql | psql`, `echo "..." | psql`): ese texto y sus .sql también cuentan como SQL.
    hay_cliente = any(_CLIENTES_SQL & {_programa(t) for t in segmento} for segmento in segmentos)
    if hay_cliente:
        textos_sql.extend(de_texto)
    for segmento in segmentos:
        programas = [_programa(t) for t in segmento]
        if programas[0] in _SOLO_TEXTO:
            if hay_cliente and programas[0] in _EMITEN:
                textos_sql.append("\n;\n".join(segmento[1:]))
                textos_sql.append(_archivos_sql(segmento, cwd))
            continue
        # Cada argumento es su propia sentencia: un `WHERE` de un `-c` no exime al de otro.
        textos_sql.append("\n;\n".join(segmento))
        if hay_cliente:
            textos_sql.append(_archivos_sql(segmento, cwd))
        for i, programa in enumerate(programas):
            regla = REGLAS.get(programa)
            args = segmento[i + 1 :]
            if regla and not _AYUDA & set(args):
                motivo = regla(args)
                if motivo:
                    motivos.append(motivo)
        # Texto entre comillas que es otro comando: `bash -c "..."`, `ssh host "..."`.
        if profundidad < _PROFUNDIDAD_MAX:
            for token in segmento[1:]:
                if re.search(r"\s", token.strip()):
                    _analizar(token, cwd, motivos, textos_sql, profundidad + 1)


def evaluar(comando: str, cwd: str | None = None) -> list[str]:
    """Motivos para pedir confirmación antes de ejecutar `comando` (vacío si no hay)."""
    if not isinstance(comando, str) or not comando.strip():
        return []
    motivos, textos_sql = [], []
    _analizar(comando, cwd, motivos, textos_sql, 0)
    motivos.extend(motivos_sql("\n;\n".join(textos_sql)))
    return list(dict.fromkeys(motivos))  # sin repetidos, en orden


def main() -> int:
    try:
        datos = json.load(sys.stdin)
        if not isinstance(datos, dict) or datos.get("tool_name") != "Bash":
            return 0
        entrada = datos.get("tool_input")
        comando = entrada.get("command") if isinstance(entrada, dict) else None
        cwd = datos.get("cwd") if isinstance(datos.get("cwd"), str) else None
        motivos = evaluar(comando, cwd)
        if motivos:
            salida = {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": "El arnés (capa software) pide confirmación: "
                    + "; ".join(motivos[:3])
                    + ". Confirma contra qué base o entorno se ejecuta.",
                }
            }
            print(json.dumps(salida, ensure_ascii=False))
    except Exception:  # noqa: BLE001 - un error del hook nunca traba la sesión
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
