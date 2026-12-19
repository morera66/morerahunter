"""Ajustes del proyecto y definición de planes (datos reales del original)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DATA_DIR = PROJECT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
# La ruta de la BD se puede sobrescribir (p. ej. en los tests) con WH_DB_PATH.
DB_PATH = Path(os.environ.get("WH_DB_PATH", DATA_DIR / "morerahunter.db"))

SECRET_KEY = "dev-only-clon-universitario-no-secreto"  # solo desarrollo

# Planes del original. priority = nivel para el gating de filtros.
PLANS = [
    {
        "key": "basic", "name": "Basic", "price": 49, "priority": 1,
        "tracked_brands": 2, "magic_ai": "50/mes", "mcp_api": "100",
        "filters": "Limitados", "support": "24/7",
        "features": ["TikTok Shop", "Magic AI (50/mes)", "Filtros limitados",
                     "Tiendas", "Anuncios", "Tendencias"],
    },
    {
        "key": "standard", "name": "Standard", "price": 79, "priority": 2,
        "tracked_brands": 30, "magic_ai": "200/mes", "mcp_api": "10K+",
        "filters": "Completos", "support": "24/7", "highlight": True,
        "features": ["TikTok Shop", "Magic AI (200/mes)", "Todos los filtros",
                     "Anuncios: Meta, TikTok, Pinterest", "Tiendas", "Tendencias"],
    },
    {
        "key": "enterprise", "name": "Enterprise", "price": 249, "priority": 3,
        "tracked_brands": 300, "magic_ai": "Ilimitado", "mcp_api": "10K+",
        "filters": "Completos", "support": "24/7 chat + llamada semanal",
        "features": ["TikTok Shop", "Magic AI ilimitado", "Todos los filtros",
                     "Anuncios: Meta, TikTok, Pinterest", "Tiendas", "Tendencias"],
    },
]

# Filtros del Ad Library que exigen plan de pago (priority >= 2).
# El valor es el token de "upgrade" que usa el original.
ADVANCED_FILTERS = {
    "adspend": "standard_adspend",
    "days_running": "standard_daysrunning",
    "reach": "standard_reach",
    "store_traffic": "standard_traffic",
    "store_created": "standard_store_created",
    "adscore": "standard_adscore",
    "scaling": "standard_scaling",
}

# Límite de marcas seguidas por nivel de plan (priority -> nº de marcas).
TRACKED_LIMITS = {p["priority"]: p["tracked_brands"] for p in PLANS}

# --- Ingesta continua (replica el método del original) --------------------
# El worker de fondo se activa con WH_INGEST_ENABLED=1. La fuente por defecto
# es la de demo ('synthetic'), que no necesita credenciales. Para datos reales:
# WH_INGEST_SOURCE=meta  WH_META_TOKEN=...
INGEST_ENABLED = os.environ.get("WH_INGEST_ENABLED", "0") == "1"
INGEST_SOURCE = os.environ.get("WH_INGEST_SOURCE", "synthetic")
INGEST_INTERVAL = int(os.environ.get("WH_INGEST_INTERVAL", "30"))  # segundos
INGEST_BATCH = int(os.environ.get("WH_INGEST_BATCH", "12"))        # ads por pasada

# Barrido de nichos para la fuente 'meta': cada pasada ataca el siguiente par
# (término de búsqueda, nicho) contra la API oficial. Así, a lo largo del día,
# se acumula cobertura amplia por nichos (volumen legítimo, puerta de delante).
# Override: WH_META_QUERY (una sola consulta) o WH_META_COUNTRIES (lista CSV).
META_SWEEP = [
    # Términos AMPLIOS de moda femenina. Palabras sueltas y comunes (ES/EN)
    # devuelven muchos más resultados que frases de 2 palabras; con la
    # paginación persistente se recorre TODO el resultado de cada término.
    ("dress", "Womenswear"),
    ("vestido", "Womenswear"),
    ("fashion", "Womenswear"),
    ("moda mujer", "Womenswear"),
    ("ropa mujer", "Womenswear"),
    ("skirt", "Womenswear"),
    ("falda", "Womenswear"),
    ("shapewear", "Womenswear"),
    ("lingerie", "Womenswear"),
    ("bikini", "Womenswear"),
    ("handbag", "Womenswear"),
    ("jewelry", "Womenswear"),
    ("coat", "Womenswear"),
    ("abrigo", "Womenswear"),
    ("boots", "Womenswear"),
    ("leggings", "Womenswear"),
]
META_COUNTRIES = [c.strip() for c in
                  os.environ.get("WH_META_COUNTRIES", "US").split(",") if c.strip()]

# Clave opcional para el endpoint de contribución (la "mina" opt-in de humanos).
CONTRIB_KEY = os.environ.get("WH_CONTRIB_KEY", "").strip()

PLATFORMS = ["meta", "tiktok", "google", "pinterest"]
NICHES = ["Beauty & Personal Care", "Womenswear", "Sports & Outdoor",
          "Skincare", "Home & Garden", "Pet Supplies", "Health",
          "Phones & Electronics", "Toys & Hobbies", "Baby & Maternity"]
