"""Pruebas de fabricacion.py y fabricantes.py.  Ejecutar: python3 -m unittest discover -s plugins/hardware/skills/fabricar

Las pruebas de integración usan kicad-cli y los proyectos de demostración de KiCad
(KICAD_DEMOS o /usr/share/kicad/demos). Si no están, se saltan y lo dicen.
"""

import dataclasses
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))

import fabricacion as fx  # noqa: E402
import fabricantes as fb  # noqa: E402

DEMOS = os.environ.get("KICAD_DEMOS", "/usr/share/kicad/demos")
HAY_KICAD = shutil.which("kicad-cli") is not None and os.path.isdir(os.path.join(DEMOS, "pic_programmer"))
SIN_KICAD = "sin kicad-cli o sin los proyectos de demostración de KiCad"

PCB_4_CAPAS = """(kicad_pcb
\t(version 20241229)
\t(general
\t\t(thickness 1.2)
\t)
\t(layers
\t\t(0 "F.Cu" signal)
\t\t(4 "In1.Cu" power)
\t\t(6 "In2.Cu" signal "GND (plano)")
\t\t(2 "B.Cu" signal)
\t\t(5 "F.SilkS" user "F.Silkscreen")
\t\t(25 "Edge.Cuts" user)
\t)
\t(setup
\t\t(stackup
\t\t\t(layer "F.Cu" (type "copper") (thickness 0.035))
\t\t\t(layer "dielectric 1" (type "prepreg") (thickness 0.1))
\t\t\t(layer "In1.Cu" (type "copper") (thickness 0.0175))
\t\t\t(layer "In2.Cu" (type "copper") (thickness 0.0175))
\t\t\t(layer "B.Cu" (type "copper") (thickness 0.035))
\t\t)
\t)
\t(footprint "R" (layer "F.Cu") (property "Reference" "R1" (layer "F.SilkS")))
)
"""


def correr_cli(*args):
    salida, error = io.StringIO(), io.StringIO()
    with redirect_stdout(salida), redirect_stderr(error):
        codigo = fx.main(list(args))
    return codigo, salida.getvalue(), error.getvalue()


def corriente_a(ancho_mm, delta_t_c, cobre_um, interna):
    """Inversa de fx.ancho_pista_mm, con la misma fórmula: corriente para un ancho dado."""
    k = fx.K_INTERNA if interna else fx.K_EXTERNA
    area_mil2 = (ancho_mm / 0.0254) * (cobre_um / 25.4)
    return k * delta_t_c ** 0.44 * area_mil2 ** 0.725


def git(carpeta, *args):
    subprocess.run(["git", "-C", carpeta, "-c", "user.email=prueba@local", "-c", "user.name=prueba", *args],
                   check=True, capture_output=True)


class PruebasPlaca(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.pcb = os.path.join(self.tmp, "p.kicad_pcb")
        with open(self.pcb, "w", encoding="utf-8") as f:
            f.write(PCB_4_CAPAS)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_capas_cobre_y_espesor(self):
        placa = fx.leer_placa(self.pcb)
        self.assertEqual(placa["capas"], ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"])  # no cuenta F.SilkS ni el footprint
        self.assertEqual(placa["espesor_mm"], 1.2)
        self.assertEqual(fx.cobre_de_placa(placa), (1, 0.5))

    def test_no_es_pcb(self):
        with open(self.pcb, "w", encoding="utf-8") as f:
            f.write("(kicad_sch)")
        with self.assertRaises(fx.Detener):
            fx.leer_placa(self.pcb)

    def test_incompleto(self):
        with open(self.pcb, "w", encoding="utf-8") as f:
            f.write(PCB_4_CAPAS[:200])
        with self.assertRaises(fx.Detener):
            fx.leer_placa(self.pcb)

    def test_mm_a_oz(self):
        self.assertEqual(fx.mm_a_oz(0.035), 1)
        self.assertEqual(fx.mm_a_oz(0.0344), 1)
        self.assertEqual(fx.mm_a_oz(0.07), 2)
        self.assertEqual(fx.mm_a_oz(0.018), 0.5)
        self.assertIsNone(fx.mm_a_oz(0.026))  # entre 0.5 y 1 oz: no se adivina


class PruebasFabricantes(unittest.TestCase):
    CASOS = [(f, c, oz, inn) for f in fb.FABRICANTES for c in (1, 2, 4, 6, 8, 10, 14)
             for oz, inn in ((1, 0.5), (1, 1), (2, 1))]

    def combinaciones(self):
        for caso in self.CASOS:
            try:
                yield caso, fb.reglas(*caso)
            except fb.SinDato:
                continue

    def test_cada_regla_tiene_fuente_y_valores_sanos(self):
        for caso, (reglas, _) in self.combinaciones():
            nombres = [r.nombre for r in reglas]
            self.assertEqual(len(nombres), len(set(nombres)), caso)
            for r in reglas:
                with self.subTest(caso=caso, regla=r.nombre):
                    self.assertTrue(r.fuente)
                    self.assertIn(r.nivel, ("minimo", "recomendado"))
                    self.assertTrue(r.valor is not None or r.maximo is not None)
                    if r.valor is not None and r.maximo is not None:
                        self.assertLess(r.valor, r.maximo)
                    self.assertTrue(all(v is None or 0 < v < 10 for v in (r.valor, r.maximo)))

    def test_ninguna_regla_tapa_a_otra(self):
        # KiCad aplica solo la última regla que coincide para cada restricción (comprobado en 10.0.8).
        for caso, (reglas, _) in self.combinaciones():
            for nivel in ("minimo", "recomendado"):
                claves = [(r.restriccion, r.capa, r.condicion) for r in reglas if r.nivel == nivel]
                with self.subTest(caso=caso, nivel=nivel):
                    self.assertEqual(len(claves), len(set(claves)))

    def test_valores_de_la_fuente(self):
        def valor(reglas, nombre):
            return next(r for r in reglas if r.nombre == nombre)
        dos, _ = fb.reglas("jlcpcb", 2, 1)
        self.assertEqual(valor(dos, "jlcpcb_pista").valor, 0.10)
        self.assertEqual(valor(dos, "jlcpcb_anillo").valor, 0.18)
        multi, _ = fb.reglas("jlcpcb", 4, 1, 0.5)
        self.assertEqual(valor(multi, "jlcpcb_pista").valor, 0.09)
        self.assertEqual(valor(multi, "jlcpcb_interna_pth").valor, 0.3)
        dos_oz, _ = fb.reglas("jlcpcb", 2, 2)
        self.assertEqual(valor(dos_oz, "jlcpcb_separacion").valor, 0.16)
        seis, _ = fb.reglas("pcbway", 6, 1, 1)
        self.assertAlmostEqual(valor(seis, "pcbway_aislamiento_interno").valor, 8 * 0.0254)
        self.assertEqual(valor(seis, "pcbway_taladro").maximo, 6.0)

    def test_sin_dato(self):
        for caso in [("jlcpcb", 4, 3), ("jlcpcb", 1, 2), ("pcbway", 16, 1), ("pcbway", 0, 1), ("otro", 2, 1)]:
            with self.subTest(caso=caso), self.assertRaises(fb.SinDato):
                fb.reglas(*caso)

    def test_faltantes_se_dicen(self):
        _, faltan = fb.reglas("pcbway", 2, 1)
        self.assertTrue(any("borde" in f for f in faltan))
        _, faltan = fb.reglas("jlcpcb", 2, 2.5)
        self.assertTrue(any("anillo" in f for f in faltan))

    def test_espesor(self):
        self.assertEqual(fb.avisos_espesor("jlcpcb", 2, 1.6), [])
        self.assertTrue(fb.avisos_espesor("jlcpcb", 2, 5.0))
        self.assertTrue(fb.avisos_espesor("pcbway", 6, 0.8))  # PCBWay pide ≥0.9 mm en 6 capas
        self.assertTrue(fb.avisos_espesor("pcbway", 2, None))


class PruebasDru(unittest.TestCase):
    def bloque(self):
        return fx.bloque_fabricante("jlcpcb", 4, 1, 0.5)[0]

    def test_bloque_solo_minimos(self):
        texto, minimas, recomendadas, _ = fx.bloque_fabricante("jlcpcb", 4, 1, 0.5)
        self.assertTrue(minimas and recomendadas)
        for r in minimas:
            self.assertIn(f'(rule "{r.nombre}"', texto)
        for r in recomendadas:
            self.assertNotIn(r.nombre, texto)
        self.assertIn("# arnes-fabricante: jlcpcb", texto)
        self.assertEqual(fx.fabricante_del_dru(texto), "jlcpcb")
        fx.comprobar_sintaxis("(version 1)\n" + texto)

    def test_regla_con_min_y_max(self):
        r = fb.Regla("x", "hole_size", 0.15, maximo=6.0, condicion="A.isPlated()", capa="inner", fuente="f")
        self.assertEqual(fx.regla_dru(r), '# Fuente: f\n(rule "x"\n\t(layer inner)\n\t(condition "A.isPlated()")\n'
                                          "\t(constraint hole_size (min 0.15mm) (max 6mm)))")
        self.assertIn('(layer "F.SilkS")', fx.regla_dru(fb.Regla("y", "text_height", 1.0, capa="F.SilkS")))

    def test_archivo_nuevo(self):
        nuevo = fx.dru_con_bloque(None, self.bloque())
        self.assertTrue(nuevo.startswith("(version 1)\n" + fx.INICIO))

    def test_conserva_reglas_propias_despues(self):
        propio = "# mío\n(version 1)\n(rule HV (condition \"A.hasNetclass('HV')\") (constraint clearance (min 1.5mm)))\n"
        nuevo = fx.dru_con_bloque(propio, self.bloque())
        self.assertLess(nuevo.index(fx.FIN), nuevo.index("(rule HV"))
        self.assertTrue(nuevo.startswith("# mío\n(version 1)\n"))
        # Regenerar reemplaza solo el bloque.
        otro = fx.bloque_fabricante("pcbway", 4, 1, 0.5)[0]
        regenerado = fx.dru_con_bloque(nuevo, otro)
        self.assertEqual(regenerado.count(fx.INICIO), 1)
        self.assertIn("pcbway_pista", regenerado)
        self.assertNotIn("jlcpcb_pista", regenerado)
        self.assertIn("(rule HV", regenerado)

    def test_bloque_roto_o_sin_version(self):
        for texto in [fx.INICIO + "\n" + fx.INICIO + "\n" + fx.FIN, fx.FIN + "\n" + fx.INICIO, "(rule x)"]:
            with self.subTest(texto=texto[:30]), self.assertRaises(fx.Detener):
                fx.dru_con_bloque(texto, self.bloque())

    def test_sintaxis(self):
        fx.comprobar_sintaxis('(version 1)\n# comentario con ) suelto\n(rule "a (b)" (constraint x))')
        for malo in ["(version 1)\n(rule a", "(version 1))", '(rule "a)']:
            with self.subTest(malo=malo), self.assertRaises(fx.Detener):
                fx.comprobar_sintaxis(malo)

    def test_regla_de_en_ingles_y_espanol(self):
        self.assertEqual(fx.regla_de({"description": "Track width (rule 'x_y' min width 0.1 mm)"}), "x_y")
        self.assertEqual(fx.regla_de({"description": "Anchura de pista (regla 'x_y' anchura mínima)"}), "x_y")
        self.assertIsNone(fx.regla_de({"description": "Silkscreen overlap"}))

    def test_unicas(self):
        v = {"type": "t", "items": [{"uuid": "b"}, {"uuid": "a"}]}
        w = {"type": "t", "items": [{"uuid": "a"}, {"uuid": "b"}], "severity": "error"}
        self.assertEqual(len(fx.unicas([v, w, {"type": "u", "items": []}])), 2)


class PruebasPista(unittest.TestCase):
    def test_valor_calculado_a_mano(self):
        # 1 A, ΔT 10 °C, 1 oz (34.40 µm según KiCad), externa:
        # A = (1 / (0.048 · 10^0.44))^(1/0.725) = 16.29 mil²; t = 1.3543 mil; W = 12.03 mil = 0.3056 mm.
        self.assertAlmostEqual(fx.ancho_pista_mm(1, 10, fx.cobre_a_um("1oz"), False), 0.3056, places=3)

    def test_interna_y_ida_y_vuelta(self):
        externa = fx.ancho_pista_mm(3, 20, 35, False)
        interna = fx.ancho_pista_mm(3, 20, 35, True)
        self.assertAlmostEqual(interna / externa, 2 ** (1 / 0.725), places=6)
        for ancho, interna_ in ((externa, False), (interna, True)):
            self.assertAlmostEqual(corriente_a(ancho, 20, 35, interna_), 3, places=6)

    def test_entradas(self):
        self.assertAlmostEqual(fx.cobre_a_um("2oz"), 68.8)
        self.assertEqual(fx.cobre_a_um("35um"), 35)
        self.assertEqual(fx.cobre_a_um("18 µm"), 18)
        for malo in ("1", "abc", "1 kg"):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                fx.cobre_a_um(malo)
        with self.assertRaises(ValueError):
            fx.ancho_pista_mm(0, 10, 35, False)

    def test_cli(self):
        codigo, salida, _ = correr_cli("pista", "--corriente", "1", "--clase", "Potencia 5V")
        self.assertEqual(codigo, 0)
        self.assertIn("0.306 mm", salida)
        self.assertIn("A.hasNetclass('Potencia 5V')", salida)
        self.assertIn('(rule "corriente_Potencia_5V_externa"', salida)
        self.assertIn("(min 0.306mm)", salida)  # se redondea hacia arriba, al µm
        codigo, _, error = correr_cli("pista", "--corriente", "-1")
        self.assertEqual(codigo, 1)
        self.assertIn("✗", error)
        for clase in ("a'b", 'a"b', "a\\b", " "):
            with self.subTest(clase=clase):
                codigo, _, error = correr_cli("pista", "--corriente", "1", "--clase", clase)
                self.assertEqual(codigo, 1)
                self.assertIn("clase de red no válida", error)


class PruebasGit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        git(self.tmp, "init", "-q")
        with open(os.path.join(self.tmp, "p.kicad_pcb"), "w") as f:
            f.write("x")
        git(self.tmp, "add", "-A")
        git(self.tmp, "commit", "-qm", "base")

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_limpio_con_archivos_locales_de_kicad(self):
        for nombre in ("p.kicad_prl", "fp-info-cache", "~p.kicad_pcb.lck", "fabricacion/abc/x.gbr", "p-backups/a.zip"):
            ruta = os.path.join(self.tmp, nombre)
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            open(ruta, "w").close()
        self.assertEqual(len(fx.commit_limpio(self.tmp)), 10)

    def test_sucio(self):
        for cambio in ("p.kicad_pcb", "nuevo.kicad_sym"):
            with self.subTest(cambio=cambio):
                with open(os.path.join(self.tmp, cambio), "w") as f:
                    f.write("cambio")
                with self.assertRaises(fx.Detener):
                    fx.commit_limpio(self.tmp)
                git(self.tmp, "add", "-A")
                git(self.tmp, "commit", "-qm", "c")

    def test_sin_repo(self):
        otro = tempfile.mkdtemp()
        try:
            with self.assertRaises(fx.Detener):
                fx.commit_limpio(otro)
        finally:
            shutil.rmtree(otro)


class PruebasFabricarSinKiCad(unittest.TestCase):
    """Lo que `fabricar` revisa antes de llamar a kicad-cli (kicad-cli se simula)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        git(self.tmp, "init", "-q")
        for ext in ("kicad_pro", "kicad_sch"):
            open(os.path.join(self.tmp, f"p.{ext}"), "w").close()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def preparar(self, pcb, *args_reglas):
        with open(os.path.join(self.tmp, "p.kicad_pcb"), "w") as f:
            f.write(pcb)
        codigo, salida, error = correr_cli("--proyecto", self.tmp, "reglas", "--fabricante", "jlcpcb", "--escribir", *args_reglas)
        self.assertEqual(codigo, 0, salida + error)
        git(self.tmp, "add", "-A")
        git(self.tmp, "commit", "-qm", "base")

    def fabricar(self):
        with mock.patch.object(fx, "correr", side_effect=fx.Detener("llegó a kicad-cli")):
            return correr_cli("--proyecto", self.tmp, "fabricar")

    def test_sin_dato_del_fabricante_sale_con_mensaje(self):
        # La placa cambió después de /hardware:reglas a una combinación que el fabricante no publica.
        self.preparar(PCB_4_CAPAS)
        with mock.patch.object(fb, "reglas", side_effect=fb.SinDato("JLCPCB no publica esto")):
            codigo, _, error = self.fabricar()
        self.assertEqual(codigo, 1)
        self.assertIn("✗ JLCPCB no publica esto", error)

    def test_cobre_de_reglas_se_usa_si_el_stackup_no_lo_dice(self):
        sin_cobre = PCB_4_CAPAS.replace('(layer "F.Cu" (type "copper") (thickness 0.035))', '(layer "F.Cu" (type "copper"))') \
                               .replace('(layer "B.Cu" (type "copper") (thickness 0.035))', '(layer "B.Cu" (type "copper"))')
        self.preparar(sin_cobre, "--cobre", "1oz")
        self.assertIsNone(fx.cobre_de_placa(fx.leer_placa(os.path.join(self.tmp, "p.kicad_pcb")))[0])
        with open(os.path.join(self.tmp, "p.kicad_dru"), encoding="utf-8") as f:
            self.assertEqual(fx.cobre_del_dru(f.read()), 1)
        codigo, _, error = self.fabricar()
        self.assertEqual(codigo, 1)
        self.assertIn("llegó a kicad-cli", error)  # pasó la lectura de la placa y la comprobación del bloque

    def test_cobre_que_contradice_el_stackup(self):
        with open(os.path.join(self.tmp, "p.kicad_pcb"), "w") as f:
            f.write(PCB_4_CAPAS)  # 1 oz exterior
        codigo, _, error = correr_cli("--proyecto", self.tmp, "reglas", "--fabricante", "jlcpcb", "--cobre", "2oz")
        self.assertEqual(codigo, 1)
        self.assertIn("contradice el stackup", error)
        self.assertEqual(correr_cli("--proyecto", self.tmp, "reglas", "--fabricante", "jlcpcb", "--cobre", "1oz")[0], 0)
        codigo, _, error = correr_cli("--proyecto", self.tmp, "reglas", "--fabricante", "jlcpcb", "--cobre", "7oz")
        self.assertIn("ningún grosor publicado", error)

    def test_cobre_del_dru(self):
        self.assertEqual(fx.cobre_del_dru("# arnes-placa: 2 capas, cobre exterior 0.5 oz, interior - oz"), 0.5)
        self.assertIsNone(fx.cobre_del_dru("# arnes-placa: 2 capas, cobre exterior 7 oz, interior - oz"))
        self.assertIsNone(fx.cobre_del_dru("(version 1)"))


@unittest.skipUnless(HAY_KICAD, SIN_KICAD)
class PruebasKiCad(unittest.TestCase):
    """Con kicad-cli real, sobre copias de los proyectos de demostración."""

    def copia(self, demo):
        destino = os.path.join(self.tmp, demo)
        shutil.copytree(os.path.join(DEMOS, demo), destino)
        return destino

    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_cada_regla_se_dispara(self):
        """Una regla mal escrita, KiCad la ignora en silencio: cada regla, exagerada, debe aparecer en el DRC."""
        for demo in ("pic_programmer", "royalblue54L_feather"):
            rutas = fx.archivos(self.copia(demo))
            placa = fx.leer_placa(rutas["pcb"])
            ext, inn = fx.cobre_de_placa(placa)
            for fabricante in fb.FABRICANTES:
                _, minimas, recomendadas, _ = fx.bloque_fabricante(fabricante, len(placa["capas"]), ext, inn)
                for nivel in (minimas, recomendadas):
                    exageradas = [dataclasses.replace(r, valor=r.valor * 50 if r.valor else None,
                                                      maximo=r.maximo / 1000 if r.maximo else None) for r in nivel]
                    vistas = {fx.regla_de(v) for v in fx.drc_solo(rutas, exageradas, os.path.join(self.tmp, "d.json"))}
                    for r in exageradas:
                        # En royalblue los textos visibles de serigrafía usan fuentes TrueType, sin grosor de trazo.
                        if demo == "royalblue54L_feather" and r.restriccion == "text_thickness":
                            continue
                        with self.subTest(demo=demo, regla=r.nombre):
                            self.assertIn(r.nombre, vistas)

    def test_serigrafia_solo_contra_pads(self):
        # La fuente dice "pad a serigrafía"; sin condición, KiCad también revisaría serigrafía contra serigrafía.
        rutas = fx.archivos(self.copia("pic_programmer"))
        regla = next(r for r in fb.reglas("jlcpcb", 2, 1)[0] if r.nombre == "jlcpcb_serigrafia_pad")
        tipos = {v["type"] for v in fx.drc_solo(rutas, [regla], os.path.join(self.tmp, "d.json"))}
        self.assertEqual(tipos, {"silk_over_copper"})

    def test_dru_roto_se_detecta(self):
        # kicad-cli ignora un .kicad_dru con errores y sale con 0 (comprobado en 10.0.8); el chequeo propio no.
        proyecto = self.copia("pic_programmer")
        rutas = fx.archivos(proyecto)
        with open(rutas["dru"], "w") as f:
            f.write("(version 1)\n(rule rota (constraint track_width (min 50mm))\n")
        with open(rutas["dru"]) as f, self.assertRaises(fx.Detener):
            fx.comprobar_sintaxis(f.read())

    def test_fabricar(self):
        proyecto = self.copia("pic_programmer")
        git(proyecto, "init", "-q")
        codigo, _, error = correr_cli("--proyecto", proyecto, "fabricar")
        self.assertEqual(codigo, 1)
        self.assertIn("hay cambios sin commit", error)
        git(proyecto, "add", "-A")
        git(proyecto, "commit", "-qm", "base")
        codigo, _, error = correr_cli("--proyecto", proyecto, "fabricar")
        self.assertIn("no tiene .kicad_dru", error)

        self.assertEqual(correr_cli("--proyecto", proyecto, "reglas", "--fabricante", "jlcpcb", "--escribir")[0], 0)
        git(proyecto, "add", "-A")
        git(proyecto, "commit", "-qm", "reglas")
        # La demo tiene avisos de DRC (cuáles, depende de la versión de KiCad y de sus bibliotecas instaladas):
        # sin aceptarlos, no fabrica.
        codigo, salida, error = correr_cli("--proyecto", proyecto, "fabricar")
        self.assertEqual(codigo, 1, salida + error)
        self.assertIn("avisos", error)
        commit = fx.git(proyecto, "rev-parse", "--short=10", "HEAD").strip()
        parcial = os.path.join(proyecto, "fabricacion", commit + ".parcial")
        self.assertTrue(os.path.isfile(os.path.join(parcial, "informes", "drc.json")))

        codigo, salida, error = correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos")
        self.assertEqual(codigo, 0, salida + error)
        final = os.path.join(proyecto, "fabricacion", commit)
        self.assertFalse(os.path.exists(parcial))
        gerber = os.listdir(os.path.join(final, "gerber"))
        for sufijo in ("F_Mask.gts", "B_Mask.gbs", "F_Silkscreen.gto", "Edge_Cuts.gm1", "job.gbrjob"):
            self.assertTrue(any(s.endswith(sufijo) for s in gerber), sufijo)
        self.assertEqual(len([s for s in gerber if s.endswith(".drl")]), 1)
        for archivo in ("bom.csv", "posiciones.csv", "resumen.md", f"pic_programmer-{commit}-gerber.zip"):
            self.assertTrue(os.path.getsize(os.path.join(final, archivo)) > 0, archivo)
        with open(os.path.join(final, "resumen.md"), encoding="utf-8") as f:
            resumen = f.read()
        self.assertIn(f"Commit: `{commit}`", resumen)
        self.assertIn("Avisos aceptados por el responsable: sí", resumen)
        self.assertIn("## Avisos aceptados por el responsable", resumen)
        # Dice cuáles, no solo "sí": cada aviso con su cantidad y su tipo, en su línea. Se cuentan aparte, desde
        # los informes de esta misma corrida, para no fijar los de una instalación de KiCad.
        def avisos_de(nombres, severidad=None, solo_reglas=False):
            conteo, vistos = {}, set()
            for nombre in nombres:
                with open(os.path.join(final, "informes", nombre)) as f:
                    informe = json.load(f)
                todas = informe.get("violations", []) + informe.get("unconnected_items", [])
                todas += informe.get("schematic_parity", [])
                todas += [v for hoja in informe.get("sheets", []) for v in hoja.get("violations", [])]
                for v in todas:
                    clave = (v.get("type"), tuple(sorted(i.get("uuid", "") for i in v.get("items", []))))
                    sev = severidad or v.get("severity", "?")
                    # En la pasada de recomendados solo cuentan las violaciones de una regla del bloque, y no se
                    # quitan repetidas (fabricar solo las quita entre el ERC y el DRC del proyecto).
                    if solo_reglas:
                        if fx.regla_de(v) is None:
                            continue
                    elif sev == "error" or clave in vistos:
                        continue
                    vistos.add(clave)
                    tipo = v.get("type", "?")
                    conteo[(tipo, sev)] = conteo.get((tipo, sev), 0) + 1
            return conteo

        seccion = resumen.split("## Avisos aceptados por el responsable\n", 1)[1].split("\n## ", 1)[0]
        lineas = dict(fila[2:].split(": ", 1) for fila in seccion.splitlines() if ": " in fila)
        esperados = {"ERC y DRC del proyecto": avisos_de(("erc.json", "drc.json")),
                     "Valores recomendados": avisos_de(("drc-recomendado.json",), "warning", True)}
        self.assertTrue(any(esperados.values()), "la demo ya no tiene avisos: la prueba no comprueba nada")
        for linea, conteo in esperados.items():
            # Exactamente esos avisos, ni uno más (p. ej., uno que no viene de una regla del bloque), y la línea
            # está aunque no haya ninguno: así se comprueba también la que hoy sale vacía.
            with self.subTest(linea=linea):
                self.assertIn(linea, lineas)
                dichos = set() if lineas[linea] == "ninguna" else set(lineas[linea].split(", "))
                self.assertEqual(dichos, {f"{n} {tipo} ({sev})" for (tipo, sev), n in conteo.items()})
        with open(os.path.join(final, "informes", "drc.json")) as f:
            self.assertIn("violations", json.load(f))

        codigo, _, error = correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos")
        self.assertIn("ya existe", error)
        # --rehacer que se detiene (avisos sin aceptar) no borra la salida buena anterior.
        codigo, _, error = correr_cli("--proyecto", proyecto, "fabricar", "--rehacer")
        self.assertEqual(codigo, 1)
        self.assertTrue(os.path.isfile(os.path.join(final, "resumen.md")))
        self.assertEqual(correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos", "--rehacer")[0], 0)

    def test_regla_propia_que_afloja_un_minimo_bloquea(self):
        # El fabricante (simulado) pide pistas de 0.45 mm; la demo tiene pistas de 0.35 y 0.4 mm.
        # Una regla propia después del bloque baja el mínimo a 0.01 mm: el DRC del proyecto pasa, pero
        # la pasada de "solo mínimos" lo detecta.
        exigente = fb.Regla("jlcpcb_pista", "track_width", 0.45, fuente="simulado")
        proyecto = self.copia("pic_programmer")
        git(proyecto, "init", "-q")
        with mock.patch.object(fb, "reglas", return_value=([exigente], [])):
            correr_cli("--proyecto", proyecto, "reglas", "--fabricante", "jlcpcb", "--escribir")
            with open(os.path.join(proyecto, "pic_programmer.kicad_dru"), "a") as f:
                f.write('(rule "mia" (constraint track_width (min 0.01mm)))\n')
            git(proyecto, "add", "-A")
            git(proyecto, "commit", "-qm", "base")
            codigo, salida, error = correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos")
        self.assertEqual(codigo, 1, salida + error)
        self.assertIn("errores de ERC/DRC", error)
        lineas = dict(l.split(": ", 1) for l in salida.splitlines() if l.startswith("DRC ("))
        self.assertNotIn("track_width", next(v for k, v in lineas.items() if k.startswith("DRC (proyecto")))
        self.assertIn("track_width (error)", next(v for k, v in lineas.items() if "solo mínimos" in k))

    def test_severidad_del_proyecto_no_esconde_un_minimo(self):
        # El .kicad_pro baja track_width a "warning" o lo apaga ("ignore"): el mínimo del fabricante
        # (simulado: 0.45 mm; la demo tiene pistas de 0.35 y 0.4 mm) igual bloquea.
        exigente = fb.Regla("jlcpcb_pista", "track_width", 0.45, fuente="simulado")
        for severidad in ("warning", "ignore"):
            with self.subTest(severidad=severidad):
                proyecto = self.copia("pic_programmer")
                git(proyecto, "init", "-q")
                pro = os.path.join(proyecto, "pic_programmer.kicad_pro")
                with open(pro) as f:
                    datos = json.load(f)
                datos["board"]["design_settings"]["rule_severities"]["track_width"] = severidad
                with open(pro, "w") as f:
                    json.dump(datos, f, indent=2)
                with mock.patch.object(fb, "reglas", return_value=([exigente], [])):
                    correr_cli("--proyecto", proyecto, "reglas", "--fabricante", "jlcpcb", "--escribir")
                    git(proyecto, "add", "-A")
                    git(proyecto, "commit", "-qm", "base")
                    codigo, salida, error = correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos")
                self.assertEqual(codigo, 1, salida + error)
                self.assertIn("errores de ERC/DRC", error)
                shutil.rmtree(proyecto)

    def test_errores_bloquean(self):
        # La demo de 8 capas tiene taladros por debajo de lo que publica PCBWay (0.15 mm).
        proyecto = self.copia("royalblue54L_feather")
        git(proyecto, "init", "-q")
        correr_cli("--proyecto", proyecto, "reglas", "--fabricante", "pcbway", "--escribir")
        git(proyecto, "add", "-A")
        git(proyecto, "commit", "-qm", "base")
        codigo, salida, error = correr_cli("--proyecto", proyecto, "fabricar", "--aceptar-avisos")
        self.assertEqual(codigo, 1)
        self.assertIn("errores de ERC/DRC", error)
        self.assertIn("pcbway", salida.lower())
        self.assertFalse(any(not n.endswith(".parcial") for n in os.listdir(os.path.join(proyecto, "fabricacion"))))


if __name__ == "__main__":
    unittest.main()
