"""API pública REST (`/api/v1`) con autenticación por `X-API-Key` (keys `mh_...`).

Igual que la API del original: una clave por usuario, se manda en la cabecera de
cada petición, y lee el almacén propio (anuncios, tiendas, TikTok Shop). La misma
clave sirve para el servidor MCP (ver app/mcp_server.py).
"""
from __future__ import annotations

import secrets

from fastapi import APIRouter, Header, HTTPException
from sqlmodel import Session, select

from ..db import engine
from ..models import ApiKey, Ad, Product, Store, User
from ..queries import PAGE_SIZE, search_ads

router = APIRouter(prefix="/api/v1", tags=["public-api"])


def new_api_key() -> str:
    """Genera una clave con el prefijo de marca, como 'mh_...' del original."""
    return "mh_" + secrets.token_urlsafe(24)


def require_key(x_api_key: str = Header(default="")) -> User:
    """Resuelve el usuario a partir de la cabecera X-API-Key (401 si falta/ inválida)."""
    key = (x_api_key or "").strip()
    if not key:
        raise HTTPException(status_code=401, detail="falta la cabecera X-API-Key")
    with Session(engine) as s:
        row = s.exec(select(ApiKey).where(ApiKey.key == key)).first()
        if not row:
            raise HTTPException(status_code=401, detail="X-API-Key inválida")
        user = s.get(User, row.user_id)
    if not user:
        raise HTTPException(status_code=401, detail="X-API-Key sin usuario")
    return user


@router.get("/me")
def me(x_api_key: str = Header(default="")):
    user = require_key(x_api_key)
    return {"email": user.email, "name": user.first_name, "access": "completo"}


@router.get("/ads")
def ads(x_api_key: str = Header(default=""),
        platform: str = "", niche: str = "", search: str = "", searchin: str = "all",
        days_running: int = 0, reach: int = 0, adspend: int = 0, adscore: int = 0,
        store_traffic: int = 0, scaling: int = 0, page: int = 1):
    """Búsqueda de anuncios sobre el almacén (el corazón de la app), por API."""
    require_key(x_api_key)
    with Session(engine) as s:
        items, has_more = search_ads(
            s, platform=platform, niche=niche, search=search, searchin=searchin,
            days_running=days_running, reach=reach, adspend=adspend, adscore=adscore,
            store_traffic=store_traffic, scaling=scaling, page=page)
    return {"items": items, "page": page, "has_more": has_more, "page_size": PAGE_SIZE}


@router.get("/stores")
def stores(x_api_key: str = Header(default=""),
           search: str = "", niche: str = "", page: int = 1):
    require_key(x_api_key)
    with Session(engine) as s:
        q = select(Store)
        if niche:
            q = q.where(Store.niche == niche)
        if search:
            q = q.where(Store.name.like(f"%{search}%") | Store.domain.like(f"%{search}%"))
        q = q.order_by(Store.monthly_revenue.desc())
        rows = s.exec(q.offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE + 1)).all()
    has_more = len(rows) > PAGE_SIZE
    rows = rows[:PAGE_SIZE]
    items = [{
        "id": st.id, "name": st.name, "domain": st.domain, "niche": st.niche,
        "country": st.country, "monthly_revenue": st.monthly_revenue,
        "monthly_visits": st.monthly_visits, "traffic_score": st.traffic_score,
        "ads_count": st.ads_count,
    } for st in rows]
    return {"items": items, "page": page, "has_more": has_more}


@router.get("/stores/{store_id}")
def store_detail(store_id: int, x_api_key: str = Header(default="")):
    require_key(x_api_key)
    with Session(engine) as s:
        st = s.get(Store, store_id)
        if not st:
            raise HTTPException(status_code=404, detail="tienda no encontrada")
        ads_rows = s.exec(select(Ad).where(Ad.store_id == store_id).limit(24)).all()
    return {
        "id": st.id, "name": st.name, "domain": st.domain, "niche": st.niche,
        "country": st.country, "monthly_revenue": st.monthly_revenue,
        "monthly_visits": st.monthly_visits, "traffic_score": st.traffic_score,
        "personas": st.personas, "angles": st.angles,
        "ads": [{
            "id": a.id, "platform": a.platform, "product_name": a.product_name,
            "ad_text": a.ad_text, "reach": a.reach, "adscore": a.adscore,
            "scaling": a.scaling, "source": a.source,
        } for a in ads_rows],
    }


@router.get("/tiktok-shop/products")
def tiktok_products(x_api_key: str = Header(default=""), page: int = 1):
    require_key(x_api_key)
    with Session(engine) as s:
        rows = s.exec(select(Product).order_by(Product.revenue.desc())
                      .offset((page - 1) * PAGE_SIZE).limit(PAGE_SIZE)).all()
    items = [{
        "id": p.id, "name": p.name, "category": p.category, "price": p.price,
        "rating": p.rating, "reviews": p.reviews, "revenue": p.revenue,
        "creator": p.creator,
    } for p in rows]
    return {"items": items, "page": page}
