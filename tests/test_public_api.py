"""Tests de la API pública REST (/api/v1) con autenticación por X-API-Key."""
from sqlmodel import Session, select

from app.db import engine
from app.models import ApiKey, User
from app.routers.public_api import new_api_key
from conftest import STANDARD


def _make_key() -> str:
    with Session(engine) as s:
        user = s.exec(select(User).where(User.email == STANDARD)).first()
        key = new_api_key()
        s.add(ApiKey(user_id=user.id, key=key))
        s.commit()
    return key


def test_api_requires_key(client):
    assert client.get("/api/v1/ads").status_code == 401


def test_api_bad_key(client):
    r = client.get("/api/v1/ads", headers={"X-API-Key": "mh_noexiste"})
    assert r.status_code == 401


def test_api_ads_with_key(client):
    key = _make_key()
    r = client.get("/api/v1/ads", headers={"X-API-Key": key},
                   params={"search": "Pillow", "searchin": "product"})
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    for ad in data["items"]:
        assert "pillow" in ad["product_name"].lower()


def test_api_me(client):
    key = _make_key()
    r = client.get("/api/v1/me", headers={"X-API-Key": key})
    assert r.status_code == 200
    assert r.json()["email"] == STANDARD


def test_api_stores_and_key_prefix(client):
    key = _make_key()
    assert key.startswith("mh_")
    r = client.get("/api/v1/stores", headers={"X-API-Key": key})
    assert r.status_code == 200
    assert "items" in r.json()
