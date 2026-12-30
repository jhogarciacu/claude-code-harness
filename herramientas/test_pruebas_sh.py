"""Pruebas de pruebas.sh (R-12).  Ejecutar: python3 -m unittest discover -s herramientas

Corren una copia del script en un repo falso dentro de una carpeta temporal: un validar.py que siempre
pasa y unas carpetas de pruebas mínimas. Así no corren las pruebas reales ni hay recursión.
"""

import os
import shutil
import subprocess
import tempfile
import tomllib
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PASA = "import unittest\n\nclass P(unittest.TestCase):\n    def test_pasa(self):\n        pass\n"
FALLA = "import unittest\n\nclass P(unittest.TestCase):\n    def test_falla(self):\n        self.fail('a propósito')\n"


class PruebasScript(unittest.TestCase):
    def setUp(self):
        self.raiz = tempfile.mkdtemp()
        shutil.copy2(os.path.join(REPO, "pruebas.sh"), self.raiz)
        self.escribir("herramientas/validar.py", "")
        self.falso_uvx()

    def tearDown(self):
        shutil.rmtree(self.raiz)

    def escribir(self, relativa, contenido):
        ruta = os.path.join(self.raiz, relativa)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(contenido)

    def falso_uvx(self, check=0, formato=0):
        """Un uvx que anota sus argumentos y sale con el código pedido: aquí no corre ruff ni se usa la red."""
        self.escribir(
            "bin/uvx",
            f'#!/bin/bash\necho "uvx $*" >> "{self.raiz}/uvx.log"\n'
            f'[ "$2" = check ] && exit {check}\n[ "$2" = format ] && exit {formato}\nexit 9\n',
        )
        os.chmod(os.path.join(self.raiz, "bin/uvx"), 0o755)

    def correr(self, path=None):
        env = {**os.environ, "PATH": path or os.path.join(self.raiz, "bin") + os.pathsep + os.environ["PATH"]}
        r = subprocess.run(
            ["bash", os.path.join(self.raiz, "pruebas.sh")], capture_output=True, text=True, timeout=60, env=env
        )
        return r.returncode, r.stdout + r.stderr

    def test_r12_todo_en_verde_sale_con_0(self):
        self.escribir("plugins/a/test_a.py", PASA)
        self.escribir("plugins/b/test_b.py", PASA)
        codigo, salida = self.correr()
        self.assertEqual(codigo, 0, salida)
        self.assertIn("todo en verde (2 pruebas)", salida)

    def test_r12_una_carpeta_rota_no_detiene_las_demas(self):
        # Las carpetas se recorren en orden alfabético: a (rota) va antes que b y c.
        self.escribir("plugins/a/test_a.py", FALLA)
        self.escribir("plugins/b/test_b.py", PASA)
        self.escribir("plugins/c/test_c.py", FALLA)
        codigo, salida = self.correr()
        self.assertEqual(codigo, 1, salida)
        self.assertIn("-- plugins/b: 1 pruebas", salida)  # corrió después de la rota
        self.assertIn("fallaron las pruebas de 2 carpeta(s):\n  - plugins/a\n  - plugins/c\n", salida)
        self.assertNotIn("todo en verde", salida)

    def test_r12_lint_o_formato_en_rojo_sale_con_1_y_corre_las_pruebas(self):
        self.escribir("plugins/a/test_a.py", PASA)
        for caso in ({"check": 1}, {"formato": 1}):
            with self.subTest(caso=caso):
                self.falso_uvx(**caso)
                codigo, salida = self.correr()
                self.assertEqual(codigo, 1, salida)
                self.assertIn("-- plugins/a: 1 pruebas", salida)
                self.assertIn("el lint o el formato no", salida)
                self.assertNotIn("todo en verde", salida)

    def test_r12_sin_uvx_no_da_el_lint_por_pasado(self):
        self.escribir("plugins/a/test_a.py", PASA)
        solo = os.path.join(self.raiz, "sin-uvx")
        os.makedirs(solo)
        for programa in ("bash", "dirname", "find", "python3", "sed", "sort"):
            os.symlink(shutil.which(programa), os.path.join(solo, programa))
        codigo, salida = self.correr(path=solo)
        self.assertEqual(codigo, 1, salida)
        self.assertIn("falta uvx", salida)
        self.assertIn("-- plugins/a: 1 pruebas", salida)

    def test_r12_el_formato_solo_se_comprueba_y_la_version_coincide(self):
        self.escribir("plugins/a/test_a.py", PASA)
        self.correr()
        with open(os.path.join(self.raiz, "uvx.log"), encoding="utf-8") as f:
            ordenes = f.read().splitlines()
        with open(os.path.join(REPO, "ruff.toml"), "rb") as f:
            version = tomllib.load(f)["required-version"].removeprefix("==")
        self.assertEqual(ordenes, [f"uvx ruff@{version} check .", f"uvx ruff@{version} format --check ."])

    def test_r12_sin_pruebas_sale_con_1(self):
        codigo, salida = self.correr()
        self.assertEqual(codigo, 1, salida)
        self.assertIn("no se ejecutó ninguna prueba", salida)


if __name__ == "__main__":
    unittest.main()
