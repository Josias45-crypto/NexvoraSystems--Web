"""Fase 5: horarios libres, confirmar_cita (sin doble reserva), Telegram simulado y recordatorio diario."""

import logging
import threading
from datetime import datetime, time, timedelta

import pytest
from sqlalchemy import delete

from app import agenda, telegram
from app import models as m
from app import scheduler
from app.chat import tool_confirmar_cita, tool_consultar_horarios, tool_guardar_lead
from app.database import SessionLocal

# Lunes 21 dic 2026, 8:00 (hora de Perú). Seed: lunes a sábado 8:00–19:00, citas de 30 min.
LUNES = datetime(2026, 12, 21, 8, 0)


@pytest.fixture
def db(client):
    with SessionLocal() as s:
        s.execute(delete(m.Appointment))
        s.commit()
        yield s
        s.execute(delete(m.Appointment))
        s.commit()


def cita(db, estado="confirmada", fecha=None, **kw):
    c = m.Appointment(nombre=kw.pop("nombre", "Ana"), celular=kw.pop("celular", "987654321"), negocio="Bodega",
                      necesidad="Bot", estado=estado, fecha_hora=fecha, **kw)
    db.add(c)
    db.commit()
    return c


def lead(db, n, sid):
    r = tool_guardar_lead(
        db, {"nombre": f"Cliente {n}", "celular": f"98765432{n}", "negocio": "Bodega", "necesidad": "Un bot"}, "resumen", None, sid
    )
    assert r["ok"]


# --- Horarios libres ---
def test_respeta_availability(db):
    libres = agenda.slots_libres(db, dias=7, ahora=LUNES)
    assert libres[0] == datetime(2026, 12, 21, 9, 0)
    assert all(time(8, 0) <= s.time() <= time(18, 30) for s in libres)
    assert any(s.time() == time(8, 0) for s in libres)  # desde las 8:00 en días siguientes
    assert all(s.weekday() != 6 for s in libres)  # domingo sin atención
    assert {s.minute for s in libres} == {0, 30}
    assert len({s.date() for s in libres}) == 7 and datetime(2026, 12, 27) not in {s.replace(hour=0, minute=0) for s in libres}


def test_domingo_se_salta_y_cuenta_dias_habiles(db):
    # 5 días hábiles desde el jueves 24: jue, vie, sáb, lun 28, mar 29 (el domingo no cuenta).
    dias = {s.date().day for s in agenda.slots_libres(db, dias=5, ahora=datetime(2026, 12, 24, 8, 0))}
    assert dias == {24, 25, 26, 28, 29}


def test_no_ofrece_horario_ocupado(db):
    cita(db, "confirmada", datetime(2026, 12, 21, 9, 0))
    cita(db, "pendiente", datetime(2026, 12, 21, 9, 30))  # no confirmada: no bloquea
    libres = agenda.slots_libres(db, dias=1, ahora=LUNES)
    assert datetime(2026, 12, 21, 9, 0) not in libres
    assert datetime(2026, 12, 21, 9, 30) in libres


def test_cita_desalineada_bloquea_los_dos_horarios_que_pisa(db):
    cita(db, "confirmada", datetime(2026, 12, 21, 9, 15))
    libres = agenda.slots_libres(db, dias=1, ahora=LUNES)
    assert datetime(2026, 12, 21, 9, 0) not in libres and datetime(2026, 12, 21, 9, 30) not in libres
    assert datetime(2026, 12, 21, 10, 0) in libres


def test_no_ofrece_pasado_ni_menos_de_una_hora(db):
    libres = agenda.slots_libres(db, dias=1, ahora=datetime(2026, 12, 21, 10, 10))
    assert libres[0] == datetime(2026, 12, 21, 11, 30)  # 10:10 + 1 h = 11:10 → primer inicio ≥ 11:10


def test_agrupa_por_dia_y_limita(db):
    grupos = agenda.horarios_libres(db, dias=5, ahora=LUNES, maximo=8)
    assert sum(len(g["horas"]) for g in grupos) == 8
    assert grupos[0]["fecha"] == LUNES.date() and len(grupos[0]["horas"]) == 3
    assert [g["fecha"] for g in grupos] == sorted(g["fecha"] for g in grupos)


def test_tool_consultar_horarios(db):
    r = tool_consultar_horarios(db, {"dias": 2})
    assert r["horarios"] and all("valor" in o for d in r["horarios"] for o in d["opciones"])
    assert sum(len(d["opciones"]) for d in r["horarios"]) <= 8
    assert "error" in tool_consultar_horarios(db, {"dias": 99})
    assert "error" in tool_consultar_horarios(db, {"dias": 2, "x": 1})  # campos extra rechazados


def test_sin_availability_no_hay_horarios(db):
    filas = db.query(m.Availability).all()
    datos = [(a.dia_semana, a.hora_inicio, a.hora_fin, a.minutos_por_cita) for a in filas]
    db.execute(delete(m.Availability))
    db.commit()
    try:
        assert agenda.slots_libres(db, ahora=LUNES) == []
        assert tool_consultar_horarios(db, {})["horarios"] == []
    finally:
        db.add_all(m.Availability(dia_semana=d, hora_inicio=a, hora_fin=b, minutos_por_cita=c) for d, a, b, c in datos)
        db.commit()


# --- confirmar_cita ---
def libre(db):
    return agenda.slots_libres(db, dias=3)[0]


def test_confirmar_cita_ok_y_telegram(db, telegram_falso):
    lead(db, 1, "sesion-aaaa-1")
    assert len(telegram_falso) == 1 and "Nuevo lead" in telegram_falso[0] and "Cliente 1" in telegram_falso[0]
    f = libre(db)
    r = tool_confirmar_cita(db, {"fecha_hora": f.strftime("%Y-%m-%dT%H:%M")}, None, "sesion-aaaa-1")
    assert r["ok"]
    c = db.query(m.Appointment).one()
    assert c.estado == "confirmada" and c.fecha_hora == f
    assert len(telegram_falso) == 2 and "Cita confirmada" in telegram_falso[1] and agenda.texto_fecha_hora(f) in telegram_falso[1]
    # el horario ya no se ofrece
    assert f not in agenda.slots_libres(db, dias=3)


def test_lead_repetido_no_duplica_aviso(db, telegram_falso):
    lead(db, 1, "sesion-aaaa-1")
    lead(db, 1, "sesion-aaaa-1")
    assert len(telegram_falso) == 1 and db.query(m.Appointment).count() == 1


def test_confirmar_sin_lead_o_horario_invalido(db):
    f = libre(db).strftime("%Y-%m-%dT%H:%M")
    assert "error" in tool_confirmar_cita(db, {"fecha_hora": f}, None, "sesion-sin-lead")
    lead(db, 1, "sesion-aaaa-1")
    for malo in ("mañana", "2026-12-27T10:00", "2030-01-05T10:00", "2026-12-22T03:00", f.replace(":00", ":10")):
        assert "error" in tool_confirmar_cita(db, {"fecha_hora": malo}, None, "sesion-aaaa-1"), malo
    assert db.query(m.Appointment).one().estado == "pendiente_agendar"


def test_no_confirma_horario_ya_tomado(db):
    lead(db, 1, "sesion-aaaa-1")
    lead(db, 2, "sesion-bbbb-2")
    f = libre(db).strftime("%Y-%m-%dT%H:%M")
    assert tool_confirmar_cita(db, {"fecha_hora": f}, None, "sesion-aaaa-1")["ok"]
    r = tool_confirmar_cita(db, {"fecha_hora": f}, None, "sesion-bbbb-2")
    assert "error" in r and "otro" in r["error"]
    assert db.query(m.Appointment).filter_by(estado="confirmada").count() == 1


def test_carrera_dos_peticiones_solo_una_gana(db):
    lead(db, 1, "sesion-aaaa-1")
    lead(db, 2, "sesion-bbbb-2")
    f = libre(db).strftime("%Y-%m-%dT%H:%M")
    barrera = threading.Barrier(2)
    res: dict[str, dict] = {}

    def pedir(sid):
        with SessionLocal() as s:
            barrera.wait()
            res[sid] = tool_confirmar_cita(s, {"fecha_hora": f}, None, sid)

    hilos = [threading.Thread(target=pedir, args=(sid,)) for sid in ("sesion-aaaa-1", "sesion-bbbb-2")]
    [h.start() for h in hilos]
    [h.join() for h in hilos]
    assert sorted("ok" in r for r in res.values()) == [False, True], res
    assert db.query(m.Appointment).filter_by(estado="confirmada").count() == 1


def test_indice_unico_en_la_bd(db):
    from sqlalchemy.exc import IntegrityError

    f = datetime(2026, 12, 22, 10, 0)
    cita(db, "confirmada", f)
    with pytest.raises(IntegrityError):
        cita(db, "confirmada", f, celular="999999999")
    db.rollback()
    cita(db, "cancelada", f, celular="999999998")  # las canceladas no bloquean


# --- Telegram ---
def test_enviar_telegram_real_llama_a_la_api_simulada(monkeypatch):
    """La función verdadera (no la del fixture) contra un httpx simulado: URL, cuerpo y manejo de errores."""
    from app.config import get_settings

    cfg = get_settings()
    monkeypatch.setattr(cfg, "TELEGRAM_BOT_TOKEN", "123:TOKEN")
    monkeypatch.setattr(cfg, "TELEGRAM_CHAT_ID", "555")
    import importlib

    real = importlib.reload(telegram)  # el fixture reemplazó enviar_telegram; se recarga el módulo original
    llamadas = []

    class R:
        def __init__(self, code):
            self.status_code, self.text = code, "x"

    def ok(url, json, timeout):
        llamadas.append((url, json))
        return R(200)

    monkeypatch.setattr(real.httpx, "post", ok)
    assert real.enviar_telegram("hola") is True
    assert llamadas == [("https://api.telegram.org/bot123:TOKEN/sendMessage", {"chat_id": "555", "text": "hola", "disable_web_page_preview": True})]

    monkeypatch.setattr(real.httpx, "post", lambda *a, **k: R(400))
    assert real.enviar_telegram("hola") is False

    def caido(*a, **k):
        raise real.httpx.ConnectError("sin red https://api.telegram.org/bot123:TOKEN/sendMessage")

    monkeypatch.setattr(real.httpx, "post", caido)
    assert real.enviar_telegram("hola") is False  # no lanza


def test_telegram_fallo_no_registra_token(monkeypatch, caplog):
    import importlib

    from app.config import get_settings

    cfg = get_settings()
    monkeypatch.setattr(cfg, "TELEGRAM_BOT_TOKEN", "123:SECRETO")
    monkeypatch.setattr(cfg, "TELEGRAM_CHAT_ID", "555")
    real = importlib.reload(telegram)

    def caido(*a, **k):
        raise real.httpx.ConnectError("fallo en https://api.telegram.org/bot123:SECRETO/sendMessage")

    monkeypatch.setattr(real.httpx, "post", caido)
    with caplog.at_level(logging.ERROR):
        assert real.enviar_telegram("x") is False
    assert "SECRETO" not in caplog.text and "ConnectError" in caplog.text


def test_telegram_sin_configurar_no_llama(monkeypatch):
    import importlib

    real = importlib.reload(telegram)
    monkeypatch.setattr(real.httpx, "post", lambda *a, **k: pytest.fail("no debe llamar sin token"))
    assert real.enviar_telegram("x") is False


# --- Recordatorio diario ---
def test_recordatorio_con_citas(db, telegram_falso):
    cita(db, "confirmada", datetime(2026, 12, 22, 15, 0), nombre="Luis", celular="911111111")
    cita(db, "confirmada", datetime(2026, 12, 22, 9, 30), nombre="Ana", celular="922222222")
    cita(db, "pendiente", datetime(2026, 12, 22, 11, 0), nombre="NoVa")
    cita(db, "cancelada", datetime(2026, 12, 22, 12, 0), nombre="Cancelada")
    cita(db, "confirmada", datetime(2026, 12, 23, 9, 0), nombre="Mañana")
    assert scheduler.recordatorio_diario(db, ahora=datetime(2026, 12, 22, 7, 0)) is True
    assert len(telegram_falso) == 1
    t = telegram_falso[0]
    assert t.startswith("Hoy tienes 2 citas") and t.index("Ana") < t.index("Luis")
    assert "09:30" in t and "15:00" in t
    assert all(x not in t for x in ("NoVa", "Cancelada", "Mañana"))


def test_recordatorio_sin_citas_no_manda(db, telegram_falso):
    cita(db, "confirmada", datetime(2026, 12, 23, 9, 0))
    assert scheduler.recordatorio_diario(db, ahora=datetime(2026, 12, 22, 7, 0)) is False
    assert telegram_falso == []


def test_recordatorio_una_cita_en_singular(db, telegram_falso):
    cita(db, "confirmada", datetime(2026, 12, 22, 9, 0))
    scheduler.recordatorio_diario(db, ahora=datetime(2026, 12, 22, 7, 0))
    assert telegram_falso[0].startswith("Hoy tienes 1 cita ")


def test_job_programado_a_las_7_hora_peru(monkeypatch):
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "SCHEDULER_ENABLED", True)
    scheduler.iniciar()
    try:
        job = scheduler._scheduler.get_job("recordatorio_diario")
        assert job and "hour='7'" in str(job.trigger) and str(job.trigger.timezone) == "America/Lima"
    finally:
        scheduler.detener()


# --- Panel admin: reprogramar ---
def test_admin_reprograma_y_avisa(admin, db, telegram_falso):
    c, h = admin
    cita_ = cita(db, "confirmada", datetime(2026, 12, 22, 10, 0), nombre="Rosa")
    r = c.patch(f"/api/admin/appointments/{cita_.id}", json={"fecha_hora": "2026-12-23T16:30:00"}, headers=h)
    assert r.status_code == 200 and r.json()["fecha_hora"].startswith("2026-12-23T16:30")
    assert len(telegram_falso) == 1
    t = telegram_falso[0]
    assert t.startswith("🔄 Cita reprogramada") and "Rosa" in t and "martes 22 de diciembre, 10:00" in t and "miércoles 23 de diciembre, 16:30" in t


def test_admin_cambiar_estado_no_avisa(admin, db, telegram_falso):
    c, h = admin
    cita_ = cita(db, "confirmada", datetime(2026, 12, 22, 10, 0))
    assert c.patch(f"/api/admin/appointments/{cita_.id}", json={"estado": "completada"}, headers=h).status_code == 200
    assert telegram_falso == []


def test_admin_no_reprograma_sobre_horario_ocupado(admin, db, telegram_falso):
    c, h = admin
    cita(db, "confirmada", datetime(2026, 12, 22, 10, 0))
    otra = cita(db, "confirmada", datetime(2026, 12, 22, 12, 0), celular="900000001")
    r = c.patch(f"/api/admin/appointments/{otra.id}", json={"fecha_hora": "2026-12-22T10:15:00"}, headers=h)
    assert r.status_code == 409 and "otra cita" in r.json()["detail"]
    assert telegram_falso == []
    db.refresh(otra)
    assert otra.fecha_hora == datetime(2026, 12, 22, 12, 0)


def test_admin_confirmar_sin_fecha_422(admin, db):
    c, h = admin
    p = cita(db, "pendiente_agendar", None)
    assert c.patch(f"/api/admin/appointments/{p.id}", json={"estado": "confirmada"}, headers=h).status_code == 422


# --- Flujo completo por el endpoint del chat (modelo simulado) ---
def test_flujo_chat_datos_horarios_confirmacion(client, db, telegram_falso):
    from app.main import app
    from app.routers.chat import _llm
    from tests.test_chat import FakeLLM, llamada, texto

    sid = "sesion-flujo-1"
    datos = {"nombre": "María Pérez", "celular": "987654321", "negocio": "Panadería", "necesidad": "Atender pedidos"}
    f = libre(db).strftime("%Y-%m-%dT%H:%M")
    fake = FakeLLM(
        llamada("guardar_lead", datos), llamada("consultar_horarios", {"dias": 3}, "c2"), texto("Tengo estos horarios: …"),
        llamada("confirmar_cita", {"fecha_hora": f}, "c3"), texto("¡Listo, quedó confirmada!"),
    )
    app.dependency_overrides[_llm] = lambda: fake
    try:
        r1 = client.post("/api/chat/message", json={"session_id": sid, "mensaje": "Soy María, 987654321", "historial": []})
        assert r1.status_code == 200 and r1.json()["lead_guardado"]
        horarios = [x for x in fake.llamadas[2][0] if x["role"] == "tool"][-1]["content"]
        assert f in horarios  # el modelo recibió los horarios reales
        r2 = client.post("/api/chat/message", json={"session_id": sid, "mensaje": "El primero", "historial": [
            {"role": "user", "content": "Soy María"}, {"role": "assistant", "content": "Tengo estos horarios"}]})
        assert r2.status_code == 200
    finally:
        app.dependency_overrides.pop(_llm, None)
    c = db.query(m.Appointment).one()
    assert c.estado == "confirmada" and c.fecha_hora.strftime("%Y-%m-%dT%H:%M") == f and c.session_id == sid
    assert [t.split("\n")[0] for t in telegram_falso] == ["🆕 Nuevo lead desde el chat", "✅ Cita confirmada"]


def test_prompt_ya_no_dice_que_no_hay_agenda(db):
    from app.chat import construir_system_prompt, herramientas

    p = construir_system_prompt(db)
    assert "aún NO existe" not in p and "consultar_horarios" in p and "confirmar_cita" in p
    assert {"consultar_horarios", "confirmar_cita"} <= {t["function"]["name"] for t in herramientas(db)}


def test_log_de_httpx_no_expone_el_token():
    import logging

    from app.main import app  # noqa: F401  (configura el logging al importar)

    assert logging.getLogger("httpx").getEffectiveLevel() >= logging.WARNING
