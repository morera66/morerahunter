"""CLI de ingesta manual.

Ejemplos:
    python -m app.ingest.run                      # una pasada con la fuente demo
    python -m app.ingest.run --source synthetic --limit 50
    python -m app.ingest.run --loop --interval 10 # ingesta continua en consola
    WH_META_TOKEN=... python -m app.ingest.run --source meta --limit 25
"""
from __future__ import annotations

import argparse
import time

from ..config import INGEST_BATCH, INGEST_INTERVAL, INGEST_SOURCE
from ..db import init_db
from .pipeline import ingest
from .sources import get_source


def main() -> None:
    p = argparse.ArgumentParser(description="Ingesta de anuncios al almacén.")
    p.add_argument("--source", default=INGEST_SOURCE,
                   help="synthetic (demo) | meta (API oficial, requiere token)")
    p.add_argument("--limit", type=int, default=INGEST_BATCH,
                   help="anuncios por pasada")
    p.add_argument("--loop", action="store_true",
                   help="ingesta continua hasta Ctrl+C")
    p.add_argument("--interval", type=int, default=INGEST_INTERVAL,
                   help="segundos entre pasadas en modo --loop")
    args = p.parse_args()

    init_db()
    source = get_source(args.source)
    print(f"Fuente: {source.name} · lote: {args.limit}")

    if not args.loop:
        print(ingest(source, args.limit))
        return

    print(f"Ingesta continua cada {args.interval}s. Ctrl+C para parar.")
    try:
        while True:
            try:
                print(ingest(source, args.limit))
            except Exception as e:  # noqa: BLE001  no tumbar el bucle por un fallo puntual
                print(f"[aviso] pasada fallida, sigo en {args.interval}s: {e}")
            time.sleep(max(1, args.interval))
    except KeyboardInterrupt:
        print("\nParado.")


if __name__ == "__main__":
    main()
