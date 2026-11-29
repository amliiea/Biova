"""Compatibility shim for the former SQLite database service.

Application data is now stored through ``services.supabase_client``.
"""

from typing import Any


def get_connection() -> Any:
    raise RuntimeError("SQLite is no longer used; use get_supabase_client() instead.")


def init_db():
    """Keep app startup compatible; Supabase schema is managed in supabase/schema.sql."""
    return None
