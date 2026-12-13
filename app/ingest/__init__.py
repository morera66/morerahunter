"""Pipeline de ingesta — replica la *forma* del original.

Flujo (idéntico al de una herramienta de ad-spy real):

    fuente.fetch()  ->  deduplicar  ->  upsert tienda  ->  upsert anuncio
                     ->  enriquecer (métricas estimadas)  ->  almacén (SQLite)

La búsqueda del Ad Library consulta SIEMPRE nuestro propio almacén, no la
plataforma en vivo. La fuente de recolección es intercambiable (adapter):

    - synthetic : colector de demo, funciona sin credenciales (ingesta en vivo).
    - meta      : adapter de la Meta Ad Library API oficial (requiere token).

Los datos son FICTICIOS salvo que se conecte una fuente real con tu token.
"""
from .base import RawAd, Source
from .pipeline import IngestResult, ingest
from .sources import get_source

__all__ = ["RawAd", "Source", "IngestResult", "ingest", "get_source"]
