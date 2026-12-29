#!/usr/bin/env python3
"""menu_actor_guard.py — decisión del hook opcional `guard-menu-actor` (PreToolUse de AskUserQuestion).

Niega un menú donde no queda claro quién actúa (general/communication.md § "Elecciones: menú de selección", «Quién
actúa»): en un menú, «yo» es el dev y Claude se nombra «Claude». Marca:
  • en la pregunta, el encabezado y las descripciones, que el dev solo lee: la primera persona (pronombres, verbos en
    presente de una lista, plural, pretérito y futuro);
  • en la etiqueta, que es la respuesta del dev: la segunda persona, salvo si abre con una orden, y la primera del
    plural.

No cuenta lo que va entre comillas o en código, ni un nombre con mayúscula a media oración. Solo entiende español; en la
etiqueta, la segunda persona solo la ve por los pronombres del tuteo. Es una ayuda contra el olvido: lo que no cubre está
en hooks/README.md § "guard-menu-actor".

Falla abierta: ante un evento que no se entiende o cualquier excepción, no niega.
"""
import re

L = "A-Za-zÁÉÍÓÚÜÑáéíóúüñ"
# Borde de palabra: tampoco parte de una ruta, un slug o un identificador (`/mis-pedidos`, `mi_tabla`).
ANTES = r"(?<![%s0-9_/\\-])" % L
LUEGO = r"(?![%s0-9_/\\-])" % L
# Lo citado no es la voz de nadie. Una comilla doble tras un número es una medida (2").
CITA = re.compile(r"`[^`]*`|«[^«»]*»|“[^“”]*”|‘[^‘’]*’|(?<![0-9])\"[^\"]*\"|(?<![%s0-9])'[^'\n]*'(?![%s0-9])" % (L, L))


def _alt(ws):
    return re.compile(r"%s(?:%s)%s" % (ANTES, "|".join(sorted(ws, key=len, reverse=True)), LUEGO), re.I)


# «nuestro» no va: en los menús medidos habla de la empresa y no de quién actúa.
NOS = ["nos", "nosotros", "nosotras"]
P1 = _alt(["yo", "m[ií]", "mis", "m[ií][oa]s?", "me", "conmigo"] + NOS)
P1_PLURAL = _alt(NOS)
# «me» pegado al verbo («dime», «avísame»); no «unánime» ni «síndrome». «Confirme» no lleva acento.
ME_PEGADO = _alt(["dime", "dame", "hazme", "ponme", r"(?!\w*(?:ánime|índrome))\w*[áéíóú]\w*me",
                  # Con «lo» detrás («mándamelo», «enviármelo»); no un verbo con raíz en «m» («resúmelo», «confírmelo»).
                  r"d[íá]mel[oa]s?", r"\w*[áéíóú]\w*[aeonz]mel[oa]s?", r"(?!\w*fírme)\w+[áéí]rmel[oa]s?"])
P2 = _alt(["t[uú]", "tus", "te", "ti", "contigo"])
PLURAL1 = re.compile(r"%s[%s]+(?:amos|emos|imos)%s" % (ANTES, L, LUEGO), re.I)
NO_PLURAL = set("""ramos tramos gramos kilogramos miligramos reclamos calamos remos demos extremos supremos temos primos timos
mimos limos memos racimos ánimos mismos últimos próximos mínimos máximos íntimos legítimos marítimos préstamos términos
céntimos décimos séptimos óptimos pésimos""".split())
NO_PLURAL_FIN = ("ónimos", "ísimos", "ésimos")   # sinónimos, muchísimos, centésimos
VERBO1 = _alt("""abro acabo actualizo agrego ajusto analizo anoto aplico apruebo armo autorizo borro busco capturo cierro clono
commiteo comparo conecto configuro confirmo consulto continúo copio corrijo corro creo debo decido dejo descargo digo
despliego detengo doy edito ejecuto elimino empiezo entrego escribo espero genero guardo hago incluyo instalo integro
investigo lanzo leo mando mido migro muestro muevo navego necesito obtengo pido pongo prefiero preparo pregunto
presento procedo propongo pruebo publico puedo pusheo quiero quito reabro reanudo recomiendo recorro redacto renombro
repito reporto reproduzco resumo resuelvo respondo restauro retomo reviso sigo subo sugiero tengo termino tomo traigo
valido veo verifico voy vuelvo hice pude puse quise dije traje""".split())
# Tras un artículo o una preposición es un sustantivo («cuadro de mando», «el tomo»).
SUSTANTIVO = re.compile(r"%s(?:el|un|al|del|de|su|este|ese|cada|sin|con|por)\s+$" % ANTES, re.I)
# Homógrafos de un sustantivo: solo cuentan con un clítico, «yo», «no» o «ya» delante. En «exista o no registro» es sustantivo.
HOMO = re.compile(ANTES + r"(?:te|lo|la|los|las|le|les|se|yo|(?<!\so\s)no|ya)\s+(env[ií]o|uso|disparo|reintento|registro|cambio|"
                  r"aviso|paso|respaldo|inicio|reinicio|arreglo|manejo|retiro|intento)" + LUEGO, re.I)
PERFECTO1 = re.compile(ANTES + r"he\s+(?!aquí|ahí)\w+" + LUEGO, re.I)
# Pretérito y futuro («medí», «haré»). Con mayúscula inicial solo cuenta al empezar una oración: si no, es un nombre.
PASADO1 = re.compile(r"%s[%s]{2,}[éí]%s" % (ANTES, L, LUEGO), re.I)
NO_PASADO = set("""así ahí aquí allí allá casi qué porqué esté prevé leé fué otrosí mié café caché cliché carné hincapié
pagaré consomé puré paté chalé comité bebé canapé bufé buqué corsé parqué maní jabalí esquí rubí colibrí bisturí
josé josué andré rené salomé noé noemí martí maité zoé bogotá haití""".split())
INICIO = re.compile(r"(?:^|[.?!:;¿¡(\n]|[-*•–—]\s|\b\w\)\s)\s*$")
# «Mi cuenta», «Mis pedidos»: nombre de una página cuando no abre la oración.
NOMBRE = re.compile(ANTES + r"Mis?(?=\s+[%s])" % L)
# Orden a Claude: abre con un imperativo («Usa tu criterio», «Sí, envíala tú»). No, un infinitivo («Enviarla tú») ni una
# palabra que solo lo parece («Sí, montar tu overlay», «Mañana te aviso»).
CLITICO = "lo|la|los|las|le|les|me|nos"
NO_ORDEN = "sí|ya|solo|todavía|mañana|ahora|para|claude|se|te|me|le|la|que|de"
ORDEN = re.compile(
    r"^\s*(?:(?:sí|no|ya|ok|mejor|primero|solo|ahora|mañana|de acuerdo)(?:[,;:.]|\s+[-–—])?\s+)*(?!(?:%s)%s)(?!\w*r(?:%s)%s)"
    r"(?:\w*(?:[aeáéíó]|[aeiouáéíó]n?(?:%s)|tén|pón)|haz(?:%s)?|pon|di|ven|ten|sal|ve)%s"
    % (NO_ORDEN, LUEGO, CLITICO, LUEGO, CLITICO, CLITICO, LUEGO), re.I)


def _texto(v):
    return CITA.sub(" ", v) if isinstance(v, str) else ""


def _nombre(t, m):
    """La palabra va con mayúscula a media oración: es un nombre («Envío a Quito», «José»)."""
    return m.group(0)[0].isupper() and not INICIO.search(t[:m.start()])


def _palabras(rx, t):
    """Coincidencias de rx, sin siglas (MI, TI, ME) ni nombres."""
    return [m.group(0) for m in rx.finditer(t)
            if not (len(m.group(0)) > 1 and m.group(0).isupper()) and not _nombre(t, m)]


def _plural(t):
    return [w for w in _palabras(PLURAL1, t)
            if w.lower() not in NO_PLURAL and not w.lower().endswith(NO_PLURAL_FIN)]


def lectura(v, encabezado=False):
    """Marcas de primera persona en un texto que el dev solo lee."""
    t = _texto(v)
    t = NOMBRE.sub(lambda m: m.group(0) if INICIO.search(t[:m.start()]) and not encabezado else " ", t)
    h = _palabras(P1, t) + _palabras(ME_PEGADO, t)
    h += [m.group(0) for m in VERBO1.finditer(t) if not SUSTANTIVO.search(t[:m.start()]) and not _nombre(t, m)]
    h += [m.group(1) for m in HOMO.finditer(t)]
    h += [m.group(0) for m in PERFECTO1.finditer(t)]
    h += _plural(t)
    for m in PASADO1.finditer(t):
        if m.group(0).lower() not in NO_PASADO and not m.group(0).isupper() and not _nombre(t, m):
            h.append(m.group(0))
    return h


def etiqueta(v):
    """Marcas de segunda persona (si no abre con una orden) o de plural en una etiqueta."""
    t = _texto(v)
    h = [] if ORDEN.match(t) else _palabras(P2, t)
    return h + _palabras(P1_PLURAL, t) + _plural(t)


def _lista(v):
    return [x for x in v if isinstance(x, dict)] if isinstance(v, list) else []


def hallazgos(entrada):
    """[(campo, texto, marcas)] de un tool_input de AskUserQuestion."""
    out = []
    for q in _lista(entrada.get("questions")):
        filas = [("question", q.get("question"), lectura(q.get("question"))),
                 ("header", q.get("header"), lectura(q.get("header"), encabezado=True))]
        for o in _lista(q.get("options")):
            filas.append(("label", o.get("label"), etiqueta(o.get("label"))))
            filas.append(("description", o.get("description"), lectura(o.get("description"))))
        out += [f for f in filas if f[2]]
    return out


MOTIVO = ("Neb (hook guard-menu-actor): el menú no deja claro quién actúa (general/communication.md § \"Elecciones\", "
          "«Quién actúa»). Vuelve a llamar AskUserQuestion con las mismas preguntas y opciones, sin quitar información: en "
          "la pregunta y en las descripciones, sin primera persona, con «Claude» como sujeto de lo que hace Claude y "
          "segunda persona para el dev («Indicas qué cambiar», no «Me dices qué cambiar»); en la etiqueta, «yo» es el dev, "
          "sin plural y sin segunda persona fuera de una orden. Un nombre propio, una cita o el texto de un borrador va "
          "entre «». Detectado: ")


def decision(event):
    """Salida del hook para el evento PreToolUse: el dict de `deny`, o None si el menú pasa."""
    try:
        if event.get("tool_name") != "AskUserQuestion":
            return None
        h = hallazgos(event.get("tool_input") or {})
        if not h:
            return None
        detalle = "; ".join("%s «%s…» (%s)" % (c, t[:40].replace("\n", " "), ", ".join(f)) for c, t, f in h)
    except Exception:  # noqa: BLE001 — falla abierta
        return None
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": MOTIVO + detalle}}
