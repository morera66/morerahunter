"""La "mina" de datos, versión legítima: contribución opt-in de HUMANOS.

Igual que la extensión de navegador del original, pero con personas reales que,
con su consentimiento, aportan anuncios que han visto. NO son bots: es un
endpoint que recibe anuncios y los mete por el mismo pipeline (fuente=contrib).

    POST /api/v1/contribute   { "ads": [ {platform, advertiser, ad_text, ...} ] }

Si se define WH_CONTRIB_KEY, hay que mandar la cabecera `X-Contrib-Key`.
"""
from __future__ import annotations

import hashlib
from typing import Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from ..config import CONTRIB_KEY, NICHES
from ..ingest.base import RawAd
from ..ingest.pipeline import ingest

router = APIRouter(prefix="/api/v1", tags=["contribute"])


class ContribAd(BaseModel):
    platform: str = "meta"
    advertiser: str = ""
    product_name: str = ""
    ad_text: str = ""
    domain: str = ""
    landing_url: str = ""
    niche: str = "Health"
    external_id: Optional[str] = None


class ContribPayload(BaseModel):
    ads: list[ContribAd] = Field(default_factory=list)


class _ListSource:
    """Fuente push: envuelve los anuncios aportados para pasarlos por el pipeline."""
    name = "contrib"

    def __init__(self, ads: list[RawAd]):
        self._ads = ads

    def fetch(self, limit: int = 1000) -> list[RawAd]:
        return self._ads[:limit]


def _domain_of(a: ContribAd) -> str:
    if a.domain:
        return a.domain.strip().lower()
    url = a.landing_url
    if "://" in url:
        return url.split("://", 1)[1].split("/", 1)[0].lower()
    return "desconocido.com"


def _external_id(a: ContribAd, domain: str) -> str:
    if a.external_id:
        return a.external_id
    seed = f"{domain}|{a.ad_text}|{a.product_name}".encode("utf-8")
    return "c-" + hashlib.sha1(seed).hexdigest()[:16]  # nosec: id de dedup, no cripto


@router.post("/contribute")
def contribute(payload: ContribPayload,
               x_contrib_key: Optional[str] = Header(default=None)):
    if CONTRIB_KEY and x_contrib_key != CONTRIB_KEY:
        raise HTTPException(status_code=401, detail="clave de contribución inválida")
    if not payload.ads:
        raise HTTPException(status_code=400, detail="no se enviaron anuncios")

    raws: list[RawAd] = []
    for a in payload.ads:
        domain = _domain_of(a)
        raws.append(RawAd(
            external_id=_external_id(a, domain),
            source="contrib",
            platform=(a.platform or "meta").lower(),
            advertiser=a.advertiser or domain,
            store_name=a.advertiser or domain,
            product_name=a.product_name or "Producto",
            ad_text=a.ad_text[:400],
            domain=domain,
            landing_url=a.landing_url,
            niche=a.niche if a.niche in NICHES else "Health",
        ))

    res = ingest(_ListSource(raws), limit=len(raws))
    return {
        "ok": True,
        "recibidos": len(raws),
        "nuevos": res.new_ads,
        "actualizados": res.updated_ads,
        "tiendas_nuevas": res.new_stores,
    }
