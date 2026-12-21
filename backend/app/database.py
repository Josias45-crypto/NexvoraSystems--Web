from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import get_settings

settings = get_settings()

_is_sqlite = settings.DATABASE_URL.startswith("sqlite")
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if _is_sqlite else {},
)

if _is_sqlite:

    @event.listens_for(engine, "connect")
    def _sqlite_fk_on(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


BACKEND_DIR = Path(__file__).resolve().parent.parent


def _alembic_config():
    from alembic.config import Config

    cfg = Config(str(BACKEND_DIR / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND_DIR / "migrations"))
    return cfg


def init_db() -> None:
    """Aplica las migraciones de Alembic hasta la última versión.

    Bases creadas antes de Alembic (fases 1–2, con create_all) se "estampan" en la revisión
    que corresponde a su esquema y luego se actualizan.
    """
    from alembic import command
    from sqlalchemy import inspect

    from . import models  # noqa: F401  (registra los modelos)

    if _is_sqlite:
        db_path = settings.DATABASE_URL.removeprefix("sqlite:///")
        if db_path and db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    cfg = _alembic_config()
    with engine.begin() as conn:
        cfg.attributes["connection"] = conn
        insp = inspect(conn)
        if not insp.has_table("alembic_version") and insp.has_table("services"):
            if insp.has_table("audit_log"):
                command.stamp(cfg, "0003")
            elif insp.has_table("posts"):
                command.stamp(cfg, "0002")
            else:
                command.stamp(cfg, "0001")
        command.upgrade(cfg, "head")
