#!/usr/bin/env python3
"""test_identidad_rutas.py — identidad de rutas del dev (hooks/README.md § "Rutas del dev: identidad y escritura").

  • Guarda estática (con `ast`) sobre los `.py` de hooks/, bootstrap/ y migrations/ (sin hooks/tests/):
      (a) un `def` llamado is_link, _is_link, same_path, _same_path, _same_file, may_be_same, is_legacy_dir o
          _same_spelling fuera de hooks/lib/neb_paths.py (una asignación no cuenta);
      (b) una comparación ==, !=, in o not in donde un operando es una llamada a `normcase` (nombre suelto u
          os.path.normcase), o un nombre o conjunto construido con `normcase` en la misma función (por
          asignación, desempaque, `+=`, `:=` o como variable de un `for` o una comprensión);
      (c) fuera de hooks/lib/neb_paths.py, un uso de `_same_spelling` (llamada, referencia por nombre o
          atributo, o import): la comparación por grafía de neb_paths. Una excepción de (b) no la cubre.
    Las excepciones de (a) y (b) se declaran por módulo y función, con su motivo; una excepción que no cubre
    ningún sitio marcado hace fallar la guarda. (c) no admite excepciones.
  • Fragmentos sintéticos que prueban que la guarda marca cada forma y no marca lo que no debe.

Alcance declarado de la guarda: no ve comparaciones a través de otro helper propio, relpath/startswith,
basename(...) == ni un acceso dinámico (getattr) a `_same_spelling`; eso lo cubren las pruebas con
`alias_variants` y la revisión.

Framework: unittest (stdlib). La guarda solo lee archivos del repo.
  py -m unittest discover -s hooks/tests -p test_identidad_rutas.py
"""
import ast
import os
import shutil
import sys
import tempfile
import textwrap
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "lib")))
import _entorno  # noqa: E402,F401

RAICES = ("hooks", "bootstrap", "migrations")
EXCLUIDA = os.path.join("hooks", "tests")
MODULO_PUNTO_UNICO = "hooks/lib/neb_paths"
NOMBRES_REGLA_A = frozenset({
    "is_link", "_is_link", "same_path", "_same_path", "_same_file", "may_be_same", "is_legacy_dir",
    "_same_spelling",
})
NOMBRE_GRAFIA = "_same_spelling"                         # comparación por grafía de neb_paths: usarla fuera es la regla (c)
AMBITO_MODULO = "<module>"

# (regla, módulo, función calificada, motivo). Módulo: ruta desde la raíz del repo, con '/' y sin `.py`.
EXCEPCIONES = (
    ("a", "hooks/preprocess-prompt", "_is_link", "respaldo mínimo para cuando `neb_paths` no importó"),
    # `neb_paths.may_be_same` se suma solo si al escribirla compara con normcase.
    ("b", "hooks/lib/neb_paths", "_same_spelling", "la definición de la identidad"),
    ("b", "hooks/lib/req_link", "_change_md_rel", "ruta relativa para `trace`, sin efecto sobre archivos"),
    ("b", "migrations/7.3.0", "_borrar_copias_anteriores", "`keep` sale del mismo `scandir`"),
    ("b", "bootstrap/check-references", "resolve_path", "herramienta de referencias, fuera del alcance"),
    ("b", "hooks/lib/usage-tracker", "_same_settings_by_spelling", "respaldo sin `neb_paths`"),
)

_OPS_REGLA_B = (ast.Eq, ast.NotEq, ast.In, ast.NotIn)
_CONSTRUCTORES = frozenset({"set", "frozenset", "list", "tuple", "sorted"})
_DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)


class Sitio(tuple):
    """(módulo, línea, regla, función calificada)."""
    __slots__ = ()

    def __new__(cls, modulo, linea, regla, funcion):
        return tuple.__new__(cls, (modulo, linea, regla, funcion))

    modulo = property(lambda self: self[0])
    linea = property(lambda self: self[1])
    regla = property(lambda self: self[2])
    funcion = property(lambda self: self[3])

    def __str__(self):
        return f"{self.modulo}.py:{self.linea} regla ({self.regla}) en {self.funcion}"


def _es_normcase(nodo):
    if not isinstance(nodo, ast.Call):
        return False
    f = nodo.func
    return (isinstance(f, ast.Name) and f.id == "normcase") or (isinstance(f, ast.Attribute) and f.attr == "normcase")


def _construido(nodo):
    """True si el valor de `nodo` es una llamada a normcase o un contenedor de ellas."""
    if _es_normcase(nodo):
        return True
    if isinstance(nodo, ast.IfExp):
        return _construido(nodo.body) or _construido(nodo.orelse)
    if isinstance(nodo, ast.BoolOp):
        return any(_construido(v) for v in nodo.values)
    if isinstance(nodo, (ast.Set, ast.List, ast.Tuple)):
        return any(_construido(e) for e in nodo.elts)
    if isinstance(nodo, (ast.SetComp, ast.ListComp, ast.GeneratorExp)):
        return _construido(nodo.elt)
    if isinstance(nodo, ast.DictComp):
        return _construido(nodo.key)
    if isinstance(nodo, ast.NamedExpr):
        return _construido(nodo.value)
    if (isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id in _CONSTRUCTORES
            and nodo.args):
        return _construido(nodo.args[0])
    return False


def _nodos_del_ambito(raices):
    """Nodos de un ámbito sin entrar a los def/class anidados; esos se devuelven aparte."""
    propios, anidados = [], []
    pila = list(raices)
    while pila:
        nodo = pila.pop()
        if isinstance(nodo, _DEFS + (ast.ClassDef,)):
            anidados.append(nodo)
            # Decoradores y valores por omisión se evalúan en el ámbito que contiene al def.
            extra = list(nodo.decorator_list)
            if isinstance(nodo, _DEFS):
                extra += list(nodo.args.defaults) + [d for d in nodo.args.kw_defaults if d is not None]
            else:
                extra += list(nodo.bases) + [k.value for k in nodo.keywords]
            pila.extend(extra)
            continue
        propios.append(nodo)
        pila.extend(ast.iter_child_nodes(nodo))
    return propios, anidados


def _registrar(destino, valor, nombres):
    """Agrega a `nombres` los nombres de `destino` que reciben un valor construido con normcase. Un desempaque
    contra un literal del mismo largo se empareja elemento por elemento; si no, cuenta el valor entero.
    `valor` None: el valor ya se sabe construido (destino de un `for` sobre un iterable construido)."""
    if isinstance(destino, ast.Starred):
        destino = destino.value
    if isinstance(destino, ast.Name):
        if valor is None or _construido(valor):
            nombres.add(destino.id)
    elif isinstance(destino, (ast.Tuple, ast.List)):
        if (isinstance(valor, (ast.Tuple, ast.List)) and len(valor.elts) == len(destino.elts)
                and not any(isinstance(e, ast.Starred) for e in destino.elts + valor.elts)):
            for d, v in zip(destino.elts, valor.elts):
                _registrar(d, v, nombres)
        elif valor is None or _construido(valor):
            for d in destino.elts:
                _registrar(d, None, nombres)


def _nombres_construidos(propios):
    nombres = set()
    for nodo in propios:
        if isinstance(nodo, ast.Assign):
            for destino in nodo.targets:
                _registrar(destino, nodo.value, nombres)
        elif isinstance(nodo, (ast.AnnAssign, ast.AugAssign, ast.NamedExpr)) and nodo.value is not None:
            _registrar(nodo.target, nodo.value, nombres)
        elif isinstance(nodo, (ast.For, ast.AsyncFor, ast.comprehension)) and _construido(nodo.iter):
            _registrar(nodo.target, None, nombres)
    return nombres


def _marcado(operando, nombres):
    return _construido(operando) or (isinstance(operando, ast.Name) and operando.id in nombres)


def _analizar_ambito(modulo, cuerpo, calificado, punto_unico, sitios):
    propios, anidados = _nodos_del_ambito(cuerpo)
    nombres = _nombres_construidos(propios)
    for nodo in propios:
        # Todo uso de `_same_spelling` fuera de neb_paths: llamada, referencia (nombre o atributo) o import.
        if not punto_unico and (
                (isinstance(nodo, ast.Name) and nodo.id == NOMBRE_GRAFIA)
                or (isinstance(nodo, ast.Attribute) and nodo.attr == NOMBRE_GRAFIA)
                or (isinstance(nodo, ast.ImportFrom) and any(a.name == NOMBRE_GRAFIA for a in nodo.names))):
            # Letra propia: una excepción de la regla (b) no la cubre.
            sitios.append(Sitio(modulo, nodo.lineno, "c", calificado or AMBITO_MODULO))
            continue
        if not isinstance(nodo, ast.Compare):
            continue
        operandos = [nodo.left] + list(nodo.comparators)
        for i, op in enumerate(nodo.ops):
            if isinstance(op, _OPS_REGLA_B) and (_marcado(operandos[i], nombres) or _marcado(operandos[i + 1], nombres)):
                sitios.append(Sitio(modulo, nodo.lineno, "b", calificado or AMBITO_MODULO))
                break
    for nodo in anidados:
        nombre = f"{calificado}.{nodo.name}" if calificado else nodo.name
        if isinstance(nodo, _DEFS) and nodo.name in NOMBRES_REGLA_A and not punto_unico:
            sitios.append(Sitio(modulo, nodo.lineno, "a", nombre))
        _analizar_ambito(modulo, nodo.body, nombre, punto_unico, sitios)


def _modulos(raiz):
    """(módulo, ruta) de cada .py bajo hooks/, bootstrap/ y migrations/ de `raiz`, sin hooks/tests/."""
    excluida = os.path.normpath(os.path.join(raiz, EXCLUIDA))
    for sub in RAICES:
        base = os.path.join(raiz, sub)
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = sorted(d for d in dirnames
                                 if os.path.normpath(os.path.join(dirpath, d)) != excluida and d != "__pycache__")
            for nombre in sorted(filenames):
                if nombre.endswith(".py"):
                    ruta = os.path.join(dirpath, nombre)
                    rel = os.path.relpath(ruta, raiz).replace(os.sep, "/")
                    yield rel[:-3], ruta


def analizar(raiz=None, fuente=None, modulo="fragmento"):
    """Sitios marcados (lista de `Sitio`) de un árbol (`raiz`) o de un texto fuente (`fuente`, con su `modulo`).
    Un archivo que no se puede leer o analizar lanza la excepción tal cual: la guarda no lo da por limpio."""
    if (raiz is None) == (fuente is None):
        raise ValueError("analizar recibe `raiz` o `fuente`, no ambos")
    textos = [(modulo, fuente, "<fragmento>")] if fuente is not None else []
    if raiz is not None:
        for mod, ruta in _modulos(raiz):
            with open(ruta, encoding="utf-8-sig") as fh:
                textos.append((mod, fh.read(), ruta))
    sitios = []
    for mod, texto, nombre in textos:
        arbol = ast.parse(texto, filename=nombre)
        _analizar_ambito(mod, arbol.body, "", mod == MODULO_PUNTO_UNICO, sitios)
    return sorted(sitios)


def revisar(raiz=None, fuente=None, modulo="fragmento", excepciones=EXCEPCIONES):
    """(sitios no cubiertos, excepciones que no cubren ningún sitio marcado). La guarda pasa si ambos vacíos."""
    sitios = analizar(raiz=raiz, fuente=fuente, modulo=modulo)
    llaves = {(r, m, f) for r, m, f, _motivo in excepciones}
    usadas = {(s.regla, s.modulo, s.funcion) for s in sitios} & llaves
    sueltos = [s for s in sitios if (s.regla, s.modulo, s.funcion) not in llaves]
    sin_uso = [e for e in excepciones if (e[0], e[1], e[2]) not in usadas]
    return sueltos, sin_uso


def _informe(sueltos, sin_uso):
    lineas = [f"  {s}" for s in sueltos]
    lineas += [f"  excepción sin sitio marcado: regla ({r}) {m}.{f} — {motivo}" for r, m, f, motivo in sin_uso]
    return "\n".join(lineas)


class TestGuardaIdentidad(unittest.TestCase):
    """T8 (i) y (iii): la guarda sobre el árbol del repo."""

    maxDiff = None

    def test_critico_arbol_sin_comparaciones_ni_definiciones_fuera_del_punto_unico(self):
        sueltos, sin_uso = revisar(raiz=REPO)
        self.assertEqual((sueltos, sin_uso), ([], []),
                         "guarda de identidad de rutas (hooks/README.md § \"Rutas del dev: identidad y escritura\"):\n"
                         + _informe(sueltos, sin_uso))

    def test_critico_excepcion_sembrada_sobre_restore_sin_normcase_falla(self):
        # T8 (iii): `neb-migrate._restore` existe y ya no compara con normcase; una excepción sobre ella no cubre
        # ningún sitio del árbol real y la guarda lo reporta (la de fragmentos no distingue si mira el árbol).
        sembrada = ("b", "bootstrap/neb-migrate", "_restore", "siembra")
        sueltos, sin_uso = revisar(raiz=REPO, excepciones=EXCEPCIONES + (sembrada,))
        self.assertEqual(sueltos, [], _informe(sueltos, sin_uso))
        self.assertEqual(sin_uso, [sembrada], _informe(sueltos, sin_uso))

    def test_excepciones_con_motivo_y_sin_repetir(self):
        llaves = [(r, m, f) for r, m, f, _motivo in EXCEPCIONES]
        self.assertEqual(len(llaves), len(set(llaves)))
        for regla, modulo, funcion, motivo in EXCEPCIONES:
            self.assertIn(regla, ("a", "b"), f"{modulo}.{funcion}: solo (a) y (b) admiten excepciones; (c) no")
            self.assertTrue(motivo.strip(), f"{modulo}.{funcion} sin motivo")
            self.assertNotIn("\n", motivo)


def _f(texto):
    return textwrap.dedent(texto).lstrip("\n")


class TestGuardaFragmentos(unittest.TestCase):
    """T8 (ii): la guarda marca cada forma de las reglas sobre fragmentos sintéticos; no depende de git."""

    def marcados(self, texto, modulo="bootstrap/fragmento"):
        return [(s.regla, s.linea, s.funcion) for s in analizar(fuente=_f(texto), modulo=modulo)]

    def test_regla_a_cada_nombre_fuera_de_neb_paths(self):
        # La lista del README, escrita aquí: si sale de NOMBRES_REGLA_A, quitar un nombre no se notaría.
        for nombre in ("is_link", "_is_link", "same_path", "_same_path", "_same_file", "may_be_same", "is_legacy_dir",
                       "_same_spelling"):
            with self.subTest(nombre=nombre):
                texto = f"import os\n\n\ndef {nombre}(a, b=None):\n    return False\n"
                self.assertEqual(self.marcados(texto), [("a", 4, nombre)])

    def test_regla_a_metodo_anidado_y_async(self):
        texto = """
        class Rutas:
            def same_path(self, a, b):
                return a is b


        def externa():
            def _is_link(p):
                return False
            return _is_link


        async def may_be_same(a, b):
            return True
        """
        self.assertEqual(self.marcados(texto), [("a", 2, "Rutas.same_path"), ("a", 7, "externa._is_link"),
                                                ("a", 12, "may_be_same")])

    def test_regla_a_no_marca_en_neb_paths_ni_una_asignacion(self):
        definicion = "def is_link(path):\n    return False\n"
        self.assertEqual(self.marcados(definicion, modulo=MODULO_PUNTO_UNICO), [])
        asignaciones = """
        import neb_paths

        is_link = neb_paths.is_link
        same_path = neb_paths.same_path
        _same_path = lambda a, b: neb_paths.same_path(a, b)
        """
        self.assertEqual(self.marcados(asignaciones), [])

    def test_regla_b_llamada_directa_con_cada_operador(self):
        for op in ("==", "!=", "in", "not in"):
            for forma, cuerpo in (("os.path", f"os.path.normcase(a) {op} b"),
                                  ("suelto", f"normcase(a) {op} b"),
                                  ("derecha", f"a {op} os.path.normcase(b)")):
                with self.subTest(op=op, forma=forma):
                    texto = f"import os\nfrom os.path import normcase\n\n\ndef f(a, b):\n    return {cuerpo}\n"
                    self.assertEqual(self.marcados(texto), [("b", 6, "f")])

    def test_regla_b_nombre_construido_con_normcase(self):
        for op in ("==", "!=", "in", "not in"):
            with self.subTest(op=op):
                texto = f"""
                import os


                def f(a, b):
                    na = os.path.normcase(os.path.abspath(a)) if a else None
                    return b {op} na
                """
                self.assertEqual(self.marcados(texto), [("b", 6, "f")])

    def test_regla_b_nombre_construido_por_desempaque_for_y_aumentada(self):
        # (línea 5, nombre comparado en la línea 6)
        formas = {
            "desempaque-tupla": ("na, nb = os.path.normcase(a), os.path.normcase(b)", "nb"),
            "desempaque-lista": ("[nx, na] = [b, os.path.normcase(a)]", "na"),
            "desempaque-anidado": ("nx, (ny, na) = b, (b, os.path.normcase(a))", "na"),
            "desempaque-de-contenedor": ("nx, na = [os.path.normcase(k) for k in keep]", "na"),
            "for": ("for na in (os.path.normcase(k) for k in keep): pass", "na"),
            "for-desempaque": ("for nx, na in [(b, os.path.normcase(a))]: pass", "na"),
            "aumentada": ("na += os.path.normcase(a)", "na"),
        }
        for op in ("==", "!=", "in", "not in"):
            for forma, (asignacion, nombre) in formas.items():
                with self.subTest(op=op, forma=forma):
                    texto = (f"import os\n\n\ndef f(a, b, keep, na=''):\n    {asignacion}\n"
                             f"    return b {op} {nombre}\n")
                    self.assertEqual(self.marcados(texto), [("b", 6, "f")])
            with self.subTest(op=op, forma="comprension"):
                texto = (f"import os\n\n\ndef f(b, keep):\n    x = 0\n"
                         f"    return any(b {op} n for n in [os.path.normcase(k) for k in keep])\n")
                self.assertEqual(self.marcados(texto), [("b", 6, "f")])

    def test_regla_b_desempaque_no_marca_el_elemento_sin_normcase(self):
        texto = """
        import os


        def f(a, b):
            na, nb = os.path.normcase(a), b
            return a == nb
        """
        self.assertEqual(self.marcados(texto), [])

    def test_regla_b_conjunto_construido_con_normcase(self):
        formas = {
            "comprension": "{os.path.normcase(os.path.abspath(k)) for k in keep}",
            "literal": "{os.path.normcase(a), os.path.normcase(b)}",
            "set()": "set(os.path.normcase(k) for k in keep)",
        }
        for op in ("in", "not in", "==", "!="):
            for forma, valor in formas.items():
                with self.subTest(op=op, forma=forma):
                    texto = f"""
                    import os


                    def f(a, b, keep):
                        keep_n = {valor}
                        return [p for p in keep if os.path.abspath(p) {op} keep_n]
                    """
                    self.assertEqual(self.marcados(texto), [("b", 6, "f")])

    def test_regla_b_conjunto_en_linea_y_walrus(self):
        texto = """
        import os


        def f(p, keep):
            if p in {os.path.normcase(k) for k in keep}:
                return 1
            if (n := os.path.normcase(p)) and keep == n:
                return 2
        """
        self.assertEqual(self.marcados(texto), [("b", 5, "f"), ("b", 7, "f")])

    def test_regla_b_expresion_en_varias_lineas(self):
        texto = """
        import os


        def f(a, b):
            if (
                os.path.normcase(
                    os.path.abspath(a)
                )
                != b
            ):
                return True
        """
        self.assertEqual(self.marcados(texto), [("b", 6, "f")])

    def test_regla_b_ambitos_metodo_anidada_y_modulo(self):
        texto = """
        import os

        RAIZ = os.path.normcase("x")


        class C:
            def m(self, a):
                def dentro(b):
                    return os.path.normcase(b) == a
                return dentro


        if os.getcwd() == RAIZ:
            pass
        """
        self.assertEqual(self.marcados(texto), [("b", 9, "C.m.dentro"), ("b", 13, AMBITO_MODULO)])

    def test_regla_b_no_marca_normcase_sin_comparar_ni_otro_ambito(self):
        texto = """
        import os


        def _real(path):
            return os.path.normcase(os.path.realpath(path))


        def prefijo(f, root):
            nf = os.path.normcase(f)
            return nf.startswith(os.path.normcase(root) + os.sep)


        def otra(a, nf):
            return a == nf


        def tamano(a):
            return len(os.path.normcase(a)) == 3
        """
        self.assertEqual(self.marcados(texto), [])

    def test_recorrido_excluye_hooks_tests_y_neb_paths_de_las_reglas_a_y_c(self):
        raiz = tempfile.mkdtemp(prefix="neb-guarda-")
        self.addCleanup(shutil.rmtree, raiz, True)
        archivos = {
            "hooks/tests/test_x.py": "def same_path(a, b):\n    return normcase(a) == b or _same_spelling(a, b)\n",
            "hooks/lib/neb_paths.py": "def same_path(a, b):\n    return normcase(a) == b or _same_spelling(a, b)\n",
            "hooks/lib/otro.py": ("def _same_path(a, b):\n    return a == b\n\n\n"
                                  "def f(a, b):\n    return neb_paths._same_spelling(a, b)\n"),
            "bootstrap/b.py": "def g(a, b):\n    return normcase(a) != b\n",
            "migrations/9.9.9.py": "def h(a, b):\n    return a in {normcase(b)}\n",
            "docs/fuera.py": "def is_link(p):\n    return False\n",
        }
        for rel, texto in archivos.items():
            ruta = os.path.join(raiz, *rel.split("/"))
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            with open(ruta, "w", encoding="utf-8") as fh:
                fh.write(texto)
        self.assertEqual([str(s) for s in analizar(raiz=raiz)], [
            "bootstrap/b.py:2 regla (b) en g",
            "hooks/lib/neb_paths.py:2 regla (b) en same_path",
            "hooks/lib/otro.py:1 regla (a) en _same_path",
            "hooks/lib/otro.py:6 regla (c) en f",
            "migrations/9.9.9.py:2 regla (b) en h",
        ])

    def test_archivo_que_no_analiza_hace_fallar(self):
        with self.assertRaises(SyntaxError):
            analizar(fuente="def f(:\n", modulo="bootstrap/roto")

    def test_excepcion_cubre_solo_su_funcion(self):
        texto = """
        import os


        def permitida(a, b):
            return os.path.normcase(a) == b


        def otra(a, b):
            return os.path.normcase(a) == b
        """
        exc = (("b", "bootstrap/frag", "permitida", "motivo"),)
        sueltos, sin_uso = revisar(fuente=_f(texto), modulo="bootstrap/frag", excepciones=exc)
        self.assertEqual([str(s) for s in sueltos], ["bootstrap/frag.py:9 regla (b) en otra"])
        self.assertEqual(sin_uso, [])

    def test_excepcion_que_no_cubre_nada_falla(self):
        texto = """
        import os


        def f(a, b):
            return os.path.samefile(a, b)


        def _is_link(p):
            return os.path.normcase(p) == p


        def _same_file(a, b):
            return a is b


        def g(a, b):
            return os.path.normcase(a) == b
        """
        casos = {
            "funcion-sin-comparacion": ("b", "bootstrap/frag", "f"),
            "funcion-inexistente": ("b", "bootstrap/frag", "no_existe"),
            "otro-modulo": ("b", "bootstrap/otro", "_is_link"),
            "regla-a-sin-def-marcado": ("a", "bootstrap/frag", "f"),
            # La función existe y tiene sitios, pero solo de la otra regla.
            "regla-b-sobre-def-marcado": ("b", "bootstrap/frag", "_same_file"),
            "regla-a-sobre-comparacion": ("a", "bootstrap/frag", "g"),
        }
        cubre = (("a", "bootstrap/frag", "_is_link", "motivo"), ("b", "bootstrap/frag", "_is_link", "motivo"),
                 ("a", "bootstrap/frag", "_same_file", "motivo"), ("b", "bootstrap/frag", "g", "motivo"))
        for caso, llave in casos.items():
            with self.subTest(caso=caso):
                exc = cubre + (llave + ("motivo",),)
                sueltos, sin_uso = revisar(fuente=_f(texto), modulo="bootstrap/frag", excepciones=exc)
                self.assertEqual(sueltos, [])
                self.assertEqual(sin_uso, [llave + ("motivo",)])


# --------------------------------------------------------------------------- flujos del REQ (etapas siguientes)
# Un TestCase por flujo del plan (§7): T2 restore (D1/D10), T3 candado (D2), T4 set-neb-env (D3),
# T5 --db alias (D4), T6 compas/mudanza/respaldos (D7, D11, Q7, D13), T7 same_path/may_be_same/is_link/try_lock
# (E1, D12), T9 alias_variants, T11 consumidores de Q1-bis.

import errno  # noqa: E402
import stat  # noqa: E402
import time  # noqa: E402
import types  # noqa: E402
from unittest import mock  # noqa: E402

import _alias  # noqa: E402
import neb_paths  # noqa: E402
from _alias import ENLACE, GRAFIA, alias_variants  # noqa: E402

WINDOWS = sys.platform == "win32"
REPARSE_NO_ENLACE = 0x9000001A          # IO_REPARSE_TAG_CLOUD_6: nube a petición, no es enlace
REPARSE_LX_SYMLINK = 0xA000001D


def _carpeta(test_case):
    carpeta = tempfile.mkdtemp(prefix="neb-ident-")
    test_case.addCleanup(shutil.rmtree, carpeta, True)
    return carpeta


def _archivo(ruta, texto="x"):
    with open(ruta, "w", encoding="utf-8") as fh:
        fh.write(texto)
    return ruta


def _letra_libre():
    import ctypes
    ocupadas = ctypes.windll.kernel32.GetLogicalDrives()
    for letra in "QRSTUVWXYZ":
        if not ocupadas & (1 << (ord(letra) - ord("A"))):
            return letra
    return None


class TestSamePath(unittest.TestCase):
    """T7: neb_paths.same_path (grafía igual, samefile, o ancestro existente más profundo + resto)."""

    def setUp(self):
        self.dir = _carpeta(self)

    def test_critico_inexistente_en_la_misma_carpeta_por_alias(self):
        nombre = "x.db"
        for variante, tipo, alias in alias_variants(self, self.dir):
            with self.subTest(variante=variante, tipo=tipo):
                # grafia y enlace: la carpeta es la misma en disco, así que el archivo por crear también.
                self.assertTrue(neb_paths.same_path(os.path.join(alias, nombre), os.path.join(self.dir, nombre)))
                self.assertTrue(neb_paths.same_path(os.path.join(self.dir, nombre), os.path.join(alias, nombre)))

    def test_inexistente_en_otra_carpeta_con_el_mismo_nombre(self):
        otra = _carpeta(self)
        self.assertFalse(neb_paths.same_path(os.path.join(otra, "x.db"), os.path.join(self.dir, "x.db")))
        for variante, _tipo, alias in alias_variants(self, otra):
            with self.subTest(variante=variante):
                self.assertFalse(neb_paths.same_path(os.path.join(alias, "x.db"), os.path.join(self.dir, "x.db")))

    def test_ninguno_existe_y_comparten_ancestro_por_alias(self):
        for variante, _tipo, alias in alias_variants(self, self.dir):
            with self.subTest(variante=variante):
                a = os.path.join(alias, "falta", "sub", "x.db")
                self.assertTrue(neb_paths.same_path(a, os.path.join(self.dir, "falta", "sub", "x.db")))
                self.assertFalse(neb_paths.same_path(a, os.path.join(self.dir, "falta", "otra", "x.db")))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "falta")))

    def test_una_existe_y_la_otra_no_es_falso(self):
        _archivo(os.path.join(self.dir, "x.db"))
        self.assertFalse(neb_paths.same_path(os.path.join(self.dir, "x.db"), os.path.join(self.dir, "x.db", "y")))
        self.assertFalse(neb_paths.same_path(os.path.join(self.dir, "x.db"), os.path.join(self.dir, "y.db")))

    @unittest.skipUnless(WINDOWS, "subst es de Windows")
    def test_critico_raiz_subst_es_el_ancestro(self):
        variantes = dict((v, r) for v, _t, r in alias_variants(self, self.dir))
        if "subst" not in variantes:
            self.skipTest("sin subst en esta máquina")
        raiz = variantes["subst"]
        self.assertEqual(len(raiz), 3, raiz)               # «Z:\»: la raíz de la unidad es la carpeta
        self.assertTrue(neb_paths.same_path(raiz + "x.db", os.path.join(self.dir, "x.db")))
        self.assertTrue(neb_paths.same_path(os.path.join(self.dir, "x.db"), raiz + "x.db"))
        self.assertFalse(os.path.exists(os.path.join(self.dir, "x.db")))

    def test_las_dos_existen_y_samefile_falla_es_falso(self):
        archivo = _archivo(os.path.join(self.dir, "x.db"))
        grafias = [(v, r) for v, t, r in alias_variants(self, archivo)
                   if t == GRAFIA and os.path.normcase(r) != os.path.normcase(archivo)]
        if not grafias:
            self.skipTest("sin variante de grafía que normcase no iguale")
        real = os.path.samefile

        def samefile(a, b):
            if os.path.normcase(os.fspath(archivo)) in (os.path.normcase(a), os.path.normcase(b)):
                raise PermissionError(errno.EACCES, "sin permiso (simulado)", a)
            return real(a, b)

        for variante, alias in grafias:
            with self.subTest(variante=variante):
                self.assertTrue(neb_paths.same_path(alias, archivo))
                with mock.patch("os.path.samefile", side_effect=samefile) as espia:
                    self.assertFalse(neb_paths.same_path(alias, archivo))
                self.assertTrue(espia.called)

    @unittest.skipUnless(WINDOWS, "letras de unidad")
    def test_unidad_inexistente_es_falso(self):
        letra = _letra_libre()
        if letra is None:
            self.skipTest("no hay letra libre")
        self.assertFalse(neb_paths.same_path(letra + ":\\x.db", os.path.join(self.dir, "x.db")))
        self.assertFalse(neb_paths.same_path(os.path.join(self.dir, "x.db"), letra + ":\\x.db"))

    @unittest.skipUnless(WINDOWS, "rutas UNC")
    def test_critico_unc_caida_es_falso_en_menos_de_10_s(self):
        for caida in ("\\\\neb-unc-caida-xyz\\recurso\\x.db", "\\\\localhost\\neb-sin-recurso\\x.db"):
            for a, b in ((caida, os.path.join(self.dir, "x.db")), (os.path.join(self.dir, "x.db"), caida)):
                with self.subTest(a=a, b=b):
                    inicio = time.monotonic()
                    self.assertFalse(neb_paths.same_path(a, b))
                    self.assertLess(time.monotonic() - inicio, 10)

    def test_critico_error_de_red_corta_sin_subir(self):
        error = FileNotFoundError(errno.ENOENT, "ruta de red inalcanzable (simulado)", "x", 53)
        if not hasattr(error, "winerror"):                   # fuera de Windows el cuarto argumento no lo fija
            error.winerror = 53
        self.assertEqual(error.winerror, 53)
        a = "\\\\neb-unc-caida-xyz\\recurso\\sub\\x.db"
        b = os.path.join(self.dir, "sub", "x.db")
        for x, y in ((a, b), (b, a)):
            with self.subTest(a=x):
                with mock.patch("os.stat", side_effect=error) as st, \
                        mock.patch("os.path.exists", wraps=os.path.exists) as exists, \
                        mock.patch("os.path.isdir", wraps=os.path.isdir) as isdir, \
                        mock.patch("os.path.lexists", wraps=os.path.lexists) as lexists:
                    self.assertFalse(neb_paths.same_path(x, y))
                self.assertEqual(st.call_count, 1, st.call_args_list)
                self.assertEqual((exists.call_count, isdir.call_count, lexists.call_count), (0, 0, 0))

    def test_critico_error_de_red_en_la_subida_corta_en_el_primer_stat(self):
        # El caso de arriba corta en el error que lanza samefile; aquí samefile dice «no existe» y se llega a la
        # subida, que debe cortar en el primer stat de la UNC sin pasar a \\host\recurso\.
        a = "\\\\neb-unc-caida-xyz\\recurso\\sub\\x.db"
        b = os.path.join(self.dir, "sub", "x.db")
        real_stat = os.stat
        no_existe = os.path.samefile

        def stat_red(p, *args, **kwargs):
            if os.fspath(p).startswith("\\\\"):
                error = FileNotFoundError(errno.ENOENT, "ruta de red inalcanzable (simulado)", p, 53)
                if not hasattr(error, "winerror"):
                    error.winerror = 53
                raise error
            return real_stat(p, *args, **kwargs)

        def samefile_no_existe(x, y):
            raise FileNotFoundError(errno.ENOENT, "no existe (simulado)", x)

        # (b, a) con samefile real: la ruta local inexistente da «no existe» antes de tocar la UNC.
        # (a, b) con samefile simulado: samefile tocaría primero la UNC y cortaría antes de la subida.
        for x, y, samefile in ((b, a, no_existe), (a, b, samefile_no_existe)):
            with self.subTest(a=x):
                with mock.patch("os.stat", side_effect=stat_red) as st, \
                        mock.patch("os.path.samefile", side_effect=samefile), \
                        mock.patch("os.path.exists", wraps=os.path.exists) as exists, \
                        mock.patch("os.path.isdir", wraps=os.path.isdir) as isdir, \
                        mock.patch("os.path.lexists", wraps=os.path.lexists) as lexists:
                    self.assertFalse(neb_paths.same_path(x, y))
                self.assertEqual((exists.call_count, isdir.call_count, lexists.call_count), (0, 0, 0))
                rutas = [os.fspath(c[0][0]) for c in st.call_args_list]
                self.assertIn(os.path.normcase(self.dir), [os.path.normcase(r) for r in rutas])   # hubo subida
                self.assertEqual([r for r in rutas if r.startswith("\\\\")], [a], rutas)

    def test_nul_es_falso(self):
        self.assertFalse(neb_paths.same_path("a\0b", os.path.join(self.dir, "x")))
        self.assertTrue(neb_paths.same_path(self.dir, self.dir + os.sep))


class TestMayBeSame(unittest.TestCase):
    """T7: neb_paths.may_be_same, falsa solo si las dos existen y samefile dice que son distintas."""

    def setUp(self):
        self.dir = _carpeta(self)
        self.a = _archivo(os.path.join(self.dir, "a.db"))
        self.b = _archivo(os.path.join(self.dir, "b.db"))

    def test_critico_las_dos_existentes_y_distintas_es_falso(self):
        self.assertFalse(neb_paths.may_be_same(self.a, self.b))

    def test_critico_mismo_archivo_por_alias_es_verdadero(self):
        for variante, tipo, alias in alias_variants(self, self.dir):
            with self.subTest(variante=variante, tipo=tipo):
                self.assertTrue(neb_paths.may_be_same(os.path.join(alias, "a.db"), self.a))
                self.assertFalse(neb_paths.may_be_same(os.path.join(alias, "a.db"), self.b))

    def test_critico_ante_cualquier_error_verdadero(self):
        with self.subTest(caso="samefile-PermissionError"):
            with mock.patch("os.path.samefile", side_effect=PermissionError(errno.EACCES, "simulado")) as espia:
                self.assertTrue(neb_paths.may_be_same(self.a, self.b))
            self.assertTrue(espia.called)
        with self.subTest(caso="uno-no-existe"):
            self.assertTrue(neb_paths.may_be_same(self.a, os.path.join(self.dir, "falta.db")))
            self.assertTrue(neb_paths.may_be_same(os.path.join(self.dir, "falta.db"), self.b))
        with self.subTest(caso="NUL"):
            self.assertTrue(neb_paths.may_be_same("a\0b", self.b))
        if WINDOWS:
            with self.subTest(caso="unc-caida"):
                self.assertTrue(neb_paths.may_be_same("\\\\localhost\\neb-sin-recurso\\b.db", self.b))


class TestIsLink(unittest.TestCase):
    """T7: neb_paths.is_link (Q1 y Q1-bis): etiqueta de reparse de enlace; ante un error de lectura, falso."""

    def setUp(self):
        self.dir = _carpeta(self)
        self.archivo = _archivo(os.path.join(self.dir, "x.db"))

    def _lstat_con(self, ruta, resultado):
        """Parche de os.lstat que solo cambia la respuesta para `ruta` (resultado: excepción o stat simulado)."""
        real = os.lstat

        def lstat(p, *args, **kwargs):
            if os.fspath(p) == ruta:
                if isinstance(resultado, BaseException):
                    raise resultado
                return resultado
            return real(p, *args, **kwargs)
        return mock.patch("os.lstat", side_effect=lstat)

    def _reparse(self, etiqueta):
        attrs = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400) | getattr(stat, "FILE_ATTRIBUTE_ARCHIVE", 0x20)
        return types.SimpleNamespace(st_mode=stat.S_IFREG | 0o644, st_file_attributes=attrs, st_reparse_tag=etiqueta)

    def test_alias_publico_y_privado(self):
        self.assertIs(neb_paths._is_link, neb_paths.is_link)

    def test_critico_enlaces_reales(self):
        variantes = alias_variants(self, self.dir)
        for variante, tipo, alias in variantes:
            with self.subTest(variante=variante, tipo=tipo):
                # enlace: el alias es un enlace; grafía: el alias nombra la carpeta misma, que no lo es.
                self.assertEqual(neb_paths.is_link(alias), tipo == ENLACE)
        if WINDOWS:
            self.assertIn("junction", [v for v, _t, _r in variantes])

    def test_critico_lx_symlink_simulado_es_enlace(self):
        with self._lstat_con(self.archivo, self._reparse(REPARSE_LX_SYMLINK)) as espia:
            self.assertTrue(neb_paths.is_link(self.archivo))
        self.assertTrue(espia.called)

    def test_critico_reparse_que_no_es_enlace_es_falso(self):
        with self._lstat_con(self.archivo, self._reparse(REPARSE_NO_ENLACE)) as espia:
            self.assertFalse(neb_paths.is_link(self.archivo))
        self.assertTrue(espia.called)

    def test_normales_e_inexistente_son_falso(self):
        self.assertFalse(neb_paths.is_link(self.archivo))
        self.assertFalse(neb_paths.is_link(self.dir))
        self.assertFalse(neb_paths.is_link(os.path.join(self.dir, "falta")))
        self.assertFalse(neb_paths.is_link("a\0b"))

    def test_critico_error_de_lectura_es_falso(self):
        error = PermissionError(errno.EACCES, "sin permiso (simulado)", self.archivo)
        with self._lstat_con(self.archivo, error) as espia:
            self.assertFalse(neb_paths.is_link(self.archivo))
        self.assertTrue(espia.called)


class TestIsLegacyDir(unittest.TestCase):
    """T7 (parte de D13): neb_paths.is_legacy_dir decide solo por identidad con <home>/.claude."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        self.legacy = os.path.join(self.home, ".claude")

    def test_critico_cada_alias_de_la_carpeta_es_legacy(self):
        self.assertTrue(neb_paths.is_legacy_dir(self.legacy, self.home))
        for variante, tipo, alias in alias_variants(self, self.legacy):
            with self.subTest(variante=variante, tipo=tipo):
                self.assertTrue(neb_paths.is_legacy_dir(alias, self.home))

    def test_critico_legacy_sin_crear_por_alias_del_home(self):
        os.rmdir(self.legacy)
        for variante, _tipo, alias in alias_variants(self, self.home):
            with self.subTest(variante=variante):
                self.assertTrue(neb_paths.is_legacy_dir(os.path.join(alias, ".claude"), self.home))

    def test_otra_carpeta_claude_no_es_legacy(self):
        otra = os.path.join(_carpeta(self), ".claude")
        os.makedirs(otra)
        self.assertFalse(neb_paths.is_legacy_dir(otra, self.home))
        self.assertFalse(neb_paths.is_legacy_dir(os.path.join(self.home, ".neb"), self.home))

    def test_home_por_omision_es_el_del_proceso(self):
        with _entorno.home_en_proceso(self.home):
            self.assertTrue(neb_paths.is_legacy_dir(self.legacy))


def _Interna(externa):
    """TestCase que no corre: recibe las limpiezas y los fallos de alias_variants fuera de la prueba (se arma
    dentro de una función para que el descubrimiento de unittest no lo cuente como prueba). Sus limpiezas corren
    también al terminar `externa`, aunque una aserción corte la prueba antes de su doCleanups."""
    class Interna(unittest.TestCase):
        def runTest(self):
            pass
    interna = Interna()
    externa.addCleanup(interna.doCleanups)
    return interna


class TestAliasVariants(unittest.TestCase):
    """T9: hooks/tests/_alias.alias_variants."""

    def test_critico_cada_variante_verifica_samefile_y_grafia_distinta(self):
        carpeta = _carpeta(self)
        archivo = _archivo(os.path.join(carpeta, "x.db"))
        for target in (carpeta, archivo):
            interna = _Interna(self)
            try:
                variantes = alias_variants(interna, target)
                self.assertTrue(variantes)
                for variante, tipo, alias in variantes:
                    with self.subTest(target=target, variante=variante):
                        self.assertIn(tipo, (ENLACE, GRAFIA))
                        self.assertNotEqual(alias, target)
                        self.assertTrue(os.path.samefile(alias, target))
                for variante, motivo in variantes.omitidas.items():
                    with self.subTest(target=target, omitida=variante):
                        self.assertTrue(motivo.strip())
                entregadas = {v for v, _t, _r in variantes}
                self.assertEqual(entregadas | set(variantes.omitidas),
                                 {"symlink", "junction", "8.3", "subst", "unc", "mayusculas"})
                self.assertFalse(entregadas & set(variantes.omitidas))
                if WINDOWS:
                    self.assertTrue(entregadas & set(_alias.DISCRIMINANTES))
            finally:
                self.assertTrue(interna.doCleanups())
        if WINDOWS:
            interna = _Interna(self)
            self.assertIn("junction", alias_variants(interna, archivo).omitidas)
            self.assertTrue(interna.doCleanups())

    def test_critico_sin_variante_discriminante_falla(self):
        if not WINDOWS:
            self.skipTest("la discriminación solo se exige en Windows")

        def omitir(test_case, target):
            raise _alias.Omitida("omitida a propósito")

        creadores = tuple((v, t, omitir if v in _alias.DISCRIMINANTES else c) for v, t, c in _alias._CREADORES)
        carpeta = _carpeta(self)
        interna = _Interna(self)
        with mock.patch.object(_alias, "_CREADORES", creadores):
            with self.assertRaises(self.failureException) as cm:
                alias_variants(interna, carpeta)
        self.assertIn("discriminante", str(cm.exception))
        self.assertTrue(interna.doCleanups())

    def test_critico_variante_que_no_verifica_se_omite(self):
        otra = _carpeta(self)
        carpeta = _carpeta(self)
        creadores = tuple((v, t, (lambda tc, tg: otra) if v == "mayusculas" else c) for v, t, c in _alias._CREADORES)
        interna = _Interna(self)
        with mock.patch.object(_alias, "_CREADORES", creadores):
            variantes = alias_variants(interna, carpeta)
        self.assertNotIn("mayusculas", [v for v, _t, _r in variantes])
        self.assertIn("samefile", variantes.omitidas["mayusculas"])
        self.assertTrue(interna.doCleanups())

    @unittest.skipUnless(WINDOWS, "subst es de Windows")
    def test_critico_subst_se_desmonta_y_se_verifica(self):
        carpeta = _carpeta(self)
        antes = _alias.subst_montadas()
        interna = _Interna(self)
        variantes = dict((v, r) for v, _t, r in alias_variants(interna, carpeta))
        self.assertIn("subst", variantes)
        letra = variantes["subst"][0]
        self.assertNotIn(letra, antes)
        self.assertIn(letra, _alias.subst_montadas())
        self.assertTrue(interna.doCleanups())
        self.assertNotIn(letra, _alias.subst_montadas())

    @unittest.skipUnless(WINDOWS, "subst es de Windows")
    def test_critico_subst_hacia_ruta_no_ascii_se_lee(self):
        # subst escribe en la página OEM cuando su salida va a una tubería: «É» y «ü» (0x90 y 0x81 en cp850) no
        # existen en cp1252, y leerla con la ANSI dejaba stdout en None (el error se queda en el hilo lector).
        carpeta = os.path.join(_carpeta(self), "JOSÉü")
        os.mkdir(carpeta)
        antes = _alias.subst_montadas()
        interna = _Interna(self)
        ruta = _alias._subst(interna, carpeta)
        letra = ruta[0].upper()
        self.assertNotIn(letra, antes)
        self.assertIn(letra, _alias.subst_montadas())
        self.assertTrue(os.path.samefile(ruta, carpeta))
        self.assertTrue(interna.doCleanups())
        self.assertNotIn(letra, _alias.subst_montadas())

    @unittest.skipUnless(WINDOWS, "subst es de Windows")
    def test_critico_subst_que_sigue_montada_hace_fallar(self):
        carpeta = _carpeta(self)
        interna = _Interna(self)
        variantes = dict((v, r) for v, _t, r in alias_variants(interna, carpeta))
        letra = variantes["subst"][0]
        try:
            with mock.patch.object(_alias, "_subst_desmontar", lambda letra: None):
                self.assertFalse(interna.doCleanups())
            self.assertIn(letra, _alias.subst_montadas())
        finally:
            _alias._subst_desmontar(letra)
        self.assertNotIn(letra, _alias.subst_montadas())

    @unittest.skipUnless(WINDOWS, "subst es de Windows")
    def test_critico_subst_montada_que_no_aparece_se_desmonta_y_no_sigue(self):
        # subst sale con 0 pero su salida no muestra la letra (otro formato o codificación): se omite la variante
        # sin montar otra letra, y la que quedó montada se desmonta al limpiar.
        montadas = _alias.subst_montadas
        libres = _alias._letras_libres()[:2]
        if len(libres) < 2:
            self.skipTest("hacen falta dos letras libres")
        antes = montadas()
        carpeta = _carpeta(self)
        interna = _Interna(self)
        try:
            with mock.patch.object(_alias, "subst_montadas", return_value=set()), \
                    mock.patch.object(_alias, "_letras_libres", return_value=libres):
                with self.assertRaises(_alias.Omitida):
                    _alias._subst(interna, carpeta)
            self.assertEqual(montadas() - antes, {libres[0]})
            self.assertTrue(interna.doCleanups())
            self.assertEqual(montadas() - antes, set())
        finally:
            for letra in libres:
                if letra in montadas() - antes:
                    _alias._subst_desmontar(letra)


import importlib.util  # noqa: E402

import _sin_registro  # noqa: E402,F401 — Ctx no lee el registro real de Windows
import _db_shared  # noqa: E402
import _guided  # noqa: E402
import _machine  # noqa: E402
import _migrations  # noqa: E402
import _relocate  # noqa: E402

PREPROCESS = os.path.join(REPO, "hooks", "preprocess-prompt.py")


def _cargar_preprocess(nombre):
    spec = importlib.util.spec_from_file_location(nombre, PREPROCESS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _stat_reparse(etiqueta, carpeta=False):
    attrs = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    modo = (stat.S_IFDIR | 0o755) if carpeta else (stat.S_IFREG | 0o644)
    return types.SimpleNamespace(st_mode=modo, st_file_attributes=attrs, st_reparse_tag=etiqueta)


def _lstat_solo(ruta, resultado):
    """Parche de os.lstat que solo cambia la respuesta para `ruta` (excepción o stat simulado) y anota cada llamada
    con esa ruta."""
    real = os.lstat
    llamadas = []

    def lstat(p, *args, **kwargs):
        if os.fspath(p) == ruta:
            llamadas.append(p)
            if isinstance(resultado, BaseException):
                raise resultado
            return resultado
        return real(p, *args, **kwargs)
    return mock.patch("os.lstat", side_effect=lstat), llamadas


class TestPuntoUnico(unittest.TestCase):
    """E1/E2 (§4): los módulos de biblioteca y preprocess-prompt usan `is_link` y `same_path` de neb_paths; con Q1
    y Q1-bis cambia lo que antes decidía cada copia."""

    def setUp(self):
        self.dir = _carpeta(self)
        self.archivo = _archivo(os.path.join(self.dir, "x.db"))

    def test_critico_un_solo_is_link_y_same_path(self):
        pre = _cargar_preprocess("preprocess_prompt_ident")
        nombres = {
            "_machine.is_link": (_machine.is_link, neb_paths.is_link),
            "_relocate.is_link": (_relocate.is_link, neb_paths.is_link),
            "preprocess-prompt._is_link": (pre._is_link, neb_paths.is_link),
            "_relocate.same_path": (_relocate.same_path, neb_paths.same_path),
            "_db_shared._same_path": (_db_shared._same_path, neb_paths.same_path),
        }
        for nombre, (local, unico) in nombres.items():
            with self.subTest(nombre=nombre):
                self.assertIs(local, unico)

    def test_critico_migrations_usa_el_is_link_de_neb_paths(self):
        self.assertFalse(hasattr(_migrations, "_is_link"))
        carpeta = os.path.join(self.dir, "respaldos")
        with mock.patch.object(neb_paths, "is_link", return_value=True) as espia:
            with self.assertRaises(OSError):
                _migrations._private_dir(carpeta)
        espia.assert_called_with(carpeta)
        self.assertFalse(os.path.exists(carpeta))

    def test_critico_reparse_que_no_es_enlace_no_es_enlace_en_cada_modulo(self):
        # Q1: un reparse point que no es enlace (nube a petición) deja de contar como enlace en las copias por
        # atributo (_relocate, preprocess-prompt, _migrations).
        pre = _cargar_preprocess("preprocess_prompt_ident_q1")
        consultas = {
            "_relocate.is_link": _relocate.is_link,
            "preprocess-prompt._is_link": pre._is_link,
            "_machine.is_link": _machine.is_link,
        }
        for nombre, funcion in consultas.items():
            with self.subTest(nombre=nombre):
                parche, llamadas = _lstat_solo(self.archivo, _stat_reparse(REPARSE_NO_ENLACE))
                with parche:
                    self.assertFalse(funcion(self.archivo))
                self.assertTrue(llamadas)
        with self.subTest(nombre="_migrations._private_dir"):
            parche, llamadas = _lstat_solo(self.dir, _stat_reparse(REPARSE_NO_ENLACE, carpeta=True))
            with parche:
                _migrations._private_dir(self.dir)          # no lanza «es un enlace»
            self.assertTrue(llamadas)

    def test_critico_error_de_lectura_no_es_enlace_en_machine(self):
        # Q1-bis: antes `_machine.is_link` respondía True ante un error de lectura distinto de «no existe».
        error = PermissionError(errno.EACCES, "sin permiso (simulado)", self.archivo)
        parche, llamadas = _lstat_solo(self.archivo, error)
        with parche:
            self.assertFalse(_machine.is_link(self.archivo))
        self.assertTrue(llamadas)

    @unittest.skipUnless(WINDOWS, "la junction es de Windows")
    def test_respaldo_de_preprocess_sin_neb_paths(self):
        # Sin neb_paths, preprocess-prompt conserva su propio `_is_link` (la única excepción de la regla (a)).
        with mock.patch.dict(sys.modules, {"neb_paths": None}):
            pre = _cargar_preprocess("preprocess_prompt_sin_neb_paths")
        self.assertIsNone(pre.neb_paths)
        self.assertIsNot(pre._is_link, neb_paths.is_link)
        enlace = os.path.join(_carpeta(self), "j")
        import _winapi
        _winapi.CreateJunction(self.dir, enlace)
        self.addCleanup(os.rmdir, enlace)
        self.assertTrue(pre._is_link(enlace))
        self.assertFalse(pre._is_link(self.archivo))
        self.assertFalse(pre._is_link(self.dir))
        self.assertFalse(pre._is_link(os.path.join(self.dir, "falta")))


class TestTryLock(unittest.TestCase):
    """T7 / D12: un error al revisar el candado recién abierto no es contención."""

    def setUp(self):
        self.dir = _carpeta(self)
        self.path = os.path.join(self.dir, ".neb-migrate.lock")

    def _soltar(self, fd):
        if isinstance(fd, int):
            _guided.unlock(fd)

    def test_critico_lstat_de_samestat_con_eacces_es_oserror_no_contencion(self):
        real = os.lstat
        llamadas = []

        def lstat(p, *args, **kwargs):
            # Solo la llamada que try_lock hace directo (la de samestat); la de is_link pasa a la función real.
            if os.fspath(p) == self.path and sys._getframe(1).f_code.co_name == "try_lock":
                llamadas.append(p)
                raise PermissionError(errno.EACCES, "sin permiso (simulado)", p)
            return real(p, *args, **kwargs)
        fd = "sin-llamar"
        with mock.patch("os.lstat", new=lstat):
            try:
                fd = _guided.try_lock(self.path)
            except OSError as e:
                error = e
            else:
                error = None
        self._soltar(fd)
        self.assertTrue(llamadas, "no se llamó el lstat de samestat")
        self.assertIsNotNone(error, f"try_lock devolvió {fd!r} (contención) en vez de lanzar OSError")
        self.assertNotIn(error.errno, _guided._LOCK_BUSY)
        # Es el error de comparación relanzado, no un «cambió al abrirlo (enlace)» que daría un motivo falso.
        self.assertIsInstance(error.__cause__, PermissionError)
        self.assertIn("no se pudo revisar el candado recién abierto", str(error))
        # El candado no quedó tomado: se puede volver a tomar.
        fd2 = _guided.try_lock(self.path)
        self._soltar(fd2)
        self.assertIsInstance(fd2, int)

    def test_contencion_real_sigue_siendo_none(self):
        # El candado lo toma otro proceso: así la contención es real con msvcrt y con flock por igual.
        import subprocess
        home = _entorno.home_temporal(self)
        code = ("import sys; sys.path.insert(0, %r); import _guided\n"
                "fd = _guided.try_lock(%r); print('tomado' if isinstance(fd, int) else repr(fd), flush=True)\n"
                "sys.stdin.readline()\n") % (os.path.join(REPO, "hooks", "lib"), self.path)
        p = subprocess.Popen([sys.executable, "-c", code], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             env=_entorno.env_con_home(home), text=True)
        try:
            self.assertEqual(p.stdout.readline().strip(), "tomado")
            fd = _guided.try_lock(self.path)
            self._soltar(fd)
            self.assertIsNone(fd, "lo tiene el otro proceso")
        finally:
            p.stdin.close()
            p.wait(30)
            p.stdout.close()


class TestConsumidoresQ1bis(unittest.TestCase):
    """T11: con `is_link` respondiendo False ante un error de lectura, los consumidores dan el motivo siguiente."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True, neb=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.ctx = _machine.Ctx(self.home, user_env={})

    def test_critico_check_declared_backup_no_dice_es_un_enlace(self):
        otra = _carpeta(self)
        path = _archivo(os.path.join(otra, "respaldo.db"))
        error = PermissionError(errno.EACCES, "sin permiso (simulado)", path)
        parche, llamadas = _lstat_solo(path, error)
        with parche:
            motivo = _guided._check_declared_backup(self.ctx, path, time.time() - 5, set())
        self.assertTrue(llamadas)
        self.assertIsNotNone(motivo)
        self.assertNotIn("es un enlace", motivo)
        self.assertIn("no está directamente en ~/.claude ni en la carpeta de respaldos", motivo)

    def _requisitos_win(self):
        return NM._requisitos(py=(3, 7, 9), sqlite=(3, 31, 1), plataforma="win32", which=lambda n: "C:/winget.exe",
                              exe="C:\\Py37\\python.exe")

    def test_critico_req_folder_ok_ante_error_de_lstat_es_falso_y_no_ofrece(self):
        r = self._requisitos_win()
        folder = os.path.dirname(NM._req_path(self.home))
        self.assertTrue(NM._req_folder_ok(self.home))                       # sin el error, sí se ofrece
        self.assertIn("No volver a ofrecer", NM._req_text(self.home, r=r))
        parche, llamadas = _lstat_solo(folder, PermissionError(errno.EACCES, "sin permiso (simulado)", folder))
        with parche:
            ok = NM._req_folder_ok(self.home)
            texto = NM._req_text(self.home, r=r)
        self.assertTrue(llamadas)
        self.assertFalse(ok)
        self.assertNotEqual(texto, "")
        self.assertNotIn("No volver a ofrecer", texto)
        self.assertNotIn("requisitos --no-ofrecer", texto)

    def test_critico_no_ofrecer_ante_error_de_lstat_sale_con_1_sin_escribir(self):
        r = self._requisitos_win()
        path = NM._req_path(self.home)
        contenido = '{"no_ofrecer": []}'
        _archivo(path, contenido)
        parche, llamadas = _lstat_solo(path, PermissionError(errno.EACCES, "sin permiso (simulado)", path))
        out, err = io.StringIO(), io.StringIO()
        with parche, contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = NM.no_ofrecer(self.home, r)
        self.assertTrue(llamadas)
        self.assertEqual(rc, 1, out.getvalue() + err.getvalue())
        with open(path, encoding="utf-8") as fh:
            self.assertEqual(fh.read(), contenido)
        self.assertNotIn("es un enlace", err.getvalue())
        self.assertIn("no se pudo leer", err.getvalue())
        self.assertEqual(sorted(os.listdir(os.path.dirname(path))).count(os.path.basename(path)), 1)
        self.assertFalse([n for n in os.listdir(os.path.dirname(path)) if n.endswith(".tmp")])


# --------------------------------------------------------------------------- T2 / T3: bootstrap/neb-migrate.py

import contextlib  # noqa: E402
import io  # noqa: E402
import json  # noqa: E402
import sqlite3  # noqa: E402

NEB_MIGRATE = os.path.join(REPO, "bootstrap", "neb-migrate.py")


def _cargar_neb_migrate(nombre):
    spec = importlib.util.spec_from_file_location(nombre, NEB_MIGRATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


NM = _cargar_neb_migrate("neb_migrate_ident")


def _junction_o_omitir(test_case, destino, enlace):
    if not WINDOWS:
        test_case.skipTest("la junction es de Windows")
    import _winapi
    _winapi.CreateJunction(destino, enlace)
    test_case.addCleanup(_alias._quitar_enlace, enlace)
    return enlace


def _correr(funcion, *args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
        rc = funcion(*args)
    texto = out.getvalue().strip()
    try:
        return rc, json.loads(texto.splitlines()[-1]) if texto else {}
    except ValueError:
        return rc, {"salida": texto}


class TestRestoreIdentidad(unittest.TestCase):
    """T2 (D1/D10): `restore` desde un neb.pre-restore.*, con las variantes aplicadas a la carpeta de `archivo` (el
    nombre intacto: _BACKUP_NAME_RE distingue mayúsculas), y la poda de neb.pre-restore.* con un `keep` alias."""

    ORIGEN = "neb.pre-restore.20250101T000000Z.db"
    OTRO = "neb.pre-restore.20240101T000000Z.db"

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True, neb=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.data = os.path.join(self.home, ".neb")
        self.db = os.path.join(self.data, "neb.db")
        with contextlib.redirect_stderr(io.StringIO()):
            _db_shared._connect(self.db).close()
        self.backups = _migrations.backup_dir(self.db)
        os.makedirs(self.backups)
        self.origen = os.path.join(self.backups, self.ORIGEN)
        self.otro = os.path.join(self.backups, self.OTRO)

    def _sembrar(self):
        """Deja la carpeta de respaldos con el origen (copia de la base) y un pre-restore viejo (más su -journal):
        cada subTest arranca igual aunque el anterior haya podado el origen."""
        for nombre in os.listdir(self.backups):
            os.remove(os.path.join(self.backups, nombre))
        src, dst = sqlite3.connect(self.db), sqlite3.connect(self.origen)
        try:
            src.backup(dst)
            dst.execute("PRAGMA journal_mode=DELETE")
        finally:
            dst.close()
            src.close()
        _archivo(self.otro)
        _archivo(self.otro + "-journal")

    def _pre_restores(self):
        return sorted(n for n in os.listdir(self.backups) if n.startswith("neb.pre-restore.") and n.endswith(".db"))

    def _restore(self, archivo):
        return _correr(NM.restore, self.home, archivo)

    def _assert_ok_sobre_canonica(self, rc, res):
        self.assertEqual((rc, res.get("ok")), (0, True), res)
        self.assertTrue(os.path.isfile(self.origen), "nunca se borra el archivo del que se restauró")
        self.assertFalse(os.path.exists(self.otro))
        self.assertFalse(os.path.exists(self.otro + "-journal"))
        self.assertEqual(len(self._pre_restores()), 2, self._pre_restores())   # el origen y el nuevo
        self.assertEqual(res["restaurada_desde"], self.origen)          # validado, opera sobre la ruta canónica

    def _assert_rechazo(self, rc, res):
        self.assertEqual((rc, res.get("motivo")), (1, "respaldo-no-valido"), res)
        self.assertTrue(os.path.isfile(self.origen))
        self.assertTrue(os.path.isfile(self.otro), "nada se poda")
        self.assertEqual(self._pre_restores(), sorted([self.ORIGEN, self.OTRO]))

    def test_critico_restore_desde_pre_restore_por_cada_alias_de_la_carpeta(self):
        for variante, tipo, alias in alias_variants(self, self.backups):
            with self.subTest(variante=variante, tipo=tipo):
                self._sembrar()
                rc, res = self._restore(os.path.join(alias, self.ORIGEN))
                if tipo == GRAFIA:
                    # grafía (incluida unc): el mismo respaldo; se poda el otro y el origen sigue.
                    self._assert_ok_sobre_canonica(rc, res)
                else:
                    # enlace: la carpeta del archivo es un enlace a la carpeta de respaldos.
                    self._assert_rechazo(rc, res)

    def test_critico_poda_directa_con_keep_alias_conserva_el_keep(self):
        for variante, tipo, alias in alias_variants(self, self.backups):
            with self.subTest(variante=variante, tipo=tipo):
                self._sembrar()
                # Los dos tipos: el keep nombra, por otra ruta, el mismo archivo que la poda encuentra.
                NM._prune_pre_restore(self.backups, (os.path.join(alias, self.ORIGEN),))
                self.assertTrue(os.path.isfile(self.origen))
                self.assertFalse(os.path.exists(self.otro))
                self.assertFalse(os.path.exists(self.otro + "-journal"))

    def test_poda_directa_ante_keep_indecidible_no_borra(self):
        self._sembrar()
        NM._prune_pre_restore(self.backups, (os.path.join(self.backups, "falta.db"),))
        self.assertTrue(os.path.isfile(self.otro))
        NM._prune_pre_restore(self.backups, (self.origen,))
        self.assertFalse(os.path.exists(self.otro))
        self.assertTrue(os.path.isfile(self.origen))

    def test_critico_symlink_al_archivo_rechaza(self):
        # Simulado (corre en toda máquina): el lstat del archivo dice symlink; isfile y la apertura lo siguen.
        self._sembrar()
        enlace = os.stat_result((stat.S_IFLNK | 0o777, 0, 0, 1, 0, 0, 0, 0, 0, 0))
        parche, llamadas = _lstat_solo(self.origen, enlace)
        with parche:
            rc, res = self._restore(self.origen)
        self.assertTrue(llamadas)
        self._assert_rechazo(rc, res)

    def test_critico_symlink_real_al_archivo_rechaza(self):
        self._sembrar()
        enlace = os.path.join(self.backups, "neb.pre-restore.20230101T000000Z.db")
        try:
            os.symlink(self.origen, enlace)
        except (OSError, NotImplementedError) as e:
            self.skipTest(f"sin privilegio de enlaces: {e}")
        self.addCleanup(_alias._quitar_enlace, enlace)
        rc, res = self._restore(enlace)
        self.assertEqual((rc, res.get("motivo")), (1, "respaldo-no-valido"), res)
        self.assertTrue(os.path.islink(enlace))
        self.assertTrue(os.path.isfile(self.origen))
        self.assertTrue(os.path.isfile(self.otro), "nada se poda")

    def test_critico_archivo_bajo_junction_a_carpeta_superior_acepta(self):
        self._sembrar()
        enlace = _junction_o_omitir(self, self.home, os.path.join(_carpeta(self), "j"))
        rc, res = self._restore(os.path.join(enlace, ".neb", "backups", self.ORIGEN))
        self._assert_ok_sobre_canonica(rc, res)

    def test_critico_archivo_bajo_junction_a_carpeta_de_datos_acepta_sobre_canonica(self):
        # Q5: solo se lee a través del enlace; validado, se opera sobre <datos>\backups\<nombre>.
        self._sembrar()
        enlace = _junction_o_omitir(self, self.data, os.path.join(_carpeta(self), "j"))
        rc, res = self._restore(os.path.join(enlace, "backups", self.ORIGEN))
        self._assert_ok_sobre_canonica(rc, res)

    def test_critico_carpeta_canonica_como_junction_rechaza(self):
        self._sembrar()
        real = os.path.join(self.home, "otra-carpeta")
        shutil.move(self.backups, real)
        _junction_o_omitir(self, real, self.backups)
        self.origen, self.otro = os.path.join(real, self.ORIGEN), os.path.join(real, self.OTRO)
        self.backups = real
        rc, res = self._restore(self.origen)                       # nombrado por el destino del enlace
        self._assert_rechazo(rc, res)

    def _con_lstat_negado(self, ruta, archivo):
        parche, llamadas = _lstat_solo(ruta, PermissionError(errno.EACCES, "sin permiso (simulado)", ruta))
        with parche:
            rc, res = self._restore(archivo)
        return rc, res, llamadas

    def test_critico_lstat_negado_en_archivo_rechaza(self):
        self._sembrar()
        rc, res, llamadas = self._con_lstat_negado(self.origen, self.origen)
        self._assert_rechazo(rc, res)
        self.assertTrue(llamadas)

    def test_critico_lstat_negado_en_la_carpeta_de_respaldos_rechaza(self):
        self._sembrar()
        rc, res, llamadas = self._con_lstat_negado(self.backups, self.origen)
        self._assert_rechazo(rc, res)
        self.assertTrue(llamadas)

    def test_critico_lstat_negado_en_la_carpeta_del_archivo_rechaza(self):
        # La carpeta tal como la escribió el dev difiere, en la cadena, de la carpeta de respaldos.
        casos = [(v, r) for v, t, r in alias_variants(self, self.backups)
                 if v in ("8.3", "subst", "mayusculas")]
        if WINDOWS:
            enlace = _junction_o_omitir(self, self.data, os.path.join(_carpeta(self), "j"))
            casos.append(("junction a la carpeta de datos", os.path.join(enlace, "backups")))
        if not casos:
            self.skipTest("ninguna grafía con otra carpeta en la cadena (no es Windows y el volumen distingue "
                          "mayúsculas)")
        for variante, carpeta in casos:
            with self.subTest(variante=variante):
                self._sembrar()
                archivo = os.path.join(carpeta, self.ORIGEN)
                padre = os.path.dirname(os.path.abspath(archivo))
                self.assertNotEqual(padre, self.backups)
                rc, res, llamadas = self._con_lstat_negado(padre, archivo)
                self._assert_rechazo(rc, res)
                self.assertTrue(llamadas)

    def test_critico_nombre_suelto_con_cwd_en_junction_a_la_carpeta_de_respaldos_rechaza(self):
        self._sembrar()
        enlace = _junction_o_omitir(self, self.backups, os.path.join(_carpeta(self), "j"))
        antes = os.getcwd()
        os.chdir(enlace)
        self.addCleanup(os.chdir, antes)
        rc, res = self._restore(self.ORIGEN)
        self._assert_rechazo(rc, res)


class TestCandadoDoble(unittest.TestCase):
    """T3 (D2): con el candado viejo de ~/.claude presente y NEB_DATA = ~/.claude escrita por otra ruta, `apply`
    toma una sola vez el mismo archivo."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        self.legacy = os.path.join(self.home, ".claude")
        self.candado_viejo = _archivo(os.path.join(self.legacy, ".neb-migrate.lock"), "")

    def _apply(self, neb_data):
        with _entorno.home_en_proceso(self.home, NEB_DATA=neb_data):
            self.assertEqual(neb_paths.data_dir(self.home), os.path.normpath(neb_data))
            return _correr(NM.apply, self.home)

    def _assert_corre(self, rc, res):
        self.assertNotIn(res.get("motivo"), ("migracion-en-curso", "candado-no-disponible"), res)
        self.assertEqual((rc, res.get("ok")), (0, True), res)
        self.assertTrue(os.path.isfile(self.candado_viejo))

    def test_critico_neb_data_en_claude_por_cada_alias(self):
        for variante, tipo, alias in alias_variants(self, self.legacy):
            with self.subTest(variante=variante, tipo=tipo):
                rc, res = self._apply(alias)
                if tipo == GRAFIA:
                    self._assert_corre(rc, res)
                else:
                    # NEB_DATA es un enlace a la carpeta de datos: ahí se escribiría a través de él.
                    self.assertEqual((rc, res.get("motivo")), (1, "candado-no-disponible"), res)

    def test_critico_neb_data_bajo_junction_a_carpeta_superior_corre(self):
        enlace = _junction_o_omitir(self, self.home, os.path.join(_carpeta(self), "j"))
        rc, res = self._apply(os.path.join(enlace, ".claude"))
        self._assert_corre(rc, res)

    def test_neb_data_en_otra_carpeta_corre(self):
        otra = os.path.join(self.home, "datos")
        rc, res = self._apply(otra)
        self._assert_corre(rc, res)
        self.assertTrue(os.path.isfile(os.path.join(otra, ".neb-migrate.lock")))

    def test_error_al_revisar_el_candado_viejo_sigue_sin_el(self):
        # D12 en el candado viejo: el OSError de la revisión tras abrir se trata como antes el de is_link, se sigue
        # sin él (una sesión 7.x tampoco lo toma) y se toma el nuevo.
        real = os.lstat
        llamadas = []

        def lstat(p, *args, **kwargs):
            if os.fspath(p) == self.candado_viejo and sys._getframe(1).f_code.co_name == "try_lock":
                llamadas.append(p)
                raise PermissionError(errno.EACCES, "sin permiso (simulado)", p)
            return real(p, *args, **kwargs)
        with _entorno.home_en_proceso(self.home):
            self.assertEqual(_guided.legacy_lock_path(_machine.Ctx(self.home)), self.candado_viejo)
            with mock.patch("os.lstat", new=lstat):
                held = NM._take_lock(self.home)
            try:
                self.assertTrue(llamadas, "no se llamó el lstat de samestat sobre el candado viejo")
                self.assertIsInstance(held, tuple, held)
                self.assertIsNone(held[0])
                self.assertIsInstance(held[1], int)
                self.assertNotEqual(held[1], -1)
            finally:
                NM._release(held)


# --------------------------------------------------------------------------- T4: bootstrap/set-neb-env.py

SET_NEB_ENV = os.path.join(REPO, "bootstrap", "set-neb-env.py")


def _cargar_por_ruta(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SNE = _cargar_por_ruta("set_neb_env_ident", SET_NEB_ENV)

# Sin BOM y con LF (Q4): el caso de BOM y CRLF va aparte.
SETTINGS_LF = b'{\n  "env": {\n    "OTRA": "1"\n  },\n  "model": "x"\n}\n'
SETTINGS_BOM_CRLF = b'\xef\xbb\xbf{\r\n  "env": {\r\n    "OTRA": "1"\r\n  },\r\n  "model": "x"\r\n}\r\n'


def _escribir(ruta, datos):
    with open(ruta, "wb") as fh:
        fh.write(datos)
    return ruta


def _leer(ruta):
    with open(ruta, "rb") as fh:
        return fh.read()


def _json_de(ruta):
    with open(ruta, encoding="utf-8-sig") as fh:
        return json.load(fh)


class TestSetNebEnv(unittest.TestCase):
    """T4 (D3): set-neb-env.py reescribe un settings.json existente por update_json (en su destino real, con el
    enlace intacto, conservando BOM y fin de línea) y crea uno ausente en su realpath."""

    PARES = ["NEB_WORKSPACE=C:/ws", "NEB_HOME=C:/neb"]

    def setUp(self):
        self.dir = _carpeta(self)
        self.settings = os.path.join(self.dir, "settings.json")

    def _main(self, settings):
        out, err = io.StringIO(), io.StringIO()
        argv = ["set-neb-env.py"] + self.PARES + ["--settings", settings]
        with mock.patch.object(sys, "argv", argv), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            try:
                SNE.main()
                rc = 0
            except SystemExit as e:
                rc = e.code
        return rc, out.getvalue() + err.getvalue()

    def _assert_claves(self, ruta, previas=True):
        data = _json_de(ruta)
        self.assertEqual(data["env"]["NEB_WORKSPACE"], "C:/ws")
        self.assertEqual(data["env"]["NEB_HOME"], "C:/neb")
        if previas:
            self.assertEqual((data["env"]["OTRA"], data["model"]), ("1", "x"), "el resto del settings se conserva")

    def _realpath_hacia(self, origen, destino):
        """Enlace simulado (Q4): os.path.realpath manda solo `origen` a `destino`; lo demás va a la función real."""
        real = os.path.realpath
        llamadas = []

        def realpath(p, *args, **kwargs):
            if os.path.normcase(os.path.abspath(os.fspath(p))) == os.path.normcase(os.path.abspath(origen)):
                llamadas.append(p)
                return destino
            return real(p, *args, **kwargs)
        return mock.patch("os.path.realpath", side_effect=realpath), llamadas

    def test_critico_enlace_simulado_escribe_en_el_destino_y_deja_el_enlace(self):
        destino = os.path.join(_carpeta(self), "settings.json")
        _escribir(self.settings, SETTINGS_LF)
        _escribir(destino, SETTINGS_LF)
        parche, llamadas = self._realpath_hacia(self.settings, destino)
        with parche:
            rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        self.assertEqual(_leer(self.settings), SETTINGS_LF, "el enlace (L) queda intacto")
        self._assert_claves(destino)
        self.assertNotIn(b"\r", _leer(destino), "el fin de línea del destino se conserva")
        self.assertTrue(llamadas, "el settings se resolvió con realpath")

    def test_critico_symlink_real_sigue_siendo_enlace(self):
        destino = _escribir(os.path.join(_carpeta(self), "settings.json"), SETTINGS_LF)
        try:
            os.symlink(destino, self.settings)
        except (OSError, NotImplementedError) as e:
            self.skipTest("symlink: sin privilegio de enlaces (%s %s)"
                          % (type(e).__name__, getattr(e, "winerror", None) or getattr(e, "errno", None)))
        rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        self.assertTrue(os.path.islink(self.settings), "el enlace no se reemplaza por un archivo regular")
        self._assert_claves(destino)

    def test_critico_cada_alias_de_la_carpeta_escribe_el_mismo_archivo(self):
        for variante, tipo, alias in alias_variants(self, self.dir):
            with self.subTest(variante=variante, tipo=tipo):
                _escribir(self.settings, SETTINGS_LF)
                rc, salida = self._main(os.path.join(alias, "settings.json"))
                self.assertEqual(rc, 0, salida)
                # grafía y enlace (junction a la carpeta): se escribe el mismo archivo. En el enlace es
                # conservación: os.replace sobre <junction>\settings.json no puede reemplazar la junction, así que
                # aquí no discrimina; el enlace al archivo lo cubren el enlace simulado (Q4) y el symlink real.
                self._assert_claves(self.settings)
                self.assertEqual(os.listdir(self.dir), ["settings.json"], "ni temporales ni otro archivo")

    def test_critico_ausente_se_crea(self):
        casos = {"carpeta existente": self.settings,
                 "carpeta ausente": os.path.join(self.dir, "nueva", ".claude", "settings.json")}
        for caso, ruta in casos.items():
            with self.subTest(caso=caso):
                rc, salida = self._main(ruta)
                self.assertEqual(rc, 0, salida)
                self._assert_claves(ruta, previas=False)

    def test_critico_ausente_se_crea_en_su_realpath(self):
        destino = os.path.join(_carpeta(self), "settings.json")
        parche, llamadas = self._realpath_hacia(self.settings, destino)
        with parche:
            rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        self.assertFalse(os.path.lexists(self.settings), "no se crea un archivo regular en lugar del enlace")
        self._assert_claves(destino, previas=False)
        self.assertTrue(llamadas)

    def test_sin_cambios_no_reescribe(self):
        datos = b'{\n  "env": {\n    "NEB_WORKSPACE": "C:/ws",\n    "NEB_HOME": "C:/neb"\n  }\n}\n'
        _escribir(self.settings, datos)
        pasado = 1000000000
        os.utime(self.settings, (pasado, pasado))
        rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        self.assertEqual(os.stat(self.settings).st_mtime, pasado, "no se reescribió")
        self.assertEqual(_leer(self.settings), datos)

    def test_carrera_otro_proceso_ya_dejo_los_valores(self):
        """Entre la lectura de main y la relectura de update_json, otro proceso deja los valores: no se escribe y
        la salida dice «ya correctos», no «actualizado»."""
        import autoupdate
        _escribir(self.settings, SETTINGS_LF)
        ajeno = b'{\n  "env": {\n    "NEB_WORKSPACE": "C:/ws",\n    "NEB_HOME": "C:/neb"\n  }\n}\n'
        pasado = 1000000000
        cargar = autoupdate._update_json

        def update_json_tras_la_carrera():
            real = cargar()

            def update_json(path, mutate):
                _escribir(self.settings, ajeno)
                os.utime(self.settings, (pasado, pasado))
                return real(path, mutate)
            return update_json
        with mock.patch.object(autoupdate, "_update_json", update_json_tras_la_carrera):
            rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        self.assertIn("valores ya correctos", salida)
        self.assertNotIn("actualizado", salida)
        self.assertEqual(_leer(self.settings), ajeno)
        self.assertEqual(os.stat(self.settings).st_mtime, pasado, "no se reescribió")
        self.assertEqual(os.listdir(self.dir), ["settings.json"])

    def test_ilegible_sale_con_1_intacto(self):
        for caso, datos in (("json roto", b'{"env": '), ("no es objeto", b"[]\n"), ("env no es objeto",
                                                                                   b'{"env": 3}\n')):
            with self.subTest(caso=caso):
                _escribir(self.settings, datos)
                rc, salida = self._main(self.settings)
                self.assertEqual(rc, 1, salida)
                self.assertEqual(_leer(self.settings), datos)
                self.assertEqual(os.listdir(self.dir), ["settings.json"])

    def test_motivo_de_update_json_sale_con_1(self):
        _escribir(self.settings, SETTINGS_LF)
        real = os.replace
        negadas = []

        def replace(src, dst, *args, **kwargs):
            if os.path.normcase(os.path.realpath(dst)) == os.path.normcase(os.path.realpath(self.settings)):
                negadas.append(dst)
                raise PermissionError(errno.EACCES, "denegado", dst)
            return real(src, dst, *args, **kwargs)
        with mock.patch("os.replace", side_effect=replace):
            rc, salida = self._main(self.settings)
        self.assertEqual(rc, 1, salida)
        self.assertTrue(negadas)
        self.assertEqual(_leer(self.settings), SETTINGS_LF)
        self.assertEqual(os.listdir(self.dir), ["settings.json"], "el temporal se borra")

    def test_error_fuera_del_try_de_update_json_sale_con_motivo(self):
        # mkstemp corre fuera del try de update_json (p. ej. un settings enlazado cuyo destino está en una carpeta
        # sin escritura): sale con 1 y el motivo, no con un traceback.
        _escribir(self.settings, SETTINGS_LF)
        real = tempfile.mkstemp
        negadas = []

        def mkstemp(*args, **kwargs):
            carpeta = kwargs.get("dir")
            if carpeta and os.path.normcase(os.path.realpath(carpeta)) == os.path.normcase(os.path.realpath(self.dir)):
                negadas.append(carpeta)
                raise PermissionError(errno.EACCES, "denegado", carpeta)
            return real(*args, **kwargs)
        out, err = io.StringIO(), io.StringIO()
        argv = ["set-neb-env.py"] + self.PARES + ["--settings", self.settings]
        with mock.patch("tempfile.mkstemp", side_effect=mkstemp), mock.patch.object(sys, "argv", argv), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            with self.assertRaises(SystemExit) as cm:
                SNE.main()
        self.assertTrue(negadas, "mkstemp se llamó en la carpeta del destino")
        self.assertEqual(cm.exception.code, 1, out.getvalue() + err.getvalue())
        self.assertIn("No se pudo escribir settings.json (", err.getvalue())
        self.assertIn("denegado", err.getvalue())
        self.assertEqual(_leer(self.settings), SETTINGS_LF)
        self.assertEqual(os.listdir(self.dir), ["settings.json"], "ningún temporal")

    def test_critico_bom_y_crlf_se_conservan(self):
        _escribir(self.settings, SETTINGS_BOM_CRLF)
        rc, salida = self._main(self.settings)
        self.assertEqual(rc, 0, salida)
        datos = _leer(self.settings)
        self.assertTrue(datos.startswith(b"\xef\xbb\xbf"), "el BOM se conserva")
        self.assertTrue(datos.endswith(b"\r\n"))
        self.assertNotIn(b"\n", datos.replace(b"\r\n", b""), "solo CRLF")
        self._assert_claves(self.settings)

    def test_docstring_no_promete_bak(self):
        self.assertNotIn(".bak", SNE.__doc__)


# --------------------------------------------------------------------------- T5: migrate-pendings-md y seed (D4)

MIG = _cargar_por_ruta("migrate_pendings_md_ident", os.path.join(REPO, "bootstrap", "migrate-pendings-md.py"))
SEED = _cargar_por_ruta("seed_pendings_taxonomy_ident", os.path.join(REPO, "bootstrap", "seed-pendings-taxonomy.py"))
LOGBOOK_SCHEMA = os.path.join(REPO, "hooks", "logbook-schema.sql")


class TestDbAliasSinMudar(unittest.TestCase):
    """T5 (D4): `--db` alias de la base por omisión con la base sin mudar (<datos>/neb.db no existe; también sin la
    carpeta de datos): la guarda se aplica igual que con la grafía canónica."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.legacy = _db_shared.legacy_db_path(self.home)
        with contextlib.redirect_stderr(io.StringIO()):
            _db_shared._connect(self.legacy, LOGBOOK_SCHEMA).close()
        self.data = neb_paths.data_dir(self.home)
        self.db = _db_shared.resolve_db_path(self.home)
        self.assertFalse(os.path.exists(self.data))
        self.esperado = _db_shared.unmoved_legacy(self.home)
        self.assertIsNotNone(self.esperado)
        self.mensaje = f"{self.esperado.detalle} Cómo: {self.esperado.accion}."
        self.src = _archivo(os.path.join(_carpeta(self), "pendings.md"), "# Pendientes\n")

    def _alias_de_la_base(self, con_carpeta):
        """(variante, tipo, --db) por cada alias de la carpeta de datos (o, sin ella, de su ancestro: el home)."""
        if con_carpeta:
            os.makedirs(self.data)
            base, resto = self.data, os.path.basename(self.db)
        else:
            base, resto = self.home, os.path.relpath(self.db, self.home)
        return [(v, t, os.path.join(a, resto)) for v, t, a in alias_variants(self, base)]

    def _limpiar(self, con_carpeta):
        """Lo que el código viejo crea al no ver el alias, para que cada subTest arranque igual."""
        if con_carpeta:
            for sufijo in ("", "-journal", "-wal", "-shm"):
                if os.path.exists(self.db + sufijo):
                    os.remove(self.db + sufijo)
        else:
            shutil.rmtree(self.data, True)

    def _prepare_por_cada_alias(self, con_carpeta):
        for variante, tipo, db in self._alias_de_la_base(con_carpeta):
            with self.subTest(variante=variante, tipo=tipo):
                self.addCleanup(self._limpiar, con_carpeta)
                # grafía, junction a la carpeta de datos o a su ancestro: es la base por omisión.
                with self.assertRaises(_db_shared.UnmovedDb) as cm:
                    MIG._prepare(db)
                self.assertEqual(cm.exception.motivo, "base-sin-mudar")
                with mock.patch("sys.stderr", new_callable=io.StringIO) as err, \
                        mock.patch("sys.stdout", new_callable=io.StringIO):
                    plan, counts = MIG.run(self.src, db, do_apply=True)
                self.assertIsNone(counts)
                self.assertIn(self.mensaje, err.getvalue())
                self.assertFalse(os.path.exists(self.db), "no crea <datos>/neb.db")
                self.assertEqual(os.path.isdir(self.data), con_carpeta)
                self._limpiar(con_carpeta)

    def test_critico_migrate_db_alias_con_la_carpeta_de_datos(self):
        self._prepare_por_cada_alias(True)

    def test_critico_migrate_db_alias_sin_la_carpeta_de_datos(self):
        self._prepare_por_cada_alias(False)

    def test_migrate_db_en_otra_carpeta_se_abre_tal_cual(self):
        otra = os.path.join(_carpeta(self), ".neb", "neb.db")
        os.makedirs(os.path.dirname(otra))
        with mock.patch("sys.stderr", new_callable=io.StringIO), \
                mock.patch("sys.stdout", new_callable=io.StringIO):
            MIG._prepare(otra)
            plan, counts = MIG.run(self.src, otra, do_apply=True)
        self.assertIsNotNone(counts)
        self.assertTrue(os.path.isfile(otra))
        self.assertFalse(os.path.exists(self.data))

    def _seed_por_cada_alias(self, con_carpeta):
        for variante, tipo, db in self._alias_de_la_base(con_carpeta):
            with self.subTest(variante=variante, tipo=tipo):
                with self.assertRaises(RuntimeError) as cm:
                    SEED.run(db, "catalogo.json", "dataset.json")
                self.assertEqual(str(cm.exception), self.mensaje)
                self.assertFalse(os.path.exists(self.db))

    def test_critico_seed_db_alias_con_la_carpeta_de_datos(self):
        self._seed_por_cada_alias(True)

    def test_critico_seed_db_alias_sin_la_carpeta_de_datos(self):
        self._seed_por_cada_alias(False)

    def test_seed_db_con_error_de_tipeo_no_existe(self):
        for caso, db in (("sin la carpeta de datos", os.path.join(self.data, "nebb.db")),
                         ("otra carpeta", os.path.join(self.home, "otra", "neb.db"))):
            with self.subTest(caso=caso):
                with self.assertRaises(RuntimeError) as cm:
                    SEED.run(db, "catalogo.json", "dataset.json")
                self.assertEqual(str(cm.exception), f"no existe la DB {db}")
                self.assertFalse(os.path.exists(db))


# --------------------------------------------------------------------------- T6: write_compas (D7)

import pendings  # noqa: E402

OBJETIVOS = [["Seguridad", 90, ["alpha"]]]
COMPAS_ORIGINAL = b"ORIGINAL\n"
IO_REPARSE_TAG_SYMLINK = 0xA000000C


class TestWriteCompas(unittest.TestCase):
    """T6 (D7): write_compas no escribe a través de un `compas.md` enlazado y escribe por temporal + os.replace;
    cli_write_compas responde JSON también ante un OSError."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, neb=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.data = neb_paths.data_dir(self.home)
        self.compas = neb_paths.compas_path(self.home)

    def _cli(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            pendings.cli_write_compas([json.dumps(OBJETIVOS)])
        return out.getvalue()

    def _assert_json_falso(self, salida):
        try:
            datos = json.loads(salida)
        except ValueError:
            self.fail(f"la salida no es JSON: {salida!r}")
        self.assertIs(datos.get("ok"), False, salida)
        self.assertTrue(datos.get("error"))

    def test_critico_compas_enlazado_simulado_se_rechaza(self):
        # Sin privilegio de enlaces (winerror 1314) el enlace se simula: lstat de compas.md dice symlink.
        _escribir(self.compas, COMPAS_ORIGINAL)
        parche, llamadas = _lstat_solo(self.compas, _stat_reparse(IO_REPARSE_TAG_SYMLINK))
        with parche:
            salida = self._cli()
        self._assert_json_falso(salida)
        self.assertTrue(llamadas, "se revisó compas.md")
        self.assertEqual(_leer(self.compas), COMPAS_ORIGINAL, "el destino queda intacto")
        self.assertEqual(sorted(os.listdir(self.data)), ["compas.md"], "no queda temporal")
        with parche:
            with self.assertRaises(ValueError):
                pendings.write_compas(self.home, OBJETIVOS)

    def test_critico_compas_symlink_real_se_rechaza(self):
        destino = _escribir(os.path.join(_carpeta(self), "compas-dotfiles.md"), COMPAS_ORIGINAL)
        try:
            os.symlink(destino, self.compas)
        except (OSError, NotImplementedError) as e:
            self.skipTest(f"symlink: sin privilegio de enlaces ({getattr(e, 'winerror', None) or e})")
        self._assert_json_falso(self._cli())
        self.assertTrue(os.path.islink(self.compas), "el enlace sigue")
        self.assertEqual(_leer(destino), COMPAS_ORIGINAL, "el destino queda intacto")

    def test_critico_permission_error_en_replace_responde_json(self):
        _escribir(self.compas, COMPAS_ORIGINAL)
        real = os.replace
        llamadas = []

        def replace(src, dst, *args, **kwargs):
            if os.fspath(dst) == self.compas:
                llamadas.append(src)
                raise PermissionError(errno.EACCES, "Acceso denegado", self.compas)
            return real(src, dst, *args, **kwargs)
        with mock.patch("os.replace", side_effect=replace):
            salida = self._cli()
        self._assert_json_falso(salida)
        self.assertTrue(llamadas, "escribe por os.replace")
        self.assertEqual(_leer(self.compas), COMPAS_ORIGINAL, "el destino queda intacto")
        self.assertEqual(sorted(os.listdir(self.data)), ["compas.md"], "el temporal se borra")

    def test_critico_residuo_de_otra_corrida_no_bloquea_ni_se_sigue(self):
        # Un temporal que dejó una corrida matada en duro (con el nombre que daba el pid, el mismo de este proceso),
        # suelto o enlazado a otro archivo: la escritura no falla, no escribe a través de él ni lo borra. El
        # hardlink se crea sin privilegio; el symlink, si la máquina lo da.
        residuo = f"{self.compas}.{os.getpid()}.tmp"
        for variante, enlazar in (("suelto", None), ("hardlink", os.link), ("symlink", os.symlink)):
            with self.subTest(variante=variante):
                _escribir(self.compas, COMPAS_ORIGINAL)
                victima = _escribir(os.path.join(_carpeta(self), "victima.md"), b"VICTIMA\n")
                try:
                    if enlazar is None:
                        _escribir(residuo, b"RESIDUO\n")
                    else:
                        enlazar(victima, residuo)
                except (OSError, NotImplementedError) as e:
                    self.skipTest(f"{variante}: no se pudo crear ({getattr(e, 'winerror', None) or e})")
                try:
                    salida = self._cli()
                    self.assertIn("compas.md escrito", salida)
                    self.assertIn(b"## Objetivo: Seguridad", _leer(self.compas))
                    self.assertEqual(_leer(victima), b"VICTIMA\n", "no se escribe a través del residuo")
                    self.assertTrue(os.path.lexists(residuo), "el residuo ajeno no se borra")
                    if enlazar is None:
                        self.assertEqual(_leer(residuo), b"RESIDUO\n")
                    else:
                        self.assertTrue(os.path.samefile(residuo, victima), "el residuo sigue enlazado")
                    self.assertEqual(sorted(os.listdir(self.data)), sorted(["compas.md", os.path.basename(residuo)]),
                                     "no queda otro temporal")
                finally:
                    if os.path.lexists(residuo):
                        os.remove(residuo)

    def test_fin_de_linea_sin_cambio(self):
        # El fin de línea es el que ya escribía open(path, "w"): os.linesep.
        pendings.write_compas(self.home, OBJETIVOS)
        datos = _leer(self.compas)
        fin = os.linesep.encode()
        self.assertIn(fin, datos)
        resto = datos.replace(fin, b"")
        self.assertNotIn(b"\n", resto)
        self.assertNotIn(b"\r", resto)
        self.assertIn("## Objetivo: Seguridad", datos.decode("utf-8"))
        self.assertEqual(sorted(os.listdir(self.data)), ["compas.md"], "no queda temporal")

    @unittest.skipUnless(os.name == "posix", "el modo POSIX solo se observa en POSIX")
    def test_modo_sin_cambio_posix(self):
        # mkstemp crea con 0600: un compas.md existente conserva su modo y uno nuevo queda con el de open("w").
        anterior = os.umask(0o022)
        self.addCleanup(os.umask, anterior)
        _escribir(self.compas, COMPAS_ORIGINAL)
        os.chmod(self.compas, 0o640)
        pendings.write_compas(self.home, OBJETIVOS)
        self.assertEqual(stat.S_IMODE(os.stat(self.compas).st_mode), 0o640, "conserva el modo del existente")
        os.remove(self.compas)
        pendings.write_compas(self.home, OBJETIVOS)
        self.assertEqual(stat.S_IMODE(os.stat(self.compas).st_mode), 0o644, "nuevo: 0666 menos la umask")

    def test_modo_sin_cambio_rama_posix_simulada(self):
        # En Windows el modo no se observa: con la rama POSIX forzada, el temporal toma el modo de compas.md
        # (copymode) si existe y, si no, 0666 menos la umask.
        anterior = os.umask(0o022)
        self.addCleanup(os.umask, anterior)
        efectiva = os.umask(0o022)          # Windows solo guarda el bit de escritura del dueño
        for existe in (True, False):
            with self.subTest(existe=existe):
                if existe:
                    _escribir(self.compas, COMPAS_ORIGINAL)
                elif os.path.exists(self.compas):
                    os.remove(self.compas)
                with mock.patch.object(pendings, "_POSIX", True), \
                        mock.patch("shutil.copymode", wraps=shutil.copymode) as copymode, \
                        mock.patch("os.chmod", wraps=os.chmod) as chmod:
                    pendings.write_compas(self.home, OBJETIVOS)
                if existe:
                    self.assertEqual(len(copymode.call_args_list), 1, "copia el modo del existente")
                    self.assertEqual(os.fspath(copymode.call_args[0][0]), self.compas)
                else:
                    self.assertEqual(len(chmod.call_args_list), 1, "pone el modo de open(\"w\")")
                    self.assertEqual(chmod.call_args[0][1], 0o666 & ~efectiva)
                    self.assertNotEqual(os.fspath(chmod.call_args[0][0]), self.compas, "sobre el temporal")
                self.assertEqual(sorted(os.listdir(self.data)), ["compas.md"], "no queda temporal")

    def test_critico_alias_de_la_carpeta_de_datos(self):
        # grafía: escribe el compas.md canónico; enlace a la carpeta de datos: rechazo, nada se escribe.
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                if os.path.exists(self.compas):
                    os.remove(self.compas)
                with _entorno.home_en_proceso(self.home, NEB_DATA=alias):
                    if tipo == GRAFIA:
                        escrito = pendings.write_compas(self.home, OBJETIVOS)
                        self.assertTrue(os.path.samefile(escrito, self.compas))
                        self.assertIn(b"## Objetivo: Seguridad", _leer(self.compas))
                    else:
                        self._assert_json_falso(self._cli())
                        self.assertFalse(os.path.exists(self.compas))
                self.assertEqual(sorted(os.listdir(self.data)), ["compas.md"] if tipo == GRAFIA else [])


# --------------------------------------------------------------------------- T6: carpeta de respaldos (D13)

class TestCarpetaRespaldos(unittest.TestCase):
    """T6 (D13): backup_dir y backups_dir usan neb-backups/ si la carpeta es, en disco, ~/.claude (is_legacy_dir)
    o se llama `.claude`; si no, backups/."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.legacy = os.path.join(self.home, ".claude")

    def _nombres(self, carpeta):
        """(backup_dir, backups_dir) con NEB_DATA = `carpeta`: el último componente de cada uno."""
        bd = _migrations.backup_dir(os.path.join(carpeta, neb_paths.DB_NAME))
        bsd = neb_paths.backups_dir(self.home, {"NEB_DATA": carpeta})
        return os.path.basename(bd), os.path.basename(bsd)

    def test_critico_neb_data_en_claude_por_cada_alias(self):
        self.assertEqual(self._nombres(self.legacy), ("neb-backups", "neb-backups"))
        for variante, tipo, alias in alias_variants(self, self.legacy):
            with self.subTest(variante=variante, tipo=tipo):
                # grafía: es ~/.claude. Enlace: el nombre sigue la identidad; rechazar la escritura a través del
                # enlace es de quien escribe (_private_dir, ensure_dir), no de esta regla.
                self.assertEqual(self._nombres(alias), ("neb-backups", "neb-backups"))

    def test_backups_dir_usa_su_home(self):
        # backups_dir decide con su `home` (el mismo de data_dir), no con el del proceso.
        otro = _entorno.home_temporal(self, claude=True)
        for variante, _tipo, alias in alias_variants(self, self.legacy):
            with self.subTest(variante=variante):
                with _entorno.home_en_proceso(otro):
                    self.assertEqual(os.path.basename(neb_paths.backups_dir(self.home, {"NEB_DATA": alias})),
                                     "neb-backups")

    def test_critico_ctx_con_db_bajo_claude_en_8_3(self):
        db = os.path.join(self.legacy, neb_paths.DB_NAME)
        con = sqlite3.connect(db)
        con.execute("CREATE TABLE t (x)")
        con.commit()
        con.close()
        # Sin nombre 8.3 en el volumen, alias_variants la deja como subTest omitido con su motivo y las demás
        # grafías (subst también da rojo sobre el código de partida) siguen corriendo.
        variantes = {v: a for v, t, a in alias_variants(self, self.legacy) if t == GRAFIA}
        for variante, alias in variantes.items():
            with self.subTest(variante=variante):
                ctx = _machine.Ctx(home=self.home, db_path=os.path.join(alias, neb_paths.DB_NAME))
                self.assertEqual(os.path.basename(ctx.backups_dir), "neb-backups")
                escrito = _migrations.take_backup(ctx.db_path, f"neb.prueba-{variante.replace('.', '')}.db")
                self.assertTrue(os.path.samefile(os.path.dirname(escrito), ctx.backups_dir),
                                "take_backup escribe en ctx.backups_dir")
                self.assertTrue(os.path.samefile(ctx.backups_dir, os.path.join(self.legacy, "neb-backups")))
        self.assertFalse(os.path.exists(os.path.join(self.legacy, "backups")), "~/.claude/backups no se toca")

    def test_critico_claude_como_junction_a_la_carpeta_de_neb_data(self):
        if not WINDOWS:
            self.skipTest("junction: no es Windows")
        os.rmdir(self.legacy)
        datos = os.path.join(_carpeta(self), "datos")
        os.makedirs(datos)
        import _winapi
        _winapi.CreateJunction(datos, self.legacy)
        self.addCleanup(_alias._quitar_enlace, self.legacy)
        self.assertEqual(self._nombres(datos), ("neb-backups", "neb-backups"))

    def test_db_en_otra_carpeta_claude(self):
        otra = os.path.join(_carpeta(self), ".claude")
        os.makedirs(otra)
        self.assertFalse(neb_paths.is_legacy_dir(otra, self.home))
        self.assertFalse(neb_paths.is_legacy_dir(otra))
        self.assertEqual(self._nombres(otra), ("neb-backups", "neb-backups"))

    def test_carpeta_de_datos_normal(self):
        self.assertEqual(os.path.basename(neb_paths.backups_dir(self.home)), "backups")
        self.assertEqual(os.path.basename(neb_paths.backups_dir(self.home, {})), "backups")
        normal = os.path.join(self.home, ".neb", neb_paths.DB_NAME)
        self.assertEqual(os.path.basename(_migrations.backup_dir(normal)), "backups")
        otra = os.path.join(_carpeta(self), "datos")
        self.assertEqual(self._nombres(otra), ("backups", "backups"))


# --------------------------------------------------------------------------- T6: mudanza (D11, Q7)

MIG800 = _cargar_por_ruta("migracion_8_0_0_ident", os.path.join(REPO, "migrations", "8.0.0.py"))
TEXTO_INDECIDIBLE = "no se pudo saber si el origen y el destino son el mismo archivo"
TEXTO_CONFLICTO = "otro contenido"


def _clave(ruta):
    return os.path.normcase(os.path.abspath(os.fspath(ruta)))


def _samefile_indecidible(src, dst):
    """Parche de os.path.samefile que lanza PermissionError solo para el par (src, dst), en cualquier orden; lo demás
    pasa a la función real. Anota cada llamada del par."""
    real = os.path.samefile
    par = frozenset((_clave(src), _clave(dst)))
    llamadas = []

    def samefile(a, b):
        if frozenset((_clave(a), _clave(b))) == par:
            llamadas.append((a, b))
            raise PermissionError(errno.EACCES, "Acceso denegado (simulado)", os.fspath(a))
        return real(a, b)
    return mock.patch("os.path.samefile", side_effect=samefile), llamadas


def _open_ilegible(ruta):
    """Parche de open que lanza PermissionError solo al abrir `ruta`; lo demás pasa al open real."""
    import builtins
    real = builtins.open
    llamadas = []

    def abrir(file, *args, **kwargs):
        if isinstance(file, (str, os.PathLike)) and _clave(file) == _clave(ruta):
            llamadas.append(file)
            raise PermissionError(errno.EACCES, "Acceso denegado (simulado)", os.fspath(file))
        return real(file, *args, **kwargs)
    return mock.patch("builtins.open", side_effect=abrir), llamadas


class _BaseMudanza(unittest.TestCase):
    """Home temporal con ~/.claude y la carpeta de datos, y el paso de 8.0.0 sobre pares armados a mano."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.legacy = os.path.join(self.home, ".claude")
        self.data = neb_paths.data_dir(self.home)
        self.ctx = types.SimpleNamespace(home=self.home, legacy_dir=self.legacy, data_dir=self.data,
                                         backups_dir=neb_paths.backups_dir(self.home))
        self.origen = os.path.join(self.legacy, "approved-plans")
        self.destino = os.path.join(self.data, "approved-plans")
        os.makedirs(self.origen)
        os.makedirs(self.destino)
        self.manifest = os.path.join(self.data, "manifest-prueba.json")

    def _manifiestos(self):
        carpeta = self.ctx.backups_dir
        if not os.path.isdir(carpeta):
            return []
        return sorted(os.path.join(carpeta, f) for f in os.listdir(carpeta) if f.startswith("manifest-"))

    def _aplicar(self, pares, newer_wins=False):
        return MIG800._apply_pairs(self.ctx, "mover-planes", pares, "planes aprobados", self.destino,
                                   newer_wins=newer_wins)

    def _par(self, nombre, origen, destino=None):
        src = _escribir(os.path.join(self.origen, nombre), origen)
        dst = os.path.join(self.destino, nombre)
        if destino is not None:
            _escribir(dst, destino)
        return src, dst

    def _assert_intacto(self, ruta, datos, *contexto):
        self.assertTrue(os.path.exists(ruta), ("el origen queda intacto",) + contexto)
        self.assertEqual(_leer(ruta), datos, contexto)

    def _assert_manual_indecidible(self, r, *origenes):
        self.assertEqual(r.get("estado"), "manual", r)
        self.assertIn(TEXTO_INDECIDIBLE, r["detalle"])
        for src in origenes:
            self.assertIn(src, r["detalle"])


class TestMudanzaIndecidibles(_BaseMudanza):
    """T6 (D11): si no se puede saber si origen y destino son el mismo archivo (samefile falla solo para ese par), la
    mudanza no quita el origen: lo lista en `indecidibles` (y en el manifiesto si se escribe uno) y el paso responde
    `manual` en cada corrida, también en mover-estado."""

    def test_critico_destino_mismo_archivo_por_grafia_no_quita_el_origen(self):
        src = _escribir(os.path.join(self.origen, "plan.md"), b"el unico ejemplar")
        for variante, tipo, alias in alias_variants(self, src):
            for newer_wins in (False, True):
                with self.subTest(variante=variante, tipo=tipo, newer_wins=newer_wins):
                    _escribir(src, b"el unico ejemplar")        # cada subTest arranca igual
                    shutil.rmtree(self.ctx.backups_dir, True)
                    parche, llamadas = _samefile_indecidible(src, alias)
                    for corrida in (1, 2):
                        llamadas.clear()                       # cada corrida cuenta solo sus consultas
                        with parche:
                            r = self._aplicar([(src, alias)], newer_wins)
                        if variante == "mayusculas":
                            # normcase iguala la grafía: same_path decide sin samefile y el par se omite, como hoy.
                            self.assertEqual(r.get("estado"), "sin-cambio", (corrida, r))
                        else:
                            # 8.3, subst, unc (y un enlace, si la máquina lo da): samefile no decide → indecidible.
                            self._assert_manual_indecidible(r, src)
                            self.assertNotIn(TEXTO_CONFLICTO, r["detalle"])
                            self.assertTrue(llamadas, "samefile se consultó para el par")
                        self._assert_intacto(src, b"el unico ejemplar", corrida)
                        self.assertEqual(self._manifiestos(), [], "ningún manifiesto")

    def test_critico_destino_distinto_mas_nuevo_en_mover_estado_no_quita_el_origen(self):
        os.makedirs(os.path.join(self.legacy, "preprocess-state"))
        src = _escribir(os.path.join(self.legacy, "preprocess-state", "s.json"), b"viejo")
        dst_dir = os.path.join(self.data, "state", "preprocess")
        os.makedirs(dst_dir)
        dst = _escribir(os.path.join(dst_dir, "s.json"), b"nuevo y distinto")
        os.utime(src, (1_000_000_000, 1_000_000_000))
        parche, llamadas = _samefile_indecidible(src, dst)
        for corrida in (1, 2):
            llamadas.clear()                                   # cada corrida cuenta solo sus consultas
            with parche:
                r = MIG800._mover_estado(self.ctx)
            self._assert_manual_indecidible(r, src)
            self.assertNotIn(TEXTO_CONFLICTO, r["detalle"])
            self.assertTrue(llamadas)
            self._assert_intacto(src, b"viejo", corrida)
            self.assertEqual(_leer(dst), b"nuevo y distinto")
            self.assertEqual(self._manifiestos(), [], "ningún manifiesto")

    def test_critico_plan_moves_lista_indecidibles_antes_de_comparar(self):
        for newer_wins in (False, True):
            with self.subTest(newer_wins=newer_wins):
                src, dst = self._par(f"p{int(newer_wins)}.md", b"aaa", b"aaa")
                parche, _llamadas = _samefile_indecidible(src, dst)
                with parche:
                    p = _relocate.plan_moves([(src, dst)], newer_wins)
                self.assertEqual([r["origen"] for r in p["indecidibles"]], [src])
                self.assertEqual((p["iguales"], p["descartar"], p["reemplazar"], p["conflictos"], p["mover"]),
                                 ([], [], [], [], []))

    def test_critico_apply_moves_repite_la_comprobacion_antes_de_borrar(self):
        # El plan se hizo cuando samefile sí decidía (iguales, reemplazar, descartar); al borrar ya no decide: no se
        # borra (reemplazar también borra el origen: os.replace o, entre volúmenes, copia y os.remove).
        for lista, newer_wins in (("iguales", False), ("reemplazar", True), ("descartar", True)):
            with self.subTest(lista=lista):
                src, dst = self._par(f"{lista}.md", b"mismo", b"mismo")
                row = {"origen": src, "destino": dst, "bytes": 5}
                plan = {"mover": [], "iguales": [], "conflictos": [], "reemplazar": [], "descartar": [],
                        "indecidibles": []}
                plan[lista] = [row]
                parche, llamadas = _samefile_indecidible(src, dst)
                manifest = os.path.join(self.data, f"manifest-{lista}.json")
                with mock.patch.object(_relocate, "plan_moves", return_value=plan), parche:
                    res = _relocate.apply_moves([(src, dst)], manifest, "8.0.0:prueba", self.data,
                                                newer_wins=newer_wins)
                self.assertTrue(llamadas)
                self._assert_intacto(src, b"mismo", lista)
                self.assertEqual([r["origen"] for r in res["indecidibles"]], [src])
                self.assertEqual((res["iguales"], res["reemplazados"], res["descartados"]), ([], [], []))
                self.assertEqual(_leer(dst), b"mismo")
                with open(manifest, encoding="utf-8") as fh:
                    self.assertEqual([r["origen"] for r in json.load(fh)["indecidibles"]], [src])

    def test_critico_retorno_temprano_trae_indecidibles(self):
        src, dst = self._par("solo.md", b"a", b"b")
        parche, _llamadas = _samefile_indecidible(src, dst)
        with parche:
            res = _relocate.apply_moves([(src, dst)], self.manifest, "8.0.0:prueba", self.data)
        self.assertIsNone(res["manifiesto"])
        self.assertFalse(os.path.exists(self.manifest))
        self.assertEqual([r["origen"] for r in res["indecidibles"]], [src])
        self.assertEqual(res["conflictos"], [])

    def test_critico_indecidible_y_fila_movible(self):
        ind, ind_dst = self._par("ind.md", b"a", b"b")
        mov, mov_dst = self._par("mov.md", b"se muda")
        parche, _llamadas = _samefile_indecidible(ind, ind_dst)
        with parche:
            r = self._aplicar([(ind, ind_dst), (mov, mov_dst)])
        self._assert_manual_indecidible(r, ind)
        self.assertEqual(_leer(mov_dst), b"se muda", "la fila movible se muda")
        self.assertFalse(os.path.exists(mov))
        self.assertEqual((_leer(ind), _leer(ind_dst)), (b"a", b"b"))
        manifiestos = self._manifiestos()
        self.assertEqual(len(manifiestos), 1)
        self.assertEqual(r["respaldo"], manifiestos[0])
        with open(manifiestos[0], encoding="utf-8") as fh:
            m = json.load(fh)
        self.assertEqual(m["estado"], "hecho")
        self.assertEqual([x["origen"] for x in m["indecidibles"]], [ind])

    def test_critico_indecidible_y_fallo(self):
        ind, ind_dst = self._par("ind.md", b"a", b"b")
        mov, mov_dst = self._par("mov.md", b"no se puede mover")
        parche, _llamadas = _samefile_indecidible(ind, ind_dst)
        with parche, mock.patch.object(_relocate, "_move_one", side_effect=OSError(errno.EIO, "falla simulada")):
            r = self._aplicar([(ind, ind_dst), (mov, mov_dst)])
        self.assertEqual(r.get("estado"), "fallo", r)
        self.assertIn(mov, r["detalle"])
        self.assertIn(ind, r["detalle"])
        self.assertIn(TEXTO_INDECIDIBLE, r["detalle"])
        self.assertEqual(_leer(ind), b"a")

    def test_critico_conflicto_e_indecidible_en_un_solo_manual(self):
        ind, ind_dst = self._par("ind.md", b"a", b"b")
        conf, _conf_dst = self._par("conf.md", b"c", b"otro")
        parche, _llamadas = _samefile_indecidible(ind, ind_dst)
        with parche:
            r = self._aplicar([(ind, ind_dst), (conf, _conf_dst)])
        self._assert_manual_indecidible(r, ind)
        self.assertIn(conf, r["detalle"])
        self.assertIn(TEXTO_CONFLICTO, r["detalle"])
        self.assertIsNone(r.get("respaldo"))
        self.assertEqual((_leer(ind), _leer(conf)), (b"a", b"c"))

    def test_fila_normal_se_sigue_mudando(self):
        mov, mov_dst = self._par("mov.md", b"se muda")
        r = self._aplicar([(mov, mov_dst)])
        self.assertNotIn("estado", r)
        self.assertEqual(_leer(mov_dst), b"se muda")
        self.assertFalse(os.path.exists(mov))
        p = _relocate.plan_moves([(self._par("otro.md", b"x")[0], os.path.join(self.destino, "otro.md"))])
        self.assertEqual((len(p["mover"]), p["indecidibles"]), (1, []))


class TestMudanzaQ7(_BaseMudanza):
    """T6 (Q7): un destino que es un reparse point sin ser enlace se compara por contenido; un destino que no se
    puede leer es conflicto antes de mirar newer_wins."""

    def test_critico_reparse_que_no_es_enlace_identico_es_iguales(self):
        src, dst = self._par("nube.md", b"igual", b"igual")
        parche, llamadas = _lstat_solo(dst, _stat_reparse(REPARSE_NO_ENLACE))
        with parche:
            p = _relocate.plan_moves([(src, dst)])
            self.assertEqual([r["origen"] for r in p["iguales"]], [src], p)
            res = _relocate.apply_moves([(src, dst)], self.manifest, "8.0.0:prueba", self.data)
        self.assertTrue(llamadas, "se revisó el destino")
        self.assertEqual([r["origen"] for r in res["iguales"]], [src])
        self.assertFalse(os.path.exists(src), "idéntico: se quita el origen")
        self.assertEqual(_leer(dst), b"igual")

    def test_critico_reparse_que_no_es_enlace_distinto_es_conflicto(self):
        src, dst = self._par("nube.md", b"del origen", b"del destino")
        parche, llamadas = _lstat_solo(dst, _stat_reparse(REPARSE_NO_ENLACE))
        with parche:
            p = _relocate.plan_moves([(src, dst)])
            r = self._aplicar([(src, dst)])
        self.assertTrue(llamadas)
        self.assertEqual([x["origen"] for x in p["conflictos"]], [src], p)
        self.assertEqual(r.get("estado"), "manual", r)
        self.assertIn(TEXTO_CONFLICTO, r["detalle"])
        self.assertEqual((_leer(src), _leer(dst)), (b"del origen", b"del destino"))

    def test_critico_destino_ilegible_mas_nuevo_es_conflicto_con_newer_wins(self):
        os.makedirs(os.path.join(self.legacy, "preprocess-state"))
        src = _escribir(os.path.join(self.legacy, "preprocess-state", "s.json"), b"viejo")
        dst_dir = os.path.join(self.data, "state", "preprocess")
        os.makedirs(dst_dir)
        dst = os.path.join(dst_dir, "s.json")
        # Mismo tamaño y otro tamaño: un archivo de nube sin conexión da su tamaño por stat pero no se abre; el
        # tamaño distinto no basta para llamarlo «distinto» sin haberlo leído.
        for datos in (b"nuevo", b"nuevo y mas largo"):
            with self.subTest(bytes_destino=len(datos)):
                _escribir(dst, datos)
                os.utime(src, (1_000_000_000, 1_000_000_000))
                parche, llamadas = _open_ilegible(dst)
                with parche:
                    p = _relocate.plan_moves([(src, dst)], newer_wins=True)
                    r = MIG800._mover_estado(self.ctx)
                self.assertTrue(llamadas, "se intentó leer el destino")
                self.assertEqual([x["origen"] for x in p["conflictos"]], [src], p)
                self.assertEqual(p["descartar"], [], p)
                self.assertEqual(r.get("estado"), "manual", r)
                self.assertIn(src, r["detalle"])
                self._assert_intacto(src, b"viejo")
                self.assertEqual(_leer(dst), datos)

    def test_same_content_distingue_ilegible_de_distinto(self):
        src, dst = self._par("x.md", b"abc", b"abd")
        self.assertIs(_relocate.same_content(src, dst), False)
        _escribir(dst, b"abcd")
        self.assertIs(_relocate.same_content(src, dst), False, "otro tamaño y legible: distinto")
        _escribir(dst, b"abc")
        self.assertIs(_relocate.same_content(src, dst), True)
        for datos in (b"abc", b"otro tamano"):
            with self.subTest(bytes_destino=len(datos)):
                _escribir(dst, datos)
                parche, _llamadas = _open_ilegible(dst)
                with parche:
                    self.assertIsNone(_relocate.same_content(src, dst))


# --------------------------------------------------------------------------- sitios latentes (PD-1061): D5, D6

def _enlace_a_carpeta(test_case, destino, enlace):
    """Junction (Windows) o symlink a la carpeta `destino`; la prueba se omite si la máquina no da ninguno."""
    if WINDOWS:
        return _junction_o_omitir(test_case, destino, enlace)
    try:
        os.symlink(destino, enlace, target_is_directory=True)
    except (OSError, NotImplementedError) as e:
        test_case.skipTest(f"sin privilegio de enlaces: {e}")
    test_case.addCleanup(_alias._quitar_enlace, enlace)
    return enlace


class TestPodaRespaldosDePaso(unittest.TestCase):
    """L2 (D5): _migrations.prune_backups conserva `keep_path` nombrado por cualquier alias y, si no puede saber si
    un respaldo es el que se conserva, no lo borra."""

    PATRON = "neb.pre-paso-2.*.db"
    KEEP = "neb.pre-paso-2.20250102T000000Z.db"
    OTRO = "neb.pre-paso-2.20240101T000000Z.db"

    def setUp(self):
        self.home = _entorno.home_temporal(self, neb=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        self.db = os.path.join(self.home, ".neb", "neb.db")
        self.backups = _migrations.backup_dir(self.db)
        os.makedirs(self.backups)
        self.keep = os.path.join(self.backups, self.KEEP)
        self.otro = os.path.join(self.backups, self.OTRO)

    def _sembrar(self):
        for ruta in (self.keep, self.otro, self.otro + "-journal"):
            _archivo(ruta)

    def _assert_podado(self, *contexto):
        self.assertTrue(os.path.isfile(self.keep), ("el respaldo que se conserva sigue",) + contexto)
        self.assertFalse(os.path.exists(self.otro), contexto)
        self.assertFalse(os.path.exists(self.otro + "-journal"), contexto)

    def test_critico_keep_por_cada_alias_de_la_carpeta(self):
        for variante, tipo, alias in alias_variants(self, self.backups):
            with self.subTest(variante=variante, tipo=tipo):
                self._sembrar()
                _migrations.prune_backups(self.db, self.PATRON, os.path.join(alias, self.KEEP))
                # grafía y enlace: `keep_path` nombra, por otra ruta, el archivo que la poda encuentra en la carpeta
                # de respaldos; sigue. La poda recorre la carpeta canónica: nada se borra a través del enlace.
                self._assert_podado(variante)

    def test_critico_keep_por_cada_alias_del_archivo(self):
        self._sembrar()
        for variante, tipo, alias in alias_variants(self, self.keep):
            with self.subTest(variante=variante, tipo=tipo):
                self._sembrar()
                _migrations.prune_backups(self.db, self.PATRON, alias)
                self._assert_podado(variante)          # los dos tipos: el mismo archivo por otra ruta

    def test_critico_si_no_se_sabe_no_se_borra(self):
        self._sembrar()
        parche, llamadas = _samefile_indecidible(self.otro, self.keep)
        with parche:
            _migrations.prune_backups(self.db, self.PATRON, self.keep)
        self.assertTrue(llamadas, "se consultó samefile para el par")
        self.assertTrue(os.path.isfile(self.otro), "indecidible: no se borra")
        self.assertTrue(os.path.isfile(self.keep))
        # Un `keep_path` que no existe tampoco se puede comparar: no se borra nada.
        _migrations.prune_backups(self.db, self.PATRON, os.path.join(self.backups, "falta.db"))
        self.assertTrue(os.path.isfile(self.otro))

    def test_sin_keep_poda_todo_el_patron(self):
        self._sembrar()
        ajeno = _archivo(os.path.join(self.backups, "neb.pre-paso-3.20240101T000000Z.db"))
        _migrations.prune_backups(self.db, self.PATRON, None)
        self.assertEqual(sorted(os.listdir(self.backups)), [os.path.basename(ajeno)])


class TestPodaCarpetasVacias(unittest.TestCase):
    """L3 (D6): _relocate._prune_empty_dirs nunca borra una carpeta de `keep`, nombrada por cualquier alias, ni entra
    a un enlace."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        self.legacy = os.path.join(self.home, ".claude")

    def _sembrar(self):
        os.makedirs(os.path.join(self.legacy, "approved-plans", "sub"), exist_ok=True)
        os.makedirs(os.path.join(self.legacy, "research"), exist_ok=True)

    def _assert_podado(self, *contexto):
        self.assertTrue(os.path.isdir(self.legacy), ("la carpeta que se conserva sigue aunque quede vacía",) + contexto)
        self.assertEqual(os.listdir(self.legacy), [], contexto)

    def test_critico_keep_por_cada_alias(self):
        for variante, tipo, alias in alias_variants(self, self.legacy):
            with self.subTest(variante=variante, tipo=tipo):
                self._sembrar()
                _relocate._prune_empty_dirs((self.legacy,), (alias,))
                # grafía y enlace: `keep` nombra, por otra ruta, la carpeta que el recorrido encuentra; sigue y las
                # demás vacías se quitan. El recorrido parte de la ruta canónica, no del enlace.
                self._assert_podado(variante)

    def test_critico_el_recorrido_no_entra_a_un_enlace(self):
        self._sembrar()
        afuera = _carpeta(self)
        os.makedirs(os.path.join(afuera, "vacia"))
        enlace = _enlace_a_carpeta(self, afuera, os.path.join(self.legacy, "enlace"))
        _relocate._prune_empty_dirs((self.legacy,), (self.legacy,))
        self.assertTrue(os.path.isdir(os.path.join(afuera, "vacia")), "no se poda a través del enlace")
        self.assertEqual(os.listdir(self.legacy), ["enlace"])
        self.assertTrue(neb_paths.is_link(enlace), "el enlace sigue")

    def test_critico_si_no_se_sabe_no_se_borra(self):
        self._sembrar()
        vacia = os.path.join(self.legacy, "research")
        parche, llamadas = _samefile_indecidible(vacia, self.legacy)
        with parche:
            _relocate._prune_empty_dirs((self.legacy,), (self.legacy,))
        self.assertTrue(llamadas, "se consultó samefile para el par")
        self.assertTrue(os.path.isdir(vacia), "indecidible: no se borra")
        self.assertFalse(os.path.exists(os.path.join(self.legacy, "approved-plans")), "las demás vacías se quitan")

    def test_sin_keep_poda_tambien_la_raiz(self):
        self._sembrar()
        raiz = os.path.join(self.legacy, "approved-plans")
        _relocate._prune_empty_dirs((raiz,), ())
        self.assertFalse(os.path.exists(raiz))
        self.assertTrue(os.path.isdir(os.path.join(self.legacy, "research")), "fuera de las raíces no se toca")


# --------------------------------------------------------------------------- sitios latentes (PD-1061): D8, D9

import subprocess  # noqa: E402
import wave  # noqa: E402

import approved_plan  # noqa: E402
import notify_sound  # noqa: E402


def _error_de_red(ruta="x"):
    error = FileNotFoundError(errno.ENOENT, "ruta de red inalcanzable (simulado)", ruta, 53)
    if not hasattr(error, "winerror"):                       # fuera de Windows el cuarto argumento no lo fija
        error.winerror = 53
    return error


def _stat_solo(ruta, error):
    """Parche de os.stat que lanza `error` solo para `ruta` (por grafía); lo demás pasa al os.stat real. Anota
    cada llamada con esa ruta."""
    real = os.stat
    clave = _clave(ruta)
    llamadas = []

    def stat_(p, *args, **kwargs):
        if isinstance(p, (str, os.PathLike)) and _clave(p) == clave:
            llamadas.append(p)
            raise error
        return real(p, *args, **kwargs)
    return mock.patch("os.stat", side_effect=stat_), llamadas


def _vaciar(carpeta):
    for nombre in os.listdir(carpeta):
        ruta = os.path.join(carpeta, nombre)
        if os.path.isdir(ruta) and not neb_paths.is_link(ruta):
            shutil.rmtree(ruta)
        else:
            os.remove(ruta)


class TestRelativeWithin(unittest.TestCase):
    """L5: neb_paths.relative_within(path, root) → (ancestro de `path` que es `root` en disco, tramo) o None."""

    def setUp(self):
        self.base = _carpeta(self)
        self.root = os.path.join(self.base, "raiz")
        os.makedirs(os.path.join(self.root, "a", "b"))
        self.dentro = os.path.join(self.root, "a", "b")
        self.tramo = os.path.join("a", "b")
        self.otra = _carpeta(self)

    def test_critico_raiz_por_cada_alias(self):
        for variante, tipo, alias in alias_variants(self, self.root):
            with self.subTest(variante=variante, tipo=tipo):
                # Los dos tipos: devuelve el ancestro de `path`, tal como está escrito, que es la raíz en disco.
                # Que la raíz o ese ancestro sean un enlace lo rechaza quien escribe (ensure_dir, ensure_within).
                escrito = os.path.abspath(alias)
                self.assertEqual(neb_paths.relative_within(self.dentro, alias), (self.root, self.tramo))
                self.assertEqual(neb_paths.relative_within(os.path.join(alias, "a", "b"), self.root),
                                 (escrito, self.tramo))
                self.assertEqual(neb_paths.relative_within(os.path.join(alias, "falta", "x"), self.root),
                                 (escrito, os.path.join("falta", "x")))
                self.assertEqual(neb_paths.relative_within(alias, self.root), (escrito, ""))
        self.assertFalse(os.path.exists(os.path.join(self.root, "falta")), "solo lee")

    def test_misma_carpeta_y_fuera(self):
        self.assertEqual(neb_paths.relative_within(self.root, self.root), (self.root, ""))
        self.assertEqual(neb_paths.relative_within(self.root + os.sep, self.root), (self.root, ""))
        self.assertIsNone(neb_paths.relative_within(os.path.join(self.otra, "x"), self.root))
        self.assertIsNone(neb_paths.relative_within(self.base, self.root), "la carpeta superior no está dentro")
        # Un nombre que empieza igual no está dentro (lo que `startswith` daría por bueno).
        self.assertIsNone(neb_paths.relative_within(self.root + "2", self.root))
        os.makedirs(self.root + "2")
        self.assertIsNone(neb_paths.relative_within(os.path.join(self.root + "2", "x"), self.root))
        for variante, _tipo, alias in alias_variants(self, self.otra):
            with self.subTest(variante=variante):
                self.assertIsNone(neb_paths.relative_within(os.path.join(alias, "x"), self.root))

    def test_critico_raiz_inexistente_decide_same_path(self):
        falta = os.path.join(self.base, "falta")
        with mock.patch.object(neb_paths, "same_path", wraps=neb_paths.same_path) as espia:
            self.assertEqual(neb_paths.relative_within(os.path.join(falta, "x", "y"), falta),
                             (falta, os.path.join("x", "y")))
        self.assertTrue(espia.called)
        self.assertEqual(neb_paths.relative_within(falta, falta), (falta, ""))
        self.assertIsNone(neb_paths.relative_within(os.path.join(self.base, "otra", "x"), falta))
        for variante, _tipo, alias in alias_variants(self, self.base):
            with self.subTest(variante=variante):
                # La carpeta que contendrá a la raíz, por otra ruta: la raíz por crear es la misma.
                self.assertEqual(neb_paths.relative_within(os.path.join(alias, "falta", "x"), falta),
                                 (os.path.join(os.path.abspath(alias), "falta"), "x"))
        self.assertFalse(os.path.exists(falta), "solo lee")

    def test_critico_error_de_red_decide_por_grafia_con_una_sola_llamada(self):
        casos = [(os.path.join(self.otra, "x"), None), (self.dentro, (self.root, self.tramo))]
        if os.path.normcase("A") == os.path.normcase("a"):
            otras = self.root.swapcase()                     # la grafía que normcase iguala también cuenta
            casos.append((os.path.join(otras, "a"), (os.path.abspath(otras), "a")))
        for path, esperado in casos:
            with self.subTest(path=path):
                with mock.patch("os.stat", side_effect=_error_de_red()) as st, \
                        mock.patch("os.path.samefile", wraps=os.path.samefile) as samefile:
                    self.assertEqual(neb_paths.relative_within(path, self.root), esperado)
                self.assertEqual(st.call_count, 1, st.call_args_list)
                self.assertEqual(samefile.call_count, 0)

    def test_critico_raiz_ilegible_bajo_la_misma_grafia_da_el_par(self):
        parche, llamadas = _stat_solo(self.root, PermissionError(errno.EACCES, "sin permiso (simulado)", self.root))
        with parche:
            self.assertEqual(neb_paths.relative_within(self.dentro, self.root), (self.root, self.tramo))
            self.assertIsNone(neb_paths.relative_within(os.path.join(self.otra, "x"), self.root))
        self.assertEqual(len(llamadas), 2, "una lectura de la raíz por consulta")

    def test_ancestro_ilegible_decide_por_grafia(self):
        intermedio = os.path.join(self.root, "a")
        error = PermissionError(errno.EACCES, "sin permiso (simulado)", intermedio)
        parche, llamadas = _stat_solo(intermedio, error)
        with parche:
            self.assertEqual(neb_paths.relative_within(self.dentro, self.root), (self.root, self.tramo))
        self.assertTrue(llamadas)
        # Con la raíz por otra grafía, la grafía no la reconoce: fuera de la raíz (el límite declarado).
        otras = [(v, r) for v, t, r in alias_variants(self, self.root)
                 if t == GRAFIA and os.path.normcase(r) != os.path.normcase(self.root)]
        if not otras:
            self.skipTest("ninguna variante de grafía distinta en esta máquina")
        for variante, alias in otras:
            with self.subTest(variante=variante):
                parche, llamadas = _stat_solo(intermedio, error)
                with parche:
                    self.assertIsNone(neb_paths.relative_within(self.dentro, alias))
                self.assertTrue(llamadas)

    @unittest.skipUnless(os.name == "nt", "raíz de recurso UNC: solo Windows")
    def test_raiz_de_recurso_unc_ilegible_decide_por_grafia(self):
        # \\srv\share (sin barra final) contra el ancestro \\srv\share\ que da dirname: la misma raíz.
        with mock.patch("os.stat", side_effect=PermissionError(errno.EACCES, "sin permiso (simulado)")):
            self.assertEqual(neb_paths.relative_within(r"\\srv\share\a\b", r"\\srv\share"),
                             ("\\\\srv\\share\\", os.path.join("a", "b")))
            self.assertEqual(neb_paths.relative_within(r"\\srv\share", "\\\\srv\\share\\"), (r"\\srv\share", ""))
            self.assertIsNone(neb_paths.relative_within(r"\\srv\otro\a", r"\\srv\share"))

    def test_nul_no_levanta(self):
        self.assertIsNone(neb_paths.relative_within(os.path.join(self.root, "a\0b"), self.otra))
        self.assertIsNone(neb_paths.relative_within(self.dentro, "raiz\0"))
        self.assertEqual(neb_paths.relative_within(os.path.join(self.root, "a\0b"), self.root),
                         (self.root, "a\0b"))


class TestEnsureDirConRaiz(unittest.TestCase):
    """L4 (D8): neb_paths.ensure_dir(path, root=...) decide «dentro de root» por identidad y revisa `root`, el
    ancestro de `path` que es `root` en disco y cada nivel de ahí a `path`."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, neb=True)
        self.data = os.path.join(self.home, ".neb")
        self.afuera = _carpeta(self)                         # destino de los enlaces: aquí no debe escribirse nada

    def _assert_rechazo(self, path, root, *contexto):
        with self.assertRaises(ValueError, msg=contexto):
            neb_paths.ensure_dir(path, root=root)
        self.assertEqual(os.listdir(self.afuera), [], ("nada escrito a través del enlace",) + contexto)

    def test_critico_subcarpeta_enlazada_con_la_raiz_por_cada_alias(self):
        _enlace_a_carpeta(self, self.afuera, os.path.join(self.data, "sub"))
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                _vaciar(self.afuera)
                # Los dos tipos, rechazo: bajo la raíz hay una subcarpeta enlazada (y en `enlace`, además, la raíz
                # está escrita como un enlace a la carpeta de datos).
                self._assert_rechazo(os.path.join(self.data, "sub", "x"), alias, variante, "path canónico")
                self._assert_rechazo(os.path.join(alias, "sub", "x"), alias, variante, "path bajo el alias")

    def test_critico_path_bajo_un_enlace_a_la_raiz_se_rechaza(self):
        enlace = _enlace_a_carpeta(self, self.data, os.path.join(_carpeta(self), "j"))
        with self.assertRaises(ValueError):
            neb_paths.ensure_dir(os.path.join(enlace, "approved-plans"), root=self.data)
        self.assertEqual(os.listdir(self.data), [], "nada creado a través del enlace a la raíz")
        _enlace_a_carpeta(self, self.data, os.path.join(self.data, "bucle"))
        with self.assertRaises(ValueError):
            neb_paths.ensure_dir(os.path.join(self.data, "bucle", "x"), root=self.data)
        self.assertEqual(os.listdir(self.data), ["bucle"])

    def test_critico_raiz_por_cada_alias_sin_enlaces_debajo(self):
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                nombre = "n-" + variante.replace(".", "")
                if tipo == GRAFIA:
                    # La misma carpeta de datos por otra grafía: se crea bajo ella, venga `path` como venga.
                    neb_paths.ensure_dir(os.path.join(self.data, nombre, "x"), root=alias)
                    neb_paths.ensure_dir(os.path.join(alias, nombre, "y"), root=alias)
                    self.assertEqual(sorted(os.listdir(os.path.join(self.data, nombre))), ["x", "y"])
                else:
                    # La raíz escrita como un enlace a la carpeta de datos: a través de él se escribiría.
                    for path in (os.path.join(alias, nombre, "x"), os.path.join(self.data, nombre, "x")):
                        with self.assertRaises(ValueError):
                            neb_paths.ensure_dir(path, root=alias)
                    self.assertFalse(os.path.exists(os.path.join(self.data, nombre)))

    def test_critico_raiz_bajo_un_enlace_que_es_carpeta_superior_se_acepta(self):
        enlace = _enlace_a_carpeta(self, self.home, os.path.join(_carpeta(self), "j"))
        root = os.path.join(enlace, ".neb")
        neb_paths.ensure_dir(os.path.join(root, "approved-plans"), root=root)
        self.assertTrue(os.path.isdir(os.path.join(self.data, "approved-plans")))

    def test_raiz_inexistente_se_crea(self):
        root = os.path.join(self.home, "nueva")
        neb_paths.ensure_dir(os.path.join(root, "a", "b"), root=root)
        self.assertTrue(os.path.isdir(os.path.join(root, "a", "b")))

    def test_raiz_que_es_un_enlace_colgante_se_rechaza(self):
        destino = os.path.join(_carpeta(self), "destino")
        os.makedirs(destino)
        root = _enlace_a_carpeta(self, destino, os.path.join(self.home, "datos"))
        os.rmdir(destino)
        with self.assertRaises(ValueError):
            neb_paths.ensure_dir(os.path.join(root, "sub"), root=root)
        self.assertFalse(os.path.exists(destino), "nada creado en el destino del enlace")

    def test_critico_raiz_con_separador_final_que_es_enlace_se_rechaza(self):
        enlace = _enlace_a_carpeta(self, self.data, os.path.join(_carpeta(self), "j"))
        real = os.lstat
        seps = tuple(s for s in (os.sep, os.altsep) if s)

        def lstat_posix(p, *args, **kwargs):
            # En POSIX, lstat de «enlace/» sigue el enlace (en Windows no): se simula para correr en las dos.
            if isinstance(p, str) and p.endswith(seps) and len(p.rstrip("".join(seps))) > 2:
                return os.stat(p, *args, **kwargs)
            return real(p, *args, **kwargs)
        for nota, simular in (("lstat real", False), ("lstat de POSIX", True)):
            with self.subTest(nota), mock.patch("os.lstat", side_effect=lstat_posix if simular else real):
                with self.assertRaises(ValueError):
                    neb_paths.ensure_dir(os.path.join(self.data, "x"), root=enlace + os.sep)
                with self.assertRaises(ValueError):
                    _relocate.ensure_within(os.path.join(self.data, "y"), enlace + os.sep)
                self.assertEqual(os.listdir(self.data), [])

    def test_raiz_que_no_es_ancestro_solo_revisa_path(self):
        neb_paths.ensure_dir(os.path.join(self.home, "otra", "sub"), root=self.data)
        self.assertTrue(os.path.isdir(os.path.join(self.home, "otra", "sub")))

    def test_import_de_neb_paths_no_carga_relocate(self):
        lib = os.path.join(REPO, "hooks", "lib")
        codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import neb_paths; "
                  "neb_paths.relative_within(sys.argv[1], sys.argv[1]); print('_relocate' in sys.modules)")
        r = subprocess.run([sys.executable, "-c", codigo, lib], capture_output=True, text=True,
                           env=_entorno.env_con_home(self.home))
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "False"), r.stderr)


class TestEscritoresBajoLaCarpetaDeDatos(unittest.TestCase):
    """L4 (D8, conservación): los llamadores de ensure_dir con `root`, con NEB_DATA escrita por cada alias de la
    carpeta de datos. write_compas: TestWriteCompas.test_critico_alias_de_la_carpeta_de_datos."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, neb=True)
        self.data = os.path.join(self.home, ".neb")
        self.wav = os.path.join(_carpeta(self), "chimes.wav")
        with wave.open(self.wav, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(8000)
            w.writeframes(b"\x00\x10" * 64)

    def test_critico_ensure_loud(self):
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                _vaciar(self.data)
                env = {"NEB_DATA": alias}
                if tipo == GRAFIA:
                    escrito = notify_sound.ensure_loud(self.wav, self.home, env)
                    self.assertTrue(os.path.samefile(escrito, notify_sound.loud_cache(self.home, {})))
                else:
                    # NEB_DATA es un enlace a la carpeta de datos: rechazo, nada escrito.
                    with self.assertRaises(ValueError):
                        notify_sound.ensure_loud(self.wav, self.home, env)
                    self.assertEqual(os.listdir(self.data), [])

    def test_critico_approved_plan_save(self):
        evento = {"tool_input": {"plan": "# Plan de prueba\n\ncuerpo"}, "session_id": "s", "cwd": "C:\\repo"}
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                _vaciar(self.data)
                with _entorno.home_en_proceso(self.home, NEB_DATA=alias):
                    if tipo == GRAFIA:
                        escrito = approved_plan.save(evento, self.home)
                        self.assertTrue(os.path.samefile(os.path.dirname(escrito),
                                                         os.path.join(self.data, "approved-plans")))
                    else:
                        with self.assertRaises(ValueError):
                            approved_plan.save(evento, self.home)
                        self.assertEqual(os.listdir(self.data), [])


class TestPrepararDestino(_BaseMudanza):
    """L4 (D9): apply_moves.prepare y migrations/8.0.0._prepare (los dos por _relocate.ensure_within) deciden «dentro
    de la raíz» por identidad y crean nivel por nivel desde el ancestro que es la raíz en disco."""

    def setUp(self):
        super().setUp()
        self.afuera = _carpeta(self)                         # destino de los enlaces: aquí no debe escribirse nada
        self.manifiestos = _carpeta(self)
        self.n = 0

    def _ctx(self, data_dir):
        return types.SimpleNamespace(home=self.home, legacy_dir=self.legacy, data_dir=data_dir,
                                     backups_dir=os.path.join(data_dir, "backups"))

    def _mover(self, destino, dst_root):
        """apply_moves de un archivo nuevo de ~/.claude a `destino`: (origen, resultado)."""
        self.n += 1
        src = _escribir(os.path.join(self.origen, f"plan-{self.n}.md"), b"plan")
        res = _relocate.apply_moves([(src, destino)], os.path.join(self.manifiestos, f"m-{self.n}.json"),
                                    "8.0.0:prueba", dst_root)
        return src, res

    def _assert_fallo(self, src, res, *contexto):
        self.assertEqual([r["origen"] for r in res["fallos"]], [src], contexto)
        self.assertIn("ValueError", res["fallos"][0]["motivo"], contexto)
        self.assertEqual(res["movidos"], [], contexto)
        self._assert_intacto(src, b"plan", *contexto)
        self.assertEqual(os.listdir(self.afuera), [], ("nada escrito a través del enlace",) + contexto)

    def _assert_prepare_rechaza(self, data_dir, folder, *contexto):
        with self.assertRaises(ValueError, msg=contexto):
            MIG800._prepare(self._ctx(data_dir), folder)
        self.assertEqual(os.listdir(self.afuera), [], ("nada escrito a través del enlace",) + contexto)

    def test_critico_subcarpeta_enlazada_con_la_raiz_por_cada_alias(self):
        _enlace_a_carpeta(self, self.afuera, os.path.join(self.data, "sub"))
        for variante, tipo, alias in alias_variants(self, self.data):
            with self.subTest(variante=variante, tipo=tipo):
                _vaciar(self.afuera)
                # Los dos tipos, rechazo: bajo la raíz hay una subcarpeta enlazada (y en `enlace`, además, la raíz
                # está escrita como un enlace a la carpeta de datos). El archivo se queda en ~/.claude.
                for nota, base in (("destino canónico", self.data), ("destino bajo el alias", alias)):
                    src, res = self._mover(os.path.join(base, "sub", "x", "plan.md"), alias)
                    self._assert_fallo(src, res, variante, nota)
                    self._assert_prepare_rechaza(alias, os.path.join(base, "sub", "x"), variante, nota)

    def test_critico_destino_bajo_un_enlace_a_la_raiz_se_rechaza(self):
        enlace = _enlace_a_carpeta(self, self.data, os.path.join(_carpeta(self), "j"))
        src, res = self._mover(os.path.join(enlace, "planes", "plan.md"), self.data)
        self._assert_fallo(src, res, "enlace a la raíz")
        self._assert_prepare_rechaza(self.data, os.path.join(enlace, "planes"), "enlace a la raíz")
        self.assertFalse(os.path.exists(os.path.join(self.data, "planes")), "nada creado a través del enlace")
        _enlace_a_carpeta(self, self.data, os.path.join(self.data, "bucle"))
        src, res = self._mover(os.path.join(self.data, "bucle", "x", "plan.md"), self.data)
        self._assert_fallo(src, res, "enlace bajo la raíz que apunta a la raíz")
        self._assert_prepare_rechaza(self.data, os.path.join(self.data, "bucle", "x"), "bucle")
        self.assertFalse(os.path.exists(os.path.join(self.data, "x")))

    def test_critico_raiz_por_grafia_con_el_destino_en_la_grafia_larga_se_muda(self):
        grafias = [(v, r) for v, t, r in alias_variants(self, self.data) if t == GRAFIA]
        if not grafias:
            self.skipTest("ninguna variante de grafía en esta máquina")
        for variante, alias in grafias:
            with self.subTest(variante=variante):
                nombre = "g-" + variante.replace(".", "")
                destino = os.path.join(self.data, nombre, "sub", "plan.md")
                src, res = self._mover(destino, alias)
                self.assertEqual(([r["origen"] for r in res["movidos"]], res["fallos"]), ([src], []))
                self.assertEqual(_leer(destino), b"plan")
                MIG800._prepare(self._ctx(alias), os.path.join(self.data, nombre, "otra"))
                self.assertTrue(os.path.isdir(os.path.join(self.data, nombre, "otra")))

    def test_carpeta_de_datos_inexistente_se_crea_nivel_por_nivel(self):
        shutil.rmtree(self.data)
        MIG800._prepare(self.ctx, self.ctx.backups_dir)
        self.assertTrue(os.path.isdir(self.ctx.backups_dir))

    def test_carpeta_de_datos_que_es_un_enlace_colgante_se_rechaza(self):
        shutil.rmtree(self.data)
        destino = os.path.join(_carpeta(self), "destino")
        os.makedirs(destino)
        _enlace_a_carpeta(self, destino, self.data)
        os.rmdir(destino)
        with self.assertRaises((ValueError, OSError)):
            MIG800._prepare(self.ctx, self.ctx.backups_dir)
        self.assertFalse(os.path.exists(destino), "nada creado en el destino del enlace")
        r = self._aplicar([self._par("plan.md", b"plan")])
        self.assertEqual(r.get("estado"), "manual", r)
        self.assertFalse(os.path.exists(destino))

    def test_critico_carpeta_de_datos_bajo_un_enlace_que_es_carpeta_superior_se_acepta(self):
        enlace = _enlace_a_carpeta(self, self.home, os.path.join(_carpeta(self), "j"))
        data = os.path.join(enlace, ".neb")
        ctx = self._ctx(data)
        MIG800._prepare(ctx, ctx.backups_dir)
        self.assertTrue(os.path.isdir(os.path.join(self.data, "backups")))
        destino = os.path.join(data, "approved-plans", "sub", "plan.md")
        src, res = self._mover(destino, data)
        self.assertEqual(([r["origen"] for r in res["movidos"]], res["fallos"]), ([src], []))
        self.assertEqual(_leer(os.path.join(self.data, "approved-plans", "sub", "plan.md")), b"plan")


# --------------------------------------------------------------------------- PD-1064 (G11, G12) y PD-1063

def _getmtime_ilegible(ruta):
    """Parche de os.path.getmtime que lanza PermissionError solo para `ruta`; anota cada llamada con ella."""
    real = os.path.getmtime
    clave = _clave(ruta)
    llamadas = []

    def getmtime(p):
        if _clave(p) == clave:
            llamadas.append(p)
            raise PermissionError(errno.EACCES, "Acceso denegado (simulado)", os.fspath(p))
        return real(p)
    return mock.patch("os.path.getmtime", side_effect=getmtime), llamadas


class TestMudanzaDescartar(_BaseMudanza):
    """L9–L11: en mover-estado (newer_wins), una fila sin fecha legible es conflicto (G11); la rama `descartar`
    vuelve a mirar el destino antes de quitar el origen (G12); y el detalle de un fallo nombra los conflictos
    (PD-1063)."""

    def setUp(self):
        super().setUp()
        self.src_dir = os.path.join(self.legacy, "preprocess-state")
        self.dst_dir = os.path.join(self.data, "state", "preprocess")
        os.makedirs(self.src_dir)
        os.makedirs(self.dst_dir)
        self.manifiestos = _carpeta(self)

    def _par_estado(self, nombre):
        """Origen viejo y destino distinto y más nuevo: lo que mover-estado descarta."""
        os.makedirs(self.src_dir, exist_ok=True)             # una corrida que vacía la carpeta la poda
        src = _escribir(os.path.join(self.src_dir, nombre), b"viejo")
        dst = _escribir(os.path.join(self.dst_dir, nombre), b"nuevo y distinto")
        os.utime(src, (1_000_000_000, 1_000_000_000))
        return src, dst

    def _plan_descartar(self, src, dst):
        plan = {"mover": [], "iguales": [], "conflictos": [], "reemplazar": [], "descartar": [], "indecidibles": []}
        plan["descartar"] = [{"origen": src, "destino": dst, "bytes": 5}]
        return plan

    def test_critico_fecha_ilegible_es_conflicto(self):
        for cual in ("origen", "destino"):
            with self.subTest(fecha_ilegible=cual):
                src, dst = self._par_estado(f"{cual}.json")
                parche, llamadas = _getmtime_ilegible(src if cual == "origen" else dst)
                with parche:
                    p = _relocate.plan_moves([(src, dst)], newer_wins=True)
                    r = MIG800._mover_estado(self.ctx)
                self.assertTrue(llamadas, "se intentó leer la fecha")
                self.assertEqual([x["origen"] for x in p["conflictos"]], [src], p)
                self.assertEqual((p["descartar"], p["reemplazar"]), ([], []), p)
                self.assertEqual(r.get("estado"), "manual", r)
                self.assertIn(src, r["detalle"])
                self.assertIn(TEXTO_CONFLICTO, r["detalle"])
                self._assert_intacto(src, b"viejo", cual)
                self.assertEqual(_leer(dst), b"nuevo y distinto")
                os.remove(src)
                os.remove(dst)

    def test_critico_descartar_recomprueba_el_destino(self):
        casos = ("ausente", "carpeta", "enlace")
        corridos = []
        for caso in casos:
            with self.subTest(destino=caso):
                src, dst = self._par_estado(f"{caso}.json")
                plan = self._plan_descartar(src, dst)       # planeado con el destino regular y más nuevo
                parche, llamadas = contextlib.nullcontext(), None
                if caso == "ausente":
                    os.remove(dst)
                elif caso == "carpeta":
                    os.remove(dst)
                    os.makedirs(dst)
                else:
                    parche, llamadas = _lstat_solo(dst, _stat_reparse(IO_REPARSE_TAG_SYMLINK))
                manifest = os.path.join(self.manifiestos, f"{caso}.json")
                corridos.append(caso)
                with mock.patch.object(_relocate, "plan_moves", return_value=plan), parche:
                    res = _relocate.apply_moves([(src, dst)], manifest, "8.0.0:prueba", self.data, newer_wins=True)
                if llamadas is not None:
                    self.assertTrue(llamadas, "se consultó el destino")
                self._assert_intacto(src, b"viejo", caso)
                self.assertEqual([r["origen"] for r in res["conflictos"]], [src], caso)
                self.assertEqual((res["descartados"], res["fallos"], res["indecidibles"]), ([], [], []), caso)
                with open(manifest, encoding="utf-8") as fh:
                    m = json.load(fh)
                self.assertEqual(([r["origen"] for r in m["conflictos"]], m["descartados"]), ([src], []), caso)
        self.assertEqual(corridos, list(casos), "corrieron los tres casos")

    def test_critico_destino_regular_y_mas_nuevo_se_descarta_por_cada_alias(self):
        for variante, tipo, alias in alias_variants(self, self.dst_dir):
            with self.subTest(variante=variante, tipo=tipo):
                nombre = "c-" + variante.replace(".", "") + ".json"
                src, dst = self._par_estado(nombre)
                res = _relocate.apply_moves([(src, os.path.join(alias, nombre))],
                                            os.path.join(self.manifiestos, nombre), "8.0.0:prueba", self.data,
                                            newer_wins=True)
                # grafía y enlace: a través del alias solo se lee el destino; lo que se quita es el origen.
                self.assertEqual([r["origen"] for r in res["descartados"]], [src], variante)
                self.assertEqual((res["conflictos"], res["fallos"], res["indecidibles"]), ([], [], []), variante)
                self.assertFalse(os.path.exists(src), variante)
                self.assertEqual(_leer(dst), b"nuevo y distinto")

    def test_critico_un_fallo_nombra_tambien_los_conflictos(self):
        conf, conf_dst = self._par("conf.md", b"c", b"otro")
        mov, mov_dst = self._par("mov.md", b"no se puede mover")
        with mock.patch.object(_relocate, "_move_one", side_effect=OSError(errno.EIO, "falla simulada")):
            r = self._aplicar([(conf, conf_dst), (mov, mov_dst)])
        self.assertEqual(r.get("estado"), "fallo", r)
        self.assertIn(mov, r["detalle"])
        self.assertIn(conf, r["detalle"])
        self.assertIn(TEXTO_CONFLICTO, r["detalle"])
        self.assertNotIn(TEXTO_INDECIDIBLE, r["detalle"])
        self.assertEqual((_leer(conf), _leer(mov)), (b"c", b"no se puede mover"))


# --------------------------------------------------------------------------- sitios sin efecto destructivo (PD-1061)

UT = _cargar_por_ruta("usage_tracker_ident", os.path.join(REPO, "hooks", "lib", "usage-tracker.py"))
NBC = _cargar_por_ruta("neb_bootstrap_context_ident", os.path.join(REPO, "bootstrap", "neb-bootstrap-context.py"))
ARBOL_EN_AVISO = "rbol de Neb `"                            # «El árbol…» abre el aviso; «el árbol…», los demás


class TestProjectOverrides(unittest.TestCase):
    """L6: usage-tracker.project_overrides no lee el settings de usuario como si fuera del proyecto cuando el cwd es
    el home por otra ruta."""

    PLUGIN = "a@mk"

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True)
        self.settings = os.path.join(self.home, ".claude", "settings.json")
        with open(self.settings, "w", encoding="utf-8") as fh:
            json.dump({"enabledPlugins": {self.PLUGIN: True}}, fh)

    def test_critico_cwd_por_cada_alias_del_home(self):
        self.assertEqual(UT.project_overrides(self.home, self.settings), {})
        for variante, tipo, alias in alias_variants(self, self.home):
            with self.subTest(variante=variante, tipo=tipo):
                # Los dos tipos: es el mismo settings de usuario (solo se lee); no cuenta como del proyecto.
                self.assertEqual(UT.project_overrides(alias, self.settings), {})

    def test_proyecto_con_su_propio_settings_se_lee(self):
        cwd = os.path.join(self.home, "repo")
        os.makedirs(os.path.join(cwd, ".claude"))
        local = os.path.join(cwd, ".claude", "settings.local.json")
        with open(local, "w", encoding="utf-8") as fh:
            json.dump({"enabledPlugins": {self.PLUGIN: False}}, fh)
        self.assertEqual(UT.project_overrides(cwd, self.settings), {self.PLUGIN: (local, False)})

    def test_sin_neb_paths_responde_como_antes(self):
        # Cargado por ruta desde una carpeta que solo trae usage-tracker.py (como la de test_autoupdate): sin
        # neb_paths, compara por grafía.
        carpeta = _carpeta(self)
        shutil.copy(os.path.join(REPO, "hooks", "lib", "usage-tracker.py"), carpeta)
        with mock.patch.dict(sys.modules, {"neb_paths": None}):
            suelto = _cargar_por_ruta("usage_tracker_suelto", os.path.join(carpeta, "usage-tracker.py"))
            with mock.patch.object(suelto, "_same_settings_by_spelling",
                                   wraps=suelto._same_settings_by_spelling) as respaldo:
                self.assertEqual(suelto.project_overrides(self.home, self.settings), {})
            self.assertTrue(respaldo.called, "sin neb_paths compara por el respaldo")
            self.assertEqual(suelto.project_overrides(self.home + os.sep, self.settings), {})
            cwd = os.path.join(self.home, "repo")
            os.makedirs(os.path.join(cwd, ".claude"))
            local = os.path.join(cwd, ".claude", "settings.json")
            shutil.copy(self.settings, local)
            self.assertEqual(suelto.project_overrides(cwd, self.settings), {self.PLUGIN: (local, True)})


class TestAvisoDeBaseUnSoloArbol(unittest.TestCase):
    """L6: el aviso de base del arranque (_db_notice) lista una sola vez el árbol propio cuando NEB_HOME lo nombra
    por otra ruta."""

    def setUp(self):
        self.home = _entorno.home_temporal(self, claude=True, neb=True)
        entorno = _entorno.home_en_proceso(self.home)
        entorno.__enter__()
        self.addCleanup(entorno.__exit__, None, None, None)
        db = _db_shared.resolve_db_path(self.home)
        with contextlib.redirect_stderr(io.StringIO()):
            _db_shared._connect(db).close()
        n = _migrations.SCHEMA_VERSION
        con = sqlite3.connect(db)
        con.execute("INSERT INTO schema_step VALUES (?, ?, 'prueba', 'x', 'x', NULL)", (n + 1, n + 1))
        con.commit()
        con.close()

    def _aviso(self, neb_home):
        return NBC._db_notice(os.path.join(REPO, "bootstrap"), neb_home, home=self.home)

    def test_critico_neb_home_por_cada_alias_del_arbol_propio(self):
        base = self._aviso(REPO)
        self.assertEqual(base.count(ARBOL_EN_AVISO), 1, base)
        for variante, tipo, alias in alias_variants(self, REPO):
            with self.subTest(variante=variante, tipo=tipo):
                # Los dos tipos: NEB_HOME nombra el árbol propio (solo se lee); el aviso lo lista una vez.
                aviso = self._aviso(alias)
                self.assertEqual(aviso.count(ARBOL_EN_AVISO), 1, aviso)

    def test_otro_arbol_que_no_opera_la_base_tambien_se_lista(self):
        clon = _carpeta(self)
        os.makedirs(os.path.join(clon, "hooks", "lib"))
        aviso = self._aviso(clon)
        self.assertEqual(aviso.count(ARBOL_EN_AVISO), 2, aviso)
        self.assertIn(clon, aviso)


class TestGuardaSinTemporales(unittest.TestCase):
    """L7: las cinco excepciones temporales de PD-1061 se retiraron; reponer una sobre una función ya corregida
    hace fallar la guarda, y el respaldo de `project_overrides` queda como permanente en su propio helper."""

    RETIRADAS = (
        ("b", "hooks/lib/_migrations", "prune_backups"),
        ("b", "hooks/lib/_relocate", "_prune_empty_dirs"),
        ("b", "hooks/lib/neb_paths", "ensure_dir"),
        ("b", "bootstrap/neb-bootstrap-context", "_db_notice"),
        ("b", "hooks/lib/neb_paths", "same_path"),
    )

    def test_critico_ninguna_excepcion_temporal(self):
        llaves = {(r, m, f) for r, m, f, _motivo in EXCEPCIONES}
        for llave in self.RETIRADAS:
            self.assertNotIn(llave, llaves)
        for _r, modulo, funcion, motivo in EXCEPCIONES:
            self.assertNotIn("PD-1061", motivo, f"{modulo}.{funcion}")

    def test_critico_excepcion_repuesta_sobre_funcion_corregida_falla(self):
        for llave in self.RETIRADAS:
            with self.subTest(funcion=llave[2]):
                sembrada = llave + ("siembra",)
                sueltos, sin_uso = revisar(raiz=REPO, excepciones=EXCEPCIONES + (sembrada,))
                self.assertEqual(sueltos, [], _informe(sueltos, sin_uso))
                self.assertEqual(sin_uso, [sembrada], _informe(sueltos, sin_uso))

    def test_critico_project_overrides_permanente_por_su_respaldo(self):
        llave = ("b", "hooks/lib/usage-tracker", "_same_settings_by_spelling")
        motivos = [motivo for r, m, f, motivo in EXCEPCIONES if (r, m, f) == llave]
        self.assertEqual(motivos, ["respaldo sin `neb_paths`"])
        marcados = {(s.regla, s.modulo, s.funcion) for s in analizar(raiz=REPO)}
        self.assertIn(llave, marcados, "cubre una comparación marcada")
        # La excepción no cubre project_overrides: un normcase que reemplace a same_path ahí hace fallar la guarda.
        self.assertNotIn(("b", "hooks/lib/usage-tracker", "project_overrides"), marcados)
        sueltos, _ = revisar(fuente="import os\n\ndef project_overrides(a, b):\n"
                                    "    return os.path.normcase(a) == os.path.normcase(b)\n",
                             modulo="hooks/lib/usage-tracker")
        self.assertEqual([s.funcion for s in sueltos], ["project_overrides"])

    def test_critico_same_spelling_fuera_de_neb_paths_se_marca(self):
        llamada = "import neb_paths\n\ndef f(a, b):\n    return neb_paths._same_spelling(a, b)\n"
        suelta = "from neb_paths import _same_spelling\n\ndef g(a, b):\n    return _same_spelling(a, b)\n"
        definicion = "import os\n\ndef _same_spelling(a, b):\n    return a == b\n"
        referencia = "import neb_paths\n\ndef h(a, b):\n    grafia = neb_paths._same_spelling\n    return grafia(a, b)\n"
        alias = "from neb_paths import _same_spelling as g\n\ndef k(a, b):\n    return g(a, b)\n"
        for fuente, esperado in ((llamada, [("c", "f")]), (suelta, [("c", AMBITO_MODULO), ("c", "g")]),
                                 (definicion, [("a", "_same_spelling")]), (referencia, [("c", "h")]),
                                 (alias, [("c", AMBITO_MODULO)])):
            with self.subTest(fuente=fuente):
                sueltos, _ = revisar(fuente=fuente, modulo="hooks/lib/otro", excepciones=())
                self.assertEqual([(s.regla, s.funcion) for s in sueltos], esperado)
        # Sano: dentro de neb_paths la llamada es el punto único; fuera, nombrarla en un texto no es usarla.
        sueltos, _ = revisar(fuente=llamada.replace("neb_paths._same_spelling", "_same_spelling"),
                             modulo=MODULO_PUNTO_UNICO, excepciones=())
        self.assertEqual(sueltos, [])
        texto = ('import neb_paths\n\ndef f(a, b):\n    """No usa _same_spelling: decide same_path."""\n'
                 '    return neb_paths.same_path(a, "_same_spelling")\n')
        sueltos, _ = revisar(fuente=texto, modulo="hooks/lib/otro", excepciones=())
        self.assertEqual(sueltos, [])

    def test_critico_excepcion_de_la_regla_b_no_tapa_el_uso_de_same_spelling(self):
        # Una función con excepción permanente de la regla (b) que pasa a usar _same_spelling vuelve a marcarse.
        de_b = [e for e in EXCEPCIONES if e[0] == "b" and e[1] != MODULO_PUNTO_UNICO]
        self.assertTrue(de_b, "sin excepciones (b) fuera de neb_paths: la prueba no probaría nada")
        for r, modulo, funcion, _motivo in de_b:
            with self.subTest(funcion=f"{modulo}.{funcion}"):
                fuente = f"import neb_paths\n\ndef {funcion}(a, b):\n    return neb_paths._same_spelling(a, b)\n"
                sueltos, _ = revisar(fuente=fuente, modulo=modulo, excepciones=EXCEPCIONES)
                self.assertEqual([(s.regla, s.funcion) for s in sueltos], [("c", funcion)])

    def test_critico_la_grafia_de_neb_paths_en_un_solo_sitio(self):
        en_neb_paths = [s.funcion for s in analizar(raiz=REPO) if s.modulo == MODULO_PUNTO_UNICO and s.regla == "b"]
        self.assertEqual(en_neb_paths, ["_same_spelling"])


if __name__ == "__main__":
    unittest.main()
