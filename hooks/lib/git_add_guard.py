#!/usr/bin/env python3
"""git_add_guard.py — decisión del hook opcional `guard-git-add` (PreToolUse de Bash y de PowerShell).

Niega la llamada cuando algún comando simple del texto es un `git … add` que agrega todo lo que haya en la
copia: una ruta `.`, `./`, `.\\`, `:/` o `*`, o bien `-A` (sola o entre flags cortas), `--all` o una abreviatura
suya, o `--no-ignore-removal`, sin rutas (`--pathspec-from-file` cuenta como ruta). `git stage` es `git add`. No niega el que no agrega archivos sin seguimiento o no agrega nada
(`-u`, `-n`, `--renormalize`, `--refresh`) ni el interactivo (`-p`, `-i`, `-e`). Es una ayuda contra el olvido,
no una frontera de seguridad: lo que no cubre está en hooks/README.md § "guard-git-add".

El texto se recorre completo, no línea por línea:
  • las comillas pueden abarcar varias líneas y lo que encierran es texto, salvo una sustitución de comando
    (`$(…)`, o backticks en bash) dentro de comillas dobles, que se recorre como comandos;
  • fuera de comillas separan comandos el salto de línea, `;`, `|`, `&` (y por tanto `&&` y `||`), los paréntesis
    y, en PowerShell, las llaves;
  • `<` y `>` fuera de comillas son una redirección: ni su descriptor (`2>`, y `*>` en PowerShell) ni su
    destino son palabras del comando;
  • en bash, `$'…'` es texto con escapes, `$((…))` y `((…))` son aritmética y lo que encierra `nombre=(…)` son
    elementos de un arreglo, no un comando (una sustitución de adentro sí se recorre); en PowerShell, una
    expresión entre paréntesis en el lugar de un argumento es una palabra del comando de afuera;
  • `\\` (bash) o backtick (PowerShell) antes del salto une las líneas;
  • el cuerpo de un heredoc (`<<EOF … EOF`) y de un here-string de PowerShell (`@'…'@`, `@"…"@`) es texto;
  • desde un `#` que abre palabra hasta el fin de la línea es comentario, y en PowerShell también `<# … #>`.

Falla abierta: ante comillas o paréntesis sin cerrar, un evento que no se entiende o cualquier excepción,
no niega.
"""
import re

MOTIVO = ("Neb (hook guard-git-add): `git add` con `.`, o con -A o --all sin rutas, agrega todo lo que haya "
          "en la copia. Agrega los archivos por nombre (git add -- <ruta> ...).")

# Opciones globales de git que llevan su valor en la palabra siguiente.
CON_VALOR = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path", "--super-prefix",
             "--config-env", "--attr-source"}
RUTAS_TODO = {".", "./", ".\\", ":/", "*"}
# Con una de estas, `git add` no agrega archivos sin seguimiento, no agrega nada o pregunta antes de agregar.
EXENTAS_CORTAS = "unpie"
EXENTAS_LARGAS = ("--update", "--dry-run", "--renormalize", "--refresh", "--patch", "--interactive", "--edit")
# Palabras del shell que pueden preceder a un comando simple en la misma lista.
RESERVADAS = {"{", "}", "!", "if", "then", "elif", "else", "while", "until", "do"}
ASIGNACION = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\+?=")
VARIABLE_PS = re.compile(r"^\$[A-Za-z_][A-Za-z0-9_:]*$")
SUSTITUCION = "\x00"   # marca de una sustitución de comando dentro de una palabra


class SinCerrar(Exception):
    """Comillas, paréntesis o here-string sin cerrar: el texto no se juzga."""


class _Parser:
    def __init__(self, texto, powershell):
        self.s = texto
        self.n = len(texto)
        self.i = 0
        self.ps = powershell
        self.escape = "`" if powershell else "\\"
        self.cmds = []
        self.heredocs = []   # [(delimitador, quita_tabs)] abiertos en la línea en curso

    # ── texto entre comillas ──────────────────────────────────────────────────
    def _simple(self):
        """Tras la comilla simple de apertura; devuelve el contenido y deja el índice tras el cierre."""
        out = []
        while self.i < self.n:
            c = self.s[self.i]
            if c == "'":
                if self.ps and self.s[self.i + 1:self.i + 2] == "'":
                    out.append("'")
                    self.i += 2
                    continue
                self.i += 1
                return "".join(out)
            out.append(c)
            self.i += 1
        raise SinCerrar()

    def _doble(self):
        """Tras la comilla doble de apertura. Una sustitución de comando de adentro se recorre como comandos."""
        out = []
        while self.i < self.n:
            c = self.s[self.i]
            if c == '"':
                if self.ps and self.s[self.i + 1:self.i + 2] == '"':
                    out.append('"')
                    self.i += 2
                    continue
                self.i += 1
                return "".join(out)
            if c == self.escape and self.i + 1 < self.n:
                out.append(self.s[self.i + 1])
                self.i += 2
                continue
            if c == "$" and self.s[self.i + 1:self.i + 2] == "(":
                self.i += 2
                if not (not self.ps and self.s[self.i:self.i + 1] == "(" and self._aritmetica()):
                    self.lista(")")
                out.append(SUSTITUCION)
                continue
            if c == "`" and not self.ps:
                self.i += 1
                self.lista("`")
                out.append(SUSTITUCION)
                continue
            out.append(c)
            self.i += 1
        raise SinCerrar()

    def _ansi_c(self):
        """bash: tras la comilla de apertura de `$'…'`; la barra invertida escapa el carácter siguiente."""
        out = []
        while self.i < self.n:
            c = self.s[self.i]
            if c == "\\" and self.i + 1 < self.n:
                out.append(self.s[self.i + 1])
                self.i += 2
                continue
            self.i += 1
            if c == "'":
                return "".join(out)
            out.append(c)
        raise SinCerrar()

    def _aritmetica(self):
        """bash: con el índice en el segundo paréntesis de `((` o de `$((`.

        Si la expresión cierra con `))`, es aritmética: recorre como comandos las sustituciones de comando
        de adentro, deja el índice después del cierre y devuelve True.
        Si no (`((a); b)` son subshells anidados), no mueve el índice y devuelve False."""
        j = self.i + 1
        hondo = 0
        while j < self.n:
            c = self.s[j]
            if c == "(":
                hondo += 1
            elif c == ")":
                if hondo:
                    hondo -= 1
                elif self.s[j + 1:j + 2] == ")":
                    self._sustituciones_de_aritmetica(j)
                    self.i = max(self.i, j + 2)   # una sustitución con `))` entre comillas termina más allá
                    return True
                else:
                    return False
            j += 1
        return False

    def _sustituciones_de_aritmetica(self, hasta):
        """bash: recorre como comandos cada `$(…)` y cada `…` entre backticks de la expresión que termina en `hasta`."""
        self.i += 1
        while self.i < hasta:
            c = self.s[self.i]
            if c == "$" and self.s[self.i + 1:self.i + 2] == "(":
                self.i += 2
                if not (self.s[self.i:self.i + 1] == "(" and self._aritmetica()):
                    self.lista(")")
            elif c == "`":
                self.i += 1
                self.lista("`")
            else:
                self.i += 1

    def _comentario_de_bloque(self):
        """PowerShell: tras `<#`; deja el índice después de `#>`."""
        fin = self.s.find("#>", self.i)
        if fin < 0:
            raise SinCerrar()
        self.i = fin + 2

    def _here_string(self):
        """PowerShell: `@'` o `@"` al final de la línea abre un cuerpo que cierra una línea que empieza con `'@` o `"@`."""
        comilla = self.s[self.i + 1]
        fin_linea = self.s.find("\n", self.i + 2)
        if fin_linea < 0 or self.s[self.i + 2:fin_linea].strip():
            return False
        cierre = self.s.find("\n" + comilla + "@", fin_linea)
        if cierre < 0:
            raise SinCerrar()
        self.i = cierre + 3
        return True

    # ── heredocs de bash ──────────────────────────────────────────────────────
    def _abre_heredoc(self):
        """Tras `<<`: lee el delimitador (con o sin comillas) y lo deja pendiente hasta el salto de línea."""
        quita_tabs = self.s[self.i:self.i + 1] == "-"
        if quita_tabs:
            self.i += 1
        while self.s[self.i:self.i + 1] in (" ", "\t"):
            self.i += 1
        delim = []
        while self.i < self.n:
            c = self.s[self.i]
            if c in " \t\r\n;&|()<>":
                break
            if c == "'":
                self.i += 1
                delim.append(self._simple())
                continue
            if c == '"':
                self.i += 1
                fin = self.s.find('"', self.i)
                if fin < 0:
                    raise SinCerrar()
                delim.append(self.s[self.i:fin])
                self.i = fin + 1
                continue
            if c == "\\" and self.i + 1 < self.n:
                delim.append(self.s[self.i + 1])
                self.i += 2
                continue
            delim.append(c)
            self.i += 1
        if delim:
            self.heredocs.append(("".join(delim), quita_tabs))

    def _salta_heredocs(self):
        """Tras un salto de línea: consume el cuerpo de cada heredoc abierto en la línea anterior."""
        while self.heredocs:
            delim, quita_tabs = self.heredocs.pop(0)
            while self.i < self.n:
                fin = self.s.find("\n", self.i)
                linea = self.s[self.i:fin] if fin >= 0 else self.s[self.i:]
                self.i = fin + 1 if fin >= 0 else self.n
                linea = linea.rstrip("\r")
                if (linea.lstrip("\t") if quita_tabs else linea) == delim:
                    break

    # ── comandos ──────────────────────────────────────────────────────────────
    def lista(self, cierre, descarta=False):
        """Recorre comandos hasta `cierre` (`)` o backtick) o, sin cierre, hasta el fin del texto.

        Con `descarta`, las palabras de este nivel no son un comando (elementos de un arreglo de bash); una
        sustitución de adentro se recorre igual."""
        actual = []
        palabra = [None]   # None: no hay palabra en curso
        destino = [False]  # la palabra que sigue es el destino de una redirección

        def suma(txt):
            palabra[0] = (palabra[0] or "") + txt

        def fin_palabra():
            if palabra[0] is not None:
                if not destino[0]:
                    actual.append(palabra[0])
                palabra[0] = None
                destino[0] = False

        def fin_comando():
            fin_palabra()
            destino[0] = False
            if actual and not descarta:
                self.cmds.append(list(actual))
            del actual[:]

        while self.i < self.n:
            c = self.s[self.i]
            if cierre and c == cierre:
                self.i += 1
                fin_comando()
                return
            if c == "\n":
                fin_comando()
                self.i += 1
                self._salta_heredocs()
            elif c in " \t\r":
                fin_palabra()
                self.i += 1
            elif c == self.escape:
                sig = self.s[self.i + 1:self.i + 2]
                if sig == "\n":
                    self.i += 2            # une la línea siguiente
                elif sig == "\r" and self.s[self.i + 2:self.i + 3] == "\n":
                    self.i += 3
                elif sig:
                    suma(sig)
                    self.i += 2
                else:
                    self.i += 1
            elif c == "'":
                self.i += 1
                if not self.ps and (palabra[0] or "")[-1:] == "$":
                    palabra[0] = palabra[0][:-1]
                    suma(self._ansi_c())
                else:
                    suma(self._simple())
            elif c == '"':
                self.i += 1
                suma(self._doble())
            elif c == "<" and self.ps and self.s[self.i + 1:self.i + 2] == "#":
                fin_palabra()
                self.i += 2
                self._comentario_de_bloque()
            elif c == "#" and palabra[0] is None:
                fin = self.s.find("\n", self.i)
                self.i = fin if fin >= 0 else self.n
            elif c == "@" and self.ps and self.s[self.i + 1:self.i + 2] in ("'", '"') and self._here_string():
                suma("")
            elif c == "`":             # bash: sustitución de comando (en PowerShell el backtick es el escape)
                self.i += 1
                self.lista("`")
                suma(SUSTITUCION)
            elif c == "(":
                self.i += 1
                if (not self.ps and (palabra[0] or "")[-1:] == "$" and self.s[self.i:self.i + 1] == "("
                        and self._aritmetica()):
                    suma(SUSTITUCION)  # $((…))
                elif palabra[0] is not None and palabra[0][-1:] in ("$", "@"):
                    self.lista(")")    # $(…): la palabra y el comando de afuera siguen
                    suma(SUSTITUCION)
                elif not self.ps and ASIGNACION.match(palabra[0] or "") and palabra[0][-1:] == "=":
                    self.lista(")", descarta=True)   # nombre=(…): elementos de un arreglo, también tras `declare`
                    suma(SUSTITUCION)
                elif not self.ps and palabra[0] is None and self.s[self.i:self.i + 1] == "(" and self._aritmetica():
                    fin_comando()      # ((…)) es un comando completo; lo que sigue a `for ((…))` es otro
                elif self.ps and actual and palabra[0] is None:
                    self.lista(")")    # PowerShell: una expresión entre paréntesis como argumento
                    suma(SUSTITUCION)
                else:
                    fin_comando()      # subshell o agrupación
                    self.lista(")")
            elif c in ";|&)" or (self.ps and c in "{}"):
                fin_comando()          # en PowerShell, las llaves de un bloque de script
                self.i += 1
            elif c == "<" and not self.ps and self.s[self.i:self.i + 3] == "<<<":
                suma("<<<")
                self.i += 3
            elif c == "<" and not self.ps and self.s[self.i:self.i + 2] == "<<":
                fin_palabra()
                self.i += 2
                self._abre_heredoc()
            elif c in "<>":
                if (palabra[0] or "").isdigit() or (self.ps and palabra[0] == "*"):
                    palabra[0] = None  # el descriptor de la redirección: 2>, y *> en PowerShell
                fin_palabra()
                destino[0] = True
                self.i += 1
                if c == ">" and self.s[self.i:self.i + 1] == "&":
                    self.i += 1        # >&1
            else:
                suma(c)
                self.i += 1
        if cierre:
            raise SinCerrar()
        fin_comando()


def comandos(texto, powershell=False):
    """Comandos simples del texto, cada uno como lista de palabras. Lanza SinCerrar si el texto no cierra."""
    p = _Parser(texto, powershell)
    p.lista(None)
    return p.cmds


def _abrevia(opcion, larga):
    """¿`opcion` es `larga` o una abreviatura suya? (git acepta el prefijo de una opción larga)"""
    return len(opcion) > 2 and larga.startswith(opcion)


def agrega_todo(argv, powershell=False):
    """¿El comando simple es un `git … add` que agrega todo?"""
    i = 0
    while i < len(argv):
        if argv[i] in RESERVADAS or ASIGNACION.match(argv[i]):
            i += 1
        elif powershell and VARIABLE_PS.match(argv[i]) and argv[i + 1:i + 2] in (["="], ["+="]):
            i += 2             # $r = git …
        else:
            break
    if i >= len(argv) or argv[i] != "git":
        return False
    i += 1
    while i < len(argv) and argv[i].startswith("-"):
        i += 2 if argv[i] in CON_VALOR else 1
    if i >= len(argv) or argv[i] not in ("add", "stage"):   # `git stage` es sinónimo de `git add`
        return False
    opciones = True
    todo = exenta = False
    rutas = []
    for a in argv[i + 1:]:
        if opciones and a == "--":
            opciones = False
        elif opciones and a.startswith("--"):
            nombre = a.split("=", 1)[0]
            if nombre == "--no-ignore-removal" or _abrevia(nombre, "--all"):
                todo = True
            elif any(_abrevia(nombre, larga) for larga in EXENTAS_LARGAS):
                exenta = True
            elif _abrevia(nombre, "--pathspec-from-file"):
                rutas.append(a)    # las rutas vienen de un archivo: no es «sin rutas»
        elif opciones and a.startswith("-") and len(a) > 1:
            todo = todo or "A" in a
            exenta = exenta or any(c in a for c in EXENTAS_CORTAS)
        else:
            rutas.append(a)
    if exenta:
        return False
    if any(r in RUTAS_TODO for r in rutas):
        return True
    return todo and not rutas


def niega(comando, powershell=False):
    """True si algún comando simple del texto agrega todo. Texto que no cierra: False."""
    try:
        return any(agrega_todo(argv, powershell) for argv in comandos(comando, powershell))
    except SinCerrar:
        return False


def decision(event):
    """Salida del hook para el evento PreToolUse: el dict de `deny`, o None si la llamada pasa."""
    try:
        herramienta = event.get("tool_name")
        if herramienta not in ("Bash", "PowerShell"):
            return None
        comando = (event.get("tool_input") or {}).get("command")
        if not isinstance(comando, str) or not niega(comando, powershell=herramienta == "PowerShell"):
            return None
    except Exception:  # noqa: BLE001 — falla abierta
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": MOTIVO}}
