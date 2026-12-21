"""Chat IA público. Rate limit por IP y por sesión; el modelo nunca bloquea el resto del sitio."""

import logging

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import schemas as s
from ..chat_filter import RESPUESTA_FILTRO, revisar
from ..chat import LLM, LLMError, bienvenida, get_llm, responder
from ..config import get_settings
from ..database import get_db
from ..quote_service import setting_map
from ..security import client_ip, public_limiter, rate_limit

log = logging.getLogger("nexvora.chat")
router = APIRouter(prefix="/api/chat", tags=["chat"])


def _chat_limit(request: Request) -> None:
    cfg = get_settings()
    rate_limit("chat", cfg.CHAT_RATE_MAX, cfg.CHAT_RATE_VENTANA_MIN * 60)(request)


def _llm(db: Session = Depends(get_db)) -> LLM:
    return get_llm(db)


@router.get("/welcome", response_model=s.ChatWelcomeOut)
def welcome(request: Request, db: Session = Depends(get_db)):
    # Tope de conversaciones nuevas por IP (la bienvenida marca el inicio de una conversación).
    cfg = get_settings()
    if not public_limiter.hit(f"chat-conv:{client_ip(request)}", cfg.CHAT_CONV_MAX, cfg.CHAT_CONV_VENTANA_MIN * 60):
        return s.ChatWelcomeOut(
            mensaje="Has iniciado varias conversaciones en poco tiempo. Espera unos minutos para empezar otra "
            "o escríbenos por WhatsApp.",
            limite=True,
        )
    return s.ChatWelcomeOut(mensaje=bienvenida(db))


def _limite(db: Session) -> s.ChatOut:
    wa = setting_map(db).get("contacto_whatsapp", "")
    cuando = f" ({wa})" if wa else ""
    return s.ChatOut(
        respuesta="Llegamos al máximo de mensajes de esta conversación. Para seguir, escríbenos por "
        f"WhatsApp{cuando} y con gusto te atendemos.",
        limite=True,
    )


@router.post("/message", response_model=s.ChatOut, dependencies=[Depends(_chat_limit)])
def mensaje(body: s.ChatIn, request: Request, db: Session = Depends(get_db), llm: LLM = Depends(_llm)):
    tope = get_settings().CHAT_MAX_MENSAJES
    # Tope por conversación: por el historial enviado y por un contador de sesión en el servidor
    # (el historial lo controla el cliente, así que no basta por sí solo).
    if len(body.historial) + 1 > tope or not public_limiter.hit(f"chat-sesion:{body.session_id}", max(1, tope // 2), 86_400):
        return _limite(db)
    if revisar(body.mensaje, client_ip(request)):  # antes de OpenRouter: no gasta tokens
        return s.ChatOut(respuesta=RESPUESTA_FILTRO)
    try:
        texto, lead = responder(db, llm, [t.model_dump() for t in body.historial], body.mensaje, request, body.session_id)
    except LLMError:
        raise HTTPException(503, "El asistente no está disponible. Intenta de nuevo o escríbenos por WhatsApp.")
    return s.ChatOut(respuesta=texto, lead_guardado=lead)
