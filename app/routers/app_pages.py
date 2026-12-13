"""Pantallas internas (requieren sesión): dashboard, ad library, stores, etc."""
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Session, select

from ..auth_utils import current_user
from ..config import NICHES, PLATFORMS
from ..db import engine
from ..models import Ad, ApiKey, Category, Product, Store, TrackedBrand
from ..routers.public_api import new_api_key

router = APIRouter(prefix="/app")
templates = None  # inyectado desde main.py


def _guard(request: Request):
    user = current_user(request)
    if not user:
        return None, RedirectResponse("/login", status_code=303)
    return user, None


def _ctx(request, user, **extra):
    base = {"request": request, "user": user, "niches": NICHES, "platforms": PLATFORMS}
    base.update(extra)
    return base


@router.get("", response_class=HTMLResponse)
def dashboard(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        cats = s.exec(select(Category).order_by(Category.rank)).all()
        top_stores = s.exec(select(Store).order_by(Store.monthly_revenue.desc()).limit(6)).all()
    return templates.TemplateResponse("app/dashboard.html",
                                      _ctx(request, user, categories=cats, top_stores=top_stores))


@router.get("/ads", response_class=HTMLResponse)
def ad_library(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    return templates.TemplateResponse("app/ad_library.html", _ctx(request, user))


@router.get("/stores", response_class=HTMLResponse)
def stores(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        rows = s.exec(select(Store).order_by(Store.monthly_revenue.desc()).limit(40)).all()
    return templates.TemplateResponse("app/stores.html", _ctx(request, user, stores=rows))


@router.get("/stores/{store_id}", response_class=HTMLResponse)
def store_detail(request: Request, store_id: int):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        store = s.get(Store, store_id)
        if not store:
            return RedirectResponse("/app/stores", status_code=303)
        ads = s.exec(select(Ad).where(Ad.store_id == store_id).limit(12)).all()
        is_tracked = s.exec(select(TrackedBrand).where(
            TrackedBrand.user_id == user.id,
            TrackedBrand.store_id == store_id)).first() is not None
        hooks = sorted({a.ad_text for a in ads})[:6]
        landing_pages = sorted({a.landing_url for a in ads if a.landing_url})[:6]
    return templates.TemplateResponse("app/store_detail.html",
                                      _ctx(request, user, store=store, ads=ads,
                                           is_tracked=is_tracked, hooks=hooks,
                                           landing_pages=landing_pages))


@router.get("/tracker", response_class=HTMLResponse)
def tracker(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        tracked = s.exec(select(Store, TrackedBrand).join(
            TrackedBrand, TrackedBrand.store_id == Store.id).where(
            TrackedBrand.user_id == user.id).order_by(
            TrackedBrand.created_at.desc())).all()
        stores = [st for st, _ in tracked]
    return templates.TemplateResponse("app/tracker.html",
                                      _ctx(request, user, stores=stores,
                                           count=len(stores)))


@router.get("/trends", response_class=HTMLResponse)
def trends(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    from datetime import date, timedelta
    recent_cutoff = date.today() - timedelta(days=30)
    with Session(engine) as s:
        top_advertisers = s.exec(
            select(Store).order_by(Store.ads_count.desc()).limit(10)).all()
        new_stores = s.exec(
            select(Store).order_by(Store.created_at.desc()).limit(8)).all()
        scaling_rows = s.exec(
            select(Ad, Store).join(Store, Ad.store_id == Store.id)
            .where(Ad.scaling == True)  # noqa: E712
            .order_by(Ad.adscore.desc()).limit(12)).all()
        recent_launch_count = len(s.exec(
            select(Ad).where(Ad.created_at >= recent_cutoff)).all())
    return templates.TemplateResponse("app/trends.html",
                                      _ctx(request, user,
                                           top_advertisers=top_advertisers,
                                           new_stores=new_stores,
                                           scaling=scaling_rows,
                                           recent_launch_count=recent_launch_count))


@router.get("/tiktok", response_class=HTMLResponse)
def tiktok_shop(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        products = s.exec(select(Product).order_by(Product.revenue.desc()).limit(40)).all()
    return templates.TemplateResponse("app/tiktok_shop.html",
                                      _ctx(request, user, products=products))


@router.get("/magic-ai", response_class=HTMLResponse)
def magic_ai(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    return templates.TemplateResponse("app/magic_ai.html", _ctx(request, user))


@router.get("/contribute", response_class=HTMLResponse)
def contribute_page(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        contributed = len(s.exec(select(Ad).where(Ad.source == "contrib")).all())
    return templates.TemplateResponse("app/contribute.html",
                                      _ctx(request, user, contributed=contributed))


@router.get("/api", response_class=HTMLResponse)
def api_page(request: Request):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        keys = s.exec(select(ApiKey).where(ApiKey.user_id == user.id)
                      .order_by(ApiKey.created_at.desc())).all()
    origin = str(request.base_url).rstrip("/")
    return templates.TemplateResponse("app/api.html",
                                      _ctx(request, user, keys=keys, origin=origin))


@router.post("/api/keys")
def api_key_create(request: Request, label: str = Form("default")):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        s.add(ApiKey(user_id=user.id, key=new_api_key(), label=(label or "default")[:40]))
        s.commit()
    return RedirectResponse("/app/api", status_code=303)


@router.post("/api/keys/{key_id}/revoke")
def api_key_revoke(request: Request, key_id: int):
    user, redirect = _guard(request)
    if redirect:
        return redirect
    with Session(engine) as s:
        row = s.get(ApiKey, key_id)
        if row and row.user_id == user.id:
            s.delete(row)
            s.commit()
    return RedirectResponse("/app/api", status_code=303)
