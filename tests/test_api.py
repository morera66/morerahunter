"""Tests de la API y del comportamiento de la app (sin límites de plan)."""
from conftest import BASIC, STANDARD, login


# --- Autenticación ---------------------------------------------------------

def test_feed_requires_auth(client):
    r = client.get("/api/ads")
    assert r.status_code == 403
    assert r.json().get("paywall") is True


def test_login_ok(client):
    r = login(client, STANDARD)
    assert r.status_code == 303
    assert r.headers["location"] == "/app"


def test_bad_login(client):
    r = login(client, STANDARD, password="malcontraseña")
    assert r.status_code == 303
    assert "error" in r.headers["location"]


# --- Búsqueda y filtros (todos disponibles, sin límites) -------------------

def test_search_basic_filters(client):
    login(client, STANDARD)
    r = client.get("/api/ads", params={"platform": "meta", "niche": "Health"})
    assert r.status_code == 200
    assert "items" in r.json()


def test_all_filters_available_for_any_user(client):
    # Cualquier usuario puede usar los filtros avanzados: ya no hay gating.
    login(client, BASIC)
    r = client.get("/api/ads", params={"adspend": 100, "scaling": 1, "adscore": 50})
    assert r.status_code == 200
    assert "items" in r.json()


def test_search_by_text(client):
    login(client, STANDARD)
    r = client.get("/api/ads", params={"search": "Pillow", "searchin": "product"})
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    for ad in data["items"]:
        assert "pillow" in ad["product_name"].lower()


# --- Brand Tracker: sin límite ---------------------------------------------

def test_unlimited_tracking(client):
    login(client, BASIC)
    for sid in range(1, 8):
        client.post(f"/api/tracker/{sid}/unfollow")  # reset
    for sid in range(1, 8):
        r = client.post(f"/api/tracker/{sid}/follow")
        assert r.status_code == 200
        assert r.json()["tracked"] is True
    for sid in range(1, 8):
        client.post(f"/api/tracker/{sid}/unfollow")


# --- Páginas internas requieren sesión ------------------------------------

def test_app_pages_redirect_when_anonymous(client):
    for path in ("/app", "/app/ads", "/app/stores", "/app/tracker", "/app/trends"):
        r = client.get(path, follow_redirects=False)
        assert r.status_code == 303
        assert r.headers["location"] == "/login"
