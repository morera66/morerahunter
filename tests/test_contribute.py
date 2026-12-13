"""Tests del endpoint de contribución (la mina opt-in de humanos)."""
from conftest import STANDARD, login

_AD = {"platform": "meta", "advertiser": "TestBrand", "product_name": "Widget",
       "ad_text": "hola", "landing_url": "https://testbrand.com/p/1", "niche": "Health"}


def test_contribute_inserts_and_dedups(client):
    r = client.post("/api/v1/contribute", json={"ads": [_AD]})
    assert r.status_code == 200
    data = r.json()
    assert data["ok"] is True
    assert data["recibidos"] == 1
    assert data["nuevos"] == 1

    # Mismo anuncio otra vez => deduplicado (0 nuevos).
    r2 = client.post("/api/v1/contribute", json={"ads": [_AD]})
    assert r2.json()["nuevos"] == 0


def test_contribute_empty_is_400(client):
    r = client.post("/api/v1/contribute", json={"ads": []})
    assert r.status_code == 400


def test_contribute_page_requires_login(client):
    r = client.get("/app/contribute", follow_redirects=False)
    assert r.status_code == 303

    login(client, STANDARD)
    r = client.get("/app/contribute")
    assert r.status_code == 200
    assert "Aportar anuncio" in r.text
