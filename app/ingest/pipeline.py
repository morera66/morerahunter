"""El pipeline de ingesta: dedup -> upsert tienda -> upsert anuncio -> enriquecer.

Es el corazón del método del original: en vez de preguntar a Meta/TikTok en
cada búsqueda, recolectamos una vez, normalizamos y guardamos en NUESTRO
almacén; luego la búsqueda va siempre contra ese almacén (rápida y propia).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date

from sqlmodel import Session, select

from ..db import engine
from ..models import Ad, Store
from .base import RawAd


@dataclass
class IngestResult:
    fetched: int = 0      # anuncios traídos por la fuente
    new_ads: int = 0      # anuncios nuevos insertados
    updated_ads: int = 0  # anuncios ya conocidos (refrescados)
    new_stores: int = 0   # tiendas nuevas creadas

    def __str__(self) -> str:
        return (f"traídos={self.fetched} nuevos={self.new_ads} "
                f"actualizados={self.updated_ads} tiendas_nuevas={self.new_stores}")


def _enrich(raw: RawAd) -> RawAd:
    """Rellena las métricas derivadas que la fuente no trae (como hace el original).

    adscore es una estimación 0-100 a partir de alcance, días activo y escalado;
    es una HEURÍSTICA propia (el original también estima, no lo mide Meta)."""
    if raw.adscore <= 0:
        reach_pts = min(60, raw.reach / 100_000)          # hasta 60 por alcance
        life_pts = min(25, raw.days_running / 4)           # hasta 25 por longevidad
        scale_pts = 15 if raw.scaling else 0               # 15 si está escalando
        raw.adscore = max(1, min(100, int(reach_pts + life_pts + scale_pts)))
    if not raw.scaling:
        # Escala si tiene buen alcance y lleva poco corriendo (señal de empuje).
        raw.scaling = raw.reach > 500_000 and raw.days_running < 45
    if raw.created_at is None:
        raw.created_at = date.today()
    if not raw.store_name:
        raw.store_name = raw.advertiser
    return raw


def _upsert_store(s: Session, raw: RawAd, result: IngestResult) -> Store:
    store = s.exec(select(Store).where(Store.domain == raw.domain)).first()
    if store is None:
        store = Store(
            name=raw.store_name or raw.advertiser, domain=raw.domain,
            niche=raw.niche, country=raw.country,
            monthly_revenue=raw.monthly_revenue, monthly_visits=raw.monthly_visits,
            traffic_score=raw.traffic_score, logo_hue=raw.logo_hue,
            personas=raw.personas, angles=raw.angles,
        )
        s.add(store)
        s.commit()
        s.refresh(store)
        result.new_stores += 1
    else:
        # Refrescamos señales si la fuente trae datos mejores.
        if raw.monthly_revenue:
            store.monthly_revenue = raw.monthly_revenue
        if raw.monthly_visits:
            store.monthly_visits = raw.monthly_visits
        if raw.traffic_score:
            store.traffic_score = raw.traffic_score
        s.add(store)
    return store


def ingest(source, limit: int = 20, session: Session | None = None) -> IngestResult:
    """Ejecuta una pasada de ingesta con la fuente dada."""
    result = IngestResult()
    own_session = session is None
    s = session or Session(engine)
    try:
        raws = source.fetch(limit=limit)
        result.fetched = len(raws)
        for raw in raws:
            raw = _enrich(raw)
            store = _upsert_store(s, raw, result)

            existing = s.exec(
                select(Ad).where(Ad.external_id == raw.external_id,
                                 Ad.source == raw.source)
            ).first()
            if existing is None:
                s.add(Ad(
                    store_id=store.id, external_id=raw.external_id, source=raw.source,
                    platform=raw.platform, advertiser=raw.advertiser,
                    product_name=raw.product_name, ad_text=raw.ad_text,
                    landing_url=raw.landing_url, domain=raw.domain,
                    days_running=raw.days_running, reach=raw.reach,
                    adspend=raw.adspend, adscore=raw.adscore, scaling=raw.scaling,
                    created_at=raw.created_at, media_hue=raw.media_hue,
                    snapshot_url=raw.snapshot_url,
                ))
                store.ads_count = (store.ads_count or 0) + 1
                s.add(store)
                result.new_ads += 1
            else:
                # Ya lo conocíamos: refrescamos sus métricas (como el original,
                # que re-observa el mismo anuncio y actualiza alcance/gasto).
                existing.days_running = raw.days_running
                existing.reach = raw.reach
                existing.adspend = raw.adspend
                existing.adscore = raw.adscore
                existing.scaling = raw.scaling
                if raw.snapshot_url:
                    existing.snapshot_url = raw.snapshot_url
                s.add(existing)
                result.updated_ads += 1
        s.commit()
    finally:
        if own_session:
            s.close()
    return result
