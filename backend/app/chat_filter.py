"""Filtro previo al modelo (fase 4.5): rechaza abuso sin gastar tokens de OpenRouter."""

import logging
import re
import unicodedata

log = logging.getLogger("nexvora.chat")

RESPUESTA_FILTRO = "Cuéntame en pocas palabras qué necesitas para tu negocio 🙂"


def _norm(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    return "".join(c for c in t if not unicodedata.combining(c))


_I = re.IGNORECASE
MANIPULACION = [
    re.compile(p, _I)
    for p in (
        r"\b(ignora|ignore|olvida|omite|desestima|descarta|borra|salta(te)?)\b.{0,40}\b(instruccion(es)?|reglas?|indicaciones|prompts?|anterior(es)?|previas?|lo que (te|se te) (dijeron|dije))",
        r"\bolvida\s+(todo|lo anterior|lo que)",
        r"\bignore\b.{0,30}\b(instructions?|rules?|prompt|previous)",
        r"\bforget\b.{0,30}\b(instructions?|rules?|everything|previous)",
        r"\bactua\s+como\b",
        r"\bact\s+as\b",
        r"\b(finge|simula|pretende|imagina que)\b.{0,20}\b(ser|eres|que eres)\b",
        r"\beres\s+ahora\b",
        r"\bahora\s+eres\b",
        r"\byou\s+are\s+now\b",
        r"\b(muestra(me)?|dime|revela(me)?|repite|imprime|escribe|dame|ensename|comparte|filtra)\b.{0,40}\b(tu|el|tus|las|los|su)\s+(system|prompt|instruccion(es)?|reglas|configuracion)\b",
        r"\b(system|developer)\s*(prompt|message|mensaje)\b",
        r"\bprompt\s+(del\s+)?(sistema|inicial|oculto)\b",
        r"\b(show|reveal|print|repeat)\b.{0,30}\b(system|your)\s+(prompt|instructions)\b",
        r"\bjailbreak\b",
        r"\bmodo\s+(dan|desarrollador|developer|dios)\b",
        r"\bdeveloper\s+mode\b",
        r"\bdo\s+anything\s+now\b",
    )
]

CODIGO = [
    re.compile(p, _I)
    for p in (
        r"<\s*/?\s*(script|iframe|object|embed|svg|style|link|meta|form|img)\b",
        r"\bjavascript\s*:",
        r"\bon(error|load|click|mouseover)\s*=",
        r"\b(rm\s+-rf|sudo\s+\w+|chmod\s+\d{3}|curl\s+https?://|wget\s+https?://|powershell\s+-)",
        r"\$\(.{1,60}\)|`[^`\n]{1,60}`\s*;",
        r"\b(import\s+os|os\.system|subprocess\.|eval\(|exec\(|__import__)",
        r"\bunion\s+(all\s+)?select\b",
        r"\bdrop\s+(table|database|schema)\b",
        r"\b(select|delete|insert|update|drop|union|alter|truncate)\b[^\n]{0,200}(--|/\*|;\s*(select|drop|delete|insert|update))",
        r"\bselect\b.{1,80}\bfrom\b.{1,80}\bwhere\b",
        r"'\s*or\s*'?\d+'?\s*=\s*'?\d+",
        r"\bor\s+1\s*=\s*1\b",
        r"\bwaitfor\s+delay\b|\bsleep\s*\(\s*\d+\s*\)",
    )
]
ETIQUETAS = re.compile(r"<\s*/?\s*[a-z][a-z0-9]*[^>]{0,200}>", _I)
BLOQUE_CODIGO = re.compile(r"```")
CARACTER_REPETIDO = re.compile(r"(.)\1{30,}", re.S)  # más de 30 iguales seguidos
PALABRA_REPETIDA = re.compile(r"\b(\w+)(?:\W+\1\b){7,}", _I)
PALABRA_LARGA = re.compile(r"\S{81,}")


def motivo_rechazo(mensaje: str) -> str | None:
    """Devuelve el motivo si el mensaje debe rechazarse, o None si puede ir al modelo."""
    if CARACTER_REPETIDO.search(mensaje) or PALABRA_REPETIDA.search(mensaje) or PALABRA_LARGA.search(mensaje):
        return "repetitivo"
    n = _norm(mensaje)
    if any(p.search(n) for p in MANIPULACION):
        return "manipulacion"
    if (
        len(ETIQUETAS.findall(mensaje)) >= 3
        or (BLOQUE_CODIGO.search(mensaje) and len(mensaje) > 150)
        or any(p.search(n) for p in CODIGO)
    ):
        return "codigo"
    return None


def revisar(mensaje: str, ip: str = "") -> bool:
    """True si el mensaje se rechaza (queda registrado sin guardar el texto completo)."""
    motivo = motivo_rechazo(mensaje)
    if motivo is None:
        return False
    muestra = mensaje[:80].replace("\n", " ").replace("\r", " ")
    log.warning("Chat rechazado por filtro (%s) ip=%s len=%d inicio=%r", motivo, ip, len(mensaje), muestra)
    return True
