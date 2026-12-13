"""Fuente de DEMO: simula la llegada continua de anuncios nuevos.

No necesita credenciales ni red. Sirve para ver el método funcionando en vivo:
cada `fetch()` "descubre" anuncios nuevos (y, de vez en cuando, re-observa uno
ya visto para que el pipeline lo actualice, igual que una fuente real).

Los datos son FICTICIOS.
"""
from __future__ import annotations

import itertools
import random
from datetime import date, timedelta

from ...config import NICHES, PLATFORMS
from ..base import RawAd

_ADJ = ["Luxe", "Nova", "Urban", "Aura", "Peak", "Viva", "Echo", "Lumi",
        "Pure", "Drift", "Bloom", "Nord", "Vela", "Zen", "Haze", "Flux", "Koa"]
_NOUN = ["Wear", "Label", "Studio", "Goods", "Co", "Threads", "Collective",
         "House", "Club", "Standard", "Supply", "Atelier", "Lab", "Shop"]
_PRODUCTS = ["Posture Corrector", "LED Face Mask", "Mini Projector",
             "Collagen Serum", "Orthopedic Pillow", "Heatless Curler",
             "Magnetic Lashes", "Thermal Leggings", "Pet Hair Remover",
             "Sunset Lamp", "Portable Blender", "Scalp Massager",
             "Compression Socks", "Blue Light Glasses", "Cloud Slippers",
             "Neck Massager", "Car Vacuum", "Silk Bonnet", "Gua Sha Tool"]
_HOOKS = ["This changed my routine", "Sold out 3 times this month",
          "Why everyone is switching", "The 30-second trick", "As seen on TikTok",
          "Dermatologists are obsessed", "I wish I found this sooner",
          "Stop scrolling — you need this", "Trending for a reason"]
_PERSONAS = ["Madres primerizas", "Gym & fitness", "Amantes de la moda",
             "Dolor de espalda / postura", "Skincare addicts", "Dueños de mascotas"]
_ANGLES = ["Antes / después", "Testimonio real", "Problema–solución",
           "Oferta por tiempo limitado", "Demostración de producto", "UGC / creador"]


def _slug(name: str) -> str:
    return name.lower().replace(" ", "").replace("&", "and")[:18]


class SyntheticSource:
    """Colector sintético de demo (ingesta en vivo, sin credenciales)."""
    name = "synthetic"

    def __init__(self, seed: int | None = None) -> None:
        # Semilla distinta en cada arranque => anuncios nuevos cada vez.
        self._rng = random.Random(seed)
        self._counter = itertools.count(self._rng.randint(1, 10_000))

    def fetch(self, limit: int = 20) -> list[RawAd]:
        rng = self._rng
        out: list[RawAd] = []
        for _ in range(limit):
            adj, noun = rng.choice(_ADJ), rng.choice(_NOUN)
            store_name = f"{adj}{noun}"
            # Dominio estable por nombre: así el pipeline agrupa anuncios por tienda.
            domain = f"{_slug(store_name)}.com"
            product = rng.choice(_PRODUCTS)
            reach = rng.randint(1_000, 5_000_000)
            days = rng.randint(1, 180)
            out.append(RawAd(
                external_id=f"syn-{next(self._counter)}",
                source=self.name,
                platform=rng.choice(PLATFORMS),
                advertiser=store_name,
                store_name=store_name,
                product_name=product,
                ad_text=f"{rng.choice(_HOOKS)} — {product}",
                domain=domain,
                landing_url=f"https://{domain}/products/{_slug(product)}",
                niche=rng.choice(NICHES),
                country=rng.choice(["US", "UK", "DE", "FR", "ES", "IT"]),
                days_running=days,
                reach=reach,
                adspend=rng.randint(20, 8_000),
                adscore=0,                       # lo estima el pipeline (_enrich)
                scaling=rng.random() < 0.25,
                created_at=date.today() - timedelta(days=rng.randint(0, 20)),
                media_hue=rng.randint(0, 359),
                logo_hue=rng.randint(0, 359),
                monthly_revenue=rng.randint(20_000, 4_000_000),
                monthly_visits=rng.randint(5_000, 900_000),
                traffic_score=rng.randint(1, 100),
                personas=rng.sample(_PERSONAS, k=rng.randint(2, 4)),
                angles=rng.sample(_ANGLES, k=rng.randint(3, 5)),
            ))
        return out
