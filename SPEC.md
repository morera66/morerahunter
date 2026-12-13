# SPEC — MoreraHunter (clon de estudio de WinningHunter)

Documento de especificación del proyecto. Distingue lo **público** (reconstruido a partir
del sitio y del código público del original) de lo **diseño propio** (inventado, porque el
interior real está tras login y no es accesible). Todos los datos son **ficticios**.

## 1. Qué es el original
WinningHunter (winninghunter.com) es una herramienta de "ad spy" / investigación de
competencia para e-commerce: biblioteca de anuncios (Meta, TikTok, Google, Pinterest),
seguimiento de tiendas y marcas, TikTok Shop y un buscador por imagen (Magic AI).
La app real vive en `app.winninghunter.com` detrás de registro.

## 2. Fuentes usadas (en `reference/`)
- `landing.html` — página pública (marketing).
- `app-signup.html` — página de registro pública.
- `query-surface.js`, `fetchwrapper.js`, `store-details-nav.js`, `main.js`, `dropdown.js`,
  `signup.js` — JavaScript público de la app, del que se extrajo la mecánica interna.
- `ad-feed-skeleton.css`, `app.css`, `styles.css`, `theme.css` — estilos públicos.

## 3. Mecánica interna recuperada del código real
- Planes y prioridad: **basic=1 ($49), standard=2 ($79), enterprise=3 ($249)**.
- Filtros del Ad Library (nombres reales): platform, niche, days_running, reach, adspend,
  adscore, store_traffic, scaling, store_created.
- Gating por plan (tokens reales): filtros avanzados sin plan → `{"upgrade":"standard_<x>"}`;
  sin sesión → `{"paywall":true}` (HTTP 403); exceso de uso → HTTP 429.
- Ámbitos de búsqueda: all / advertiser / product / domain / landing url / page.
- El front llama a la API por AJAX (patrón de `fetchwrapper.js`).
- **Método de ingesta (el núcleo):** recolectar anuncios de una fuente →
  deduplicar → guardar en almacén propio → enriquecer con métricas estimadas →
  buscar SIEMPRE sobre esa copia, no sobre la plataforma en vivo. Replicamos esa
  *forma* (es una arquitectura, no un dato privado), con la fuente intercambiable.

## 4. Qué se ha construido
Backend FastAPI (Python) + plantillas Jinja2 + JS plano + SQLite (SQLModel).

| Área | Estado | Origen |
|------|--------|--------|
| Landing pública (hero, features, steps, pricing, FAQ, footer) | ✅ Completo | Público (copiado de estructura/contenido) |
| Registro / Login / Logout (sesión, hash PBKDF2) | ✅ Completo | Público (forma) + diseño propio (lógica) |
| Dashboard interno (tiles, ranking de categorías, tiendas top) | ✅ Completo | Diseño propio informado por el original |
| **Ad Library** (feed vía API, filtros, búsqueda, cargar más) | ✅ Completo | Mecánica real recuperada del JS público |
| Planes y límites | ❌ Eliminado a petición | La app va a tope, sin muros ni límites |
| Tiendas (listado + ficha con KPIs y anuncios) | ✅ Básico | Diseño propio informado por el original |
| **Brand Tracker** (seguir marcas, estrategia: personas, ángulos, hooks, landing pages) | ✅ Completo | Funciones reales del original + límite por plan |
| **Tendencias** (los que más anuncian, tiendas nuevas, creativos que escalan) | ✅ Completo | Función real del original ("Los que más anuncian") |
| TikTok Shop (productos, ingresos, creador) | ✅ Básico | Diseño propio |
| Magic AI (subida de imagen → marcas, demo) | ✅ Básico | Diseño propio |
| **Ingesta continua** (recolectar → dedup → upsert → enriquecer → almacén) | ✅ Completo | Método del original replicado (`app/ingest/`), fuente conectable |
| **Fuente Meta oficial** (barrido por nichos + paginación) | ✅ Completo | API oficial Ad Library con tu token (`WH_META_TOKEN`) |
| **Mina opt-in** (`POST /api/v1/contribute` + `/app/contribute`) | ✅ Completo | Contribución consentida de humanos (no bots) |
| **API pública + MCP** (`/api/v1` con `mh_...`, `app/mcp_server.py`) | ✅ Completo | Misma interfaz que la API/MCP del original |
| Datos (anuncios, tiendas, productos, categorías) | ✅ Ficticios | Generados en `seed.py` + ingesta demo |

## 5. Qué se replica y qué no
**Se replica la *forma* (método/arquitectura), no los datos ni el código:**
- El pipeline de ingesta y búsqueda sobre almacén propio (`app/ingest/`).
- La fuente es conectable: demo sin credenciales (`synthetic`) o la **API oficial
  de Meta** con tu propio token (`meta`). No hay scraping ni evasión de bloqueos.

**NO se reproduce (y por qué):**
- Sus **datos reales** (500M anuncios, 2,25M tiendas): están tras login, son suyos.
  Nosotros poblamos con datos ficticios y/o una fuente legítima con tu token.
- El **HTML interno real** y la **lógica exacta** de su backend (solo vemos su JS/CSS
  público); los reconstruimos con criterio propio, no copiados.
- Magic AI real, emails de marcas y la estimación de ingresos con su IA.

## 6. Roadmap (siguientes iteraciones)
- [x] Demo del gating con un usuario Basic (muestra el modal de upgrade: filtro de pago
      → HTTP 403 → modal "Mejora a Standard"). Usuario: basic@morerahunter.local / demo1234.
- [x] Brand Tracker: seguir marcas y ver su estrategia (personas, ángulos, hooks, landing
      pages), con límite de marcas por plan (Basic 2 / Standard 30 / Enterprise 300) y su
      muro de pago al superarlo.
- [x] Página de Tendencias: "los que más anuncian", tiendas nuevas y creativos que escalan.
- [x] Afinar el aspecto visual: tipografía Geist, acento azul (#2563eb) y fondo casi negro
      del original, resplandor del hero, mockup de la app y franja de "trusted by".
- [ ] Paginación real y más variedad en los datos de ejemplo.
- [x] Tests (pytest) de la API y del pipeline de ingesta. Ver `tests/`.
- [x] **Ingesta continua** que replica el método del original: `app/ingest/`
      (fuente demo sin credenciales + adapter de la API oficial de Meta), worker de
      fondo (`WH_INGEST_ENABLED=1`) y CLI (`python -m app.ingest.run --loop`).
- [x] Fuente Meta oficial con **barrido por nichos** y paginación (`META_SWEEP`).
- [x] **Mina opt-in**: endpoint `POST /api/v1/contribute` + página `/app/contribute`
      para que humanos aporten anuncios (source="contrib"), por el mismo pipeline.
- [x] **API pública `/api/v1`** con `X-API-Key` (keys `mh_...`): `/me`, `/ads`,
      `/stores`, `/stores/{id}`, `/tiktok-shop/products`. Página `/app/api` para
      crear/revocar claves. **Servidor MCP** (`app/mcp_server.py`) con las mismas
      herramientas sobre el almacén. Igual que la API+MCP del original.
- [ ] Adapters de más fuentes (TikTok Creative Center, etc.) y Magic AI real.
