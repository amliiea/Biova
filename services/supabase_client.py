"""Supabase client shared by BIOVA services."""

import streamlit as st
from supabase import Client, create_client


@st.cache_resource(show_spinner=False)
def get_supabase_client() -> Client:
    """Create one server-side Supabase client from Streamlit secrets."""
    # Prefer a server-only key for backend operations, but keep the configured
    # publishable key usable for normal reads/login when no server key exists.
    key = (
        st.secrets.get("SUPABASE_SERVICE_ROLE_KEY")
        or st.secrets.get("SUPABASE_SECRET_KEY")
        or st.secrets.get("SUPABASE_KEY")
    )
    if not key:
        raise RuntimeError("Konfigurasi SUPABASE_URL atau SUPABASE_KEY belum tersedia.")
    return create_client(
        st.secrets["SUPABASE_URL"],
        key,
    )
