"""BIOVA Header Component.

Displays the user avatar, greeting, and star counter.
Optimized with short-lived caching for better performance.
"""

import base64
import html

import streamlit as st

from components.i18n import t
from components.icons import get_icon_base64
from components.navigation import render_home_nav
from services.profile_service import get_profile_photo_base64
from services.game_service import get_user_stats


# Cache statistik selama 5 detik untuk mengurangi query database.
@st.cache_data(ttl=5, show_spinner=False)
def _get_cached_user_stats(user_id: int) -> dict:
    return get_user_stats(user_id)


def render_header(
    show_stars: bool = True,
    show_nav: bool = True,
):
    """Render the authenticated user's header."""

    user = st.session_state.get("authenticated_user")

    username = html.escape(
        str(user["username"]) if user else t("auth.username")
    )

    # ==========================================
    # USER STATS
    # ==========================================
    if user and st.session_state.get("mode") == "nesamate":
        # Mode NesaMate: hanya bintang yang didapat lewat NesaMate (mulai 0),
        # bukan bintang akun Supabase lama.
        visitor_id = str(st.session_state.get("visitor_id") or "")
        stars = int(
            st.session_state.get("nesa_total_stars", {}).get(visitor_id, 0)
        )
        user["stars"] = stars
        st.session_state["user_stars"] = stars

    elif user:
        try:
            stats = _get_cached_user_stats(int(user["id"]))
            database_stars = int(stats.get("stars", 0))
        except Exception:
            database_stars = 0

        session_stars = int(
            st.session_state.get(
                "user_stars",
                user.get("stars", 0),
            )
        )

        stars = max(database_stars, session_stars)

        user["stars"] = stars
        st.session_state["user_stars"] = stars

    else:
        stars = int(st.session_state.get("user_stars", 0))

    # ==========================================
    # PROFILE PHOTO
    # ==========================================
    photo_html = ""

    # Mode NesaMate: jangan tampilkan foto akun Supabase lama.
    if user and st.session_state.get("mode") != "nesamate":
        try:
            photo_data = get_profile_photo_base64(user["id"])

            if photo_data:

                photo_html = (
                    '<img class="biova-header-photo" '
                    f'src="data:image/png;base64,{photo_data}" '
                    f'alt="Foto profil {username}">'
                )

        except (OSError, TypeError, ValueError):
            photo_html = ""

    # ==========================================
    # STAR COUNTER
    # ==========================================
    stars_html = ""

    if show_stars:
        star_data = get_icon_base64("bintang")

        star_icon = ""

        if star_data:
            star_icon = (
                '<img class="biova-header-star-icon" '
                f'src="data:image/png;base64,{star_data}" '
                'alt="Bintang">'
            )

        stars_html = (
            '<div class="biova-header-stars">'
            f'{star_icon}'
            f'<span>{stars}</span>'
            '</div>'
        )

    # ==========================================
    # HEADER LAYOUT
    # ==========================================
    with st.container(key="biova-header"):

        st.html(
            f"""
            <div class="biova-header-row">

                <div class="biova-header-avatar">
                    {photo_html}
                </div>

                <div class="biova-header-user-text">
                    <span class="biova-header-caption">
                        Selamat Datang Kembali
                    </span>

                    <strong class="biova-header-name">
                        {username}
                    </strong>
                </div>

                {stars_html}

            </div>
            """
        )

    # ==========================================
    # NAVIGATION
    # ==========================================
    if show_nav:
        render_home_nav()


def render_public_header(welcome_layout: bool = False):
    """Keep the public-header API without rendering a language control."""
    return None