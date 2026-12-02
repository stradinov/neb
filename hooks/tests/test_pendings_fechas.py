#!/usr/bin/env python3
"""
test_pendings_fechas.py — fechas de inicio y compromiso del pendiente (8.3.0, paso de base 4).

Cubre:
  • paso de base 4 real: base nueva con las dos columnas; base en la versión 3 con datos (agrega las columnas en
    NULL, el resto igual, sin respaldo); columna ya presente (no falla); un código 8.2.0 (SCHEMA_VERSION 3) opera
    la base migrada (min_code 2);
  • `create` con --inicio/--compromiso (solo justo después del tipo; un `--` dentro del contexto es texto),
    fecha inválida, inicio posterior al compromiso, `-` no se acepta al crear;
  • `curate --inicio/--compromiso`: fija, normaliza, borra con `-`, valida el orden contra la fecha guardada;
  • base sin el paso 4 (espera): el CLI opera sin fechas y fijar una responde error sin escribir;
  • señal de compromiso: vencido +25, a ≤7 días +10, lejano o sin fecha 0; la banda curada no cambia y triage
    expone due_status también para el curado.

Framework: unittest (stdlib). Bases temporales; nunca ~/.claude ni ~/.neb reales (_entorno quita NEB_DATA).
  py -m unittest discover -s hooks/tests -p test_pendings_fechas.py
"""

import contextlib
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import unittest
from datetime import date
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "..", "lib")
sys.path.insert(0, HERE)
sys.path.insert(0, LIB)

import _entorno  # noqa: E402,F401 — quita NEB_DATA
import _db_shared  # noqa: E402
import _migrations  # noqa: E402
import pendings  # noqa: E402

SCHEMA = os.path.join(HERE, "..", "logbook-schema.sql")
HOY = date(2026, 12, 1)
STEPS_SIN_4 = tuple(s for s in _migrations.STEPS if s.n < 4)


def _cols(con, table="pending"):
    return [r[1] for r in con.execute(f"PRAGMA table_info({table})")]


class Base(unittest.TestCase):

    def setUp(self):
        self.home = _entorno.home_temporal(self)
        self.db = _db_shared.resolve_db_path(self.home)
        os.makedirs(os.path.dirname(self.db), exist_ok=True)
        hoy = mock.patch.object(pendings, "_today", return_value=HOY)
        hoy.start()
        self.addCleanup(hoy.stop)

    def connect(self, steps=None):
        with contextlib.redirect_stderr(io.StringIO()):
            return _db_shared._connect(self.db, SCHEMA, steps=steps)

    def cli(self, *argv):
        out = io.StringIO()
        with _entorno.home_en_proceso(self.home), \
                mock.patch.object(sys, "stdout", out), mock.patch.object(sys, "stderr", io.StringIO()):
            pendings.cli_main(list(argv))
        return out.getvalue().strip()

    def cli_json(self, *argv):
        return json.loads(self.cli(*argv))

    def row(self, pid):
        con = sqlite3.connect(self.db)
        try:
            return con.execute("SELECT starts_on, due_on FROM pending WHERE id=?", (pid,)).fetchone()
        finally:
            con.close()


class TestPaso4(Base):

    def test_base_nueva_trae_las_dos_columnas(self):
        con = self.connect()
        self.assertIn("starts_on", _cols(con))
        self.assertIn("due_on", _cols(con))
        self.assertEqual(_migrations.read_version(con)[0], 4)
        con.close()

    def test_base_en_version_3_agrega_columnas_en_null_sin_respaldo(self):
        con = self.connect(steps=STEPS_SIN_4)
        pid = pendings.create(con, "task", "viejo")
        con.commit()
        self.assertNotIn("due_on", _cols(con))
        self.assertEqual(_migrations.read_version(con)[0], 3)
        con.close()
        con = self.connect()
        self.assertEqual(_migrations.read_version(con), (4, 2))
        self.assertEqual(con.execute("SELECT context_origin, starts_on, due_on FROM pending WHERE id=?",
                                     (pid,)).fetchone(), ("viejo", None, None))
        con.close()
        bdir = _migrations.backup_dir(self.db)
        self.assertFalse(os.path.isdir(bdir) and any(n.startswith("neb.pre-paso-4.") for n in os.listdir(bdir)))

    def test_columna_ya_presente_no_detiene_el_paso(self):
        con = self.connect(steps=STEPS_SIN_4)
        con.execute("ALTER TABLE pending ADD COLUMN due_on TEXT")
        con.commit()
        con.close()
        con = self.connect()
        self.assertEqual(_migrations.read_version(con)[0], 4)
        self.assertEqual(_cols(con).count("due_on"), 1)
        self.assertIn("starts_on", _cols(con))
        con.close()

    def test_paso_2_detenido_no_bloquea_la_base(self):
        """Con el paso 2 detenido (precheck con motivo), los pasos 3 y 4 esperan: la base queda en la versión 1
        y se opera, sin columnas de fecha. Sin `espera` en el paso 4 sería paso-bloqueado."""
        s2 = _migrations.STEPS[1]
        detenido = _migrations.Step(2, s2.titulo, s2.aplicar, min_code=s2.min_code, destructivo=True,
                                    espera=True, precheck=lambda con: "detenido en la prueba")
        con = self.connect(steps=(_migrations.STEPS[0], detenido) + _migrations.STEPS[2:])
        self.assertIsNotNone(con)
        self.assertEqual(_migrations.read_version(con)[0], 1)
        self.assertFalse(pendings.has_date_columns(con))
        pid = pendings.create(con, "task", "sin fechas")
        con.commit()
        self.assertEqual(pendings._intrinsic_signals(con, [pid])[pid][-1], None)
        con.close()

    def test_codigo_8_2_0_opera_la_base_migrada(self):
        self.connect().close()
        with mock.patch.object(_migrations, "SCHEMA_VERSION", 3):
            con = self.connect(steps=STEPS_SIN_4)
        self.assertIsNotNone(con)
        con.execute("INSERT INTO pending (type, context_origin, status, created_at) "
                    "VALUES ('task', 'de 8.2.0', 'open', '2026-12-01')")
        con.commit()
        self.assertEqual(con.execute("SELECT due_on FROM pending WHERE context_origin='de 8.2.0'").fetchone(),
                         (None,))
        con.close()


class TestCreate(Base):

    def test_create_con_fechas(self):
        pid = int(self.cli("create", "task", "--inicio", "2026-12-08", "--compromiso", "2026-12-15",
                           "[algo]", "con", "fecha"))
        self.assertEqual(self.row(pid), ("2026-12-08", "2026-12-15"))
        con = self.connect()
        self.assertEqual(con.execute("SELECT context_origin FROM pending WHERE id=?", (pid,)).fetchone()[0],
                         "[algo] con fecha")
        con.close()

    def test_create_sin_fechas_igual_que_antes(self):
        pid = int(self.cli("create", "task", "[x]", "texto"))
        self.assertEqual(self.row(pid), (None, None))

    def test_flag_dentro_del_contexto_es_texto(self):
        pid = int(self.cli("create", "task", "revisar", "--compromiso", "2026-12-15"))
        self.assertEqual(self.row(pid), (None, None))
        con = self.connect()
        self.assertEqual(con.execute("SELECT context_origin FROM pending WHERE id=?", (pid,)).fetchone()[0],
                         "revisar --compromiso 2026-12-15")
        con.close()

    def test_errores_no_escriben(self):
        for argv in (("--compromiso", "15-12-2026", "x"), ("--inicio", "2026-12-20", "--compromiso", "2026-12-15", "x"),
                     ("--compromiso", "-", "x"), ("--compromiso",), ("--inicio", "2026-12-01")):
            with self.subTest(argv=argv):
                out = json.loads(self.cli("create", "task", *argv))
                self.assertFalse(out["ok"])
        con = self.connect()
        self.assertEqual(con.execute("SELECT count(*) FROM pending").fetchone()[0], 0)
        con.close()


class TestCurate(Base):

    def setUp(self):
        super().setUp()
        self.pid = int(self.cli("create", "task", "[p] algo"))

    def test_fija_normaliza_y_borra(self):
        out = self.cli_json("curate", str(self.pid), "--compromiso", "2026-12-15", "--inicio", "2026-12-02")
        self.assertTrue(out["ok"], out)
        self.assertEqual((out["starts_on"], out["due_on"]), ("2026-12-02", "2026-12-15"))
        self.assertTrue(self.cli_json("curate", str(self.pid), "--inicio", "-")["ok"])
        self.assertEqual(self.row(self.pid), (None, "2026-12-15"))

    def test_orden_contra_la_fecha_guardada(self):
        self.assertTrue(self.cli_json("curate", str(self.pid), "--compromiso", "2026-12-10")["ok"])
        out = self.cli_json("curate", str(self.pid), "--inicio", "2026-12-11")
        self.assertFalse(out["ok"])
        self.assertEqual(self.row(self.pid), (None, "2026-12-10"))

    def test_fecha_invalida_y_doble_valor(self):
        self.assertFalse(self.cli_json("curate", str(self.pid), "--compromiso", "2026-02-30")["ok"])
        self.assertFalse(self.cli_json("curate", str(self.pid), "--compromiso", "2026-12-10",
                                       "--compromiso", "2026-12-11")["ok"])
        self.assertEqual(self.row(self.pid), (None, None))

    def test_show_y_list_las_muestran(self):
        self.cli_json("curate", str(self.pid), "--compromiso", "2026-12-15")
        self.assertEqual(self.cli_json("show", str(self.pid))["due_on"], "2026-12-15")
        item = self.cli_json("list")[0]
        self.assertEqual((item["starts_on"], item["due_on"]), (None, "2026-12-15"))


class TestBaseSinPaso4(Base):
    """El paso 4 tiene espera: si no corrió, el CLI opera sin fechas y fijar una responde error sin escribir."""

    def setUp(self):
        super().setUp()
        self.connect(steps=STEPS_SIN_4).close()
        real = _db_shared._connect
        patcher = mock.patch.object(pendings, "_connect",       # pendings lo importa por nombre
                                    lambda *a, **kw: real(*a, **{**kw, "steps": STEPS_SIN_4}))
        patcher.start()
        self.addCleanup(patcher.stop)
        ver = mock.patch.object(_migrations, "SCHEMA_VERSION", 3)
        ver.start()
        self.addCleanup(ver.stop)

    def test_opera_sin_fechas_y_fijar_responde_error(self):
        pid = int(self.cli("create", "task", "[s] sin paso"))
        tri = self.cli_json("triage")
        self.assertEqual(tri["items"][0]["due_on"], None)
        self.assertEqual(self.cli_json("list")[0]["due_on"], None)
        self.assertFalse(json.loads(self.cli("create", "task", "--compromiso", "2026-12-15", "x"))["ok"])
        self.assertFalse(self.cli_json("curate", str(pid), "--compromiso", "2026-12-15")["ok"])
        con = sqlite3.connect(self.db)
        self.assertEqual(con.execute("SELECT count(*) FROM pending").fetchone()[0], 1)
        con.close()


class TestSenal(Base):

    def _score(self, due_on):
        con = self.connect()
        pid = pendings.create(con, "task", "neutro", due_on=due_on)
        con.commit()
        s = pendings._apply_intrinsic_signals(con, pid, 0)
        con.close()
        return s

    def test_vencido_proximo_lejano_y_sin_fecha(self):
        base = self._score(None)                      # solo la recencia (+5)
        self.assertEqual(self._score("2026-11-30") - base, 25.0)
        self.assertEqual(self._score("2026-12-01") - base, 10.0)
        self.assertEqual(self._score("2026-12-08") - base, 10.0)
        self.assertEqual(self._score("2026-12-09") - base, 0.0)

    def test_due_status(self):
        self.assertEqual(pendings.due_status("2026-11-30"), "vencido")
        self.assertEqual(pendings.due_status("2026-12-08"), "proximo")
        self.assertIsNone(pendings.due_status("2026-12-09"))
        self.assertIsNone(pendings.due_status(None))
        self.assertIsNone(pendings.due_status("basura"))

    def test_triage_ordena_vencidos_y_proximos_primero(self):
        """Sin clasificar (score 0) también se adelantan: el orden es por due_status, estable por created_at DESC."""
        ids = {}
        for nombre, flags in (("lejano", ["--compromiso", "2027-03-01"]), ("vencido", ["--compromiso", "2026-11-01"]),
                              ("sin-fecha", []), ("proximo", ["--compromiso", "2026-12-05"])):
            ids[nombre] = int(self.cli("create", "task", *flags, f"[{nombre}] algo"))
            time.sleep(0.002)                         # created_at distinto
        items = self.cli_json("triage")["items"]
        self.assertEqual([i["id"] for i in items][:2], [ids["vencido"], ids["proximo"]])
        self.assertEqual({i["due_status"] for i in items[2:]}, {None})
        venc = items[0]
        self.assertEqual((venc["source"], venc["score"]), ("unclassified", 0))

    def test_banda_curada_no_cambia_y_triage_expone_due_status(self):
        con = self.connect()
        root = con.execute("INSERT INTO topic (slug, name) VALUES ('topico', 'Tópico')").lastrowid
        con.execute("INSERT INTO topic (slug, name, parent_id) VALUES ('ops', 'Ops', ?)", (root,))
        con.commit()
        con.close()
        pid = int(self.cli("create", "task", "--compromiso", "2026-11-20", "[c] curado"))
        self.assertTrue(self.cli_json("curate", str(pid), "--topico", "ops", "--band", "baja")["ok"])
        item = next(i for i in self.cli_json("triage")["items"] if i["id"] == pid)
        self.assertEqual((item["band"], item["source"]), ("baja", "curated"))
        self.assertEqual((item["due_on"], item["due_status"]), ("2026-11-20", "vencido"))


if __name__ == "__main__":
    unittest.main()
