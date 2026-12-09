"""Pruebas de pruebas.sh (R-12).  Ejecutar: python3 -m unittest discover -s herramientas

Corren una copia del script en un repo falso dentro de una carpeta temporal: un validar.py que siempre
pasa y unas carpetas de pruebas mínimas. Así no corren las pruebas reales ni hay recursión.
"""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PASA = "import unittest\n\nclass P(unittest.TestCase):\n    def test_pasa(self):\n        pass\n"
FALLA = "import unittest\n\nclass P(unittest.TestCase):\n    def test_falla(self):\n        self.fail('a propósito')\n"


class PruebasScript(unittest.TestCase):
    def setUp(self):
        self.raiz = tempfile.mkdtemp()
        shutil.copy2(os.path.join(REPO, "pruebas.sh"), self.raiz)
        self.escribir("herramientas/validar.py", "")

    def tearDown(self):
        shutil.rmtree(self.raiz)

    def escribir(self, relativa, contenido):
        ruta = os.path.join(self.raiz, relativa)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(contenido)

    def correr(self):
        r = subprocess.run(["bash", os.path.join(self.raiz, "pruebas.sh")], capture_output=True, text=True,
                           timeout=60)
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

    def test_r12_sin_pruebas_sale_con_1(self):
        codigo, salida = self.correr()
        self.assertEqual(codigo, 1, salida)
        self.assertIn("no se ejecutó ninguna prueba", salida)


if __name__ == "__main__":
    unittest.main()
