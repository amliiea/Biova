
"""BIOVA Header Component.

Displays the user avatar, greeting, and star counter.
"""

import base64
import html
import time

import streamlit as st

from components.i18n import t
from components.icons import get_icon_base64
from components.navigation import render_home_nav
from services.profile_service import get_profile_photo_path
from services.game_service import get_user_stats


def render_header(show_stars: bool = True, show_nav: bool = True):
    """Render the authenticated user's header."""

    user = st.session_state.get("authenticated_user")

    username = html.escape(
        str(user["username"]) if user else t("auth.username")
    )

    if user:
        perf_start = time.perf_counter()
        stats = get_user_stats(user["id"])
        print(
        f"[BIOVA PERF] get_user_stats: "
        f"{time.perf_counter() - perf_start:.4f} detik"
    )
        # Keep the just-awarded session total visible immediately while still
        # accepting newer totals from the database (for quiz rewards, etc.).
        stars = max(
            int(stats["stars"]),
            int(st.session_state.get("user_stars", user.get("stars", 0))),
        )

        user["stars"] = stars
        st.session_state["user_stars"] = stars
    else:
        stars = int(st.session_state.get("user_stars", 0))

    photo_html = ""
    if user:
        photo = get_profile_photo_path(user["id"])
        if photo:
            try:
                photo_data = base64.b64encode(photo.read_bytes()).decode("ascii")
                photo_html = f'<img class="biova-header-photo" src="data:image/png;base64,{photo_data}" alt="Foto profil {username}">'
            except OSError:
                photo_html = ""

    star_data = get_icon_base64("bintang") if show_stars else None
    star_icon = f'<img class="biova-header-star-icon" src="data:image/png;base64,{star_data}" alt="Bintang">' if star_data else ""
    stars_html = f'<div class="biova-header-stars">{star_icon}<span>{stars}</span></div>' if show_stars else ""

    with st.container(key="biova-header"):
        st.html(
            f"""
            <div class="biova-header-row">
                <div class="biova-header-avatar">{photo_html}</div>
                <div class="biova-header-user-text">
                    <span class="biova-header-caption">Selamat Datang Kembali</span>
                    <strong class="biova-header-name">{username}</strong>
                </div>
                {stars_html}
            </div>
            """
        )

    if show_nav:
        render_home_nav()


def render_public_header(welcome_layout: bool = False):
    """Keep the public-header API without rendering a language control."""
    return None
