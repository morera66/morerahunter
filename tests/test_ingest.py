"""Tests del pipeline de ingesta: inserta, deduplica y enriquece."""
from sqlmodel import Session, func, select

from app.db import engine
from app.ingest import ingest
from app.ingest.base import RawAd
from app.ingest.sources import get_source
from app.models import Ad


class FakeSource:
    """Fuente de test con anuncios fijos (para comprobar la deduplicación)."""
    name = "test"

    def __init__(self, ads):
        self._ads = ads

    def fetch(self, limit=20):
        return self._ads[:limit]


def _raw(i):
    return RawAd(external_id=f"t-{i}", source="test", platform="meta",
                 advertiser=f"Store{i}", product_name="Widget",
                 ad_text="hola", domain=f"store{i}.com",
                 reach=600_000, days_running=10, niche="Health")


def _count():
    with Session(engine) as s:
        return s.exec(select(func.count()).select_from(Ad)).one()


def test_ingest_inserts_and_dedups(client):  # client => BD sembrada
    before = _count()
    res = ingest(FakeSource([_raw(1), _raw(2)]))
    assert res.new_ads == 2
    assert res.new_stores == 2
    assert _count() == before + 2

    # Segunda pasada con los MISMOS external_id: no duplica, actualiza.
    res2 = ingest(FakeSource([_raw(1), _raw(2)]))
    assert res2.new_ads == 0
    assert res2.updated_ads == 2
    assert _count() == before + 2


def test_enrich_estimates_adscore_and_scaling(client):
    res = ingest(FakeSource([_raw(99)]))
    assert res.new_ads == 1
    with Session(engine) as s:
        ad = s.exec(select(Ad).where(Ad.external_id == "t-99")).first()
    assert 1 <= ad.adscore <= 100          # se estimó (venía en 0)
    assert ad.scaling is True              # 600k alcance y <45 días => escalando


def test_synthetic_source_produces_ads(client):
    source = get_source("synthetic")
    res = ingest(source, limit=5)
    assert res.fetched == 5
    assert res.new_ads >= 1
