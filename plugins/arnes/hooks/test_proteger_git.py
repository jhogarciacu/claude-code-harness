"""Pruebas del hook proteger_git (R-02).  Ejecutar: python3 -m unittest discover -s plugins/arnes/hooks

Usan repos temporales de git, con un "remoto" que es otra carpeta. Ningún comando evaluado se ejecuta.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))

from proteger_git import evaluar  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proteger_git.py")
PRIVADA = "-----BEGIN PRIVATE KEY-----\nno es real\n-----END PRIVATE KEY-----\n"
PUBLICA = "-----BEGIN CERTIFICATE-----\nno es real\n-----END CERTIFICATE-----\n"


class ConRepo(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.repo = os.path.join(temporal.name, "repo")
        os.makedirs(self.repo)
        self.git("init", "-q", "-b", "main")
        self.escribir("app.py", "x = 1\n")
        self.git("add", "app.py")
        self.commit("base")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def commit(self, mensaje):
        self.git("-c", "user.name=p", "-c", "user.email=p@example.invalid", "commit", "-q", "-m", mensaje)

    def escribir(self, ruta, texto=""):
        completa = os.path.join(self.repo, ruta)
        os.makedirs(os.path.dirname(completa), exist_ok=True)
        with open(completa, "w", encoding="utf-8") as f:
            f.write(texto)

    def bloquea(self, *comandos, cwd=None):
        for comando in comandos:
            with self.subTest(comando=comando):
                self.assertIsNotNone(evaluar(comando, cwd or self.repo))

    def permite(self, *comandos, cwd=None):
        for comando in comandos:
            with self.subTest(comando=comando):
                self.assertIsNone(evaluar(comando, cwd or self.repo))


class PruebasPush(ConRepo):
    def test_r02_push_a_la_principal(self):
        self.git("switch", "-q", "-c", "T-01/algo")
        self.bloquea(
            "git push origin main",
            "git push -u origin main",
            "git push --force origin +main",
            "git push origin HEAD:main",
            "git push origin T-01/algo:refs/heads/main",
            "git push origin T-01/algo main",
            "git push origin --delete main",
            "git push origin :main",
            "git push origin master",
            "git push --all",
            "git push --mirror respaldo",
            "git push -o ci.skip origin main",
            "sudo -E git push origin main",
            "GIT_SSH=x git push origin main",
            "timeout 30 git push origin main 2>&1 | tail -3",
            "ls && (git push origin main)",
            "bash -c 'git push origin main'",
            "bash -c \"bash -c 'git push origin main'\"",
            f"git -C {self.repo} -c a.b=c push origin main",
            "git switch main && git push",
            "git checkout main; git push origin HEAD",
        )

    def test_r02_push_de_otra_rama(self):
        self.git("switch", "-q", "-c", "T-01/algo")
        self.permite(
            "git push",
            "git push 2>&1 | tail -3",
            "git push -u origin T-01/algo",
            "git push origin HEAD",
            "git push origin main:T-01/algo",
            "git push origin arreglo/main",
            "git push --tags",
            "git push --dry-run origin main",
            "git pull origin main",
            "git fetch origin main",
            "echo git push origin main",
            "git commit --allow-empty -m 'git push origin main'",
            "git log --grep 'git push origin main'",
            "git switch -c otra && git push",
        )

    def test_r02_formas_que_encontro_el_revisor(self):
        self.bloquea(
            'cd "$(git rev-parse --show-toplevel)" && git push origin main',
            'cd "$REPO" && git push origin main',
            'git -C "$REPO" push origin main',
            'git push origin "$(git branch --show-current)"',
            "git push origin $(git rev-parse --abbrev-ref HEAD)",
            "timeout 30s git push origin main",
            "sudo -u x git push origin main",
            "exec git push origin main",
            "until git push origin main; do sleep 5; done",
            "git checkout app.py && git push",
            "git checkout -- app.py && git push",
            "(cd /tmp && ls); git push",
            "git clone u nuevo && cd nuevo && git push origin main",
            "read a <<< hola\ngit push origin main",
            "git push origin main # it's",
            'cd "$REPO" && git push',
            'git -C "$REPO" push',
            "git checkout -- borrado.py && git push",
        )
        self.permite("git checkout -b app.py && git push")
        self.git("switch", "-q", "-c", "T-01/algo")
        self.bloquea("git switch - && git push")
        self.permite(
            'git push origin "$(git branch --show-current)"',
            'cd "$(git rev-parse --show-toplevel)" && git push',
            "git checkout app.py && git push",
            "echo sudo -u x git push origin main",
            "git checkout -b otra origin/main && git push",
        )
        self.git("switch", "-q", "main")
        self.escribir("docs/a.md")
        self.git("branch", "docs")  # una rama que se llama como una carpeta
        self.permite("git checkout docs && git push")
        self.permite("git checkout T-01/algo && git push", "git fetch && git checkout remota && git push")

    def test_r02_cd_dentro_de_un_subshell(self):
        fuera = os.path.dirname(self.repo)
        self.bloquea("(cd repo && git push)", "(cd repo && (cd /tmp; ls); git push)", cwd=fuera)
        self.permite("(cd repo && ls); git push", cwd=fuera)

    def test_r02_sin_rama_cuenta_la_actual(self):
        self.bloquea(
            "git push",
            "git push origin",
            "git push origin HEAD",
            "git push origin @",
            "git push origin 2>&1 | tail",
            "git push -o ci.skip origin",
            "git push >sal.txt 2>&1",
        )
        self.permite("git push --tags", "git switch -c otra && git push")

    def test_r02_la_principal_la_dice_el_remoto(self):
        self.git("update-ref", "refs/remotes/origin/desarrollo", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/desarrollo")
        self.bloquea("git push origin desarrollo")
        self.permite("git push origin main")

    def test_r02_otra_carpeta(self):
        fuera = os.path.dirname(self.repo)
        self.bloquea("cd repo && git push", "git -C repo push", cwd=fuera)
        self.permite("git -C no-existe push", "git status", cwd=fuera)


class PruebasCommit(ConRepo):
    def test_r02_secretos_en_el_area_de_preparacion(self):
        casos = {
            ".env": "A=1",
            "web/.env.production": "A=1",
            "llaves/id_ed25519": "x",
            "a.p12": "x",
            "firma.pem": PRIVADA,
            "tls/servidor.key": PRIVADA,
        }
        for ruta, texto in casos.items():
            self.escribir(ruta, texto)
            self.git("add", "-f", ruta)
            with self.subTest(ruta=ruta):
                self.assertIn(ruta, evaluar("git commit -m x", self.repo))
            self.git("rm", "-q", "--cached", ruta)

    def test_r02_lo_que_no_es_secreto(self):
        for ruta in (".env.example", ".env.sample", "entorno.env.md", "id_rsa.pub", "app2.py"):
            self.escribir(ruta, "A=1")
        self.escribir("ca.pem", PUBLICA)
        self.escribir("presentacion.key", "no es una llave")
        self.git("add", "-A")
        self.permite("git commit -m x", "git commit -am 'agrega .env'", "git commit -m x -- app.py")

    def test_r02_add_y_commit_en_el_mismo_comando(self):
        self.escribir(".env", "A=1")
        self.bloquea(
            "git add .env && git commit -m x",
            "git add -A && git commit -m x",
            "git add . ; git commit -qm x",
            "git add -v .env && git commit -m x",
        )
        self.permite("git commit -m x", "git add app.py && git commit -m x", "git add -A")
        self.escribir(".gitignore", ".env\n")
        self.permite("git add -A && git commit -m x")
        self.bloquea("git add -f .env && git commit -m x")

    def test_r02_env_creado_en_el_mismo_comando(self):
        self.bloquea(
            "echo A=1 > .env && git add .env && git commit -m x",
            "echo A=1 > .env && git add -A && git commit -m x",
            "cp .env.example .env; git add . ; git commit -m x",
            "touch web/.env && git add web/.env && git commit -m x",
        )
        self.permite(
            "echo A=1 > .env && git add app.py && git commit -m x",
            "echo A=1 > .env.example && git add -A && git commit -m x",
        )
        self.escribir(".gitignore", ".env\n")
        self.permite("echo A=1 > .env && git add -A && git commit -m x")

    def test_r02_primer_commit_de_un_repo_nuevo(self):
        nuevo = os.path.join(os.path.dirname(self.repo), "nuevo")
        os.makedirs(nuevo)
        for nombre in (".env", "app.py"):
            with open(os.path.join(nuevo, nombre), "w", encoding="utf-8") as f:
                f.write("A=1\n")
        self.bloquea("git init && git add -A && git commit -m x", "git init -q; git add .; git commit -m x", cwd=nuevo)
        self.permite("git init && git add app.py && git commit -m x", cwd=nuevo)
        with open(os.path.join(nuevo, ".gitignore"), "w", encoding="utf-8") as f:
            f.write(".env\n")
        self.permite("git init && git add -A && git commit -m x", cwd=nuevo)
        self.assertEqual(sorted(os.listdir(nuevo)), [".env", ".gitignore", "app.py"])  # no dejó nada

    def test_r02_env_que_ya_estaba_versionado(self):
        self.escribir(".env", "A=1")
        self.git("add", ".env")
        self.commit("env")
        self.permite("git commit -m x")
        self.escribir(".env", "A=2")
        self.git("checkout", "-q", "--", ".env")
        self.bloquea("echo A=3 > .env && git add .env && git commit -m x")
        self.escribir(".env", "A=2")
        self.bloquea("git commit -am x", "git commit --all -m x", "git commit -m x .env")
        self.permite("git commit -m x", "git commit -m a", "git commit -m '.env' app.py", "git commit --dry-run -am x")
        self.git("rm", "-q", "-f", "--cached", ".env")
        self.permite("git commit -m 'saca .env'")

    def test_r02_desde_una_subcarpeta(self):
        self.escribir("sub/llave.pem", PRIVADA)
        self.bloquea("cd sub && git add llave.pem && git commit -m x", "git add sub && git commit -m x")
        self.git("add", "-A")
        self.bloquea("git commit -m x", cwd=os.path.join(self.repo, "sub"))


class PruebasScript(ConRepo):
    def correr(self, entrada):
        return subprocess.run([sys.executable, SCRIPT], input=entrada, capture_output=True, text=True, timeout=20)

    def test_salida_deny(self):
        entrada = {"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": self.repo}
        salida = json.loads(self.correr(json.dumps(entrada)).stdout)["hookSpecificOutput"]
        self.assertEqual((salida["hookEventName"], salida["permissionDecision"]), ("PreToolUse", "deny"))
        self.assertIn("a mano", salida["permissionDecisionReason"])

    def test_sin_salida_y_entradas_invalidas(self):
        for entrada in [
            "no es json",
            "[1]",
            "null",
            '{"tool_name": ["Bash"]}',
            '{"tool_name": "Bash", "tool_input": null}',
            '{"tool_name": "Bash", "tool_input": {"command": 5}}',
            '{"tool_name": "Bash", "tool_input": {"command": "git status"}, "cwd": 5}',
            '{"tool_name": "Bash", "tool_input": {"command": "git push"}, "cwd": "/no/existe"}',
            '{"tool_name": "Bash", "tool_input": {"command": "git -C a\\u0000b push"}, "cwd": "/"}',
            '{"tool_name": "Read", "tool_input": {"command": "git push origin main"}}',
        ]:
            with self.subTest(entrada=entrada):
                r = self.correr(entrada)
                self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
