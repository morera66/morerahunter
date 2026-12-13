# MoreraHunter — Manual del proyecto (clon de estudio de WinningHunter)

> Clon de estudio de **winninghunter.com** (herramienta de "ad spy" / investigación de
> competencia para e-commerce). Proyecto universitario. Reconstruye la interfaz pública y
> la mecánica interna a partir del código público del original, con **datos de ejemplo
> propios** (no hay datos reales ni código del original copiado tal cual).

## Qué leer antes de tocar nada
- Este archivo. No hace falta releer todo el proyecto en cada cambio.
- `reference/` = material real descargado del sitio original (SOLO consulta, no se sirve).
- `SPEC.md` = qué es público (copiado) vs. diseño propio (inventado) + cobertura.

## Stack
- **Backend:** FastAPI (Python). Sirve HTML renderizado en servidor (Jinja2) + API JSON.
  Imita la arquitectura del original (server-rendered + JS por página + llamadas AJAX).
- **Frontend:** plantillas Jinja2 + JavaScript plano (sin frameworks) + CSS propio.
- **Datos:** SQLite vía SQLModel, poblado desde `app/seed.py` con datos de ejemplo.
- **Python para todo lo que se pueda** (regla del proyecto).

## Arrancar
```powershell
cd C:\Users\Morera\Desktop\winninghunter-clone
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # si falla por políticas: usa .\.venv\Scripts\python.exe directamente
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed        # crea y puebla la base de datos de ejemplo
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```
Abrir http://127.0.0.1:8000

## Tests
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```
Los tests usan una BD temporal (variable `WH_DB_PATH`) y cubren auth, gating de filtros
y el límite del Brand Tracker. Ver `tests/`.

## Estructura
```
app/
  main.py          # app FastAPI, monta routers y estáticos
  config.py        # ajustes y planes
  db.py            # engine SQLite + sesión
  models.py        # modelos SQLModel (User, Store, Ad, Product, Category)
  seed.py          # genera datos de ejemplo
  queries.py       # búsqueda de anuncios reutilizable (feed interno + API pública)
  mcp_server.py    # servidor MCP (search_ads, list_stores, get_store...)
  routers/
    public.py      # landing, pricing, FAQ, login, signup
    app_pages.py   # pantallas internas (ad library, stores, tiktok, api, aportar)
    api.py         # API JSON interna (feed AJAX del Ad Library, tracker)
    contribute.py  # POST /api/v1/contribute (mina opt-in de humanos)
    public_api.py  # API pública /api/v1 con X-API-Key (mh_...): ads, stores, tiktok
  templates/
  static/css, static/js
data/               # base de datos sqlite (generada, ignorada por git)
reference/          # assets reales del original (consulta)
```

## Mecánica interna real (extraída de reference/)
- Planes y prioridad: basic=1, standard=2, premium=3. Precios: 49 / 79 / 249 $/mes.
- Filtros del Ad Library (nombres reales): platform (meta/tiktok/google/pinterest),
  niche, days_running, reach, adspend, adscore, scaling, store_traffic, store_created.
- Respuestas AJAX en JSON; el front usa un `fetchWrapper` (ver reference/fetchwrapper.js).
- **Método de ingesta (el "corazón"): recolectar → deduplicar → upsert → enriquecer
  → almacén propio.** La búsqueda NO consulta Meta/TikTok en vivo; consulta nuestra
  copia. En `app/ingest/`: `base.py` (RawAd + Source), `pipeline.py` (dedup por
  external_id, upsert tienda por dominio, estimación de adscore/scaling),
  `sources/synthetic.py` (colector de demo, sin credenciales) y
  `sources/meta_ad_library.py` (API oficial de Meta con tu `WH_META_TOKEN`).
  Worker de fondo en el `lifespan` (activar con `WH_INGEST_ENABLED=1`), o a mano:
  `python -m app.ingest.run --loop`.
- **Fuente `meta` con barrido por nichos:** cada pasada ataca el siguiente par
  (término, nicho) de `META_SWEEP` contra la API oficial y pagina (`paging.next`).
  Requiere `WH_META_TOKEN`. Así se acumula cobertura amplia por la puerta de delante.
- **Mina opt-in (humanos, no bots):** `app/routers/contribute.py` expone
  `POST /api/v1/contribute` y la página `/app/contribute` (formulario) para que
  personas reales aporten anuncios que ven; entran por el mismo pipeline
  (source="contrib"). NO se recolecta con bots imitando usuarios (eso es scraping
  que Meta bloquea); la mina es legítima porque son contribuciones consentidas.
- NOTA: los planes y límites se ELIMINARON a petición. La app va a tope, sin muros ni
  límites: todos los filtros disponibles y marcas seguidas ilimitadas. (El código de
  gating se puede recuperar del historial de git si hiciera falta mostrarlo.)

## Decisiones y convenciones
- Todo texto de marca es para un clon de estudio; no se publica como si fuera el original.
- Usuarios de ejemplo (creados en el seed, contraseña demo1234). Ambos con acceso completo:
  - demo@morerahunter.local
  - basic@morerahunter.local
- Los datos (anuncios, tiendas, ingresos) son FICTICIOS y generados; marcados como tales.

## Estado / pendiente
Ver la sección "Roadmap" al final de SPEC.md.
