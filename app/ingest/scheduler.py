"""Worker de fondo que ejecuta la ingesta cada N segundos.

Es la parte de "todo el tiempo metiendo anuncios" del original: un proceso que
recolecta sin parar. Aquí es un bucle asyncio arrancado en el `lifespan` de
FastAPI y controlado por variables de entorno (ver config). La pasada real del
pipeline (síncrona, SQLite) se lanza en un hilo para no bloquear el servidor.
"""
from __future__ import annotations

import asyncio
import logging

from ..config import INGEST_BATCH, INGEST_INTERVAL, INGEST_SOURCE
from .pipeline import ingest
from .sources import get_source

log = logging.getLogger("wh.ingest")


class IngestScheduler:
    def __init__(self, source_name: str = INGEST_SOURCE,
                 interval: int = INGEST_INTERVAL, batch: int = INGEST_BATCH) -> None:
        self.source_name = source_name
        self.interval = max(5, interval)
        self.batch = batch
        self._task: asyncio.Task | None = None
        self._stop = asyncio.Event()

    async def _loop(self) -> None:
        try:
            source = get_source(self.source_name)
        except Exception as exc:  # fuente mal configurada: no arrancamos el bucle
            log.warning("Ingesta desactivada: %s", exc)
            return
        log.info("Ingesta en marcha: fuente=%s cada=%ss lote=%s",
                 self.source_name, self.interval, self.batch)
        while not self._stop.is_set():
            try:
                result = await asyncio.to_thread(ingest, source, self.batch)
                log.info("Pasada de ingesta: %s", result)
            except Exception:  # una fuente real puede fallar; seguimos vivos
                log.exception("Fallo en una pasada de ingesta")
            try:
                await asyncio.wait_for(self._stop.wait(), timeout=self.interval)
            except asyncio.TimeoutError:
                pass

    def start(self) -> None:
        if self._task is None:
            self._stop.clear()
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        self._stop.set()
        if self._task:
            await self._task
            self._task = None
