#!/usr/bin/env python3
"""Revisa y sella la sección «Issues relacionados» de la tabla de supuestos de plataforma.

Uso: py bootstrap/check-issue-links.py [--root <dir>]
     py bootstrap/check-issue-links.py [--root <dir>] --stale
     py bootstrap/check-issue-links.py [--root <dir>] --seal R9 [R42 ...] [--date AAAA-MM-DD]

Lee methodology/platform-assumptions.md bajo --root (por defecto, el repo del script) sin depender de git: el
pre-push lo corre sobre el árbol extraído del commit. Qué es cada tipo y cuándo se relee una línea lo dice ese
archivo, en § "Issues relacionados" y § "Mantenimiento".

- Sin opciones, revisa la forma. Una línea por hallazgo:
  <archivo>:<renglón> TAB <fila> TAB <qué pasa> TAB <qué corregir>.
- --stale lista las líneas atrasadas, las que se cotejaron con otro texto del supuesto:
  <fila> TAB <fecha> TAB <issues y tipos>.
- --seal pone en la línea de cada fila la fecha del cotejo (hoy, o --date) y la huella del supuesto: quien lo corre
  dice que comprobó sus tipos. Una línea nueva se escribe sin el paréntesis (`- R<n>: <issue> <tipo>`) y se sella.

La huella son seis caracteres del SHA-256 de la columna «Supuesto», sin contar cambios de espacios; lo que cambie en
las demás columnas no atrasa la línea. Las filas se leen solo fuera de la sección: un renglón `| R9 |` dentro de ella
le llegaría al lector de la adecuación a la plataforma como si fuera un supuesto. No se nota una
línea borrada, ni una mal escrita fuera de la sección, ni un issue o un tipo cambiado sin volver a sellar su línea.

Exit 0 sin hallazgos (--stale, también con atrasadas), 1 con hallazgos (--seal no escribe nada), 2 error de uso.
"""
import argparse
import datetime
import hashlib
import os
import re
import sys

TABLE = "methodology/platform-assumptions.md"
HEADING = "## Issues relacionados"
TYPES = ("riesgo", "por-probar", "pedido", "defecto", "respuesta")
SHAPE = "- R<n> (<AAAA-MM-DD>, <huella>): <issue> <tipo>, <issue> <tipo>"
SEAL = "coteja sus tipos y corre: py bootstrap/check-issue-links.py --seal %s"
RECOVER = "recupérala del historial del archivo"

ROW = re.compile(r"\| (R\d+) \|")
PIPE = re.compile(r"(?<!\\)\|")
# La lista empieza en la primera viñeta o en el primer renglón que abre con una fila; de ahí al final no va prosa
START = re.compile(r"\s*[-*+•–—]\s|[\W\d_]*R\d+\b")
LINE = re.compile(r"- (R\d+)(?: \((\d{4}-\d\d-\d\d), ([0-9a-f]{6})\))?: (.+)")
ISSUE = re.compile(r"([1-9]\d{0,6}) (\S+)")


def fingerprint(text):
    return hashlib.sha256(" ".join(text.split()).encode("utf-8")).hexdigest()[:6]


def real_date(text):
    try:
        return datetime.date.fromisoformat(text).isoformat() == text
    except ValueError:
        return False


def link_line(line):
    """Si un renglón de fuera de la sección es una línea suya: sellada, o con puros issues y tipos. `- R3: se retiró` no lo es."""
    m = LINE.fullmatch(line)
    if not m:
        return False
    items = [ISSUE.fullmatch(item) for item in m.group(4).split(", ")]
    return bool(m.group(2)) or all(i and i.group(2) in TYPES for i in items)


class Table:
    """Las filas de la tabla, las líneas de la sección y lo que está mal escrito.

    rows: fila → texto del supuesto. links: fila → (índice del renglón, fecha, huella, issues).
    found: (número de renglón, fila, qué pasa, qué corregir)."""

    def __init__(self, text):
        self.lines = text.split("\n")
        self.rows, self.twice, self.links, self.found = {}, set(), {}, []
        heads, entries = self.read()
        if not self.rows:
            self.add(0, "-", "la tabla no tiene filas", RECOVER)
        if not heads:
            self.add(0, "-", "falta la sección «%s»" % HEADING, RECOVER)
        elif not entries:
            self.add(heads[0], "-", "la sección «%s» no tiene líneas" % HEADING, RECOVER)
        for n in heads[1:]:
            self.add(n, "-", "la sección «%s» está dos veces" % HEADING, "deja una, la del renglón %d" % (heads[0] + 1))
        for n, line in entries:
            self.entry(n, line)
        self.found.sort(key=lambda f: f[0])  # el pre-push muestra los primeros: «falta la sección» va antes que sus líneas sueltas

    def add(self, n, row, what, fix):
        self.found.append((n + 1, row, what, fix))

    def read(self):
        """Los renglones donde abre la sección y los de su lista."""
        heads, entries, inside, listing = [], [], False, False
        for n, raw in enumerate(self.lines):
            line = raw.rstrip("\r")
            if re.match(r"#{1,2} ", line):
                inside, listing = line.rstrip() == HEADING, False
                if inside:
                    heads.append(n)
            elif inside:
                listing = listing or bool(START.match(line))
                if listing and line.strip():
                    entries.append((n, line))
            elif ROW.match(line):
                row = ROW.match(line).group(1)
                if row in self.rows:
                    self.twice.add(row)
                self.rows[row] = (PIPE.split(line) + [""])[2]
            elif link_line(line):
                self.add(n, line.split()[1].rstrip(":"), "la línea está fuera de la sección «%s»" % HEADING, "muévela con las demás")
        return heads, entries

    def entry(self, n, line):
        m = LINE.fullmatch(line)
        if not m:
            self.add(n, "-", "línea mal formada: «%s»" % line[:80], "va en un solo renglón: " + SHAPE)
            return
        row, date, seal, issues = m.groups()
        if row not in self.rows:
            self.add(n, row, "la tabla no tiene esa fila", "si se retiró, quita la línea; si no, corrige el ID o escribe la fila como `| %s | …`" % row)
        elif row in self.twice:
            self.add(n, row, "la tabla trae esa fila dos veces: no se sabe con cuál se cotejó", "deja una")
        if row in self.links:
            self.add(n, row, "la fila ya tiene línea, en el renglón %d" % (self.links[row][0] + 1), "junta sus issues en una sola")
            return
        self.links[row] = (n, date, seal, issues)
        if date is None:
            self.add(n, row, "la línea no está sellada", SEAL % row)
        elif not real_date(date):
            self.add(n, row, "la fecha %s no existe" % date, SEAL % row)
        seen = set()
        for item in issues.split(", "):
            i = ISSUE.fullmatch(item)
            if not i:
                self.add(n, row, "no es un número de issue y un tipo: «%s»" % item[:40], "va así: " + SHAPE)
                continue
            number, kind = i.groups()
            if kind not in TYPES:
                self.add(n, row, "el tipo «%s» no existe" % kind[:40], "usa uno de: " + ", ".join(TYPES))
            if number in seen:
                self.add(n, row, "el issue %s está repetido" % number, "déjalo una vez, con un tipo")
            seen.add(number)

    def stale(self):
        return [row for row, (_, _, seal, _) in self.links.items() if seal and row in self.rows and seal != fingerprint(self.rows[row])]

    def seal(self, row, date):
        n, _, _, issues = self.links[row]
        cr = "\r" if self.lines[n].endswith("\r") else ""
        self.lines[n] = "- %s (%s, %s): %s%s" % (row, date, fingerprint(self.rows[row]), issues, cr)


def report(found, out):
    for n, row, what, fix in found:
        print("%s:%d\t%s\t%s\t%s" % (TABLE, n, row, what, fix), file=out)


def seal(table, path, rows, date):
    # La falta de sello y la fecha imposible las arregla este mismo paso: no lo frenan, tampoco las de otra línea
    pending = [f for f in table.found if f[3] != SEAL % f[1]]
    pending += [(0, r, "la fila no tiene línea en la sección", "escríbela sin el paréntesis y vuelve a sellar") for r in rows if r not in table.links]
    if pending:
        report(pending, sys.stdout)
        print("no se selló nada: corrige antes lo de arriba", file=sys.stderr)
        return 1
    for r in rows:
        table.seal(r, date)
    with open(path + ".tmp", "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(table.lines))
    os.replace(path + ".tmp", path)  # un corte a media escritura no se lleva lo que no está confirmado
    print("selladas con fecha %s: %s" % (date, ", ".join(rows)))
    return 0


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", newline="\n")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    help="raíz del árbol (por defecto, el repo del script)")
    how = ap.add_mutually_exclusive_group()
    how.add_argument("--stale", action="store_true", help="lista las líneas atrasadas")
    how.add_argument("--seal", nargs="+", metavar="R<n>", help="sella la línea de esas filas")
    ap.add_argument("--date", help="fecha del cotejo que se sella, AAAA-MM-DD (por defecto, hoy)")
    args = ap.parse_args()
    if not os.path.isdir(args.root):
        ap.error("no es un directorio: " + args.root)
    if args.date is not None and not (args.seal and real_date(args.date)):
        ap.error("--date va con --seal y es una fecha AAAA-MM-DD")
    path = os.path.join(args.root, *TABLE.split("/"))
    try:
        with open(path, encoding="utf-8", newline="") as f:
            table = Table(f.read())
    except (OSError, UnicodeDecodeError) as e:
        report([(0, "-", "no se pudo leer la tabla: %s" % type(e).__name__, RECOVER)], sys.stderr if args.stale else sys.stdout)
        return 1
    if args.seal:
        return seal(table, path, args.seal, args.date or datetime.date.today().isoformat())

    stale = table.stale()
    if args.stale:
        if table.found:
            report(table.found, sys.stderr)
            return 1
        for row in stale:
            print("%s\t%s\t%s" % (row, table.links[row][1], table.links[row][3]))
        return 0
    report(table.found, sys.stdout)
    print("hallazgos: %d · líneas: %d · enlaces: %d · atrasadas: %d%s" % (
        len(table.found), len(table.links), sum(len(issues.split(", ")) for _, _, _, issues in table.links.values()), len(stale),
        " (--stale las lista)" if stale else ""), file=sys.stderr)
    return 1 if table.found else 0


if __name__ == "__main__":
    sys.exit(main())
