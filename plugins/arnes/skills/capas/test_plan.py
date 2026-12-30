"""Pruebas de plan.py y de `arnes.py tarea`.  Ejecutar: python3 -m unittest discover -s plugins/arnes/skills/capas"""

import io
import os
import shutil
import stat
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))

import arnes  # noqa: E402
import plan  # noqa: E402

PLAN = """# Plan: demo

## Fases
| Fase | Objetivo | Hito (cómo se sabe que terminó) | Requisitos |
|---|---|---|---|
| F-1 | Algo | Hito | R-01 |

## Tareas
| ID | Tarea | Fase | Requisito | Estado | Verificación |
|---|---|---|---|---|---|
| T-1 | Primera | F-1 | R-01 | Pendiente | — |
| T-10 | Décima, con `a \\| b` y [enlace](x.md) | F-1 | R-02 | En curso | — |
| **T-11** | En negrita | F-1 | R-01 | Pendiente | — |
| [T-12](tareas.md#t-12) | Con enlace | F-1 | R-01 | Pendiente | — |
| **[T-13](tareas.md#t-13)** | Enlace en negrita | F-1 | R-01 | Pendiente | — |

## Propuestas (sin aprobar)
- T-1 aparece aquí en texto, no en una tabla.
"""

TAREAS = """# Tareas

## Siguiente

### S-1: Sprint de prueba

#### Ítems
| ID | Ítem | Requisito |
|---|---|---|
| S1-01 | Base | R-01 |

### T-1: Primera tarea

- **Estado:** Pendiente

#### Verificación y cierre
Nada aún.

### T-10: Décima

Texto de la décima.

## Otra sección
"""


class Base(unittest.TestCase):
    def setUp(self):
        self.proyecto = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.proyecto, "Docs"))
        self.escribir(plan.PLAN, PLAN)

    def tearDown(self):
        shutil.rmtree(self.proyecto)

    def escribir(self, archivo, texto, newline=None):
        with open(os.path.join(self.proyecto, archivo), "w", encoding="utf-8", newline=newline) as f:
            f.write(texto)

    def leer(self, archivo=plan.PLAN):
        with open(os.path.join(self.proyecto, archivo), encoding="utf-8", newline="") as f:
            return f.read()


class PruebasCeldas(unittest.TestCase):
    def test_fila_simple(self):
        self.assertEqual(plan.celdas("| a | b |\n"), ["a", "b"])

    def test_barra_escapada(self):
        self.assertEqual(plan.celdas("| a \\| b | `x \\| y` | c |"), ["a \\| b", "`x \\| y`", "c"])

    def test_como_github_la_barra_en_codigo_separa_y_la_comilla_suelta_no_importa(self):
        self.assertEqual(plan.celdas("| `x | y` |"), ["`x", "y`"])
        self.assertEqual(plan.celdas("| usa ` suelto | Pendiente |"), ["usa ` suelto", "Pendiente"])

    def test_no_es_fila(self):
        for linea in ("texto | suelto", "- lista", "| sin cierre", "antes | a |", ""):
            self.assertIsNone(plan.celdas(linea), linea)


class PruebasBuscar(Base):
    def test_id_exacto_no_prefijo(self):
        self.assertEqual(plan.buscar(self.proyecto, "T-1").celdas[1], "Primera")
        self.assertEqual(plan.buscar(self.proyecto, "T-10").celdas[3], "R-02")

    def test_id_con_negrita_y_enlace(self):
        self.assertEqual(plan.buscar(self.proyecto, "T-11").celdas[1], "En negrita")
        self.assertEqual(plan.buscar(self.proyecto, "T-12").celdas[1], "Con enlace")
        self.assertEqual(plan.buscar(self.proyecto, "T-13").celdas[1], "Enlace en negrita")

    def test_sin_separador_no_es_tabla(self):
        self.escribir(plan.PLAN, "| ID | Tarea | Estado |\n| T-5 | x | Pendiente |\n| T-6 | y | Pendiente |\n")
        for tarea in ("T-5", "T-6"):
            with self.assertRaisesRegex(plan.ErrorPlan, f"{tarea} no está"):
                plan.buscar(self.proyecto, tarea)

    def test_ignora_tablas_que_no_empiezan_por_id(self):
        with self.assertRaises(plan.ErrorPlan):
            plan.buscar(self.proyecto, "F-1")

    def test_inexistente(self):
        with self.assertRaisesRegex(plan.ErrorPlan, "T-99 no está"):
            plan.buscar(self.proyecto, "T-99")

    def test_sin_plan(self):
        os.remove(os.path.join(self.proyecto, plan.PLAN))
        with self.assertRaisesRegex(plan.ErrorPlan, "/arnes:iniciar"):
            plan.buscar(self.proyecto, "T-1")

    def test_repetido(self):
        self.escribir(plan.PLAN, PLAN.replace("| T-10 |", "| T-1 |"))
        with self.assertRaisesRegex(plan.ErrorPlan, "varias filas"):
            plan.buscar(self.proyecto, "T-1")

    def test_comilla_suelta_no_corta_la_tabla(self):
        self.escribir(
            plan.PLAN,
            "| ID | Tarea | Estado |\n|---|---|---|\n| T-1 | usa ` suelto | Pendiente |\n| T-2 | x | Pendiente |\n",
        )
        self.assertEqual(plan.buscar(self.proyecto, "T-2").celdas[1], "x")

    def test_ignora_bloques_de_codigo(self):
        texto = (
            "## Tareas\n```markdown\n# comentario\n| ID | Tarea |\n|---|---|\n| T-7 | ejemplo |\n```\n"
            "| ID | Tarea |\n|---|---|\n| T-8 | real |\n"
        )
        self.escribir(plan.PLAN, texto)
        with self.assertRaisesRegex(plan.ErrorPlan, "T-7 no está"):
            plan.buscar(self.proyecto, "T-7")
        self.assertEqual(plan.buscar(self.proyecto, "T-8").seccion, "Tareas")

    def test_cae_a_tareas_md_con_su_ruta_de_secciones(self):
        self.escribir(plan.TAREAS, TAREAS)
        fila = plan.buscar(self.proyecto, "S1-01")
        self.assertEqual(fila.archivo, plan.TAREAS)
        self.assertEqual(fila.seccion, "Siguiente › S-1: Sprint de prueba › Ítems")
        self.assertEqual(fila.celdas, ["S1-01", "Base", "R-01"])

    def test_plan_tiene_prioridad(self):
        self.escribir(plan.TAREAS, TAREAS.replace("| S1-01 |", "| T-1 |"))
        self.assertEqual(plan.buscar(self.proyecto, "T-1").archivo, plan.PLAN)

    def test_separador_con_alineacion_y_espacios(self):
        """R-07: `| :--- | :---: | ---: |` también separa el encabezado de una tabla de tareas."""
        self.escribir(plan.PLAN, "| ID | Tarea | Estado |\n| :--- | :---: | ---: |\n| T-5 | x | Pendiente |\n")
        self.assertEqual(plan.buscar(self.proyecto, "T-5").celdas, ["T-5", "x", "Pendiente"])

    def test_encabezado_en_la_ultima_linea(self):
        """R-07: un encabezado `| ID |` al final del archivo, sin separador, no rompe la búsqueda."""
        self.escribir(plan.PLAN, "# Plan\n| ID | Tarea | Estado |")
        with self.assertRaisesRegex(plan.ErrorPlan, "T-1 no está"):
            plan.buscar(self.proyecto, "T-1")

    def test_tabla_termina_en_la_primera_linea_que_no_es_fila(self):
        self.escribir(plan.PLAN, PLAN.replace("| [T-12]", "\n| [T-12]"))
        with self.assertRaises(plan.ErrorPlan):
            plan.buscar(self.proyecto, "T-12")


class PruebasSeccion(Base):
    def setUp(self):
        super().setUp()
        self.escribir(plan.TAREAS, TAREAS)

    def test_hasta_el_siguiente_titulo_del_mismo_nivel(self):
        texto = plan.seccion(self.proyecto, "T-1")
        self.assertTrue(texto.startswith("### T-1: Primera tarea"))
        self.assertIn("#### Verificación y cierre", texto)
        self.assertNotIn("T-10", texto)

    def test_hasta_un_titulo_de_nivel_mayor(self):
        texto = plan.seccion(self.proyecto, "T-10")
        self.assertIn("Texto de la décima.", texto)
        self.assertNotIn("Otra sección", texto)

    def test_titulo_en_negrita(self):
        """R-07: `### **T-1**: …` también es la sección de T-1."""
        self.escribir(plan.TAREAS, TAREAS.replace("### T-1: Primera tarea", "### **T-1**: Primera tarea"))
        self.assertTrue(plan.seccion(self.proyecto, "T-1").startswith("### **T-1**: Primera tarea"))

    def test_id_con_caracteres_de_regex(self):
        """R-07: el ID se busca literal: `T.1` no es la sección de `T-1`."""
        self.assertIsNone(plan.seccion(self.proyecto, "T.1"))

    def test_bloque_de_codigo_no_corta_la_seccion(self):
        self.escribir(
            plan.TAREAS,
            "### T-1: algo\nPasos:\n```bash\n# instalar\n~~~\n### T-2 falso\n```\nFin de T-1.\n### T-2: otra\n",
        )
        texto = plan.seccion(self.proyecto, "T-1")
        self.assertIn("Fin de T-1.", texto)
        self.assertNotIn("### T-2: otra", texto)
        self.assertEqual(plan.seccion(self.proyecto, "T-2"), "### T-2: otra\n")

    def test_cerco_corto_no_cierra_uno_largo(self):
        self.escribir(plan.TAREAS, "### T-1: algo\n````\n```\n### T-2 falso\n````\nFin de T-1.\n")
        self.assertIn("Fin de T-1.", plan.seccion(self.proyecto, "T-1"))

    def test_sin_seccion_o_sin_archivo(self):
        self.assertIsNone(plan.seccion(self.proyecto, "T-12"))
        self.assertIsNone(plan.seccion(self.proyecto, "T"))
        os.remove(os.path.join(self.proyecto, plan.TAREAS))
        self.assertIsNone(plan.seccion(self.proyecto, "T-1"))


class PruebasCambiarEstado(Base):
    def test_cambia_solo_la_celda(self):
        self.assertEqual(plan.cambiar_estado(self.proyecto, "T-1", " En curso "), ("Pendiente", "En curso"))
        esperado = PLAN.replace(
            "| T-1 | Primera | F-1 | R-01 | Pendiente |", "| T-1 | Primera | F-1 | R-01 | En curso |"
        )
        self.assertEqual(self.leer(), esperado)

    def test_fila_con_barra_escapada(self):
        plan.cambiar_estado(self.proyecto, "T-10", "Terminada")
        self.assertIn("| T-10 | Décima, con `a \\| b` y [enlace](x.md) | F-1 | R-02 | Terminada | — |", self.leer())

    def test_conserva_crlf_y_permisos(self):
        self.escribir(plan.PLAN, PLAN.replace("\n", "\r\n"), newline="")
        ruta = os.path.join(self.proyecto, plan.PLAN)
        os.chmod(ruta, 0o640)
        plan.cambiar_estado(self.proyecto, "T-1", "En curso")
        texto = self.leer()
        self.assertNotIn("\n", texto.replace("\r\n", ""))
        self.assertIn("| R-01 | En curso |", texto)
        self.assertEqual(stat.S_IMODE(os.stat(ruta).st_mode), 0o640)

    def test_estados_invalidos(self):
        for estado in ("", "  ", "dos\nlíneas", "a | b"):
            with self.assertRaises(plan.ErrorPlan, msg=estado):
                plan.cambiar_estado(self.proyecto, "T-1", estado)
        self.assertEqual(self.leer(), PLAN)

    def test_barra_escapada_en_el_estado_vale(self):
        plan.cambiar_estado(self.proyecto, "T-1", "a \\| b")
        self.assertIn("| a \\| b |", self.leer())

    def test_sin_columna_estado(self):
        self.escribir(plan.PLAN, "| ID | Tarea |\n|---|---|\n| T-1 | x |\n")
        with self.assertRaisesRegex(plan.ErrorPlan, "columna Estado"):
            plan.cambiar_estado(self.proyecto, "T-1", "En curso")

    def test_fila_corta(self):
        self.escribir(plan.PLAN, "| ID | Tarea | Estado |\n|---|---|---|\n| T-1 | x |\n")
        with self.assertRaisesRegex(plan.ErrorPlan, "menos celdas"):
            plan.cambiar_estado(self.proyecto, "T-1", "En curso")

    def test_item_de_tareas_md_no_se_cambia(self):
        self.escribir(plan.TAREAS, TAREAS)
        antes = self.leer(plan.TAREAS)
        with self.assertRaisesRegex(plan.ErrorPlan, "a mano"):
            plan.cambiar_estado(self.proyecto, "S1-01", "En curso")
        self.assertEqual(self.leer(plan.TAREAS), antes)

    def test_error_al_escribir_no_deja_temporales(self):
        with mock.patch("plan.os.replace", side_effect=OSError("disco lleno")), self.assertRaises(OSError):
            plan.cambiar_estado(self.proyecto, "T-1", "En curso")
        self.assertEqual(os.listdir(os.path.join(self.proyecto, "Docs")), ["plan.md"])
        self.assertEqual(self.leer(), PLAN)


class PruebasCLI(Base):
    def test_plan_que_no_es_utf8(self):
        with open(os.path.join(self.proyecto, plan.PLAN), "wb") as f:
            f.write("| ñ |".encode("latin-1"))
        codigo, salida, errores = self.correr("T-1")
        self.assertEqual((codigo, salida), (1, ""))
        self.assertIn("no está en UTF-8", errores)

    def correr(self, *args):
        salida, errores = io.StringIO(), io.StringIO()
        with (
            redirect_stdout(salida),
            redirect_stderr(errores),
            mock.patch("arnes.raiz_marketplace", side_effect=AssertionError("no debe consultar el marketplace")),
        ):
            codigo = arnes.main(["--proyecto", self.proyecto, "tarea", *args])
        return codigo, salida.getvalue(), errores.getvalue()

    def test_muestra_fila_y_seccion(self):
        self.escribir(plan.TAREAS, TAREAS)
        codigo, salida, _ = self.correr("T-1")
        self.assertEqual(codigo, 0)
        self.assertIn("Tarea T-1 (Docs/plan.md, sección «Tareas», línea 11)", salida)
        self.assertIn("  Estado: Pendiente", salida)
        self.assertIn("### T-1: Primera tarea", salida)
        self.assertEqual(self.leer(), PLAN)

    def test_sin_seccion(self):
        codigo, salida, _ = self.correr("T-12")
        self.assertEqual(codigo, 0)
        self.assertIn("Sin sección propia", salida)

    def test_cambia_estado(self):
        codigo, salida, _ = self.correr("T-1", "--estado", "En curso")
        self.assertEqual(codigo, 0)
        self.assertIn("✓ T-1: estado «Pendiente» → «En curso»", salida)
        self.assertIn("| R-01 | En curso |", self.leer())

    def test_error_sin_traceback(self):
        codigo, salida, errores = self.correr("T-99")
        self.assertEqual(codigo, 1)
        self.assertEqual(salida, "")
        self.assertTrue(errores.startswith("✗ T-99 no está"))

    def test_funciona_en_el_repo_del_arnes(self):
        # A diferencia de las demás órdenes, `tarea` no rechaza el repo del arnés.
        with mock.patch("arnes.comprobar_proyecto", side_effect=AssertionError("no debe comprobar")):
            codigo, _, _ = self.correr("T-1")
        self.assertEqual(codigo, 0)


if __name__ == "__main__":
    unittest.main()
