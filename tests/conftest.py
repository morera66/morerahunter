"""Configuración de los tests: base de datos temporal y cliente de prueba."""
import os
import tempfile
from pathlib import Path

import pytest

# Debe definirse ANTES de importar la app, porque config.DB_PATH se lee al importar.
_TMP_DB = Path(tempfile.gettempdir()) / "morerahunter_test.db"
os.environ["WH_DB_PATH"] = str(_TMP_DB)


@pytest.fixture(scope="session", autouse=True)
def _db():
    if _TMP_DB.exists():
        _TMP_DB.unlink()
    from app.seed import build
    build()  # crea usuarios demo + datos de ejemplo en la BD temporal
    yield
    # Cerrar la conexión antes de borrar (Windows bloquea el fichero si no).
    from app.db import engine
    engine.dispose()
    try:
        _TMP_DB.unlink(missing_ok=True)
    except PermissionError:
        pass  # el SO liberará el fichero temporal más tarde


@pytest.fixture
def client():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as c:
        yield c


def login(client, email, password="demo1234"):
    """Inicia sesión y deja la cookie en el cliente."""
    return client.post("/login", data={"email": email, "password": password},
                       follow_redirects=False)


STANDARD = "demo@morerahunter.local"
BASIC = "basic@morerahunter.local"
