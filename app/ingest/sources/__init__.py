"""Registro de fuentes (adapters). Elige la fuente por nombre."""
from __future__ import annotations

from ..base import Source
from .synthetic import SyntheticSource
from .meta_ad_library import MetaAdLibrarySource

_SOURCES = {
    "synthetic": SyntheticSource,
    "meta": MetaAdLibrarySource,
}


def get_source(name: str) -> Source:
    """Devuelve una instancia de la fuente pedida.

    `synthetic` funciona sin credenciales (demo). `meta` necesita WH_META_TOKEN.
    """
    key = (name or "synthetic").lower()
    if key not in _SOURCES:
        raise ValueError(f"Fuente desconocida: {name!r}. "
                         f"Disponibles: {', '.join(_SOURCES)}")
    return _SOURCES[key]()


__all__ = ["get_source", "SyntheticSource", "MetaAdLibrarySource"]
