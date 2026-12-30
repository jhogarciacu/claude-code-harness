"""Pruebas de trazar.py y de `arnes.py trazar` (S1-14, R-16)."""

import io
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arnes  # noqa: E402
import trazar  # noqa: E402

BASE = {
    "Docs/contexto.md": "| ID | Criterio |\n|---|---|\n| E-01 | Riega solo |\n",
    "Docs/requisitos.md": "| ID | Requisito | Origen |\n|---|---|---|\n| R-01 | Regar | E-01 |\n| **R-02** | Medir | E-01 |\n",
    "Docs/plan.md": "| Fase | Requisitos |\n|---|---|\n| F-1 | R-01 |\n\n"
    "| ID | Tarea | Fase | Requisito |\n|---|---|---|---|\n| T-01 | Regar | F-1 | R-01, R-02 |\n",
    "Docs/pruebas.md": "| Requisito | Prueba(s) |\n|---|---|\n| R-01 | `test_riego.py` |\n\n"
    "## No verificable automáticamente\n| Requisito | Por qué |\n|---|---|\n| R-02 (sensor) | Pide la placa |\n",
}


class Base(unittest.TestCase):
    def setUp(self):
        self.proyecto = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.proyecto)
        for relativa, texto in BASE.items():
            self.escribir(relativa, texto)

    def escribir(self, relativa, texto, codificacion="utf-8"):
        ruta = os.path.join(self.proyecto, relativa)
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding=codificacion) as f:
            f.write(texto)

    def rotos(self):
        return trazar.trazar(self.proyecto).rotos


class PruebasRotos(Base):
    def test_proyecto_completo(self):
        informe = trazar.trazar(self.proyecto)
        self.assertEqual((informe.rotos, informe.sin_prueba, informe.requisitos), ({}, [], 2))

    def test_cada_familia_con_su_lugar(self):
        self.escribir("Docs/notas/a.md", "uno\nR-09, T-09 y D-09; F-09, E-09\nR-09 y R-09\n")
        self.assertEqual(
            self.rotos(),
            {i: ["Docs/notas/a.md:2"] for i in ("T-09", "D-09", "F-09", "E-09")}
            | {"R-09": ["Docs/notas/a.md:2", "Docs/notas/a.md:3"]},
        )

    def test_claude_y_readme(self):
        self.escribir("CLAUDE.md", "R-08\n")
        self.escribir("README.md", "R-09\n")
        self.escribir("OTRO.md", "R-10\n")
        self.escribir("Docs/nota.txt", "R-11\n")
        self.assertEqual(self.rotos(), {"R-08": ["CLAUDE.md:1"], "R-09": ["README.md:1"]})

    def test_fase_y_fuente_no_se_confunden(self):
        self.escribir("Docs/a.md", "F-01\n")
        self.assertEqual(list(self.rotos()), ["F-01"])

    def test_no_son_citas(self):
        self.escribir(
            "Docs/a.md",
            "<!-- R-91\nR-92 -->\n```\nR-93\n```\n[ver](x.md#R-94) `R-95/rama` XR-96 R-97-B PR-98 R-xx R-0x S1-99\n",
        )
        self.assertEqual(self.rotos(), {})

    def test_id_solo_en_codigo_y_linea_tras_comentario(self):
        self.escribir("Docs/a.md", "<!-- a\nb -->\nver `R-09`\n")
        self.assertEqual(self.rotos(), {"R-09": ["Docs/a.md:3"]})

    def test_celda_con_id_y_nombre(self):
        self.escribir("Docs/tareas.md", "| Fase | Hito |\n|---|---|\n| **F-7: Banco** | Ver F-8 |\n")
        self.escribir("Docs/a.md", "F-7\n")
        self.assertEqual(self.rotos(), {"F-8": ["Docs/tareas.md:3"]})

    def test_parte_de_una_tarea(self):
        self.escribir("Docs/a.md", "T-01a y T-02a\n")
        self.assertEqual(list(self.rotos()), ["T-02a"])

    def test_titulos_y_decisiones_definen(self):
        self.escribir("Docs/tareas.md", "### T-02: Otra\nT-02\n")
        self.escribir(
            "Docs/decisiones.md",
            "- **D-1. Un repo**\n\n| Fecha | Decisión |\n|---|---|\n| 2026-01-02 | **D-02.** Relé |\n| 2026-01-03 | Cambia D-03 |\n",
        )
        self.escribir("Docs/a.md", "D-1, D-02\n")
        self.assertEqual(self.rotos(), {"D-03": ["Docs/decisiones.md:6"]})

    def test_una_vineta_fuera_de_decisiones_no_define(self):
        self.escribir("Docs/a.md", "- **D-05.** lo de siempre\n")
        self.assertEqual(list(self.rotos()), ["D-05"])


class PruebasRequisitos(Base):
    def test_sin_fila_o_con_celda_vacia(self):
        for vacia in ("", "...", "…", "—", "-"):
            with self.subTest(vacia=vacia):
                self.escribir("Docs/pruebas.md", f"| Requisito | Prueba(s) |\n|---|---|\n| R-01 | {vacia} |\n")
                self.assertEqual(trazar.trazar(self.proyecto).sin_prueba, ["R-01", "R-02"])

    def test_sin_archivo_de_pruebas(self):
        os.remove(os.path.join(self.proyecto, "Docs", "pruebas.md"))
        self.assertEqual(trazar.trazar(self.proyecto).sin_prueba, ["R-01", "R-02"])


class PruebasCLI(Base):
    def correr(self):
        salida, errores = io.StringIO(), io.StringIO()
        with (
            redirect_stdout(salida),
            redirect_stderr(errores),
            mock.patch("arnes.raiz_marketplace", side_effect=AssertionError("no debe consultar el marketplace")),
        ):
            return arnes.main(["--proyecto", self.proyecto, "trazar"]), salida.getvalue(), errores.getvalue()

    def test_completa(self):
        self.assertEqual(self.correr(), (0, "✓ Trazabilidad completa: 2 requisitos con prueba y ningún ID roto.\n", ""))

    def test_informa_y_termina_en_cero(self):
        self.escribir("Docs/a.md", "R-08\n" + "R-09\n" * 5 + "T-09\n" * 3)
        self.escribir("Docs/pruebas.md", "")
        codigo, salida, _ = self.correr()
        self.assertEqual(codigo, 0)
        self.assertEqual(
            salida.splitlines(),
            [
                "ID sin definir: R-08 (citado en Docs/a.md:1)",
                "ID sin definir: R-09 (citado en Docs/a.md:2, Docs/a.md:3, Docs/a.md:4 y 2 más)",
                "ID sin definir: T-09 (citado en Docs/a.md:7, Docs/a.md:8, Docs/a.md:9)",
                "Requisitos sin prueba en Docs/pruebas.md: R-01, R-02",
            ],
        )

    def test_solo_un_id_roto_no_dice_completa(self):
        self.escribir("Docs/a.md", "R-08\n")
        self.assertEqual(self.correr()[1], "ID sin definir: R-08 (citado en Docs/a.md:1)\n")

    def test_sin_requisitos_no_dice_completa(self):
        self.escribir("Docs/requisitos.md", "Requisitos en prosa\n")
        self.assertIn("no tiene requisitos con ID", self.correr()[1])
        self.assertNotIn("✓", self.correr()[1])

    def test_errores(self):
        self.escribir("Docs/a.md", "ñ\n", "latin-1")
        self.assertEqual(self.correr(), (1, "", "✗ Docs/a.md no está en UTF-8\n"))
        os.remove(os.path.join(self.proyecto, "Docs", "requisitos.md"))
        self.assertIn("arráncalo con /arnes:iniciar", self.correr()[2])


if __name__ == "__main__":
    unittest.main()
