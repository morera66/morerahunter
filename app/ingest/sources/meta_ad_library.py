"""Adapter de la Meta Ad Library API **oficial**, con barrido por nichos.

Esta es la vía legítima: la API pública de la biblioteca de anuncios de Meta,
con TU token (`WH_META_TOKEN`), respetando sus términos y sus límites de uso.
No scrapea ni evade nada; pide a Meta por la puerta de delante.

Cada `fetch()` ataca el SIGUIENTE par (término, nicho) del barrido (config
`META_SWEEP`) y pagina sus resultados. Así, pasada tras pasada, se acumula
cobertura amplia por nichos (el "volumen" sale de sumar consultas, no de evadir).

Si no hay token, `fetch()` lanza un error claro (no hay datos falsos aquí).
Docs: https://www.facebook.com/ads/library/api/
"""
from __future__ import annotations

import itertools
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone

from sqlmodel import Session

from ...config import META_COUNTRIES, META_SWEEP
from ...db import engine
from ...models import SweepState
from ..base import RawAd

_API = "https://graph.facebook.com/v21.0/ads_archive"
_FIELDS = ",".join([
    "id", "page_name", "ad_creative_bodies", "ad_creative_link_captions",
    "ad_creative_link_titles", "ad_delivery_start_time", "ad_delivery_stop_time",
    "publisher_platforms", "ad_snapshot_url", "eu_total_reach",
])


def _days_running(start: str, stop: str = "") -> int:
    """Días activo REALES a partir de las fechas de entrega de la API."""
    if not start:
        return 0
    try:
        s = date.fromisoformat(start[:10])
    except ValueError:
        return 0
    end = date.today()
    if stop:
        try:
            end = date.fromisoformat(stop[:10])
        except ValueError:
            pass
    return max(0, (end - s).days)


def _domain_from(caption: str, page_name: str) -> str:
    cap = (caption or "").strip().lower()
    if cap:
        return cap.replace("https://", "").replace("http://", "").split("/")[0]
    slug = "".join(c for c in page_name.lower() if c.isalnum()) or "tienda"
    return f"{slug}.com"


def _platform_from(publisher_platforms) -> str:
    pubs = {p.lower() for p in (publisher_platforms or [])}
    if "tiktok" in pubs:
        return "tiktok"
    if "google" in pubs:
        return "google"
    if "pinterest" in pubs:
        return "pinterest"
    return "meta"  # facebook / instagram / audience_network / messenger


class MetaAdLibrarySource:
    """Fuente real: Meta Ad Library API oficial, barriendo nichos (requiere token)."""
    name = "meta"

    def __init__(self) -> None:
        self.token = os.environ.get("WH_META_TOKEN", "").strip()
        # Combos (término, nicho, país) a barrer, uno por pasada.
        single = os.environ.get("WH_META_QUERY", "").strip()
        pairs = [(single, os.environ.get("WH_META_NICHE", "Health"))] if single \
            else list(META_SWEEP)
        self._combos = [(q, niche, country)
                        for (q, niche) in pairs for country in (META_COUNTRIES or ["US"])]
        self._cycle = itertools.cycle(self._combos)

    def _get(self, url: str) -> dict:
        req = urllib.request.Request(url, headers={"User-Agent": "mh-clone-study"})
        with urllib.request.urlopen(req, timeout=30) as resp:  # nosec: API de Meta
            return json.loads(resp.read().decode("utf-8"))

    # --- Estado de paginación por combo (persistido en la BD) -----------------
    def _load_cursor(self, key: str) -> tuple[str, bool]:
        """Devuelve (after, exhausted) guardados para este combo."""
        with Session(engine) as s:
            st = s.get(SweepState, key)
            if st is None:
                return "", False
            return st.after, st.exhausted

    def _save_cursor(self, key: str, after: str, exhausted: bool,
                     pages_done: int) -> None:
        with Session(engine) as s:
            st = s.get(SweepState, key) or SweepState(key=key)
            st.after = after
            st.exhausted = exhausted
            st.pages = (st.pages or 0) + pages_done
            st.updated_at = datetime.now(timezone.utc)
            s.add(st)
            s.commit()

    def _parse(self, item: dict, niche: str) -> RawAd:
        page_name = item.get("page_name", "") or "Anunciante"
        bodies = item.get("ad_creative_bodies") or [""]
        titles = item.get("ad_creative_link_titles") or [""]
        captions = item.get("ad_creative_link_captions") or [""]
        domain = _domain_from(captions[0], page_name)
        return RawAd(
            external_id=str(item.get("id")),
            source=self.name,
            platform=_platform_from(item.get("publisher_platforms")),
            advertiser=page_name,
            store_name=page_name,
            product_name=(titles[0] or bodies[0] or "Producto")[:80],
            ad_text=bodies[0][:400],
            domain=domain,
            landing_url=f"https://{domain}",
            niche=niche,  # el nicho viene del término del barrido
            snapshot_url=item.get("ad_snapshot_url", "") or "",
            # Datos REALES que sí da la API (transparencia DSA/UE):
            days_running=_days_running(
                item.get("ad_delivery_start_time", ""),
                item.get("ad_delivery_stop_time", ""),
            ),
            reach=int(item.get("eu_total_reach") or 0),
            # adspend no lo da para ads comerciales: lo estima el pipeline.
        )

    def fetch(self, limit: int = 20) -> list[RawAd]:
        if not self.token:
            raise RuntimeError(
                "Falta WH_META_TOKEN. Consigue un token en "
                "https://www.facebook.com/ads/library/api/ y expórtalo para usar "
                "la fuente 'meta'. (Para una demo sin token usa la fuente "
                "'synthetic'.)"
            )
        query, niche, country = next(self._cycle)   # siguiente combo del barrido
        key = f"{query}|{niche}|{country}"

        # Retomamos donde se quedó este combo la última vez (aunque fuera en otra
        # ejecución: el cursor vive en la BD). Si ya se agotó, reempezamos de cero
        # para capturar los anuncios NUEVOS que hayan aparecido desde entonces.
        after, exhausted = self._load_cursor(key)
        if exhausted:
            after = ""

        params = {
            "access_token": self.token,
            "search_terms": query,
            "ad_reached_countries": f"['{country}']",
            "ad_type": "ALL",
            "fields": _FIELDS,
            "limit": min(int(limit), 100),  # máx. por página de la API (100)
        }
        if after:
            params["after"] = after
        url = f"{_API}?{urllib.parse.urlencode(params)}"

        # Paginación oficial: seguimos `paging.next` hasta juntar `limit` o agotar
        # el término. Guardamos el cursor final para continuar en la próxima pasada
        # DONDE NOS QUEDAMOS (no en la página 1). Respeta los límites de la API.
        out: list[RawAd] = []
        next_after = after
        pages = 0
        now_exhausted = False
        try:
            while url and len(out) < limit:
                payload = self._get(url)
                pages += 1
                for item in payload.get("data", []):
                    out.append(self._parse(item, niche))
                    if len(out) >= limit:
                        break
                paging = payload.get("paging") or {}
                next_after = (paging.get("cursors") or {}).get("after", next_after)
                nxt = paging.get("next")
                if not nxt:                 # no hay más páginas: término agotado
                    now_exhausted = True
                    break
                url = nxt
        except urllib.error.HTTPError:
            # Un cursor viejo puede caducar: si lo teníamos, lo reseteamos para
            # reempezar limpio la próxima vez en lugar de atascarnos en él.
            if after:
                self._save_cursor(key, after="", exhausted=False, pages_done=pages)
                return out
            raise                           # token/limite real: que suba el error

        # Si se agotó, guardamos after="" (reempezar); si no, el cursor para seguir.
        self._save_cursor(key, after=("" if now_exhausted else next_after),
                          exhausted=now_exhausted, pages_done=pages)
        return out
