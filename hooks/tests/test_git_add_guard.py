#!/usr/bin/env python3
"""test_git_add_guard.py — hook opcional guard-git-add (hooks/lib/git_add_guard.py y su rama en neb-hook.py).

  • niega `git … add` (o `git stage`) que agrega todo: `.`, `./`, `:/`, `*`, o -A / --all sin rutas, en bash y
    en PowerShell, también tras `&&`, `;`, paréntesis, `VAR=valor`, opciones globales, una línea continuada o
    una sustitución
  • pasa lo que agrega por nombre (también `-A <ruta>`), lo que no agrega archivos sin seguimiento (`-u`, `-n`)
    y lo que solo menciona el comando: comillas de varias líneas, el cuerpo de un heredoc o de un here-string,
    un comentario, `echo`
  • falla abierta: evento que no se entiende, comillas o paréntesis sin cerrar
  • dispatcher de punta a punta: con el hook activado, stdout es el JSON de `deny` y nada más; apagado, en la
    subsesión interna o con un comando que pasa, stdout vacío; el código siempre es 0

Framework: unittest (stdlib). HOME temporal (_entorno); no corre git ni toca ningún repositorio.
  py -m unittest discover -s hooks/tests -p test_git_add_guard.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
HOOKS_DIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HOOKS_DIR, "lib"))

import _entorno  # noqa: E402 — quita NEB_DATA del entorno antes de todo
import git_add_guard as g  # noqa: E402

SCRIPT = os.path.join(HOOKS_DIR, "neb-hook.py")

NIEGA_BASH = [
    "git add -A",
    "git add --all",
    "git add --al",
    "git add --no-ignore-removal",
    "git add .",
    "git add ./",
    "git add :/",
    "git add *",
    "git add -Av",
    "git add -vA",
    "git add a.txt .",
    "git add -- .",
    "git -C x add -A",
    "git -c a=b add .",
    "git --git-dir x --work-tree y add -A",
    "X=1 git add -A",
    "X=1 Y=2 git add .",
    "a && git add .",
    "a || git add .",
    "a; git add -A",
    "a | git add -A",
    "(git add -A)",
    "{ git add -A; }",
    "if a; then git add -A; fi",
    "! git add -A",
    "echo hola\ngit add -A",
    "git add \\\n-A",
    "git add \\\r\n-A",
    "git \\\n  add .",
    'echo "$(git add -A)"',
    "x=$(git add -A)",
    "echo `git add .`",
    'git commit -m "uno\ndos" && git add .',
    "cat > x <<EOF\ngit add -A\nEOF\ngit add .",
    "cat <<'EOF' > x\ntexto\nEOF\ngit add -A",
    "cat <<-EOF\n\tcuerpo\n\tEOF\ngit add -A",
    'git add "."',
    "git status # nota\ngit add -A",
    "git status # it's una nota\ngit add -A",
    "git add -A .",
    "git add -f .",
    "git add -N .",
    "git add . 2>&1",
    "git add .>/dev/null",
    "git add --all>log",
    "git add -A 2>/dev/null",
    "git add -A >> log 2>&1",
    "git add --all > 'un log'",
    "git add -A < /dev/null",
    "echo $((1<<2))\ngit add -A",
    "echo $(( (1+2) * 3 )) && git add .",
    "git commit -m $'it\\'s' && git add -A",
    "a=($(git add -A))",
    "a=(x y)\ngit add .",
    'echo "$((1<<2))"\ngit add -A',
    "(( x<<2 ))\ngit add -A",
    "for ((i=0;i<<2;i++)); do :; done\ngit add .",
    "((git add -A); echo x)",
    'echo "$((git add -A) 2>&1)"',
    "git stage -A",
    "git stage .",
    "git add 2>&1 -A",
    "for ((i=0;i<3;i++)) do git add .; done",
    "if ((n>0)) then git add -A; fi",
    'echo "$(( $(git add -A | wc -l) + 1 ))"',
    "echo $(( $(git add -A | wc -l) + 1 ))",
    'echo "$(( `git add -A | wc -l` + 1 ))"',
    "echo $(( $((1<<2)) + 1 ))\ngit add -A",
    'echo $(( $(echo ")))" | wc -c) + 1 ))\ngit add -A',
]

PASA_BASH = [
    "git add a.txt",
    "git add .gitignore",
    "git add ./a.txt",
    "git add -- dir/",
    "git add -- -A",
    "git add -p",
    "git add -u",
    "git add --dry-run a.txt",
    "git add --update",
    "git add --",
    "git add",
    "git status",
    "git log -- .",
    "git commit -a -m x",
    "git commit -m 'no usar git add -A'",
    'git commit -m "no usar git add -A"',
    'git commit -m "uno\ngit add -A\ndos"',
    "git commit -m 'uno\ngit add -A\ndos'",
    'git commit -m "con \\" comilla; git add -A"',
    "cat > x <<EOF\ngit add -A\nEOF\ngit status",
    "cat > x <<'EOF'\ngit add -A\nEOF",
    "cat > x <<\"EOF\"\ngit add .\nEOF",
    "cat <<-EOF\n\tgit add -A\n\tEOF\ngit status",
    "cat <<A <<B\ngit add -A\nA\ngit add .\nB\ngit status",
    'git commit -m "$(cat <<\'EOF\'\ntítulo con "comillas"\n\ngit add -A\nEOF\n)"',
    "echo git add -A",
    "echo 'git add -A'",
    "# git add -A",
    "git status # git add -A",
    "git add a.txt # sin -A",
    "git add a.txt # y no .",
    "grep 'git add \\.' archivo",
    "gitx add -A",
    "git.exe add -A",
    "/usr/bin/git add -A",
    "sh -c 'git add -A'",
    "git stash -A",
    "git addx .",
    "cat <<< 'git add -A'",
    "git add -A -- a.txt",
    "git add -A dir/",
    "git add --all -- a.txt b.txt",
    "git add -u .",
    "git add --update .",
    "git add -n .",
    "git add --dry-run -A",
    "git add -nA",
    "git add --renormalize .",
    "git add --refresh .",
    "git add -p .",
    "git add -i",
    "git add -e .",
    "a=(git add -A)",
    "git commit -m $'git add -A'",
    "git commit -m $'it\\'s; git add -A'",
    "echo $((1<<2)) > x",
    "git add a.txt > salida.log",
    "git add a.txt 2>&1",
    "git add a.txt > .",
    "git add $(cat lista) -A",
    "git add 'a b' -A",
    "git add -A --pathspec-from-file=lista.txt",
    "git add --pathspec-from-file=lista.txt --all",
    "git add --pathspec-from-file lista.txt -A",
    "declare -a c=(git add -A)",
    "local c=(git add -A)",
    "if x; then c=(git add -A); fi",
    "git stage a.txt",
    "echo $((2*(3+4)))",
    "for ((i=0;i<3;i++)) do echo $i; done",
    'echo "$(( $(wc -l < a.txt) + 1 ))"',
    "echo $(( $((1+2)) * 2 ))",
    'echo "$((2*(3+4)))"',
]

NIEGA_PS = [
    "git add -A",
    "git add .; git status",
    "git status; git add --all",
    "git add `\n-A",
    "git add `\r\n.",
    "git add .\\",
    "ls | % { git add -A }",
    "& git add -A",
    "if ($x) { git add . }",
    '$m = @"\ncuerpo\n"@\ngit add .',
    "$m = @'\ncuerpo\n'@\r\ngit add -A",
    "git commit -m 'it''s' ; git add .",
    'git -C "C:\\ruta con espacios" add -A',
    "$m = @'\nit's\n'@\ngit add -A",
    "$r = git add -A",
    "$r += git add .",
    "try{ git add -A }catch{}",
    "if($x){git add .}",
    "git add .>$null",
    "git add -A *> $null",
    "<# nota #> git add -A",
    "<#\nnota\n#>\ngit add .",
    "$r = (git add -A)",
    "git stage -A",
]

PASA_PS = [
    "git add a.txt",
    "git add .\\src\\a.txt",
    "git add 'C:\\ruta\\a.txt'",
    "$m = @'\ngit add -A\n'@\ngit commit -m $m",
    '$m = @"\ngit add .\n"@\ngit commit -m $m',
    "$m = @'\nit's\ngit add -A\nit's\n'@\ngit commit -m $m",
    "git commit -m 'it''s git add -A'",
    'git commit -m "a `"git add -A`" b"',
    'git commit -m "a ""git add -A"" b"',
    "Write-Output 'git add -A'",
    "# git add -A",
    "git status",
    "<#\ngit add -A\n#>\ngit status",
    "git status <# git add -A #>",
    "git add -u .",
    "git add -A -- a.txt",
    "git add ${f}",
    "git add a.txt *> $null",
    "git add a.txt 2>$null",
    "$r = git add a.txt",
    "$env:X = '.'; git add a.txt",
    "git add -A (Join-Path $d 'a.txt')",
    "git add -A -- (Join-Path $d 'a.txt')",
    "git add (Get-ChildItem *.md)",
]

SIN_CERRAR_PS = [
    "<# git add -A",
    "git add -A <# sin cerrar",
]

SIN_CERRAR = [
    "git add -A 'sin cerrar",
    'git add -A "sin cerrar',
    "(git add -A",
    "echo `git add -A",
    'echo "$(git add -A"',
    "git add -A $((1+2",
    "git add -A $'sin cerrar",
    "a=(git add -A",
]


class TestDecision(unittest.TestCase):

    def test_niega_en_bash(self):
        for cmd in NIEGA_BASH:
            with self.subTest(cmd=cmd):
                self.assertTrue(g.niega(cmd))

    def test_pasa_en_bash(self):
        for cmd in PASA_BASH:
            with self.subTest(cmd=cmd):
                self.assertFalse(g.niega(cmd))

    def test_niega_en_powershell(self):
        for cmd in NIEGA_PS:
            with self.subTest(cmd=cmd):
                self.assertTrue(g.niega(cmd, powershell=True))

    def test_pasa_en_powershell(self):
        for cmd in PASA_PS:
            with self.subTest(cmd=cmd):
                self.assertFalse(g.niega(cmd, powershell=True))

    def test_el_escape_es_el_de_cada_shell(self):
        # El backtick une líneas en PowerShell y abre una sustitución en bash; la barra invertida, al revés.
        self.assertFalse(g.niega("git add `\n-A"))
        self.assertFalse(g.niega("git add \\\n-A", powershell=True))
        self.assertTrue(g.niega("git add -A\\", powershell=True))

    def test_sin_cerrar_no_se_juzga(self):
        for cmd in SIN_CERRAR:
            with self.subTest(cmd=cmd):
                self.assertRaises(g.SinCerrar, g.comandos, cmd)
                self.assertFalse(g.niega(cmd))
        for cmd in SIN_CERRAR_PS:
            with self.subTest(cmd=cmd, shell="powershell"):
                self.assertRaises(g.SinCerrar, g.comandos, cmd, True)
                self.assertFalse(g.niega(cmd, powershell=True))

    def test_decision_del_evento(self):
        deny = g.decision({"tool_name": "Bash", "tool_input": {"command": "git add -A"}})
        self.assertEqual(deny, {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                                       "permissionDecisionReason": g.MOTIVO}})
        self.assertIn("guard-git-add", g.MOTIVO)
        self.assertIn("por nombre", g.MOTIVO)
        self.assertEqual(g.decision({"tool_name": "PowerShell", "tool_input": {"command": "git add ."}}), deny)
        # El shell lo dice tool_name: el mismo texto se lee distinto en cada uno.
        self.assertIsNone(g.decision({"tool_name": "PowerShell", "tool_input": {"command": "git add \\\n-A"}}))
        self.assertIsNone(g.decision({"tool_name": "Bash", "tool_input": {"command": "git add a.txt"}}))

    def test_falla_abierta(self):
        for event in ({}, {"tool_name": "Bash"}, {"tool_name": "Bash", "tool_input": None},
                      {"tool_name": "Bash", "tool_input": {}}, {"tool_name": "Bash", "tool_input": {"command": None}},
                      {"tool_name": "Bash", "tool_input": {"command": ["git", "add", "-A"]}},
                      {"tool_name": "Bash", "tool_input": "git add -A"},
                      {"tool_name": "Write", "tool_input": {"command": "git add -A"}},
                      {"tool_input": {"command": "git add -A"}},
                      {"tool_name": "Bash", "tool_input": {"command": "git add -A 'sin cerrar"}}):
            with self.subTest(event=event):
                self.assertIsNone(g.decision(event))
        with mock.patch.object(g, "niega", side_effect=RuntimeError("defecto del propio hook")):
            self.assertIsNone(g.decision({"tool_name": "Bash", "tool_input": {"command": "git add -A"}}))


class TestDispatcher(unittest.TestCase):
    """neb-hook.py guard-git-add como lo lanza el gate del shell: proceso aparte, JSON por stdin, HOME temporal."""

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="neb-test-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.env = _entorno.env_con_home(self.home, NEB_HOOKS=None, NEB_PROJECT_HOOKS=None, NEB_HOME=None,
                                         NEB_INTERNAL_SUBSESSION=None, CLAUDE_PREPROCESS_RECURSION=None)

    def _run(self, stdin, **env):
        if not isinstance(stdin, bytes):
            stdin = json.dumps(stdin).encode("utf-8")
        r = subprocess.run([sys.executable, SCRIPT, "guard-git-add"], input=stdin, env=dict(self.env, **env),
                           capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def _evento(self, command, tool="Bash"):
        return {"session_id": "s", "cwd": "/w/demo", "hook_event_name": "PreToolUse", "permission_mode": "auto",
                "tool_name": tool, "tool_input": {"command": command, "description": "x"}}

    def test_activado_niega_y_stdout_es_solo_el_json(self):
        for var in ("NEB_HOOKS", "NEB_PROJECT_HOOKS"):
            for tool in ("Bash", "PowerShell"):
                with self.subTest(var=var, tool=tool):
                    out = self._run(self._evento("git -C . add -A", tool), **{var: "notify-on-stop,guard-git-add"})
                    self.assertEqual(json.loads(out.decode("ascii")), g.decision(self._evento("git add -A", tool)))

    def test_activado_y_el_comando_pasa(self):
        self.assertEqual(self._run(self._evento("git add a.txt"), NEB_HOOKS="guard-git-add"), b"")

    def test_apagado(self):
        self.assertEqual(self._run(self._evento("git add -A")), b"")
        self.assertEqual(self._run(self._evento("git add -A"), NEB_HOOKS="notify-on-stop"), b"")

    def test_subsesion_interna(self):
        self.assertEqual(self._run(self._evento("git add -A"), NEB_HOOKS="guard-git-add",
                                   NEB_INTERNAL_SUBSESSION="1"), b"")

    def test_falla_abierta(self):
        for stdin in (b"", b"no es json", b'["lista"]', json.dumps({"tool_name": "Bash", "tool_input": {}}).encode(),
                      json.dumps(self._evento("git add -A 'sin cerrar")).encode()):
            with self.subTest(stdin=stdin):
                self.assertEqual(self._run(stdin, NEB_HOOKS="guard-git-add"), b"")


if __name__ == "__main__":
    unittest.main()
