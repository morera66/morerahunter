"""API JSON. Feed del Ad Library (búsqueda + filtros). Sin límites de plan."""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlmodel import Session, select

from ..auth_utils import current_user
from ..db import engine
from ..models import Store, TrackedBrand
from ..queries import search_ads

router = APIRouter(prefix="/api")


@router.get("/ads")
def ads_feed(request: Request,
             platform: str = "", niche: str = "", search: str = "",
             searchin: str = "all",
             days_running: int = 0, reach: int = 0, adspend: int = 0,
             adscore: int = 0, store_traffic: int = 0,
             scaling: int = 0, store_created: int = 0,
             page: int = 1):
    """Devuelve una página de anuncios. Todos los filtros disponibles, sin límites.
    Sin sesión -> {"paywall": true} (403)."""
    user = current_user(request)
    if not user:
        return JSONResponse({"paywall": True}, status_code=403)

    with Session(engine) as s:
        items, has_more = search_ads(
            s, platform=platform, niche=niche, search=search, searchin=searchin,
            days_running=days_running, reach=reach, adspend=adspend, adscore=adscore,
            store_traffic=store_traffic, scaling=scaling, page=page)
    return {"items": items, "page": page, "has_more": has_more}


@router.get("/magic")
def magic_lookup(request: Request, niche: str = ""):
    """Magic AI (demo): sin visión por ordenador real, cruza con las tiendas
    REALES del almacén y devuelve las de mayor facturación + saturación estimada."""
    user = current_user(request)
    if not user:
        return JSONResponse({"paywall": True}, status_code=403)
    with Session(engine) as s:
        q = select(Store)
        if niche:
            q = q.where(Store.niche == niche)
        stores = s.exec(q.order_by(Store.monthly_revenue.desc()).limit(6)).all()
    items = [{
        "store_id": st.id, "name": st.name, "domain": st.domain,
        "niche": st.niche, "monthly_revenue": st.monthly_revenue,
        "ads_count": st.ads_count, "logo_hue": st.logo_hue,
        "saturation": min(99, 15 + (st.ads_count or 0) * 6),
    } for st in stores]
    return {"items": items}


def _tracked_count(s, user_id: int) -> int:
    return len(s.exec(select(TrackedBrand).where(TrackedBrand.user_id == user_id)).all())


@router.post("/tracker/{store_id}/follow")
def follow_brand(request: Request, store_id: int):
    user = current_user(request)
    if not user:
        return JSONResponse({"paywall": True}, status_code=403)
    with Session(engine) as s:
        existing = s.exec(select(TrackedBrand).where(
            TrackedBrand.user_id == user.id,
            TrackedBrand.store_id == store_id)).first()
        if existing:
            return {"tracked": True, "count": _tracked_count(s, user.id)}
        s.add(TrackedBrand(user_id=user.id, store_id=store_id))
        s.commit()
        count = _tracked_count(s, user.id)
    return {"tracked": True, "count": count}


@router.post("/tracker/{store_id}/unfollow")
def unfollow_brand(request: Request, store_id: int):
    user = current_user(request)
    if not user:
        return JSONResponse({"paywall": True}, status_code=403)
    with Session(engine) as s:
        existing = s.exec(select(TrackedBrand).where(
            TrackedBrand.user_id == user.id,
            TrackedBrand.store_id == store_id)).first()
        if existing:
            s.delete(existing)
            s.commit()
        count = _tracked_count(s, user.id)
    return {"tracked": False, "count": count}
