#!/usr/bin/env python3
"""test_menu_actor_guard.py — hook opcional guard-menu-actor (hooks/lib/menu_actor_guard.py y su rama en neb-hook.py).

  • niega un menú con primera persona en la pregunta, el encabezado o una descripción, y con segunda persona (salvo
    si abre con una orden) o plural en una etiqueta; cada fila compara las palabras exactas que marca, para que la sostenga la
    regla que nombra y no otra
  • pasa lo citado, un nombre con mayúscula a media oración, la segunda persona dentro de una orden y los sustantivos
    que se parecen a un verbo
  • falla abierta: un evento malformado no truena y se decide por lo que sí se lee
  • dispatcher de punta a punta: con el hook activado, stdout es el JSON de `deny` y nada más; apagado, en la subsesión
    interna o con un menú que pasa, stdout vacío; el código siempre es 0

Los textos son inventados o salen de los ejemplos de la regla. Framework: unittest (stdlib). HOME temporal (_entorno).
  py -m unittest discover -s hooks/tests -p test_menu_actor_guard.py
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
import menu_actor_guard as g  # noqa: E402

SCRIPT = os.path.join(HOOKS_DIR, "neb-hook.py")

# (regla, texto que el dev solo lee, palabras que marca)
LECTURA_NIEGA = [
    ("pronombre", "Me dices qué cambiar", ["Me"]),
    ("pronombre", "Claude espera hasta que yo lo pida", ["yo"]),
    ("pronombre", "corre sin mí y queda en mis pendientes", ["mí", "mis"]),
    ("pronombre", "que el equipo nos diga", ["nos"]),
    ("«me» pegado", "Claude detiene el envío; dime qué color va", ["dime"]),
    ("«me» pegado", "Avísame si falla", ["Avísame"]),
    ("«me» pegado", "Si prefieres otra cosa, dímelo", ["dímelo"]),
    ("«me» pegado", "El log: mándamelo", ["mándamelo"]),
    ("«me» pegado", "antes de enviármelo", ["enviármelo"]),
    ("presente tras un número", "1) Reviso el hook", ["Reviso"]),
    ("presente", "el resumen que te acabo de pasar", ["acabo"]),
    ("presente", "Te digo qué hilo cerrar", ["digo"]),
    ("pronombre", "Quedan 3 avisos míos sin leer", ["míos"]),
    ("homógrafo con «te»", "Claude corre la suite y te aviso", ["aviso"]),
    ("presente", "¿Procedo?", ["Procedo"]),
    ("presente", "Hago el respaldo nocturno", ["Hago"]),
    ("presente", "¿Cierro el requerimiento?", ["Cierro"]),
    ("presente irregular", "lo que quise decir", ["quise"]),
    ("presente tras una viñeta", "Cambios:\n- Reviso el hook", ["Reviso"]),
    ("homógrafo con clítico", "Lo envío hoy", ["envío"]),
    ("homógrafo con «yo»", "yo aviso", ["yo", "aviso"]),
    ("homógrafo con «no»", "Pero no registro nada", ["registro"]),
    ("perfecto", "He medido la carga", ["He medido"]),
    ("perfecto irregular", "he devuelto el correo", ["he devuelto"]),
    ("plural", "¿Cómo validamos el cambio?", ["validamos"]),
    ("plural corto", "¿Vamos con la opción A?", ["Vamos"]),
    ("plural en futuro", "lo veremos mañana", ["veremos"]),
    ("pretérito", "Medí la carga", ["Medí"]),
    ("pretérito a media oración", "la hoja que te mandé ayer", ["mandé"]),
    ("futuro", "te pediré el folio", ["pediré"]),
    ("«Mi» que abre la oración", "Mis pruebas pasaron", ["Mis"]),
    ("fuera de la cita", "Publicar «lo que reviso» y me dices si queda", ["me"]),
    ("cita sin cerrar", "Publicar «8.0 y me dices si «main» queda", ["me"]),
    ("pulgadas, no comillas", 'Tubo de 1" y me dices si el de 2" va', ["me"]),
]
# (exclusión, texto que el dev solo lee)
LECTURA_PASA = [
    ("ejemplo de la regla", "Claude lo compara contra el plan y te deja un resumen; lo más rápido"),
    ("ejemplo de la regla", "Lees el diff completo; más lento, y Claude espera tu veredicto"),
    ("forma que pide la regla", "¿Quieres que Claude haga el commit?"),
    ("futuro de Claude", "Claude revisará la carga y dejará el dato"),
    ("cita «»", "Claude responde «lo revisamos y les avisamos mañana»"),
    ("cita “”", "Claude responde “me dices cuándo”"),
    ("cita ‘’", "Claude responde ‘yo aviso’"),
    ("cita \"\"", 'Claude responde "yo aviso"'),
    ("cita ''", "Claude responde 'yo aviso'"),
    ("código", "Claude quita `me` y `reviso` del texto"),
    ("cita en varias líneas", "Claude manda «lo revisamos\ny les avisamos»"),
    ("ruta y slug", "falla /mis-pedidos y el campo mi_tabla"),
    ("ruta y slug", "la rama fix-mi y el campo id_yo"),
    ("sigla", "la región MI y el puerto ME"),
    ("sigla al inicio", "MI es la clave de la región"),
    ("página con nombre", "la página Mis pedidos sigue con el error"),
    ("botón con nombre", "Quitar el botón Me gusta y el botón Avísame"),
    ("raíz en «m» con «lo» pegado", "Revise el correo y confírmelo; si es largo, resúmelo"),
    ("«he aquí»", "He aquí el resumen"),
    ("termina en -me sin pronombre", "Cuando el cliente confirme el síndrome, hay acuerdo unánime"),
    ("«nuestro»: la empresa, no quién actúa", "Claude revisa si el pago sale de nuestra caja"),
    ("nombre con acento", "Lo aprueba René Medí"),
    ("nombre en -emos", "Lo aprueba Ana Lemos"),
    ("nombre igual a un verbo", "Claude lo manda a Quito"),
    ("sustantivo tras artículo", "el cuadro de mando y el tomo 2"),
    ("sustantivo homógrafo", "El envío, el registro y el aviso quedan igual"),
    ("sustantivo homógrafo tras «o no»", "Claude lo agrega, exista o no registro previo"),
    ("sustantivo en -amos", "Los tramos, los préstamos, los memos y las demos quedan; 40 zips de demos"),
    ("sustantivo en -ónimos o -ísimos", "Los acrónimos y muchísimos sinónimos"),
    ("adverbio o sustantivo en -í, -é", "Así queda el café; aquí el comité prevé que esté en caché"),
]
# (regla, etiqueta, palabras que marca)
ETIQUETA_NIEGA = [
    ("segunda persona", "No, yo te aviso", ["te"]),
    ("segunda persona", "Montar tu overlay", ["tu"]),
    ("infinitivo con pronombre pegado", "Enviarla tú", ["tú"]),
    ("infinitivo con pronombre pegado", "Mandarles tu resumen", ["tu"]),
    ("Claude como sujeto", "Claude te avisa al terminar", ["te"]),
    ("«sí» y «ya» no son una orden", "Sí, montar tu overlay", ["tu"]),
    ("«sí» y «ya» no son una orden", "Ya, Claude te avisa", ["te"]),
    ("no es una orden", "Mañana te avisa Claude", ["te"]),
    ("no es una orden", "Ahora montar tu overlay", ["tu"]),
    ("no es una orden", "Para tu consulta", ["tu"]),
    ("no es una orden", "Solo montar tu overlay", ["tu"]),
    ("no es una orden", "Todavía no, yo te aviso", ["te"]),
    ("no es una orden", "Lo imprimes tú", ["tú"]),
    ("plural", "Lo guardamos para el lunes", ["guardamos"]),
    ("plural en una orden", "Usa lo que acordamos", ["acordamos"]),
    ("plural: pronombre", "Que nos avise el cliente", ["nos"]),
]
# (exclusión, etiqueta)
ETIQUETA_PASA = [
    ("ejemplo de la regla", "Claude lo revisa (Recomendado)"),
    ("primera persona del dev", "Lo envío yo"),
    ("primera persona del dev", "No, yo aviso"),
    ("sin actor", "Todavía no"),
    ("orden", "Sí, descárgalo"),
    ("orden con «tú»", "Envíala tú"),
    ("orden con «tú»", "Decide tú el orden"),
    ("orden con «tu»", "Aplica tu propuesta"),
    ("orden irregular con «tu»", "Haz tu propuesta"),
    ("orden irregular con «tu»", "Pon tu propuesta al final"),
    ("orden con «te»", "Haz lo que te convenga"),
    ("orden con su subordinada", "Usa lo que te mandé"),
    ("orden con su subordinada", "Usa lo que ya te mandé"),
    ("orden con su subordinada", "Espera a que el cliente te dé acceso"),
    ("abre con una orden: lo demás no se revisa", "Espera, te aviso mañana"),
    ("orden irregular con pronombre pegado", "Hazlo tú"),
    ("orden irregular con acento", "Mantén tu propuesta"),
    ("orden tras dos palabras", "No, mejor usa tu propuesta"),
    ("orden tras «ahora»", "Ahora usa tu propuesta"),
    ("orden tras «mañana»", "Mañana envíala tú"),
    ("orden tras «de acuerdo»", "De acuerdo, usa tu propuesta"),
    ("orden con «me» pegado", "Sí, y muéstrame el diff antes"),
    ("orden tras «sí»", "Sí, usa tu criterio"),
    ("orden tras «sí»", "Sí. Usa tu criterio"),
    ("orden tras «sí»", "Sí — usa tu criterio"),
    ("página con nombre", "Corregir Tu carrito"),
    ("cita", "Responder «te aviso mañana»"),
]


def menu(pregunta="¿Quién revisa el diff?", encabezado="Revisión", etiqueta="Lo reviso yo", descripcion="Lees el diff."):
    return {"questions": [{"question": pregunta, "header": encabezado, "multiSelect": False,
                           "options": [{"label": "Claude lo revisa", "description": "Claude deja un resumen."},
                                       {"label": etiqueta, "description": descripcion}]}]}


def evento(entrada, tool="AskUserQuestion"):
    return {"session_id": "s", "cwd": "/w/demo", "hook_event_name": "PreToolUse", "permission_mode": "auto",
            "tool_name": tool, "tool_input": entrada}


class TestReglas(unittest.TestCase):

    def test_critico_lectura_niega(self):
        for regla, texto, marcas in LECTURA_NIEGA:
            with self.subTest(regla=regla, texto=texto):
                self.assertEqual(sorted(g.lectura(texto)), sorted(marcas))

    def test_critico_lectura_pasa(self):
        for exclusion, texto in LECTURA_PASA:
            with self.subTest(exclusion=exclusion, texto=texto):
                self.assertEqual(g.lectura(texto), [])

    def test_critico_etiqueta_niega(self):
        for regla, texto, marcas in ETIQUETA_NIEGA:
            with self.subTest(regla=regla, texto=texto):
                self.assertEqual(g.etiqueta(texto), marcas)

    def test_critico_etiqueta_pasa(self):
        for exclusion, texto in ETIQUETA_PASA:
            with self.subTest(exclusion=exclusion, texto=texto):
                self.assertEqual(g.etiqueta(texto), [])

    def test_encabezado_con_nombre_de_pagina(self):
        self.assertEqual(g.hallazgos(menu(encabezado="Mis pedidos")), [])
        self.assertEqual(g.hallazgos(menu(pregunta="Mis pedidos")), [("question", "Mis pedidos", ["Mis"])])

    def test_cada_campo_con_su_regla(self):
        self.assertEqual(g.hallazgos(menu()), [])
        for campo, args in (("question", {"pregunta": "Reviso el diff"}), ("header", {"encabezado": "Reviso el diff"}),
                            ("description", {"descripcion": "Reviso el diff"})):
            with self.subTest(campo=campo):
                self.assertEqual(g.hallazgos(menu(**args)), [(campo, "Reviso el diff", ["Reviso"])])
        self.assertEqual(g.hallazgos(menu(etiqueta="Montar tu overlay")), [("label", "Montar tu overlay", ["tu"])])

    def test_recorre_todas_las_preguntas_y_opciones(self):
        m = menu()
        m["questions"].append(menu(descripcion="Me dices qué cambiar")["questions"][0])
        self.assertEqual(g.hallazgos(m), [("description", "Me dices qué cambiar", ["Me"])])


class TestDecision(unittest.TestCase):

    def test_deny_con_el_motivo(self):
        out = g.decision(evento(menu(pregunta="¿Procedo?", descripcion="Me dices qué cambiar")))
        h = out["hookSpecificOutput"]
        self.assertEqual((h["hookEventName"], h["permissionDecision"]), ("PreToolUse", "deny"))
        motivo = h["permissionDecisionReason"]
        self.assertTrue(motivo.startswith(g.MOTIVO))
        for parte in ("guard-menu-actor", "sin quitar información", "va entre «»", "question «¿Procedo?…» (Procedo)",
                      "description «Me dices qué cambiar…» (Me)"):
            self.assertIn(parte, motivo)

    def test_pasa(self):
        self.assertIsNone(g.decision(evento(menu())))
        self.assertIsNone(g.decision(evento(menu(pregunta="¿Procedo?"), tool="Bash")))

    def test_critico_evento_malformado(self):
        # Sin nada legible, pasa. Con un defecto en lo que sí se lee, lo malformado no lo esconde ni truena.
        for entrada in (None, {}, [], "¿Procedo?", {"questions": None}, {"questions": "¿Procedo?"}, {"questions": [5]},
                        {"questions": {"question": "¿Procedo?"}}, {"questions": [{"question": ["¿Procedo?"]}]}):
            with self.subTest(entrada=entrada):
                self.assertIsNone(g.decision(evento(entrada)))
        for event in ({}, {"tool_name": "AskUserQuestion"}, {"tool_input": menu(pregunta="¿Procedo?")}):
            with self.subTest(event=event):
                self.assertIsNone(g.decision(event))
        for entrada in ({"questions": [7, {"question": "¿Procedo?"}]},
                        {"questions": [{"question": "¿Procedo?", "header": None, "options": "no"}]},
                        {"questions": [{"question": 5, "options": [None, {"label": 3, "description": "¿Procedo?"}]}]}):
            with self.subTest(entrada=entrada):
                self.assertIn("(Procedo)", g.decision(evento(entrada))["hookSpecificOutput"]["permissionDecisionReason"])

    def test_critico_excepcion_propia(self):
        with mock.patch.object(g, "hallazgos", side_effect=RuntimeError("defecto del propio hook")):
            self.assertIsNone(g.decision(evento(menu(pregunta="¿Procedo?"))))


class TestDispatcher(unittest.TestCase):
    """neb-hook.py guard-menu-actor como lo lanza el gate del shell: proceso aparte, JSON por stdin, HOME temporal."""

    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="neb-test-")
        self.addCleanup(shutil.rmtree, self.home, True)
        self.env = _entorno.env_con_home(self.home, NEB_HOOKS=None, NEB_PROJECT_HOOKS=None, NEB_HOME=None,
                                         NEB_INTERNAL_SUBSESSION=None, CLAUDE_PREPROCESS_RECURSION=None)
        self.malo = evento(menu(pregunta="Medí la carga. ¿Cómo validamos?"))

    def _run(self, stdin, **env):
        if not isinstance(stdin, bytes):
            stdin = json.dumps(stdin, ensure_ascii=False).encode("utf-8")
        r = subprocess.run([sys.executable, SCRIPT, "guard-menu-actor"], input=stdin, env=dict(self.env, **env),
                           capture_output=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_activado_niega_y_stdout_es_solo_el_json(self):
        for var in ("NEB_HOOKS", "NEB_PROJECT_HOOKS"):
            with self.subTest(var=var):
                out = json.loads(self._run(self.malo, **{var: "guard-git-add,guard-menu-actor"}).decode("ascii"))
                self.assertEqual(out, g.decision(self.malo))
                # Los acentos llegan íntegros del stdin al motivo, sin pasar por la página de códigos de Windows.
                self.assertIn("(validamos, Medí)", out["hookSpecificOutput"]["permissionDecisionReason"])

    def test_no_escribe(self):
        activado = {"NEB_HOOKS": "guard-menu-actor"}
        for nombre, stdin, env in (("menú que pasa", evento(menu()), activado),
                                   ("apagado", self.malo, {}),
                                   ("otro hook activado", self.malo, {"NEB_HOOKS": "guard-git-add"}),
                                   ("subsesión interna", self.malo, dict(activado, NEB_INTERNAL_SUBSESSION="1")),
                                   ("sin evento", b"", activado), ("no es JSON", b"\xff no es json", activado),
                                   ("no es un objeto", b'["lista"]', activado)):
            with self.subTest(nombre):
                self.assertEqual(self._run(stdin, **env), b"")


if __name__ == "__main__":
    unittest.main()
