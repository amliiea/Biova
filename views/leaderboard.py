"""BIOVA Leaderboard View.
Displays global rankings of registered users with podium,
profile photos, and total stars.
"""

import base64
import html
import streamlit as st

from components.header import render_header
from components.icons import render_icon
from components.navigation import navigate_to, render_bottom_nav, render_home_nav
from components.i18n import t

from services.leaderboard_service import get_leaderboard
from services.profile_service import get_profile_photo_path



def _get_profile_photo_mtime(user_id: int) -> int:
    """Return the photo mtime as an int for cache-busting."""

    try:
        photo = get_profile_photo_path(int(user_id))
        if photo and photo.exists():
            return int(photo.stat().st_mtime)
    except Exception:
        pass

    return 0


@st.cache_data(ttl=300, show_spinner=False)
def _get_profile_photo_base64(user_id: int, photo_mtime: int):
    """Return cached base64 profile photo bytes for fast, reliable rendering.

    `photo_mtime` is only used to invalidate the cache when the user updates
    their profile photo.
    """

    try:
        photo = get_profile_photo_path(int(user_id))
        if photo and photo.exists():
            return base64.b64encode(photo.read_bytes()).decode("ascii")
    except Exception:
        return None

    return None


def _leader_avatar(row, size_class=""):
    """Render user avatar using Supabase Storage profile photo."""

    username = str(row.get("username") or "?")
    image_html = ""

    try:
        user_id = row.get("user_id")
        if user_id is not None:
            photo_data = _get_profile_photo_base64(
                int(user_id),
                _get_profile_photo_mtime(int(user_id)),
            )
            if photo_data:
                image_html = (
                    f'<img src="data:image/png;base64,{photo_data}" '
                    f'alt="Foto profil {html.escape(username, quote=True)}" loading="lazy" decoding="async">'
                )
    except Exception:
        image_html = ""

    # Gunakan inisial jika foto belum tersedia.
    initials = "".join(
        part[0] for part in username.split()[:2]
    ).upper() or "?"

    avatar_content = image_html or html.escape(initials)

    return (
        f'<span class="biova-leaderboard-avatar {size_class}">'
        f'{avatar_content}'
        f'</span>'
    )


def render_leaderboard():
    """Render the full leaderboard screen."""

    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    # Header dan navigasi utama.
    render_header(show_stars=True, show_nav=False)
    render_home_nav(current_active="leaderboard")

    # Ambil data leaderboard.
    try:
        leaders = get_leaderboard(limit=None)
    except Exception as error:
        st.error("Gagal memuat papan peringkat. Silakan coba kembali.")
        print(f"[BIOVA LEADERBOARD ERROR] {error}")
        render_bottom_nav(current_active="leaderboard")
        return

    if not leaders:
        st.info(t("leaderboard.empty"))
        render_bottom_nav(current_active="leaderboard")
        return

    leaders_by_rank = {
        int(row["rank"]): row
        for row in leaders
    }

    # =========================
    # PODIUM 3 BESAR
    # =========================

    podium_cards = []

    for rank in (3, 1, 2):

        row = leaders_by_rank.get(rank)

        slot_class = (
            "biova-leaderboard-podium-slot "
            f"biova-leaderboard-podium-slot--{rank}"
        )

        place = {
            1: "1st",
            2: "2nd",
            3: "3rd",
        }[rank]

        crown = (
            '<span class="biova-leaderboard-crown" '
            'aria-hidden="true">👑</span>'
            if rank == 1 else
            '<span class="biova-leaderboard-crown '
            'biova-leaderboard-crown--placeholder" '
            'aria-hidden="true"></span>'
        )

        if row is None:
            podium_cards.append(
                f'<div class="{slot_class} '
                'biova-leaderboard-podium-slot--empty">'
                f'{crown}'
                f'<span class="biova-leaderboard-place">{place}</span>'
                '<span class="biova-leaderboard-avatar '
                'biova-leaderboard-avatar--podium">·</span>'
                f'<strong class="biova-leaderboard-podium-name">'
                f'{html.escape(t("leaderboard.waiting"))}'
                '</strong>'
                '<span class="biova-leaderboard-podium-stand"></span>'
                '</div>'
            )
            continue

        is_me = (
            int(row["user_id"]) == int(user["id"])
        )

        if is_me:
            slot_class += " biova-leaderboard-podium-slot--me"

        podium_cards.append(
            f'<div class="{slot_class}">'
            f'{crown}'
            f'<span class="biova-leaderboard-place">{place}</span>'
            f'{_leader_avatar(row, "biova-leaderboard-avatar--podium")}'
            f'<strong class="biova-leaderboard-podium-name">'
            f'{html.escape(str(row["username"]))}'
            '</strong>'
            '<span class="biova-leaderboard-podium-stand">'
            '<span class="biova-leaderboard-podium-score">'
            f'{render_icon("bintang", 18, "biova-icon--reward", "Bintang")}'
            f'{int(row["stars"])}'
            '</span></span>'
            '</div>'
        )

    podium_html = (
        '<div class="biova-leaderboard-podium">'
        + "".join(podium_cards)
        + '</div>'
    )

    # =========================
    # DAFTAR PERINGKAT
    # =========================

    ranking_rows = []

    for page_index, row in enumerate(leaders):

        is_me = (
            int(row["user_id"]) == int(user["id"])
        )

        rank = int(row["rank"])

        row_class = "biova-leaderboard-row"

        if page_index % 2:
            row_class += " biova-leaderboard-row--alternate"

        if is_me:
            row_class += " biova-leaderboard-row--me"

        ranking_rows.append(
            f"""
            <div class="{row_class}">
                <span class="biova-leaderboard-rank">
                    {rank}
                </span>

                {_leader_avatar(row, "biova-leaderboard-avatar--list")}

                <span class="biova-leaderboard-name">
                    {html.escape(str(row["username"]))}
                </span>

                <div class="biova-leaderboard-stars">
                    {render_icon("bintang", 22, "biova-icon--reward", "Bintang")}
                    <span>{int(row["stars"])}</span>
                </div>
            </div>
            """.strip()
        )

    if not ranking_rows:
        ranking_rows.append(
            '<p class="biova-leaderboard-no-others">'
            f'{html.escape(t("leaderboard.no_others"))}'
            '</p>'
        )

    # =========================
    # TAMPILKAN LEADERBOARD
    # =========================

    leaderboard_html = (
        '<div class="biova-leaderboard-stage">'
        + podium_html
        + '<section class="biova-leaderboard-panel '
        'biova-leaderboard-panel--list">'
        '<h3>PAPAN PERINGKAT</h3>'
        '<div class="biova-leaderboard-list">'
        + "".join(ranking_rows)
        + '</div></section></div>'
    )

    if hasattr(st, "html"):
        st.html(leaderboard_html)
    else:
        st.markdown(leaderboard_html, unsafe_allow_html=True)

    render_bottom_nav(current_active="leaderboard")
