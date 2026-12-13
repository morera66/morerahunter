"""Servidor MCP de MoreraHunter (como el MCP del original).

Expone la búsqueda sobre TU almacén a clientes MCP (Claude, Cursor...). Usa la
misma clave `mh_...` que la API REST. El servidor REST debe estar en marcha.

Arranque (con el server REST ya corriendo):

    set MH_API_KEY=mh_...
    set MH_BASE_URL=http://127.0.0.1:8000
    python -m app.mcp_server

Config en un cliente MCP (ejemplo):
    {"command": "python", "args": ["-m", "app.mcp_server"],
     "env": {"MH_API_KEY": "mh_...", "MH_BASE_URL": "http://127.0.0.1:8000"}}
"""
from __future__ import annotations

import json
import os
import urllib.parse
import urllib.request

try:
    # mcp >= 2.x: FastMCP se renombró a MCPServer (misma API .tool()/.run()).
    from mcp.server.mcpserver import MCPServer as _Server
except ModuleNotFoundError:
    try:
        from mcp.server.fastmcp import FastMCP as _Server  # mcp 1.x
    except ModuleNotFoundError as exc:  # pragma: no cover
        raise SystemExit(
            "Falta el paquete 'mcp'. Instálalo con:\n"
            "  .\\.venv\\Scripts\\python.exe -m pip install mcp\n"
        ) from exc

BASE = os.environ.get("MH_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
KEY = os.environ.get("MH_API_KEY", "").strip()

mcp = _Server("MoreraHunter")


def _get(path: str, params: dict) -> dict:
    url = f"{BASE}{path}?{urllib.parse.urlencode({k: v for k, v in params.items() if v != ''})}"
    req = urllib.request.Request(url, headers={"X-API-Key": KEY,
                                               "User-Agent": "morerahunter-mcp"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # nosec: base local/propia
        return json.loads(resp.read().decode("utf-8"))


@mcp.tool()
def search_ads(search: str = "", platform: str = "", niche: str = "",
               scaling: int = 0, adscore: int = 0, page: int = 1) -> dict:
    """Busca anuncios en el almacén de MoreraHunter (el corazón de la app)."""
    return _get("/api/v1/ads", {"search": search, "platform": platform,
                                "niche": niche, "scaling": scaling,
                                "adscore": adscore, "page": page})


@mcp.tool()
def list_stores(search: str = "", niche: str = "", page: int = 1) -> dict:
    """Lista/busca tiendas por nombre, dominio o nicho."""
    return _get("/api/v1/stores", {"search": search, "niche": niche, "page": page})


@mcp.tool()
def get_store(store_id: int) -> dict:
    """Ficha de una tienda con sus anuncios, personas y ángulos."""
    return _get(f"/api/v1/stores/{store_id}", {})


@mcp.tool()
def tiktok_products(page: int = 1) -> dict:
    """Productos de TikTok Shop ordenados por ingresos."""
    return _get("/api/v1/tiktok-shop/products", {"page": page})


if __name__ == "__main__":
    mcp.run()
