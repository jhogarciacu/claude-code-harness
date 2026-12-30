"""Pruebas de esqueleto.py y de `arnes.py iniciar`. Ejecutar: python3 -m unittest discover -s plugins/arnes/skills/capas"""

import copy
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))

import arnes  # noqa: E402
import esqueleto  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
HOY = "2026-11-27"

PROPIO = {
    "nombre": "Riego",
    "descripcion": "Controlador de riego\npor humedad del suelo.",
    "tipo": "propio",
    "norte": {
        "para_quien": "Mi huerta",
        "problema": "Riego a mano y se me olvida",
        "no_es": "Un sistema comercial",
        "sale_bien_si": "La huerta pasa un mes sin riego manual",
    },
    "problema": "Hoy riego a mano.",
    "alcance": {"entra": ["Sensor de humedad", "Válvula"], "no_entra": ["App móvil"]},
    "criterios_exito": [{"criterio": "Un mes sin riego manual", "como_se_mide": "Bitácora", "meta": "30 días"}],
    "requisitos": [
        {
            "requisito": "Medir humedad cada 10 min",
            "tipo": "Funcional",
            "prioridad": "Debe",
            "origen": "E-01",
            "verificacion": "Prueba en banco",
        },
        {"requisito": "Consumo | bajo", "tipo": "No funcional", "prioridad": "Debería"},
    ],
    "fases": [{"objetivo": "Prototipo", "hito": "Riega solo un día", "requisitos": ["R-01", "R-02"]}],
}
CLIENTE = {
    **PROPIO,
    "tipo": "cliente",
    "cliente": {
        "cliente": "Finca El Roble",
        "aprueba": "Jefe de operaciones",
        "entregables": [{"entregable": "Prototipo instalado", "fecha": "2027-02-01", "aceptacion": "A-01"}],
        "aceptacion": [{"criterio": "Riega 7 días seguidos", "verificacion": "Visita de campo"}],
    },
}
PRODUCTO = {
    **PROPIO,
    "tipo": "producto",
    "producto": {
        "mercado": "Huertas urbanas",
        "hipotesis": [{"hipotesis": "Pagan 40 USD", "como_se_valida": "Preventa de 20"}],
    },
}


def leer(carpeta, *partes):
    with open(os.path.join(carpeta, *partes), encoding="utf-8") as f:
        return f.read()


class PruebasValidar(unittest.TestCase):
    def errores(self, datos):
        with self.assertRaises(esqueleto.BorradorInvalido) as ctx:
            esqueleto.validar(datos)
        return str(ctx.exception)

    def test_valido_y_pendientes(self):
        b, pendientes = esqueleto.validar(copy.deepcopy(PROPIO))
        self.assertEqual(b["nombre"], "Riego")
        for etiqueta in ("Usuarios", "Propuesta de valor", "Restricciones", "Principios no negociables"):
            self.assertIn(etiqueta, pendientes)
        self.assertNotIn("Problema", pendientes)
        self.assertNotIn("Alcance: entra", pendientes)
        self.assertFalse(any(p.startswith("Cliente") for p in pendientes))

    def test_r15_fuentes_y_preguntas(self):
        datos = copy.deepcopy(PROPIO)
        datos["fuentes"] = [{"documento": "Datasheet SHT31", "version": "Rev. 7", "para_que": "Precisión"}]
        datos["preguntas"] = [
            {"pregunta": "¿Qué válvula?", "bloquea": "R-01", "como_se_resuelve": "Comparar 3"},
            {"pregunta": "¿Caudal | presión?"},
        ]
        b, pendientes = esqueleto.validar(datos)
        self.assertFalse({"Fuentes", "Preguntas abiertas"} & set(pendientes))
        v = esqueleto.valores_de_borrador(b, "ninguna", lambda n, x: "", HOY)
        self.assertEqual(v["fuentes"], "| F-01 | Datasheet SHT31 | Rev. 7 | ... | Precisión |")
        self.assertEqual(
            v["preguntas"].splitlines(),
            [
                "| P-01 | ¿Qué válvula? | R-01 | Comparar 3 | Abierta |",
                "| P-02 | ¿Caudal \\| presión? | ... | ... | Abierta |",
            ],
        )
        datos["preguntas"][0]["bloquea"] = "R-09"
        self.assertIn("preguntas #1.bloquea: R-09 no existe", self.errores(datos))

    def test_r15_versiones_y_enlaces_no_son_telefonos(self):
        for campo, valor in (
            ("version", "Rev. 1.2 2023-11-15"),
            ("version", "Rev 5 2021-05-04"),
            ("seccion", "https://www.ti.com/lit/ds/x.pdf?ts=1712345678901"),
        ):
            with self.subTest(valor=valor):
                esqueleto.validar({**PROPIO, "fuentes": [{"documento": "x", campo: valor}]})
        for datos in (
            {**PROPIO, "fuentes": [{"documento": "Llamar al 300 123 4567"}]},
            {**PROPIO, "usuarios": "Ver https://wa.me/573001234567"},
            {**PROPIO, "usuarios": "2026-01-02 300 123 4567"},
        ):
            self.assertIn("parece un correo o un teléfono", self.errores(datos))

    def test_r15_sin_investigacion_no_es_pendiente(self):
        _, pendientes = esqueleto.validar(copy.deepcopy(PROPIO))
        self.assertFalse({"Fuentes", "Preguntas abiertas"} & set(pendientes))

    def test_obligatorios_juntos(self):
        mensaje = self.errores({"tipo": "otro", "norte": {"para_quien": "x"}})
        for parte in (
            "nombre: obligatorio",
            "descripcion: obligatorio",
            "tipo: debe ser uno de",
            "norte.problema",
            "norte.no_es",
            "norte.sale_bien_si",
        ):
            self.assertIn(parte, mensaje)
        self.assertNotIn("norte.para_quien", mensaje)

    def test_formas_y_claves(self):
        casos = {
            "claves desconocidas: vision": {**PROPIO, "vision": "x"},
            "problema: debe ser texto": {**PROPIO, "problema": ["x"]},
            "restricciones: debe ser una lista de textos": {**PROPIO, "restricciones": "x"},
            "requisitos #1: claves desconocidas: id": {**PROPIO, "requisitos": [{"requisito": "x", "id": "R-01"}]},
            "alcance: claves desconocidas: fuera": {**PROPIO, "alcance": {"fuera": []}},
            "norte: debe ser un objeto": {**PROPIO, "norte": "x"},
            "cliente: solo va con tipo cliente": {**PROPIO, "cliente": {"cliente": "x"}},
            "producto: solo va con tipo producto": {**CLIENTE, "producto": {}},
            "prioridad «Alta»": {**PROPIO, "requisitos": [{"requisito": "x", "prioridad": "Alta"}]},
            "tipo «Otro»": {**PROPIO, "requisitos": [{"requisito": "x", "tipo": "Otro"}]},
            "cliente.aprueba: parece un correo o un teléfono": {**CLIENTE, "cliente": {"aprueba": "ana@finca.com"}},
        }
        for esperado, datos in casos.items():
            with self.subTest(esperado=esperado):
                self.assertIn(esperado, self.errores(datos))
        self.assertIn("el borrador debe ser un objeto", self.errores([]))

    def test_referencias(self):
        casos = {
            "requisitos #1.origen: E-02 no existe": {**PROPIO, "requisitos": [{"requisito": "x", "origen": "E-02"}]},
            "fases #1.requisitos: R-03 no existe": {**PROPIO, "fases": [{"objetivo": "x", "requisitos": ["R-03"]}]},
            "«1» no es un ID de requisito": {**PROPIO, "fases": [{"objetivo": "x", "requisitos": ["1"]}]},
            "«E-01» no es un ID de requisito": {**PROPIO, "fases": [{"objetivo": "x", "requisitos": ["E-01"]}]},
            "cliente.entregables #1.aceptacion: A-02 no existe": {
                **CLIENTE,
                "cliente": {"entregables": [{"entregable": "x", "aceptacion": "A-02"}]},
            },
            "requisitos #1.origen: A-01 no existe": {**PROPIO, "requisitos": [{"requisito": "x", "origen": "A-01"}]},
        }
        for esperado, datos in casos.items():
            with self.subTest(esperado=esperado):
                self.assertIn(esperado, self.errores(datos))
        esqueleto.validar(
            {**CLIENTE, "requisitos": [{"requisito": "x", "origen": "A-01, E-01"}], "fases": []}
        )  # sí existen

    def test_vacios_no_cuentan(self):
        b, pendientes = esqueleto.validar(
            {
                **PROPIO,
                "usuarios": "  ",
                "restricciones": ["", " "],
                "criterios_exito": [{"criterio": ""}],
                "requisitos": [],
                "fases": [],
            }
        )
        self.assertIsNone(b["usuarios"])
        self.assertIn("Restricciones", pendientes)
        self.assertIn("Criterios de éxito", pendientes)  # una fila vacía no cuenta
        self.assertIn("Requisitos", pendientes)


class BaseProyecto(unittest.TestCase):
    def setUp(self):
        self.proyecto = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.proyecto)

    def iniciar(self, datos, capas=(), escribir=True):
        b, _ = esqueleto.validar(copy.deepcopy(datos))
        return arnes.iniciar(self.proyecto, b, list(capas), hoy=HOY, escribir=escribir)

    def docs(self):
        return {doc: leer(self.proyecto, "Docs", doc) for doc in arnes.DOCS}


class PruebasIniciar(BaseProyecto):
    def test_propio(self):
        informe = self.iniciar(PROPIO, ["firmware"])
        self.assertIn("Docs/contexto.md", [c.replace(os.sep, "/") for c in informe["creados"]])
        docs = self.docs()
        for doc, texto in docs.items():
            self.assertNotIn("$", texto, doc)
        contexto = docs["contexto.md"]
        self.assertIn("- **Tipo:** Propio, en construcción", contexto)
        self.assertIn("- **Qué es:** Controlador de riego por humedad del suelo.", contexto)  # sin saltos de línea
        self.assertIn("- **Qué NO es:** Un sistema comercial", contexto)
        self.assertIn("Hoy riego a mano.", contexto)
        self.assertIn("### No entra\n<!--", contexto)
        self.assertIn("- App móvil", contexto)
        self.assertIn("| E-01 | Un mes sin riego manual | Bitácora | 30 días |", contexto)
        self.assertIn(f"| {HOY} | Contexto inicial |", contexto)
        self.assertNotIn("## Cliente", contexto)
        self.assertNotIn("## Producto y mercado", contexto)
        requisitos = docs["requisitos.md"]
        self.assertIn(
            "| R-01 | Medir humedad cada 10 min | Funcional | Debe | E-01 | Prueba en banco | Pendiente |", requisitos
        )
        self.assertIn(
            "| R-02 | Consumo \\| bajo | No funcional | Debería | ... | ... | Pendiente |", requisitos
        )  # | escapado
        self.assertIn("| F-1 | Prototipo | Riega solo un día | R-01, R-02 |", docs["plan.md"])
        self.assertIn("Capas del arnés: firmware.", docs["plan.md"])
        self.assertIn("| R-02 | ... | ... | Pendiente |", docs["pruebas.md"])
        self.assertIn(
            f"| {HOY} | Se crea el esqueleto del proyecto: propio, en construcción, capas: firmware |",
            docs["decisiones.md"],
        )
        claude = leer(self.proyecto, "CLAUDE.md")
        self.assertTrue(claude.startswith("# Riego\n"))
        self.assertIn("## Revisión: firmware", claude)

    def test_cliente(self):
        self.iniciar(CLIENTE)
        contexto = self.docs()["contexto.md"]
        self.assertIn("- **Tipo:** Para un cliente", contexto)
        self.assertLess(contexto.index("## Principios no negociables"), contexto.index("## Cliente"))
        self.assertLess(contexto.index("## Cliente"), contexto.index("## Historial del contexto"))
        self.assertIn("- **Quién aprueba los entregables (rol):** Jefe de operaciones", contexto)
        self.assertIn("- **Alcance contratado:** ...", contexto)
        self.assertIn("| D-01 | Prototipo instalado | 2027-02-01 | A-01 |", contexto)
        self.assertIn("| A-01 | Riega 7 días seguidos | Visita de campo |", contexto)
        self.assertNotIn("$", contexto)

    def test_cliente_sin_datos(self):
        datos = {**PROPIO, "tipo": "cliente"}
        _, pendientes = esqueleto.validar(copy.deepcopy(datos))
        self.assertIn("Cliente: quién aprueba", pendientes)
        self.iniciar(datos)
        contexto = self.docs()["contexto.md"]
        self.assertIn("| D-01 | ... | ... | A-01 |", contexto)
        self.assertNotIn("$", contexto)

    def test_producto(self):
        self.iniciar(PRODUCTO)
        contexto = self.docs()["contexto.md"]
        self.assertIn("- **Tipo:** Producto para vender", contexto)
        self.assertIn("## Producto y mercado", contexto)
        self.assertIn("- **Mercado:** Huertas urbanas", contexto)
        self.assertIn("- **Quién paga:** ...", contexto)
        self.assertIn("| H-01 | Pagan 40 USD | Preventa de 20 | Pendiente |", contexto)
        self.assertNotIn("## Cliente", contexto)
        self.assertNotIn("$", contexto)

    def test_texto_con_signo_pesos(self):
        self.iniciar({**PRODUCTO, "producto": {"modelo_ingresos": "Suscripción de $10 al mes"}})
        self.assertIn("Suscripción de $10 al mes", self.docs()["contexto.md"])

    def test_sin_escribir_no_toca_nada(self):
        informe = self.iniciar(PROPIO, escribir=False)
        self.assertIn("CLAUDE.md", informe["creados"])
        self.assertEqual(os.listdir(self.proyecto), [])

    def test_no_sobrescribe_y_avisa(self):
        os.makedirs(os.path.join(self.proyecto, "Docs"))
        for doc, texto in (("contexto.md", "# Mío\n"), ("vision.md", "# Visión vieja\n")):
            with open(os.path.join(self.proyecto, "Docs", doc), "w", encoding="utf-8") as f:
                f.write(texto)
        informe = self.iniciar(PROPIO)
        self.assertEqual(leer(self.proyecto, "Docs", "contexto.md"), "# Mío\n")
        self.assertEqual(leer(self.proyecto, "Docs", "vision.md"), "# Visión vieja\n")
        self.assertIn(os.path.join("Docs", "contexto.md"), informe["existentes"])
        avisos = " ".join(informe["avisos"])
        self.assertIn("vision.md existe", avisos)
        self.assertIn("contexto.md ya existía", avisos)
        self.assertIn("Riego", leer(self.proyecto, "Docs", "requisitos.md"))  # lo demás sí se creó

    def test_segunda_corrida_no_cambia_nada(self):
        """A-11 (2): proyecto que ya existe: nunca sobrescribe, aunque el borrador sea otro."""
        self.iniciar(PROPIO, ["firmware"])
        antes = {
            **self.docs(),
            "CLAUDE.md": leer(self.proyecto, "CLAUDE.md"),
            ".gitignore": leer(self.proyecto, ".gitignore"),
        }
        informe = self.iniciar({**CLIENTE, "nombre": "Otro"}, ["firmware"])
        self.assertEqual(informe["creados"], [])
        self.assertEqual(len(informe["existentes"]), len(antes))
        despues = {
            **self.docs(),
            "CLAUDE.md": leer(self.proyecto, "CLAUDE.md"),
            ".gitignore": leer(self.proyecto, ".gitignore"),
        }
        self.assertEqual(antes, despues)

    def test_docs_es_archivo(self):
        with open(os.path.join(self.proyecto, "Docs"), "w", encoding="utf-8") as f:
            f.write("x")
        with self.assertRaises(arnes.ErrorArnes):
            self.iniciar(PROPIO)
        self.assertEqual(sorted(os.listdir(self.proyecto)), ["Docs"])


class PruebasCLI(BaseProyecto):
    def correr(self, datos, *extra):
        # Sin "proyecto/..": la limpieza corre después de borrar el proyecto y la ruta ya no resolvería.
        ruta = os.path.join(os.path.dirname(self.proyecto), os.path.basename(self.proyecto) + "-borrador.json")
        self.addCleanup(lambda: os.path.exists(ruta) and os.remove(ruta))
        with open(ruta, "w", encoding="utf-8") as f:
            f.write(datos if isinstance(datos, str) else json.dumps(datos))
        salida, error = io.StringIO(), io.StringIO()
        with (
            redirect_stdout(salida),
            redirect_stderr(error),
            mock.patch.object(arnes, "raiz_marketplace", return_value=REPO),
        ):
            codigo = arnes.main(["--proyecto", self.proyecto, "iniciar", "--datos", ruta, *extra])
        return codigo, salida.getvalue(), error.getvalue()

    def test_sin_escribir(self):
        codigo, salida, _ = self.correr({**PROPIO, "capas": ["hardware"]})
        self.assertEqual(codigo, 0)
        self.assertIn("Se crearía: CLAUDE.md", salida)
        self.assertIn("Pendiente (quedó «...»): Usuarios", salida)
        self.assertIn("No se escribió nada", salida)
        self.assertEqual(os.listdir(self.proyecto), [])

    def test_escribir_activa_capas_y_conserva(self):
        os.makedirs(os.path.join(self.proyecto, ".claude"))
        with open(os.path.join(self.proyecto, ".claude", "settings.json"), "w") as f:
            json.dump({"enabledPlugins": {"firmware@claude-code-harness": True}}, f)
        codigo, salida, error = self.correr({**PROPIO, "capas": ["hardware"]}, "--escribir")
        self.assertEqual(codigo, 0, error)
        self.assertIn("Creado: CLAUDE.md", salida)
        self.assertIn("Capas activas: firmware, hardware", salida)
        plugins = json.loads(leer(self.proyecto, ".claude", "settings.json"))["enabledPlugins"]
        self.assertTrue(plugins["firmware@claude-code-harness"] and plugins["hardware@claude-code-harness"])
        claude = leer(self.proyecto, "CLAUDE.md")
        self.assertIn("## Revisión: firmware", claude)
        self.assertIn("## Revisión: hardware", claude)

    def test_sin_capas(self):
        codigo, salida, error = self.correr(PROPIO, "--escribir")
        self.assertEqual(codigo, 0, error)
        self.assertIn("Capas: solo el núcleo", salida)
        self.assertFalse(os.path.exists(os.path.join(self.proyecto, ".claude")))

    def test_errores(self):
        codigo, _, error = self.correr("{ no es json", "--escribir")
        self.assertEqual(codigo, 1)
        self.assertIn("no es JSON válido", error)
        codigo, _, error = self.correr({**PROPIO, "tipo": "venta"}, "--escribir")
        self.assertEqual(codigo, 1)
        self.assertIn("tipo: debe ser uno de cliente, producto, propio", error)
        codigo, _, error = self.correr({**PROPIO, "capas": ["inventada"]}, "--escribir")
        self.assertEqual(codigo, 1)
        self.assertEqual(os.listdir(self.proyecto), [])
        codigo, _, error = self.correr({**PROPIO, "tipo": ["propio"]})  # tipo que no es texto: ✗, sin traceback
        self.assertEqual(codigo, 1)
        self.assertIn("tipo: debe ser uno de", error)
        codigo, _, error = self.correr(b"\xff\xfe{}".decode("latin-1"))  # se escribe como UTF-8 de otros bytes
        self.assertEqual(codigo, 1)

    def test_borrador_no_utf8(self):
        ruta = os.path.join(os.path.dirname(self.proyecto), os.path.basename(self.proyecto) + "-latin.json")
        self.addCleanup(lambda: os.path.exists(ruta) and os.remove(ruta))
        with open(ruta, "wb") as f:
            f.write(b'{"nombre": "Ri\xe9go"}')
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as error:
            codigo = arnes.main(["--proyecto", self.proyecto, "iniciar", "--datos", ruta])
        self.assertEqual(codigo, 1)
        self.assertIn("no está en UTF-8", error.getvalue())

    def test_si_falla_el_esqueleto_no_activa_capas(self):
        with open(os.path.join(self.proyecto, "Docs"), "w") as f:
            f.write("no soy carpeta")
        codigo, _, error = self.correr({**PROPIO, "capas": ["firmware"]}, "--escribir")
        self.assertEqual(codigo, 1)
        self.assertIn("no es una carpeta", error)
        self.assertFalse(os.path.exists(os.path.join(self.proyecto, ".claude")))

    def test_simulacro_muestra_las_capas_que_se_escribiran(self):
        os.makedirs(os.path.join(self.proyecto, ".claude"))
        with open(os.path.join(self.proyecto, ".claude", "settings.json"), "w") as f:
            json.dump({"enabledPlugins": {"firmware@claude-code-harness": True}}, f)
        _, salida, _ = self.correr({**PROPIO, "capas": ["hardware"]})
        self.assertIn("Capas: firmware, hardware", salida)

    def test_norte_con_puntos_y_datos_personales(self):
        norte = {**PROPIO["norte"], "no_es": "..."}
        self.assertIn("norte.no_es", PruebasValidar.errores(self, {**PROPIO, "norte": norte}))
        errores = PruebasValidar.errores(self, {**PROPIO, "usuarios": "Llamar al 300 123 4567"})
        self.assertIn("usuarios: parece un correo o un teléfono", errores)
        esqueleto.validar({**PROPIO, "fases": [{"objetivo": "Instalar", "hito": "2027-03-01", "requisitos": []}]})


if __name__ == "__main__":
    unittest.main()
