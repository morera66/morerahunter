# Graph Report - winninghunter-clone  (2026-12-20)

## Corpus Check
- Corpus is ~13,046 words - fits in a single context window. You may not need a graph.

## Summary
- 322 nodes · 717 edges · 12 communities (11 shown, 1 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 67 edges (avg confidence: 0.92)
- Token cost: 95,375 input · 0 output

## Community Hubs (Navigation)
- Ingest Pipeline Core
- Data Models & Search
- Ad Sources & Contributions
- Internal App Pages
- Config, DB & Public Auth
- Meta API Source & MCP
- Tests & Dependencies
- JSON API & Brand Tracker
- GitHub Actions Collector
- App Startup & Scheduler
- Ad Library Frontend

## God Nodes (most connected - your core abstractions)
1. `RawAd` - 22 edges
2. `Store` - 20 edges
3. `ingest()` - 18 edges
4. `Ad` - 18 edges
5. `_guard()` - 15 edges
6. `User` - 13 edges
7. `ApiKey` - 12 edges
8. `base_app.html (app layout + sidebar)` - 12 edges
9. `TrackedBrand` - 11 edges
10. `_ctx()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `Meta niche sweep (META_SWEEP + paging)` --references--> `MetaAdLibrarySource`  [EXTRACTED]
  CLAUDE.md → app/ingest/sources/meta_ad_library.py
- `Ingest method: collect -> dedup -> upsert -> enrich -> own store` --references--> `lifespan()`  [EXTRACTED]
  CLAUDE.md → app/main.py
- `base_app.html (app layout + sidebar)` --implements--> `Visual style (Geist font, #2563eb accent, near-black bg)`  [INFERRED]
  app/templates/app/base_app.html → SPEC.md
- `Ingest method: collect -> dedup -> upsert -> enrich -> own store` --references--> `RawAd`  [EXTRACTED]
  CLAUDE.md → app/ingest/base.py
- `Ingest method: collect -> dedup -> upsert -> enrich -> own store` --references--> `SyntheticSource`  [EXTRACTED]
  CLAUDE.md → app/ingest/sources/synthetic.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Internal app pages extending base_app.html** — app_templates_app_base_app, app_templates_app_ad_library, app_templates_app_api, app_templates_app_contribute, app_templates_app_dashboard, app_templates_app_magic_ai, app_templates_app_store_detail, app_templates_app_stores, app_templates_app_tiktok_shop, app_templates_app_tracker, app_templates_app_trends [EXTRACTED 1.00]
- **Opt-in contribution flow into ingest pipeline** — app_templates_app_contribute_contrib_form_submit, app_routers_contribute_contribute, app_ingest_pipeline_ingest, claude_opt_in_mine [INFERRED 0.85]
- **API key access surface (REST + MCP)** — app_templates_app_api, app_routers_public_api, app_routers_public_api_require_key, app_mcp_server, app_models_apikey [INFERRED 0.85]

## Communities (12 total, 1 thin omitted)

### Community 0 - "Ingest Pipeline Core"
Cohesion: 0.09
Nodes (15): init_db(), Source, _enrich(), ingest(), IngestResult, _upsert_store(), main(), get_source() (+7 more)

### Community 1 - "Data Models & Search"
Cohesion: 0.10
Nodes (20): ApiKey, Category, Product, User, _utcnow(), search_ads(), ads(), me() (+12 more)

### Community 2 - "Ad Sources & Contributions"
Cohesion: 0.08
Nodes (14): RawAd, _slug(), SyntheticSource, ContribAd, ContribPayload, contribute(), _domain_of(), _external_id() (+6 more)

### Community 3 - "Internal App Pages"
Cohesion: 0.15
Nodes (26): Store, ad_library(), api_key_create(), api_key_revoke(), api_page(), contribute_page(), _ctx(), dashboard() (+18 more)

### Community 4 - "Config, DB & Public Auth"
Cohesion: 0.10
Nodes (16): _normalize(), landing(), login_page(), login_submit(), logout(), signup_page(), signup_submit(), hash_password() (+8 more)

### Community 5 - "Meta API Source & MCP"
Cohesion: 0.10
Nodes (11): _days_running(), _domain_from(), MetaAdLibrarySource, _platform_from(), _get(), get_store(), list_stores(), search_ads() (+3 more)

### Community 6 - "Tests & Dependencies"
Cohesion: 0.10
Nodes (12): requirements.txt (fastapi, sqlmodel, mcp, psycopg...), requirements-dev.txt (pytest, httpx), client(), _db(), login(), test_all_filters_available_for_any_user(), test_bad_login(), test_login_ok() (+4 more)

### Community 7 - "JSON API & Brand Tracker"
Cohesion: 0.14
Nodes (12): current_user(), plan_priority(), TrackedBrand, ads_feed(), follow_brand(), magic_lookup(), _tracked_count(), unfollow_brand() (+4 more)

### Community 8 - "GitHub Actions Collector"
Cohesion: 0.08
Nodes (23): concurrency, cancel-in-progress, group, DATABASE_URL, WH_META_COUNTRIES, WH_META_TOKEN, jobs, recolectar (+15 more)

### Community 9 - "App Startup & Scheduler"
Cohesion: 0.15
Nodes (3): IngestScheduler, health(), lifespan()

### Community 10 - "Ad Library Frontend"
Cohesion: 0.48
Nodes (6): card(), load(), params(), showUpgrade(), val(), ad_library.html template

## Ambiguous Edges - Review These
- `Plans and limits removed (full access)` → `#upgrade-modal (shown on {upgrade:...})`  [AMBIGUOUS]
  app/templates/app/base_app.html · relation: conceptually_related_to

## Knowledge Gaps
- **3 isolated node(s):** `Ad Library filters (platform, niche, days_running, reach, adspend, adscore, scaling, store_traffic, store_created)`, `reference/ public sources (landing.html, fetchwrapper.js, query-surface.js...)`, `Search scopes (all/advertiser/product/domain/landing url/page)`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 107 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `RawAd` connect `Ad Sources & Contributions` to `Ingest Pipeline Core`, `Meta API Source & MCP`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `RawAd` (e.g. with `_enrich()` and `_upsert_store()`) actually correct?**
  _`RawAd` has 5 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Ad Library filters (platform, niche, days_running, reach, adspend, adscore, scaling, store_traffic, store_created)`, `reference/ public sources (landing.html, fetchwrapper.js, query-surface.js...)`, `Search scopes (all/advertiser/product/domain/landing url/page)` to the rest of the system?**
  _3 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Ingest Pipeline Core` be split into smaller, more focused modules?**
  _Cohesion score 0.08985200845665962 - nodes in this community are weakly interconnected._
- **Why does `Store` connect `Internal App Pages` to `Ingest Pipeline Core`, `Data Models & Search`, `JSON API & Brand Tracker`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 10 inferred relationships involving `Store` (e.g. with `search_ads()` and `magic_lookup()`) actually correct?**
  _`Store` has 10 INFERRED edges - model-reasoned connections that need verification._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Plans and limits removed (full access)` and `#upgrade-modal (shown on {upgrade:...})`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._