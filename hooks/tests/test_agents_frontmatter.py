#!/usr/bin/env python3
"""test_agents_frontmatter.py — los agentes que revisan declaran `model: inherit` (8.28.0).

Con la variable `CLAUDE_CODE_SUBAGENT_MODEL` definida, un agente sin `model:` corre en el modelo de la variable, sin el
esfuerzo de la sesión cuando ese modelo es otro; con `model: inherit` corre con el modelo y el esfuerzo de la sesión
(supuesto R20 de methodology/platform-assumptions.md). Un revisor no declara `effort:`: lo fijaría por debajo o por
encima de la sesión.

  • cada `.md` de `agents/`, también en subcarpetas, que no está en EXENTOS trae, en su frontmatter y en columna 0,
    exactamente una línea `model:`, igual a `model: inherit`, y ninguna `effort:`; una clave entre comillas cuenta
  • los de EXENTOS (agentes que no revisan) quedan sin condición, pero cada uno existe; y hay al menos un revisor:
    con la raíz mal calculada o la lista desfasada, la prueba falla en vez de pasar sin revisar nada
  • el detector, con textos sintéticos: la línea en el cuerpo, indentada, con otra caja, duplicada, con `effort:`,
    con BOM o sin cierre no pasa; con CRLF pasa

`revisar_agentes` recibe el directorio: un overlay la corre sobre sus propios agentes. Con un directorio que no
existe, lanza NotADirectoryError: sin eso reportaría cero agentes y cero fallas. Con los exentos como texto, lanza
TypeError.

Framework: unittest (stdlib). Solo lee `agents/`; el detector del directorio escribe en una carpeta temporal.
  py -m unittest discover -s hooks/tests -p test_agents_frontmatter.py
"""
import os
import re
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
AGENTS = os.path.abspath(os.path.join(HERE, "..", "..", "agents"))

# Agentes que no revisan: siguen la variable. No revisa el agente cuyo rol no figura como revisor en la columna «Tipo»
# de methodology/roles-catalog.md § "Resumen de roles" ni en el roles.md de ningún profile que lo despacha; un agente
# funcional que revisa, como correspondence-fact-checker, no va aquí.
EXENTOS = ("pendings-recommender",)

LINEA = "model: inherit"
MODEL_RE = re.compile(r"""(?i)["']?model["']?\s*:""")
EFFORT_RE = re.compile(r"""(?i)["']?effort["']?\s*:""")


def problemas_frontmatter(data):
    """Por qué el frontmatter de un agente que revisa no cumple; lista vacía si cumple."""
    try:
        lineas = [ln[:-1] if ln.endswith("\r") else ln for ln in data.decode("utf-8").split("\n")]
    except UnicodeDecodeError:
        return ["no es UTF-8"]
    if lineas[0] != "---":
        return ["no abre con `---` en el primer byte (una BOM o una línea antes lo impiden)"]
    try:
        cierre = lineas.index("---", 1)
    except ValueError:
        return ["el frontmatter no cierra con `---`"]
    bloque = lineas[1:cierre]
    problemas = []
    modelos = [ln for ln in bloque if MODEL_RE.match(ln)]
    if len(modelos) != 1:
        problemas.append("%d líneas `model:` en columna 0 del frontmatter; va una" % len(modelos))
    elif modelos[0] != LINEA:
        problemas.append("trae `%s`; va `%s`" % (modelos[0], LINEA))
    if any(EFFORT_RE.match(ln) for ln in bloque):
        problemas.append("declara `effort:`")
    return problemas


def revisar_agentes(directorio, exentos=EXENTOS):
    """(revisores leídos, {ruta: [problemas]}, exentos sin archivo) de los `.md` bajo `directorio`.

    La ruta va relativa a `directorio`, con `/`. Un exento se reconoce por su nombre de archivo, en cualquier nivel.
    Si `directorio` no es un directorio, lanza NotADirectoryError (`os.walk` lo recorrería sin error y sin archivos).
    Si `exentos` es un texto, lanza TypeError: `("nombre")` sin coma es un `str`, y `in` eximiría por subcadena.
    """
    if isinstance(exentos, str):
        raise TypeError("exentos va como tupla o lista de nombres, no como texto: %r" % exentos)
    if not os.path.isdir(directorio):
        raise NotADirectoryError(directorio)
    rutas = sorted(os.path.relpath(os.path.join(base, n), directorio).replace(os.sep, "/")
                   for base, _dirs, nombres in os.walk(directorio) for n in nombres if n.endswith(".md"))
    agentes = [(ruta, ruta.rsplit("/", 1)[-1][:-3]) for ruta in rutas]
    faltan = [e for e in exentos if e not in [nombre for _ruta, nombre in agentes]]
    revisores, fallas = 0, {}
    for ruta, nombre in agentes:
        if nombre in exentos:
            continue
        revisores += 1
        with open(os.path.join(directorio, ruta), "rb") as fh:
            problemas = problemas_frontmatter(fh.read())
        if problemas:
            fallas[ruta] = problemas
    return revisores, fallas, faltan


def _mensaje(fallas):
    lineas = ["agents/%s: %s" % (n, "; ".join(p)) for n, p in sorted(fallas.items())]
    lineas.append("Si el agente revisa: una línea `%s` en columna 0 de su frontmatter y ninguna `effort:`. "
                  "Si no revisa: súmalo a EXENTOS en hooks/tests/test_agents_frontmatter.py." % LINEA)
    return "\n".join(lineas)


class TestAgentesDelNucleo(unittest.TestCase):

    def test_critico_los_revisores_heredan_el_nivel_de_la_sesion(self):
        revisores, fallas, faltan = revisar_agentes(AGENTS)
        self.assertEqual(faltan, [], "EXENTOS nombra agentes que no existen en %s" % AGENTS)
        self.assertGreater(revisores, 0, "no revisó ningún agente en %s" % AGENTS)
        self.assertEqual(fallas, {}, _mensaje(fallas))


class TestDetector(unittest.TestCase):

    BUENO = "---\nname: x\ndescription: y\ntools:\n  - Read\nmodel: inherit\n---\n\nCuerpo.\n"

    def test_detector_del_frontmatter(self):
        self.assertEqual(problemas_frontmatter(self.BUENO.encode("utf-8")), [])
        self.assertEqual(problemas_frontmatter(self.BUENO.replace("\n", "\r\n").encode("utf-8")), [])
        malos = {
            "sin la línea": "---\nname: x\n---\n",
            "en el cuerpo": "---\nname: x\n---\nmodel: inherit\n",
            "indentada bajo otra clave": "---\nname: x\ndescription: |\n  model: inherit\n---\n",
            "otra caja en la clave": "---\nname: x\nModel: inherit\n---\n",
            "otra caja en el valor": "---\nname: x\nmodel: Inherit\n---\n",
            "otro modelo": "---\nname: x\nmodel: haiku\n---\n",
            "duplicada": "---\nname: x\nmodel: inherit\nmodel: inherit\n---\n",
            "duplicada con otra caja": "---\nname: x\nmodel: inherit\nModel: haiku\n---\n",
            "espacio al final": "---\nname: x\nmodel: inherit \n---\n",
            "con effort": "---\nname: x\nmodel: inherit\neffort: low\n---\n",
            "con Effort": "---\nname: x\nmodel: inherit\nEffort: high\n---\n",
            "effort entre comillas": "---\nname: x\nmodel: inherit\n\"effort\": low\n---\n",
            "otro model entre comillas": "---\nname: x\nmodel: inherit\n'model': opus\n---\n",
            "con BOM": "\ufeff" + self.BUENO,
            "sin cierre": "---\nname: x\nmodel: inherit\n",
            "sin apertura": "name: x\nmodel: inherit\n---\n",
            "línea en blanco antes de la apertura": "\n" + self.BUENO,
        }
        for caso, texto in malos.items():
            with self.subTest(caso=caso):
                self.assertNotEqual(problemas_frontmatter(texto.encode("utf-8")), [], caso)
        self.assertNotEqual(problemas_frontmatter(b"---\nname: \xff\nmodel: inherit\n---\n"), [], "no es UTF-8")

    def test_detector_del_directorio(self):
        d = tempfile.mkdtemp(prefix="neb-test-agents-")
        self.addCleanup(shutil.rmtree, d, True)

        def escribe(nombre, texto):
            with open(os.path.join(d, nombre), "wb") as fh:
                fh.write(texto.encode("utf-8"))

        escribe("funcional.md", "---\nname: funcional\n---\n")
        escribe("notas.txt", "no es un agente")
        self.assertEqual(revisar_agentes(d, ("funcional",)), (0, {}, []))
        self.assertEqual(revisar_agentes(d, ("funcional", "ausente")), (0, {}, ["ausente"]))
        revisores, fallas, faltan = revisar_agentes(d, ())
        self.assertEqual((revisores, sorted(fallas), faltan), (1, ["funcional.md"], []))
        escribe("revisor.md", self.BUENO)
        self.assertEqual(revisar_agentes(d, ("funcional",)), (1, {}, []))
        os.mkdir(os.path.join(d, "sub"))
        escribe(os.path.join("sub", "anidado.md"), "---\nname: anidado\n---\n")
        revisores, fallas, faltan = revisar_agentes(d, ("funcional",))
        self.assertEqual((revisores, sorted(fallas), faltan), (2, ["sub/anidado.md"], []))
        self.assertEqual(revisar_agentes(d, ("funcional", "anidado")), (1, {}, []))
        with self.assertRaises(NotADirectoryError):
            revisar_agentes(os.path.join(d, "no-existe"), ())
        with self.assertRaises(TypeError):
            revisar_agentes(d, ("funcional"))
        mensaje = _mensaje(revisar_agentes(d, ())[1])
        self.assertIn("agents/funcional.md", mensaje)
        self.assertIn("EXENTOS", mensaje)
        self.assertIn(LINEA, mensaje)


if __name__ == "__main__":
    unittest.main()
