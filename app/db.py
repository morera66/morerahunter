"""Motor de base de datos y utilidades de sesión.

Por defecto usa SQLite (local, archivo en data/). Si existe la variable de
entorno DATABASE_URL (p. ej. una Postgres de Neon), usa esa en su lugar: así
el mismo código vale para el recolector en la nube (GitHub Actions -> Neon) y
para la web en local, compartiendo el mismo almacén.
"""
import os

from sqlmodel import Session, SQLModel, create_engine

from .config import DB_PATH

_DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()


def _normalize(url: str) -> str:
    """Normaliza la URL de Postgres al driver psycopg v3."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


if _DATABASE_URL:
    # Postgres (Neon u otra). pool_pre_ping evita conexiones muertas tras pausas.
    engine = create_engine(_normalize(_DATABASE_URL), echo=False, pool_pre_ping=True)
else:
    # SQLite local (desarrollo y tests).
    engine = create_engine(f"sqlite:///{DB_PATH}", echo=False,
                           connect_args={"check_same_thread": False})


def init_db() -> None:
    import app.models  # noqa: F401  (registra las tablas)
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
