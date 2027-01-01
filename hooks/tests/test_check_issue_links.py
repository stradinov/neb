#!/usr/bin/env python3
"""test_check_issue_links.py — los issues de cada supuesto de plataforma (bootstrap/check-issue-links.py).

  • forma: cada falla de la sección sale con su renglón, su fila, qué pasa y qué corregir; una sección sana no da ninguna
  • atrasadas: solo las marca un cambio en el texto del supuesto, también con barra escapada; consumidores, evidencia y
    espacios no cuentan; la huella es la de siempre
  • sellar: todo o nada, una línea a la vez, solo cambia el renglón sellado y conserva CRLF o LF
  • códigos de salida: 0 sin hallazgos, 1 con hallazgos, 2 error de uso
  • del repo real comprueba solo la forma: una línea atrasada es un estado permitido

Framework: unittest (stdlib). Árboles temporales; del repo real solo lee.
  py -m unittest discover -s hooks/tests -p test_check_issue_links.py
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
NEB = os.path.abspath(os.path.join(HERE, "..", ".."))
SCRIPT = os.path.join(NEB, "bootstrap", "check-issue-links.py")
TABLE = "methodology/platform-assumptions.md"

R1 = "| R1 | El hook entrega el texto completo | `docs/a.md` | 2.1.3 |"
R9 = "| R9 | El modo automático aprueba sin preguntar | `docs/b.md` | 2.1.4 |"
R31 = "| R31 | Un patrón `a\\|b` cuenta como dos | `docs/c.md` | 2.1.5 |"
R47 = "| R47 | Una fila sin línea en la sección | `docs/d.md` | 2.1.6 |"
# Huellas escritas a mano (`printf '%s' '<supuesto>' | sha256sum`): si cambiara el algoritmo, todas las líneas publicadas
# quedarían atrasadas a la vez
L1 = "- R1 (2027-01-01, 6a11c7): 101 respuesta, 102 pedido"
L9 = "- R9 (2027-01-01, d19e8a): 103 riesgo, 101 defecto, 104 por-probar"
L31 = "- R31 (2027-01-01, d64387): 105 pedido"
BEFORE = """# Supuestos de plataforma

| ID | Supuesto | Consumidores | Verificado |
|---|---|---|---|
%s
%s
%s
%s

""" % (R1, R9, R31, R47)
SECTION = """## Issues relacionados

Cada línea lleva la fila y sus issues:

| Tipo | Cuándo |
|---|---|
| `riesgo` | Contradice la fila |

La forma la revisa un guion. La fecha es la del cotejo.

%s
%s
%s

""" % (L1, L9, L31)
AFTER = """## Filas retiradas

- R3: se retiró.

## Mantenimiento

- Quien cambia un supuesto coteja su línea.
"""
SANE = BEFORE + SECTION + AFTER
FORM = "va en un solo renglón: - R<n> (<AAAA-MM-DD>, <huella>): <issue> <tipo>, <issue> <tipo>"


class CheckIssueLinksTest(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="neb-issues-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.path = os.path.join(self.root, *TABLE.split("/"))
        os.makedirs(os.path.dirname(self.path))

    def write(self, text):
        with open(self.path, "w", encoding="utf-8", newline="") as f:
            f.write(text)

    def read(self):
        with open(self.path, encoding="utf-8", newline="") as f:
            return f.read()

    def run_check(self, *args, root=None):
        r = subprocess.run([sys.executable, SCRIPT, "--root", root or self.root, *args], capture_output=True)
        return r.returncode, r.stdout.decode("utf-8"), r.stderr.decode("utf-8")

    def swap(self, old, new, text=SANE):
        self.assertIn(old, text)
        self.write(text.replace(old, new, 1))

    def line_of(self, text):
        """El número del primer renglón del archivo que empieza así."""
        return next(n for n, l in enumerate(self.read().split("\n"), 1) if l.startswith(text))

    def assertFound(self, row, what, fix, line=None):
        """Un hallazgo, y solo uno, con esa fila, ese motivo y esa corrección."""
        rc, out, err = self.run_check()
        found = [l.split("\t") for l in out.splitlines()]
        self.assertEqual((rc, len(found)), (1, 1), out + err)
        place, got_row, got_what, got_fix = found[0]
        self.assertEqual(got_row, row, out)
        self.assertIn(what, got_what)
        self.assertIn(fix, got_fix)
        self.assertEqual(place, "%s:%d" % (TABLE, line or self.line_of("- R9")), out)
        self.assertIn("hallazgos: 1 ·", err)

    # ── forma ─────────────────────────────────────────────────────────────────
    def test_una_seccion_sana_no_da_hallazgos(self):
        self.write(SANE)
        self.assertEqual(self.run_check(), (0, "", "hallazgos: 0 · líneas: 3 · enlaces: 6 · atrasadas: 0\n"))
        self.assertEqual(self.run_check("--stale"), (0, "", ""))

    def test_linea_mal_formada(self):
        """Cada variante deja un hallazgo que cita el renglón; ninguna pierde la línea en silencio."""
        for name, old, new in (
                ("sangría", L9, "  " + L9),
                ("otra viñeta", L9, "*" + L9[1:]),
                ("sin viñeta", L9, L9[2:]),
                ("numerada", L9, "1. " + L9[2:]),
                ("primera con sangría", L1, "  " + L1),
                ("primera sin viñeta", L1, L1[2:]),
                ("partida en dos renglones", "103 riesgo, 101", "103 riesgo,\n101"),
                ("partida y con sangría", "103 riesgo, 101", "103 riesgo,\n  101"),
                ("prosa entre líneas", L9, "Nota suelta.\n" + L9),
                ("renglón de tabla entre líneas", L9, R9 + "\n" + L9),
                ("fila en minúscula", "- R9 (", "- r9 ("),
                ("huella corta", "d19e8a", "d19e8"),
                ("huella en mayúscula", "d19e8a", "D19E8A"),
                ("fecha con otra forma", "- R9 (2027-01-01", "- R9 (1-ene-2027"),
                ("sin dos puntos", "d19e8a):", "d19e8a)"),
                ("sin issues", L9, "- R9 (2027-01-01, d19e8a):")):
            with self.subTest(name):
                self.swap(old, new)
                rc, out, _ = self.run_check()
                found = [l.split("\t") for l in out.splitlines() if "línea mal formada" in l]
                self.assertEqual((rc, len(found)), (1, 1), out)
                self.assertEqual(found[0][3], FORM)
                quoted = re.search("«(.*)»", found[0][2]).group(1)
                self.assertTrue(self.read().split("\n")[int(found[0][0].split(":")[1]) - 1].startswith(quoted), out)

    def test_issue_mal_escrito(self):
        for name, new in (("con gato", "#103 riesgo"), ("con cero", "0103 riesgo"), ("sin tipo", "103"), ("tipo y número al revés", "riesgo 103"),
                          ("sin espacio tras la coma", "103 riesgo,106 pedido"), ("coma de más", "103 riesgo, "), ("número largo", "12345678 riesgo")):
            with self.subTest(name):
                self.swap("103 riesgo", new)
                self.assertFound("R9", "no es un número de issue y un tipo", "- R<n> (")

    def test_tipo_desconocido(self):
        for kind in ("duda", "Riesgo", "riesgo."):
            with self.subTest(kind):
                self.swap("103 riesgo", "103 " + kind)
                self.assertFound("R9", "el tipo «%s» no existe" % kind, "riesgo, por-probar, pedido, defecto, respuesta")

    def test_issue_repetido_en_la_fila(self):
        self.swap("104 por-probar", "103 pedido")
        self.assertFound("R9", "el issue 103 está repetido", "déjalo una vez, con un tipo")

    def test_fila_con_dos_lineas(self):
        self.swap(L31, L31 + "\n- R1 (2027-01-01, 6a11c7): 106 pedido")
        self.assertFound("R1", "la fila ya tiene línea, en el renglón %d" % self.line_of(L1), "junta sus issues", self.line_of(L31) + 1)

    def test_fila_que_no_esta_en_la_tabla(self):
        self.swap(R9 + "\n", "")
        self.assertFound("R9", "la tabla no tiene esa fila", "si se retiró, quita la línea; si no, corrige el ID")
        for cell in ("| R9  |", "|R9|"):  # la fila está, con otros espacios: ni el retiro ni el ID lo arreglan
            with self.subTest(cell):
                self.swap("| R9 |", cell)
                self.assertFound("R9", "la tabla no tiene esa fila", "escribe la fila como `| R9 | …`")

    def test_fila_dos_veces_en_la_tabla(self):
        """Solo detiene si la fila tiene línea: ahí no se sabe contra qué texto se cotejó."""
        self.swap(R9, R9 + "\n" + R9.replace("sin preguntar", "casi todo"))
        self.assertFound("R9", "la tabla trae esa fila dos veces", "deja una")
        self.swap(R47, R47 + "\n" + R47)
        self.assertEqual(self.run_check()[0], 0)

    def test_fecha_que_no_existe(self):
        self.swap("- R9 (2027-01-01", "- R9 (2027-02-30")
        self.assertFound("R9", "la fecha 2027-02-30 no existe", "--seal R9")

    def test_linea_sin_sellar(self):
        self.swap(" (2027-01-01, d19e8a)", "")
        self.assertFound("R9", "la línea no está sellada", "coteja sus tipos y corre: py bootstrap/check-issue-links.py --seal R9")

    def test_linea_fuera_de_la_seccion(self):
        for name, line in (("sellada", "- R47 (2027-01-01, 693793): 106 riesgo"), ("sin sellar", "- R47: 106 riesgo, 107 pedido")):
            with self.subTest(name):
                self.swap("- R3: se retiró.", "- R3: se retiró.\n" + line)  # la viñeta de una fila retirada no es una línea de la sección
                self.assertFound("R47", "fuera de la sección", "muévela con las demás", self.line_of("- R47"))
        with self.subTest("un encabezado a media lista"):
            self.swap(L31, "## Otra\n\n" + L31)
            self.assertFound("R31", "fuera de la sección", "muévela con las demás", self.line_of("- R31"))

    def test_seccion_ausente_vacia_o_repetida(self):
        first, recover = BEFORE.count("\n") + 1, "recupérala del historial del archivo"
        for name, text, what, fix, line in (
                ("ausente", BEFORE + AFTER, "falta la sección «## Issues relacionados»", recover, 1),
                ("sin líneas", BEFORE + SECTION[:SECTION.index(L1)] + AFTER, "no tiene líneas", recover, first),
                ("repetida", BEFORE + SECTION + "## Issues relacionados\n\n" + AFTER, "está dos veces", "deja una, la del renglón %d" % first,
                 (BEFORE + SECTION).count("\n") + 1)):
            with self.subTest(name):
                self.write(text)
                self.assertFound("-", what, fix, line)
        with self.subTest("con otro nivel de encabezado"):
            self.swap("## Issues relacionados", "### Issues relacionados")
            out = self.run_check()[1].splitlines()
            self.assertIn("falta la sección", out[0])  # antes que las líneas que quedaron sueltas: el pre-push muestra los primeros
            self.assertEqual(["fuera de la sección" in l for l in out], [False, True, True, True], out)

    def test_tabla_sin_filas_o_que_no_se_puede_leer(self):
        self.write("# Supuestos de plataforma\n\n" + SECTION + AFTER)
        rc, out, _ = self.run_check()
        self.assertEqual(rc, 1)
        self.assertIn("la tabla no tiene filas", out)
        os.remove(self.path)
        for args in ((), ("--stale",), ("--seal", "R9")):
            with self.subTest("ausente", args=args):
                rc, out, err = self.run_check(*args)
                self.assertEqual((rc, "no se pudo leer la tabla" in (err if args[:1] == ("--stale",) else out)), (1, True), out + err)

    # ── atrasadas ─────────────────────────────────────────────────────────────
    def test_cambiar_el_supuesto_atrasa_su_linea_y_no_detiene(self):
        for row, old, new, expected in (
                (R9, "sin preguntar", "casi sin preguntar", "R9\t2027-01-01\t103 riesgo, 101 defecto, 104 por-probar\n"),
                (R31, "cuenta como dos", "cuenta como uno", "R31\t2027-01-01\t105 pedido\n"),  # el cambio va después de la barra escapada
                (R47, "sin línea", "aún sin línea", "")):
            with self.subTest(row[:6]):
                self.swap(row, row.replace(old, new))
                self.assertEqual(self.run_check("--stale"), (0, expected, ""))
                rc, out, err = self.run_check()
                self.assertEqual((rc, out), (0, ""))
                self.assertIn("atrasadas: 1 (--stale las lista)" if expected else "atrasadas: 0\n", err)

    def test_consumidores_evidencia_y_espacios_no_atrasan(self):
        for name, row, new in (
                ("consumidores", R9, R9.replace("`docs/b.md`", "`docs/b.md`, `docs/z.md`")),
                ("evidencia", R9, R9.replace("2.1.4", "2.1.9, con otra prueba")),
                ("consumidores tras una barra escapada", R31, R31.replace("`docs/c.md`", "`docs/z.md`")),
                ("espacios", R9, R9.replace("automático aprueba", "automático   aprueba").replace("| El", "|   El"))):
            with self.subTest(name):
                self.assertNotEqual(row, new)
                self.swap(row, new)
                self.assertEqual(self.run_check("--stale"), (0, "", ""))

    def test_stale_con_la_forma_mal_no_se_confunde_con_ninguna(self):
        self.swap("103 riesgo", "103 duda")
        rc, out, err = self.run_check("--stale")
        self.assertEqual((rc, out), (1, ""))
        self.assertIn("el tipo «duda» no existe", err)

    # ── sellar ────────────────────────────────────────────────────────────────
    def test_sellar_pone_fecha_y_huella_solo_en_su_renglon(self):
        for name, eol in (("LF", "\n"), ("CRLF", "\r\n")):
            with self.subTest(name):
                text = SANE.replace("sin preguntar", "casi sin preguntar").replace("\n", eol)
                self.write(text)
                rc, out, err = self.run_check("--seal", "R9", "--date", "2027-03-04")
                self.assertEqual((rc, out, err), (0, "selladas con fecha 2027-03-04: R9\n", ""))
                before, after = text.split("\n"), self.read().split("\n")
                changed = [(a, b) for a, b in zip(before, after) if a != b]
                self.assertEqual((len(before), len(changed)), (len(after), 1))
                self.assertRegex(changed[0][1], r"^- R9 \(2027-03-04, (?!d19e8a)[0-9a-f]{6}\): 103 riesgo, 101 defecto, 104 por-probar%s$" % eol.strip("\n"))
                self.assertEqual(self.run_check("--stale"), (0, "", ""))
                self.assertEqual(os.listdir(os.path.dirname(self.path)), ["platform-assumptions.md"])

    def test_sellar_sin_fecha_pone_la_de_hoy(self):
        self.write(SANE.replace("2027-01-01", "2026-12-01"))
        before = datetime.date.today().isoformat()
        self.assertEqual(self.run_check("--seal", "R1", "R31")[0], 0)
        dates = set(re.findall(r"- R(?:1|31) \((\S+),", self.read()))
        self.assertTrue(len(dates) == 1 and dates <= {before, datetime.date.today().isoformat()}, dates)
        self.assertIn(L9.replace("2027-01-01", "2026-12-01"), self.read())

    def test_dos_lineas_nuevas_se_sellan_una_a_la_vez(self):
        self.write(SANE.replace(" (2027-01-01, d19e8a)", "").replace(" (2027-01-01, d64387)", ""))
        self.assertEqual(self.run_check("--seal", "R9", "--date", "2027-01-01")[0], 0)
        self.assertFoundOnly("R31")
        self.assertEqual(self.run_check("--seal", "R31", "--date", "2027-01-01")[0], 0)
        self.assertEqual(self.read(), SANE)

    def assertFoundOnly(self, row):
        self.assertFound(row, "la línea no está sellada", "--seal " + row, self.line_of("- " + row))

    def test_sellar_arregla_una_fecha_que_no_existe(self):
        self.swap("- R9 (2027-01-01", "- R9 (2027-02-30")
        self.assertEqual(self.run_check("--seal", "R9", "--date", "2027-01-01")[0], 0)
        self.assertEqual(self.read(), SANE)

    def test_sellar_es_todo_o_nada(self):
        for name, old, new, rows, what in (
                ("una fila sin línea", L1, L1, ("R9", "R47"), "la fila no tiene línea en la sección"),
                ("otra línea mal escrita", "102 pedido", "102 duda", ("R9",), "el tipo «duda» no existe"),
                ("una fila que ya no está en la tabla", R9 + "\n", "", ("R9",), "la tabla no tiene esa fila")):
            with self.subTest(name):
                self.swap(old, new)
                before = self.read()
                rc, out, err = self.run_check("--seal", *rows)
                self.assertEqual((rc, self.read() == before), (1, True), out)
                self.assertIn(what, out)
                self.assertIn("no se selló nada", err)

    # ── uso y repo real ───────────────────────────────────────────────────────
    def test_error_de_uso(self):
        self.write(SANE)
        for args in (("--date", "2027-01-01"), ("--seal", "R9", "--date", "2027-13-01"), ("--seal", "R9", "--date", ""), ("--seal",), ("--stale", "--seal", "R9"), ("--otra",)):
            with self.subTest(args):
                rc, out, err = self.run_check(*args)
                self.assertEqual((rc, out, "usage: check-issue-links.py" in err), (2, "", True), err)  # 2 también sale si falta el guion
        rc, _, err = self.run_check(root=os.path.join(self.root, "no-existe"))
        self.assertEqual((rc, "no es un directorio" in err), (2, True), err)
        self.assertEqual(self.read(), SANE)

    def test_el_repo_real_esta_bien_escrito(self):
        rc, out, err = self.run_check(root=NEB)
        self.assertEqual((rc, out), (0, ""), err)


if __name__ == "__main__":
    unittest.main()
