"""Utilidades de sesión de usuario."""
from typing import Optional

from sqlmodel import Session, select

from .db import engine
from .models import User


def current_user(request) -> Optional[User]:
    uid = request.session.get("uid")
    if not uid:
        return None
    with Session(engine) as s:
        return s.get(User, uid)


def plan_priority(request) -> int:
    u = current_user(request)
    return u.priority if u else 0
