"""Consultas reutilizables sobre el almacén. Una sola fuente de verdad para la
búsqueda de anuncios, que usan tanto el feed interno (AJAX) como la API pública."""
from __future__ import annotations

from sqlmodel import Session, select

from .models import Ad, Store

PAGE_SIZE = 24


def search_ads(s: Session, *, platform: str = "", niche: str = "", search: str = "",
               searchin: str = "all", days_running: int = 0, reach: int = 0,
               adspend: int = 0, adscore: int = 0, store_traffic: int = 0,
               scaling: int = 0, page: int = 1, page_size: int = PAGE_SIZE):
    """Busca anuncios con los filtros del original. Devuelve (items, has_more)."""
    q = select(Ad, Store).join(Store, Ad.store_id == Store.id)
    if platform:
        q = q.where(Ad.platform == platform)
    if niche:
        q = q.where(Store.niche == niche)
    if search:
        like = f"%{search}%"
        if searchin == "advertiser":
            q = q.where(Ad.advertiser.like(like))
        elif searchin == "domain":
            q = q.where(Ad.domain.like(like))
        elif searchin == "product":
            q = q.where(Ad.product_name.like(like))
        else:
            q = q.where(Ad.ad_text.like(like) | Ad.product_name.like(like))
    if days_running:
        q = q.where(Ad.days_running >= days_running)
    if reach:
        q = q.where(Ad.reach >= reach)
    if adspend:
        q = q.where(Ad.adspend >= adspend)
    if adscore:
        q = q.where(Ad.adscore >= adscore)
    if store_traffic:
        q = q.where(Store.traffic_score >= store_traffic)
    if scaling:
        q = q.where(Ad.scaling == True)  # noqa: E712
    q = q.order_by(Ad.adscore.desc())

    rows = s.exec(q.offset((page - 1) * page_size).limit(page_size + 1)).all()
    has_more = len(rows) > page_size
    rows = rows[:page_size]
    items = [{
        "id": ad.id, "platform": ad.platform, "advertiser": ad.advertiser,
        "ad_text": ad.ad_text, "product_name": ad.product_name,
        "domain": ad.domain, "landing_url": ad.landing_url,
        "days_running": ad.days_running, "reach": ad.reach,
        "adspend": ad.adspend, "adscore": ad.adscore, "scaling": ad.scaling,
        "source": ad.source, "media_hue": ad.media_hue,
        "snapshot_url": ad.snapshot_url,
        "store_id": st.id, "store_name": st.name,
    } for ad, st in rows]
    return items, has_more
