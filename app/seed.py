"""Genera y puebla la base de datos con datos de ejemplo FICTICIOS.

Uso:  python -m app.seed
"""
import random
from datetime import date, timedelta

from sqlmodel import Session, select

from .config import NICHES, PLATFORMS
from .db import engine, init_db
from .models import Ad, Category, Product, Store, User
from .security import hash_password

random.seed(42)

ADJ = ["Luxe", "Nova", "Urban", "Aura", "Peak", "Viva", "Echo", "Lumi",
       "Pure", "Drift", "Bloom", "Nord", "Vela", "Zen", "Haze"]
NOUN = ["Wear", "Label", "Studio", "Goods", "Co", "Threads", "Collective",
        "House", "Club", "Standard", "Supply", "Atelier"]
PRODUCTS = ["Posture Corrector", "LED Face Mask", "Mini Projector",
            "Collagen Serum", "Orthopedic Pillow", "Heatless Curler",
            "Magnetic Lashes", "Thermal Leggings", "Pet Hair Remover",
            "Sunset Lamp", "Portable Blender", "Scalp Massager",
            "Compression Socks", "Blue Light Glasses", "Cloud Slippers"]
HOOKS = ["This changed my routine", "Sold out 3 times this month",
         "Why everyone is switching", "The 30-second trick", "As seen on TikTok",
         "Dermatologists are obsessed", "I wish I found this sooner"]
PERSONAS = ["Madres primerizas", "Gym & fitness", "Amantes de la moda",
            "Dolor de espalda / postura", "Skincare addicts", "Dueños de mascotas",
            "Viajeros frecuentes", "Trabajo desde casa", "Mayores de 50",
            "Estudiantes con poco presupuesto"]
ANGLES = ["Antes / después", "Testimonio real", "Problema–solución",
          "Oferta por tiempo limitado", "Demostración de producto", "UGC / creador",
          "Comparativa con la competencia", "Garantía de devolución",
          "Envío gratis", "Prueba social (reseñas)"]


def _slug(name: str) -> str:
    return name.lower().replace(" ", "").replace("&", "and")[:18]


def _ensure_user(s, email, plan, priority, first_name):
    if not s.exec(select(User).where(User.email == email)).first():
        s.add(User(email=email, password_hash=hash_password("demo1234"),
                   first_name=first_name, last_name="Demo",
                   plan=plan, priority=priority))


def build():
    init_db()
    with Session(engine) as s:
        # Usuarios de ejemplo (idempotente). Standard ve todos los filtros;
        # Basic sirve para enseñar el muro de pago (gating).
        _ensure_user(s, "demo@morerahunter.local", "standard", 2, "Demo")
        _ensure_user(s, "basic@morerahunter.local", "basic", 1, "Basic")
        s.commit()

        if s.exec(select(Store)).first():
            print("Usuarios demo verificados. Los datos de ejemplo ya existen.")
            print("  Standard: demo@morerahunter.local  / demo1234")
            print("  Basic:    basic@morerahunter.local / demo1234")
            return

        # Tiendas
        stores = []
        for i in range(60):
            name = f"{random.choice(ADJ)}{random.choice(NOUN)}"
            niche = random.choice(NICHES)
            store = Store(
                name=name, domain=f"{_slug(name)}-{i}.com", niche=niche,
                country=random.choice(["US", "UK", "DE", "FR", "ES", "IT"]),
                monthly_revenue=random.randint(20_000, 4_000_000),
                monthly_visits=random.randint(5_000, 900_000),
                created_at=date.today() - timedelta(days=random.randint(3, 1500)),
                ads_count=random.randint(1, 300),
                traffic_score=random.randint(1, 100),
                logo_hue=random.randint(0, 359),
                personas=random.sample(PERSONAS, k=random.randint(2, 4)),
                angles=random.sample(ANGLES, k=random.randint(3, 5)),
            )
            stores.append(store)
            s.add(store)
        s.commit()
        for st in stores:
            s.refresh(st)

        # Anuncios
        for st in stores:
            for _ in range(random.randint(2, 8)):
                prod = random.choice(PRODUCTS)
                s.add(Ad(
                    store_id=st.id, platform=random.choice(PLATFORMS),
                    advertiser=st.name, product_name=prod,
                    ad_text=f"{random.choice(HOOKS)} — {prod}",
                    landing_url=f"https://{st.domain}/products/{_slug(prod)}",
                    domain=st.domain,
                    days_running=random.randint(1, 180),
                    reach=random.randint(1_000, 5_000_000),
                    adspend=random.randint(20, 8_000),
                    adscore=random.randint(1, 100),
                    scaling=random.random() < 0.3,
                    created_at=date.today() - timedelta(days=random.randint(0, 120)),
                    media_hue=random.randint(0, 359),
                ))

        # TikTok Shop
        for _ in range(40):
            prod = random.choice(PRODUCTS)
            s.add(Product(
                name=prod, category=random.choice(NICHES),
                price=round(random.uniform(9.9, 79.9), 2),
                rating=round(random.uniform(3.8, 5.0), 1),
                reviews=random.randint(50, 40_000),
                revenue=random.randint(10_000, 3_000_000),
                creator="@" + random.choice(ADJ).lower() + random.choice(NOUN).lower(),
                hue=random.randint(0, 359),
            ))

        # Categorías (ranking por ingresos)
        cats = sorted(NICHES, key=lambda _: random.random())
        for rank, name in enumerate(cats, 1):
            s.add(Category(name=name,
                           revenue=random.randint(20_000_000, 240_000_000),
                           rank=rank))

        s.commit()
        print("Datos de ejemplo creados.")
        print("  Standard: demo@morerahunter.local  / demo1234")
        print("  Basic:    basic@morerahunter.local / demo1234")


if __name__ == "__main__":
    build()
