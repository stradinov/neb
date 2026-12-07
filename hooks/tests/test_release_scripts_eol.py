#!/usr/bin/env python3
"""test_release_scripts_eol.py — los guiones de versión escriben LF también en Windows (8.11.0, PD-767).

  • bootstrap/assemble-changelog.py: CHANGELOG.md sin `\\r`
  • bootstrap/bump-version.sh --patch: .claude-plugin/plugin.json sin `\\r` y con la versión nueva

En Windows, un archivo abierto en modo texto sin `newline` traduce cada `\\n` a `\\r\\n`. En macOS y Linux no hay
traducción: ahí las dos pruebas son guardas de regresión que no pueden caer.

Framework: unittest (stdlib).
  py -m unittest discover -s hooks/tests -p test_release_scripts_eol.py
"""
import contextlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
NEB_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from test_neb_root import BASH  # noqa: E402 — bash como lo resuelve Claude Code (Git Bash en Windows)


def _tmp(test_case):
    d = tempfile.mkdtemp(prefix="neb-test-eol-")
    test_case.addCleanup(shutil.rmtree, d, True)
    return Path(d)


class TestAssembleChangelog(unittest.TestCase):

    def test_critico_changelog_en_lf(self):
        d = _tmp(self)
        frags = d / "changelog.d"
        frags.mkdir()
        (frags / "1.0.0.md").write_bytes("## [1.0.0] - 2026-12-01\n\n### Fixed\n- uno ñ\n".encode("utf-8"))
        (frags / "1.1.0.md").write_bytes("## [1.1.0] - 2026-12-05\n\n### Added\n- dos →\n".encode("utf-8"))
        spec = importlib.util.spec_from_file_location(
            "assemble_changelog_eol", os.path.join(NEB_ROOT, "bootstrap", "assemble-changelog.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.FRAGMENTS_DIR = frags
        mod.CHANGELOG_PATH = d / "CHANGELOG.md"
        with mock.patch.object(sys, "argv", ["assemble-changelog.py"]), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(mod.main(), 0)
        data = mod.CHANGELOG_PATH.read_bytes()
        self.assertNotIn(b"\r", data)
        self.assertEqual(data.decode("utf-8"), mod.assemble())


@unittest.skipUnless(BASH, "requiere bash (Git Bash en Windows)")
class TestBumpVersion(unittest.TestCase):

    def test_critico_plugin_json_en_lf(self):
        d = _tmp(self)
        for sub in ("bootstrap", ".claude-plugin", "changelog.d"):
            (d / sub).mkdir()
        shutil.copy(os.path.join(NEB_ROOT, "bootstrap", "bump-version.sh"), str(d / "bootstrap"))
        (d / "VERSION").write_bytes(b"1.2.3\n")
        (d / ".claude-plugin" / "plugin.json").write_bytes(b'{\n  "name": "neb",\n  "version": "1.2.3"\n}\n')
        script = str(d / "bootstrap" / "bump-version.sh").replace("\\", "/")
        r = subprocess.run([BASH, script, "--patch"], capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr.decode("utf-8", "replace"))
        data = (d / ".claude-plugin" / "plugin.json").read_bytes()
        self.assertNotIn(b"\r", data)
        self.assertEqual(json.loads(data.decode("utf-8"))["version"], "1.2.4")
        self.assertEqual((d / "VERSION").read_bytes(), b"1.2.4\n")


if __name__ == "__main__":
    unittest.main()
