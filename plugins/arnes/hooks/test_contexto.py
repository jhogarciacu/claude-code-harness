"""Pruebas del hook contexto.  Ejecutar: python3 -m unittest discover -s plugins/arnes/hooks"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))

import contexto  # noqa: E402

SCRIPT = os.path.join(os.path.dirname(__file__), "contexto.py")
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

NORTE = """# Contexto: Riego

<!-- comentario de la plantilla
     en varias líneas -->

## Norte
<!-- Máximo 8 líneas. -->
- **Tipo:** Propio, en construcción
- **Qué es:** Controlador de riego
- **Qué NO es:** Un sistema comercial

## Problema
Hoy riego a mano.
"""


def proyecto(carpeta: str, contexto_md: str | None = None, vision: bool = False) -> None:
    os.makedirs(os.path.join(carpeta, "Docs"), exist_ok=True)
    if contexto_md is not None:
        with open(os.path.join(carpeta, "Docs", "contexto.md"), "w", encoding="utf-8") as f:
            f.write(contexto_md)
    if vision:
        with open(os.path.join(carpeta, "Docs", "vision.md"), "w", encoding="utf-8") as f:
            f.write("# Visión\n")


def texto(salida: dict) -> str:
    return salida["hookSpecificOutput"]["additionalContext"]


class PruebasNorte(unittest.TestCase):
    def test_extrae_solo_el_bloque_sin_comentarios(self):
        bloque = contexto.norte(NORTE)
        self.assertIn("**Qué NO es:** Un sistema comercial", bloque)
        self.assertNotIn("Máximo", bloque)
        self.assertNotIn("riego a mano", bloque)

    def test_sin_bloque_o_vacio(self):
        self.assertIsNone(contexto.norte("# Contexto\n\n## Problema\nalgo\n"))
        self.assertIsNone(contexto.norte("## Norte\n<!-- nada -->\n\n## Problema\nalgo\n"))

    def test_subtitulos_no_cortan_el_bloque(self):
        self.assertIn("dentro", contexto.norte("## Norte\n### Detalle\n- dentro\n## Otro\n- fuera\n"))


class PruebasConstruir(unittest.TestCase):
    def test_con_contexto_inyecta_norte_y_recordatorio(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, NORTE)
            for origen in ("startup", "resume", "compact", "clear"):
                with self.subTest(origen=origen):
                    salida = texto(contexto.construir(carpeta, origen))
                    self.assertIn("Controlador de riego", salida)
                    self.assertIn("Docs/requisitos.md", salida)
                    self.assertNotIn("sin llenar", salida)

    def test_norte_por_llenar_lo_dice(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, "## Norte\n- **Para quién:** ...\n")
            self.assertIn("sin llenar", texto(contexto.construir(carpeta)))

    def test_puntos_suspensivos_en_un_texto_lleno_no_avisan(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, "## Norte\n- **Qué es:** riego, abono...\n- **Para quién:** Mi huerta\n")
            self.assertNotIn("sin llenar", texto(contexto.construir(carpeta)))

    def test_campo_sin_llenar_despues_del_recorte_avisa(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, "## Norte\n" + "- línea larga del norte\n" * 500 + "- **Sale bien si:** ...\n")
            salida = texto(contexto.construir(carpeta))
        self.assertIn("recortado", salida)
        self.assertIn("sin llenar", salida)

    def test_contexto_sin_norte_avisa(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, "# Contexto\n\n## Problema\nalgo\n")
            self.assertIn("no tiene un bloque `## Norte`", texto(contexto.construir(carpeta)))

    def test_limite_de_tamano(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, "## Norte\n" + "- línea larga del norte\n" * 500)
            salida = texto(contexto.construir(carpeta))
        self.assertIn("recortado", salida)
        self.assertLess(len(salida), contexto.LIMITE + 1000)

    def test_sin_contexto_ofrece_iniciar_solo_al_abrir(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta)
            for origen in ("startup", "clear"):
                with self.subTest(origen=origen):
                    salida = texto(contexto.construir(carpeta, origen))
                    self.assertIn("/arnes:iniciar", salida)
                    self.assertNotIn("vision.md", salida)
            for origen in ("resume", "compact", "fork"):
                with self.subTest(origen=origen):
                    self.assertIsNone(contexto.construir(carpeta, origen))

    def test_sin_contexto_con_vision_lo_menciona(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, vision=True)
            self.assertIn("vision.md", texto(contexto.construir(carpeta)))

    def test_carpetas_excluidas(self):
        self.assertIsNone(contexto.construir(os.sep))
        with tempfile.TemporaryDirectory() as casa, mock.patch.dict(os.environ, {"HOME": casa}):
            self.assertIsNone(contexto.construir(casa))

    def test_limite_borde_exacto_no_recorta(self):
        """A-11 (3): un Norte de LIMITE caracteres justos entra entero; uno más, se recorta."""
        for largo, recorta in ((contexto.LIMITE, False), (contexto.LIMITE + 1, True)):
            with self.subTest(largo=largo), tempfile.TemporaryDirectory() as carpeta:
                bloque = "- " + "x" * (largo - 3) + "Z"
                proyecto(carpeta, "## Norte\n" + bloque + "\n")
                salida = texto(contexto.construir(carpeta))
                self.assertEqual("recortado" in salida, recorta)
                self.assertEqual(bloque in salida, not recorta)

    def test_repo_del_arnes_con_su_norte_y_sin_oferta(self):
        """S1-16: su Norte entra; sin contexto.md no se ofrece iniciar (allí no trabaja)."""
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, NORTE)
            os.makedirs(os.path.join(carpeta, ".claude-plugin"))
            with open(os.path.join(carpeta, ".claude-plugin", "marketplace.json"), "w", encoding="utf-8") as f:
                json.dump({"name": contexto.MARKETPLACE}, f)
            self.assertIn("Controlador de riego", texto(contexto.construir(carpeta)))
            os.remove(os.path.join(carpeta, "Docs", "contexto.md"))
            self.assertIsNone(contexto.construir(carpeta))

    def test_subcarpeta_de_la_casa_no_se_excluye(self):
        """A-11 (3): solo se excluye la carpeta personal misma, no los proyectos que cuelgan de ella."""
        with tempfile.TemporaryDirectory() as casa:
            sub = os.path.join(casa, "proyecto")
            proyecto(sub, NORTE)
            with mock.patch.dict(os.environ, {"HOME": casa}):
                self.assertIsNone(contexto.construir(casa))
                self.assertIn("Controlador de riego", texto(contexto.construir(sub)))

    def test_marketplace_malformado_no_excluye(self):
        """A-11 (3): un marketplace.json roto o que no es objeto no excluye ni rompe el hook."""
        for contenido in ("[]", "{ roto", '"claude-code-harness"'):
            with self.subTest(contenido=contenido), tempfile.TemporaryDirectory() as carpeta:
                os.makedirs(os.path.join(carpeta, ".claude-plugin"))
                with open(os.path.join(carpeta, ".claude-plugin", "marketplace.json"), "w", encoding="utf-8") as f:
                    f.write(contenido)
                self.assertIn("/arnes:iniciar", texto(contexto.construir(carpeta)))

    def test_subcarpetas_usan_la_raiz_del_proyecto(self):
        salida = texto(contexto.construir(os.path.join(REPO, "plugins", "arnes")))
        self.assertIn("Un arnés para Claude Code", salida)  # el Norte real de este repo, entero
        self.assertNotIn("recortado", salida)
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, NORTE)
            os.makedirs(os.path.join(carpeta, ".git"))
            os.makedirs(os.path.join(carpeta, "firmware", "src"))
            salida = texto(contexto.construir(os.path.join(carpeta, "firmware", "src")))
        self.assertIn("Controlador de riego", salida)  # el Norte de la raíz, no la oferta de iniciar

    def test_otro_marketplace_no_se_excluye(self):
        with tempfile.TemporaryDirectory() as carpeta:
            os.makedirs(os.path.join(carpeta, ".claude-plugin"))
            with open(os.path.join(carpeta, ".claude-plugin", "marketplace.json"), "w", encoding="utf-8") as f:
                json.dump({"name": "otro"}, f)
            self.assertIn("/arnes:iniciar", texto(contexto.construir(carpeta)))

    def test_contexto_no_utf8_no_dice_nada(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta)
            with open(os.path.join(carpeta, "Docs", "contexto.md"), "wb") as f:
                f.write(b"## Norte\n\xe1\xff\n")
            self.assertIsNone(contexto.construir(carpeta))


class PruebasScript(unittest.TestCase):
    def correr(self, entrada: str, **env) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, SCRIPT],
            input=entrada,
            capture_output=True,
            text=True,
            env={**os.environ, **env},
            timeout=10,
        )

    def test_usa_cwd_de_la_entrada(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, NORTE)
            r = self.correr(json.dumps({"cwd": carpeta, "source": "startup"}))
        self.assertEqual(r.returncode, 0)
        self.assertIn("Controlador de riego", texto(json.loads(r.stdout)))

    def test_sin_source_es_startup_y_resume_calla(self):
        """A-11 (3): sin `source` se trata como apertura; en resume, sin contexto, no se repite la oferta."""
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta)
            r = self.correr(json.dumps({"cwd": carpeta}))
            self.assertIn("/arnes:iniciar", texto(json.loads(r.stdout)))
            r = self.correr(json.dumps({"cwd": carpeta, "source": "resume"}))
            self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_sin_cwd_usa_claude_project_dir(self):
        with tempfile.TemporaryDirectory() as carpeta:
            proyecto(carpeta, NORTE)
            r = self.correr(json.dumps({"source": "startup"}), CLAUDE_PROJECT_DIR=carpeta)
        self.assertIn("Controlador de riego", texto(json.loads(r.stdout)))

    def test_entradas_raras_salen_con_cero(self):
        for entrada in (
            "",
            "no es json",
            "[]",
            json.dumps({"cwd": 5, "source": ["x"]}),
            json.dumps({"cwd": "/no/existe/\x00"}),
        ):
            with self.subTest(entrada=entrada):
                r = self.correr(entrada)
                self.assertEqual(r.returncode, 0)
                self.assertEqual(r.stderr, "")


if __name__ == "__main__":
    unittest.main()
