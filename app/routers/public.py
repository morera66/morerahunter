"""Páginas públicas: landing, precios, FAQ, login, signup."""
from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import Session, select

from ..config import PLANS
from ..db import engine
from ..models import User
from ..security import hash_password, verify_password

router = APIRouter()
templates = None  # inyectado desde main.py

FAQ = [
    ("¿Qué es MoreraHunter?",
     "Investigación de mercado y competencia para e-commerce: los anuncios, tiendas, "
     "ofertas y funnels de cada marca de tu nicho en Meta, TikTok, Google y Pinterest."),
    ("¿Para quién es?",
     "Dropshippers, fundadores, equipos creativos y agencias que quieren partir de lo que "
     "ya funciona en lugar de adivinar."),
    ("¿De dónde salen los datos?",
     "En este clon de estudio los datos son FICTICIOS y generados para la demo."),
    ("¿Hay permanencia?",
     "No. En el original puedes cancelar cuando quieras."),
]


@router.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse("landing.html", {
        "request": request, "plans": PLANS, "faq": FAQ,
        "stats": {"ads": "500.000", "shops": "2.250.000", "ads_total": "500M+"},
    })


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, error: str = ""):
    return templates.TemplateResponse("auth.html", {
        "request": request, "mode": "login", "error": error})


@router.get("/signup", response_class=HTMLResponse)
def signup_page(request: Request, error: str = ""):
    return templates.TemplateResponse("auth.html", {
        "request": request, "mode": "signup", "error": error})


@router.post("/login")
def login_submit(request: Request, email: str = Form(...), password: str = Form(...)):
    with Session(engine) as s:
        user = s.exec(select(User).where(User.email == email.lower().strip())).first()
    if not user or not verify_password(password, user.password_hash):
        return RedirectResponse("/login?error=Credenciales+incorrectas", status_code=303)
    request.session["uid"] = user.id
    return RedirectResponse("/app", status_code=303)


@router.post("/signup")
def signup_submit(request: Request, email: str = Form(...), password: str = Form(...),
                  first_name: str = Form(""), last_name: str = Form("")):
    email = email.lower().strip()
    with Session(engine) as s:
        if s.exec(select(User).where(User.email == email)).first():
            return RedirectResponse("/signup?error=Ese+email+ya+existe", status_code=303)
        user = User(email=email, password_hash=hash_password(password),
                    first_name=first_name, last_name=last_name,
                    plan="basic", priority=1)
        s.add(user)
        s.commit()
        s.refresh(user)
    request.session["uid"] = user.id
    return RedirectResponse("/app", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)
