"""Contrato de una fuente de anuncios (adapter) y el anuncio en crudo.

Una fuente solo sabe *traer* anuncios en crudo; no toca la base de datos.
De guardar, deduplicar y enriquecer se encarga el pipeline. Así se puede
cambiar de fuente (demo, Meta, TikTok...) sin tocar el resto.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Optional, Protocol, runtime_checkable


@dataclass
class RawAd:
    """Un anuncio tal y como llega de la fuente, antes de normalizar/guardar."""
    external_id: str           # id del anuncio EN la fuente (para deduplicar)
    source: str                # origen: synthetic / meta / tiktok...
    platform: str              # meta / tiktok / google / pinterest
    advertiser: str            # página/anunciante
    product_name: str
    ad_text: str
    domain: str                # dominio de la tienda (clave para upsert)
    landing_url: str = ""
    niche: str = "Health"
    country: str = "US"
    # Señales del anuncio (si la fuente no las da, las estima el pipeline).
    days_running: int = 0
    reach: int = 0
    adspend: int = 0
    adscore: int = 0
    scaling: bool = False
    created_at: Optional[date] = None
    media_hue: int = 210
    snapshot_url: str = ""     # URL de Meta que renderiza el anuncio real (si la da)
    # Señales de la tienda (para crear/actualizar la ficha de tienda).
    store_name: str = ""
    monthly_revenue: int = 0
    monthly_visits: int = 0
    traffic_score: int = 0
    logo_hue: int = 210
    personas: list = field(default_factory=list)
    angles: list = field(default_factory=list)


@runtime_checkable
class Source(Protocol):
    """Adapter de fuente. Implementa `name` y `fetch`."""
    name: str

    def fetch(self, limit: int = 20) -> list[RawAd]:
        """Devuelve hasta `limit` anuncios en crudo recién observados."""
        ...
