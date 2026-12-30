"""Pruebas del hook proteger_software.  Ejecutar: python3 -m unittest discover -s plugins/software/hooks"""

import json
import os
import shlex
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from proteger_software import evaluar, motivos_sql  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(__file__), "proteger_software.py")

PREGUNTAN = [
    # SQL destructivo
    'psql -c "DROP TABLE users"',
    "psql -c 'drop database tienda'",
    'mysql -e "ALTER TABLE t DROP COLUMN a"',
    'psql -c "TRUNCATE pedidos"',
    'psql -c "delete from t"',
    'psql -c "DELETE FROM t; SELECT * FROM b WHERE x=1"',
    'sqlite3 app.db "UPDATE usuarios SET activo=0"',
    "redis-cli FLUSHALL",
    'mongosh --eval "db.dropDatabase()"',
    'mongosh --eval "db.logs.deleteMany({})"',
    "psql <<EOF\nDROP TABLE x;\nEOF",
    "python3 -c \"conn.execute('DELETE FROM t')\"",
    'docker exec db psql -U app -c "DROP TABLE x"',
    "dropdb tienda",
    "mysqladmin -u root drop tienda",
    # migraciones
    "alembic upgrade head",
    "uv run alembic downgrade -1",
    "python manage.py migrate",
    "./manage.py flush",
    "npx prisma migrate deploy",
    "npx prisma migrate reset --force",
    "npx prisma db push",
    "bin/rails db:migrate",
    "rake db:drop",
    "php artisan migrate:fresh",
    "npx knex migrate:latest",
    "npx sequelize-cli db:migrate",
    "npx typeorm migration:run -d src/ds.ts",
    "migrate -path db -database $DB up",
    "sqlx migrate run",
    "diesel migration run",
    "goose postgres $DB up",
    "dbmate up",
    "flyway migrate",
    "liquibase update",
    "atlas schema apply -u $DB --to file://schema.hcl",
    "supabase db push",
    # despliegue
    "terraform apply -auto-approve",
    "terraform -chdir=infra destroy",
    "tofu apply",
    "terraform state rm aws_instance.web",
    "pulumi up --yes",
    "cdk deploy",
    "kubectl apply -f k8s/",
    "kubectl -n prod delete pod web-1",
    "kubectl rollout undo deploy/web",
    "helm upgrade --install web ./chart",
    "docker push registro/app:1.0",
    "docker volume rm db_data",
    "docker compose down -v",
    "docker-compose down --volumes",
    "docker system prune -a --volumes",
    "ansible-playbook -i prod site.yml",
    "gcloud run deploy web --image x",
    "aws cloudformation delete-stack --stack-name web",
    "aws s3 rm s3://b/x --recursive",
    "aws s3 sync dist s3://b --delete",
    "az group delete -n rg",
    "firebase deploy",
    "vercel --prod",
    "netlify deploy --prod",
    "fly deploy",
    "wrangler deploy",
    "railway up",
    "sls deploy",
    "eb deploy",
    "heroku pg:reset DATABASE",
    # paquetes y scripts
    "npm publish",
    "pnpm publish --access public",
    "twine upload dist/*",
    "cargo publish",
    "poetry publish",
    "uv publish",
    "gem push x.gem",
    "npm run deploy",
    "npm run db:migrate",
    "yarn release",
    "pnpm run migrate:prod",
    "make deploy",
    "make migrate",
    "just release",
    # comandos anidados y prefijos
    'ssh prod "kubectl delete pod x"',
    'bash -c "helm upgrade a b"',
    "bash <<EOF\nterraform apply\nEOF",
    "sudo -u deploy kubectl apply -f x.yaml",
    "cd infra && terraform apply",
    "timeout 60 npx prisma migrate deploy",
]

NO_PREGUNTAN = [
    'psql -c "DELETE FROM t WHERE id=1"',
    'psql -c "UPDATE t SET a=1 WHERE id=2"',
    'psql -c "SELECT * FROM t"',
    'git commit -m "fix: DROP TABLE en migración"',
    'grep -rn "DELETE FROM" src/',
    'echo "terraform apply"',
    "cat <<EOF > migraciones/0002.sql\nDROP TABLE x;\nEOF",
    "alembic revision --autogenerate -m x",
    "alembic history",
    "python manage.py makemigrations",
    "python manage.py runserver",
    "npx prisma generate",
    "npx prisma migrate status",
    "terraform plan",
    "terraform init",
    "kubectl get pods",
    "kubectl apply --dry-run=server -f x.yaml",
    "kubectl apply --dry-run=client -f x.yaml",
    "helm upgrade web ./chart --dry-run",
    "helm template web ./chart",
    "docker compose up -d",
    "docker compose down",
    "docker build -t app .",
    "docker volume ls",
    "ansible-playbook site.yml --check",
    "npm publish --dry-run",
    "npm run dev",
    "npm run build",
    "npm test",
    "npm install",
    "make test",
    "make",
    "pytest -q",
    "pip install requests",
    "sudo apt update",
    "truncate -s 0 app.log",
    "vercel",
    "aws s3 ls",
    "gcloud config list",
    "ls migrations/",
    "",
]


class PruebasEvaluar(unittest.TestCase):
    def test_preguntan(self):
        for comando in PREGUNTAN:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando), f"debería preguntar: {comando!r}")

    def test_no_preguntan(self):
        for comando in NO_PREGUNTAN:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [], f"no debería preguntar: {comando!r}")

    def test_entradas_raras(self):
        for comando in [None, 42, ["kubectl", "apply"], 'psql -c "DROP TABLE', "\x00", "(((", "a <<EOF"]:
            with self.subTest(comando=comando):
                self.assertIsInstance(evaluar(comando), list)


class PruebasSQL(unittest.TestCase):
    def test_delete_por_sentencia(self):
        self.assertEqual(motivos_sql("DELETE FROM t WHERE id=1;"), [])
        self.assertTrue(motivos_sql("DELETE FROM a; SELECT 1 FROM b WHERE x"))

    def test_update_sin_set_no_cuenta(self):
        self.assertEqual(motivos_sql("apt update"), [])


class PruebasArchivosSQL(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        with open(os.path.join(self.tmp.name, "borrar.sql"), "w") as f:
            f.write("DROP TABLE clientes;\n")
        with open(os.path.join(self.tmp.name, "leer.sql"), "w") as f:
            f.write("SELECT * FROM clientes WHERE id = 1;\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_cliente_con_archivo_destructivo(self):
        for comando in ["psql -f borrar.sql", "mysql tienda < borrar.sql", "psql --file=borrar.sql"]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando, self.tmp.name))

    def test_cliente_con_archivo_inofensivo(self):
        self.assertEqual(evaluar("psql -f leer.sql", self.tmp.name), [])

    def test_sin_cliente_no_lee(self):
        self.assertEqual(evaluar("cp borrar.sql copia.sql", self.tmp.name), [])

    def test_archivo_que_no_existe(self):
        self.assertEqual(evaluar("psql -f no_existe.sql", self.tmp.name), [])


class PruebasMain(unittest.TestCase):
    def _correr(self, entrada):
        texto = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run([sys.executable, SCRIPT], input=texto, capture_output=True, text=True, timeout=10)

    def test_pide_confirmacion(self):
        r = self._correr({"tool_name": "Bash", "tool_input": {"command": "terraform apply"}, "cwd": "/tmp"})
        self.assertEqual(r.returncode, 0)
        salida = json.loads(r.stdout)["hookSpecificOutput"]
        self.assertEqual(salida["hookEventName"], "PreToolUse")
        self.assertEqual(salida["permissionDecision"], "ask")
        self.assertIn("capa software", salida["permissionDecisionReason"])
        self.assertIn("terraform", salida["permissionDecisionReason"])

    def test_comando_inofensivo_no_imprime(self):
        r = self._correr({"tool_name": "Bash", "tool_input": {"command": "pytest -q"}})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_otra_herramienta_no_imprime(self):
        r = self._correr({"tool_name": "Edit", "tool_input": {"command": "terraform apply"}})
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_entradas_invalidas_salen_con_cero(self):
        for entrada in [
            "",
            "no es json",
            "[1, 2]",
            "null",
            {"tool_name": "Bash"},
            {"tool_name": "Bash", "tool_input": 3},
            {"tool_name": "Bash", "tool_input": {"command": ["a"]}},
            {"tool_name": ["Bash"]},
            {"tool_name": "Bash", "tool_input": {"command": "psql -f x.sql"}, "cwd": 5},
        ]:
            with self.subTest(entrada=entrada):
                r = self._correr(entrada)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_r13_stdin_no_utf8_sale_con_cero(self):
        """R-13: bytes que no son UTF-8 en el stdin no trabán la sesión."""
        r = subprocess.run([sys.executable, SCRIPT], input=b"\xff\xfe{\x00", capture_output=True, timeout=10)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, b"", b""))

    def test_r13_motivo_limitado_a_tres(self):
        """R-13: el motivo junta como mucho tres razones, para que el aviso se lea."""
        comando = "terraform apply && kubectl apply -f x && helm install a b && npm publish && cargo publish"
        r = self._correr({"tool_name": "Bash", "tool_input": {"command": comando}})
        razon = json.loads(r.stdout)["hookSpecificOutput"]["permissionDecisionReason"]
        self.assertIn("terraform", razon)
        self.assertNotIn("cargo", razon)

    def test_r13_lee_sql_relativo_al_cwd_del_json(self):
        """R-13: los .sql relativos se buscan en el `cwd` que manda Claude Code, no en el del hook."""
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "borrar.sql"), "w") as f:
                f.write("DROP TABLE clientes;\n")
            r = self._correr({"tool_name": "Bash", "tool_input": {"command": "psql -f borrar.sql"}, "cwd": tmp})
            self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "ask")


class PruebasSoloTexto(unittest.TestCase):
    """R-13: los programas de solo texto se ignoran, pero solo en su propio segmento."""

    def test_r13_solo_texto_no_pregunta(self):
        for comando in [
            'printf "DROP TABLE x"',
            'echo "DELETE FROM t" > a.txt',
            'gh pr create --body "terraform apply"',
            'git log --grep "npm publish"',
            "cat <<EOF\nkubectl delete pod x\nEOF",
            'psql -c "SELECT 1" | grep "DROP TABLE"',
            'git commit -m "dropdb tienda"',
        ]:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [])

    def test_r13_otro_segmento_si_pregunta(self):
        for comando in [
            "echo hola; terraform apply",
            "echo hola && kubectl delete pod x",
            'git log | psql -c "DROP TABLE x"',
            "grep -q x f || npm publish",
            "sed -i s/a/b/ f\nflyway migrate",
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))


class PruebasSimulacro(unittest.TestCase):
    """R-13: un simulacro no pregunta; `--dry-run=none` sí es real."""

    def test_r13_simulacro_no_pregunta(self):
        for comando in [
            "kubectl delete pod x --dry-run=client",
            "pnpm publish --dry-run",
            "cargo publish --dry-run",
            "aws s3 sync dist s3://b --delete --dryrun",
            "ansible-playbook -C site.yml",
            "atlas schema apply --dry-run -u $DB",
            "make deploy --dry-run",
            "alembic upgrade head --dry-run",
        ]:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [])

    def test_r13_dry_run_none_si_pregunta(self):
        for comando in ["kubectl apply --dry-run=none -f x.yaml", "npm publish --dry-run=none"]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))


class PruebasHeredocs(unittest.TestCase):
    """R-13: el cuerpo de un heredoc de shell se analiza como comandos; el de un programa, como texto (SQL)."""

    def test_r13_heredoc_de_shell_se_analiza_como_comandos(self):
        # Como comandos: `terraform apply` pregunta, y un `echo` con SQL no.
        self.assertTrue(evaluar("bash <<EOF\ncd infra\nterraform apply\nEOF"))
        self.assertTrue(evaluar('sh <<EOF\npsql -c "DROP TABLE x"\nEOF'))
        self.assertEqual(evaluar("bash <<EOF\necho DROP TABLE x\nEOF"), [])

    def test_r13_heredoc_de_programa_es_texto(self):
        # Como texto: el SQL pregunta, y un "comando" escrito dentro no se ejecuta.
        self.assertTrue(evaluar("python3 <<EOF\nDROP TABLE x\nEOF"))
        self.assertEqual(evaluar("python3 <<EOF\nterraform apply\nEOF"), [])
        self.assertEqual(evaluar("psql <<EOF\nSELECT 1;\nEOF"), [])

    def test_r13_variantes_de_marca(self):
        for comando in [
            "psql <<'SQL'\nDROP TABLE x;\nSQL",
            'psql <<"FIN"\nDROP TABLE x;\nFIN',
            "psql <<-EOF\n\tDROP TABLE x;\n\tEOF",
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))

    def test_r13_lo_que_sigue_al_heredoc_se_analiza(self):
        self.assertTrue(evaluar("psql <<EOF\nSELECT 1;\nEOF\nterraform apply"))
        self.assertEqual(evaluar("cat <<EOF > a.sql\nDROP TABLE x;\nEOF\nls"), [])

    def test_r13_linea_de_cierre_no_es_un_comando(self):
        # La marca de cierre se salta: si se analizara como comando, `dropdb` preguntaría.
        self.assertEqual(evaluar("cat <<dropdb > notas.txt\nhola\ndropdb"), [])

    def test_r13_lo_que_no_es_un_heredoc(self):
        self.assertTrue(evaluar("read a <<< hola\nterraform apply\nhola"))
        for antes in ("read a <<< hola", "M=$((1 << n))"):
            with self.subTest(antes=antes):
                self.assertTrue(evaluar(f"{antes}\nterraform apply\necho listo"))

    def test_r13_heredoc_sin_cierre(self):
        self.assertTrue(evaluar("psql <<EOF\nDROP TABLE x;"))


class PruebasAnidados(unittest.TestCase):
    """R-13: el texto entre comillas que es otro comando se analiza; el que no, no."""

    def test_r13_anidado_pregunta(self):
        for comando in [
            'bash -c "bash -c \\"terraform apply\\""',
            "ssh prod 'cd app && npx prisma migrate deploy'",
            'kubectl exec db -- sh -c "redis-cli FLUSHALL"',
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))

    def test_r13_anidado_inofensivo(self):
        for comando in ['ssh prod "echo hola"', 'bash -c "ls -la"', 'python3 -c "print(1 + 1)"']:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [])

    def test_r13_anidamiento_profundo_termina(self):
        comando = "terraform apply"
        for _ in range(12):
            comando = "bash -c " + shlex.quote(comando)
        self.assertIsInstance(evaluar(comando), list)


class PruebasSQLDetalle(unittest.TestCase):
    """R-13: cada patrón de SQL destructivo, y la división por sentencias."""

    def test_r13_patrones(self):
        for texto in [
            "drop table x",
            "DROP SCHEMA s CASCADE",
            "drop materialized view v",
            "TRUNCATE TABLE t",
            "truncate `t`",
            "flushdb",
            "db.users.drop()",
            "db.x.deleteMany( { } )",
            "db.dropDatabase ()",
            "update t set a=1",
            'DELETE FROM "t"',
        ]:
            with self.subTest(texto=texto):
                self.assertTrue(motivos_sql(texto))

    def test_r13_no_destructivo(self):
        for texto in [
            "SELECT drop FROM t",
            "truncate -s 0 a.log",
            "DELETE FROM t WHERE id = 1",
            "UPDATE t SET a = 1 WHERE id = 2",
            "db.x.deleteMany({a: 1})",
            "apt update && apt upgrade",
            "",
        ]:
            with self.subTest(texto=texto):
                self.assertEqual(motivos_sql(texto), [])

    def test_r13_where_de_otra_sentencia_no_exime(self):
        self.assertTrue(motivos_sql("UPDATE t SET a=1; SELECT * FROM b WHERE c=2"))
        self.assertTrue(motivos_sql("SELECT * FROM b WHERE c=2; delete from t"))

    def test_r13_sin_repetidos(self):
        self.assertEqual(len(evaluar('psql -c "DROP TABLE a; DROP TABLE b"')), 1)
        self.assertEqual(len(evaluar("terraform apply && terraform apply")), 1)


class PruebasArchivosSQLDetalle(unittest.TestCase):
    """R-13: solo un cliente de base de datos hace leer los .sql, también con prefijos."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.borrar = os.path.join(self.tmp.name, "borrar.sql")
        with open(self.borrar, "w") as f:
            f.write("SELECT 1;\n-- limpieza\nTRUNCATE pedidos;\n")

    def tearDown(self):
        self.tmp.cleanup()

    def test_r13_clientes_y_prefijos(self):
        for comando in [
            "sudo -u postgres psql -f borrar.sql",
            "PGPASSWORD=x psql -f borrar.sql",
            "sqlite3 app.db < borrar.sql",
            f"psql --file={self.borrar}",
            "mysql -e 'source x' < borrar.sql",
            "psql -f no_existe.sql -f borrar.sql",
            "docker exec -i db psql -U app < borrar.sql",
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando, self.tmp.name))

    def test_r13_sin_cliente_no_lee(self):
        for comando in [
            "cat borrar.sql",
            "vim borrar.sql",
            "python3 cargar.py borrar.sql",
            "git add borrar.sql",
            "mv borrar.sql viejo.sql",
        ]:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando, self.tmp.name), [])

    def test_r13_ruta_absoluta_sin_cwd(self):
        self.assertTrue(evaluar(f"psql -f {self.borrar}"))

    def test_r13_carpeta_con_nombre_sql(self):
        os.mkdir(os.path.join(self.tmp.name, "dir.sql"))
        self.assertEqual(evaluar("psql -f dir.sql", self.tmp.name), [])


class PruebasHallazgos(unittest.TestCase):
    """R-13: regresiones de los errores que encontró el probador de A-06 (arreglados en la misma tarea)."""

    def test_r13_where_en_subconsulta_no_exime(self):
        self.assertTrue(evaluar('psql -c "UPDATE t SET a=(SELECT b FROM c WHERE d)"'))
        self.assertEqual(evaluar('psql -c "DELETE FROM t WHERE id IN (SELECT id FROM v)"'), [])

    def test_r13_archivo_por_tuberia_a_un_cliente(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "b.sql"), "w") as f:
                f.write("DROP TABLE x;\n")
            self.assertTrue(evaluar("cat b.sql | psql", tmp))
            self.assertEqual(evaluar("cat b.sql", tmp), [])

    def test_r13_patron_de_grep_no_es_sql(self):
        self.assertEqual(evaluar('psql -c "SELECT 1" | grep "DROP TABLE"'), [])

    def test_r13_mas_ayuda_y_simulacros(self):
        for comando in [
            "dropdb --help",
            "file /usr/bin/dropdb",
            "terraform apply -help",
            "make -n deploy",
            "ansible-playbook --list-tasks site.yml",
            "kubectl help delete",
        ]:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [])

    def test_r13_where_de_otro_c_no_exime_el_delete(self):
        self.assertTrue(evaluar('psql -c "DELETE FROM t" -c "SELECT 1 FROM b WHERE a"'))

    def test_r13_where_en_comentario_no_exime(self):
        self.assertTrue(evaluar('psql -c "DELETE FROM t -- falta el WHERE"'))

    def test_r13_sql_por_tuberia_a_un_cliente(self):
        self.assertTrue(evaluar("cat <<EOF | psql\nDROP TABLE x;\nEOF"))

    def test_r13_echo_por_tuberia_a_un_cliente(self):
        self.assertTrue(evaluar('echo "DROP TABLE x" | psql'))

    def test_r13_sql_dentro_de_bash_c(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "b.sql"), "w") as f:
                f.write("DROP TABLE x;\n")
            self.assertTrue(evaluar('bash -c "psql -f b.sql"', tmp))

    def test_r13_marca_de_heredoc_no_es_un_programa(self):
        # Cada token del segmento se prueba como programa: la marca `dropdb` dispara la regla de `dropdb`.
        self.assertEqual(evaluar("psql <<dropdb\nSELECT 1;\ndropdb"), [])

    def test_r13_syntax_check_no_pregunta(self):
        self.assertEqual(evaluar("ansible-playbook --syntax-check site.yml"), [])

    def test_r13_docker_compose_dry_run(self):
        self.assertEqual(evaluar("docker compose down -v --dry-run"), [])


class PruebasRevisor(unittest.TestCase):
    """R-13: regresiones de lo que encontró el revisor de A-06."""

    def test_r13_borrados_que_faltaban(self):
        for comando in [
            'psql -c "EXPLAIN ANALYZE DELETE FROM t WHERE id>0"',
            'psql -c "EXPLAIN (ANALYZE, BUFFERS) UPDATE t SET a=1 WHERE b"',
            'psql -c "ALTER TABLE t DROP c"',
            'mysql -e "DELETE t FROM t JOIN u ON t.a=u.a"',
            'mysql -e "UPDATE t JOIN u ON t.a=u.a SET t.b=1"',
            'mongosh --eval "db.x.remove({})"',
            "pg_restore --clean -d app dump.bak",
            "pg_restore -cv -d app dump.bak",
            "mongorestore --drop dump/",
            "npx prisma db execute --file b.sql",
            "npm unpublish x@1.0.0",
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))

    def test_r13_lectura_no_pregunta(self):
        for comando in [
            'psql -c "EXPLAIN ANALYZE SELECT * FROM t"',
            "pg_restore -l dump.bak",
            "kubectl rollout status deploy/web",
            "kubectl rollout history deploy/web",
            "bin/rails db:migrate:status",
            "npx sequelize-cli db:migrate:status",
            "php artisan migrate:status",
            "python manage.py sqlflush",
            "alembic upgrade head --sql",
            "fly scale show",
            "aws deploy list-applications",
            "cargo test publish",
            "npm run reset-cache",
            "make release-notes",
            "helm diff upgrade web ./chart",
            "# luego terraform apply\nterraform plan",
        ]:
            with self.subTest(comando=comando):
                self.assertEqual(evaluar(comando), [])

    def test_r13_siguen_preguntando(self):
        for comando in [
            "kubectl rollout restart deploy/web",
            "kubectl rollout undo deploy/web",
            "bin/rails db:migrate:redo",
            "npx sequelize-cli db:migrate:undo",
            "npm run release",
            "make deploy # a producción",
            "echo listo # nota\nterraform apply",
        ]:
            with self.subTest(comando=comando):
                self.assertTrue(evaluar(comando))

    def test_r13_mensajes_correctos(self):
        self.assertIn("group create", evaluar("az group create -n rg")[0])
        self.assertIn("despliega", evaluar("supabase functions deploy f")[0])
        self.assertIn("base de datos", evaluar("supabase db push")[0])


if __name__ == "__main__":
    unittest.main()
