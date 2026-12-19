"""Modelos de datos (SQLModel). Todos los datos son FICTICIOS / de ejemplo."""
from datetime import date, datetime, timezone
from typing import Optional
from sqlalchemy import Column, JSON
from sqlmodel import SQLModel, Field


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    password_hash: str
    first_name: str = ""
    last_name: str = ""
    plan: str = "basic"       # basic / standard / enterprise
    priority: int = 1          # 1 / 2 / 3 (nivel de plan)
    created_at: datetime = Field(default_factory=_utcnow)


class Store(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    domain: str = Field(index=True)
    niche: str = Field(index=True)
    country: str = "US"
    monthly_revenue: int = 0   # $ estimado
    monthly_visits: int = 0
    created_at: date = Field(default_factory=date.today)  # alta de la tienda
    ads_count: int = 0
    traffic_score: int = 0     # 0-100 (para filtro store_traffic)
    logo_hue: int = 210        # color placeholder del logo
    # Estrategia de marca (Brand Tracker): generada en seed.py
    personas: list = Field(default_factory=list, sa_column=Column(JSON))
    angles: list = Field(default_factory=list, sa_column=Column(JSON))


class Ad(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    store_id: int = Field(foreign_key="store.id", index=True)
    # Trazabilidad de la ingesta (como en el original: id de la fuente + origen).
    external_id: Optional[str] = Field(default=None, index=True)  # id en la fuente
    source: str = Field(default="seed", index=True)               # seed/demo/meta...
    platform: str = Field(index=True)        # meta/tiktok/google/pinterest
    advertiser: str                          # page name
    ad_text: str
    product_name: str = Field(index=True)
    landing_url: str = ""
    domain: str = ""
    days_running: int = 0
    reach: int = 0
    adspend: int = 0            # $ estimado/día
    adscore: int = 0            # 0-100
    scaling: bool = False
    created_at: date = Field(default_factory=date.today)
    media_hue: int = 210        # color placeholder del creativo
    snapshot_url: str = ""      # URL oficial de Meta que renderiza el anuncio real


class Product(SQLModel, table=True):
    """TikTok Shop."""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    category: str = Field(index=True)
    price: float = 0.0
    rating: float = 0.0
    reviews: int = 0
    revenue: int = 0
    creator: str = ""
    hue: int = 330


class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    revenue: int = 0
    rank: int = 0


class TrackedBrand(SQLModel, table=True):
    """Marca que un usuario sigue (Brand Tracker)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    store_id: int = Field(foreign_key="store.id", index=True)
    created_at: datetime = Field(default_factory=_utcnow)


class SweepState(SQLModel, table=True):
    """Cursor de paginación por combo (término|nicho|país) de la fuente 'meta'.

    Sin esto, cada pasada releía la PÁGINA 1 de cada término y nunca entraba a
    las siguientes: había un techo artificial de ~1ª página por combo. Guardando
    aquí el cursor `after` de Meta, cada pasada continúa donde se quedó la
    anterior —y entre ejecuciones distintas, porque vive en la BD (Neon)—,
    recorriendo TODO el resultado del término. Al agotarlo (`exhausted`), vuelve
    a empezar para capturar los anuncios nuevos que hayan aparecido."""
    key: str = Field(primary_key=True)          # "término|nicho|país"
    after: str = ""                              # cursor paging.cursors.after
    exhausted: bool = False                      # True si ya no hay más páginas
    pages: int = 0                               # páginas recorridas (diagnóstico)
    updated_at: datetime = Field(default_factory=_utcnow)


class ApiKey(SQLModel, table=True):
    """Clave de API/MCP de un usuario (como el 'mh_...' del original)."""
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", index=True)
    key: str = Field(index=True, unique=True)
    label: str = "default"
    created_at: datetime = Field(default_factory=_utcnow)
