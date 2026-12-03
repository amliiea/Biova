"""BIOVA profile view."""

import base64
import html
from pathlib import Path

import streamlit as st

from components.navigation import navigate_to, render_bottom_nav, render_home_nav
from components.i18n import t
from components.icons import render_icon

from services.game_service import (
    get_user_stats,
    sync_nesamate_completion,
)
from services.leaderboard_service import get_leaderboard
from services.profile_service import (
    get_profile_photo_path,
    remove_profile_photo,
    validate_and_save_profile_photo,
)


NESAMATE_HOME_URL = "https://nesamate.vercel.app/?screen=challenge"
STAR_ICON_PATH = Path(__file__).resolve().parent.parent / "icon" / "icon_bintang.png"


# =========================================================
# STAR ICON
# =========================================================

@st.cache_data(show_spinner=False)
def get_star_icon():
    try:
        if STAR_ICON_PATH.is_file():
            return base64.b64encode(
                STAR_ICON_PATH.read_bytes()
            ).decode("ascii")
    except OSError:
        pass

    return ""


# =========================================================
# AVATAR
# =========================================================

def get_avatar_html(user_id: int, username: str) -> str:
    photo = get_profile_photo_path(user_id)

    if photo:
        try:
            photo_data = base64.b64encode(
                photo.read_bytes()
            ).decode("ascii")

            return (
                '<div class="biova-profile-avatar">'
                f'<img src="data:image/png;base64,{photo_data}" '
                f'alt="{html.escape(username, quote=True)}">'
                '</div>'
            )
        except (OSError, AttributeError):
            pass

    initials = (
        "".join(part[0] for part in username.split()[:2]).upper()
        or "?"
    )

    return (
        '<div class="biova-profile-avatar biova-profile-avatar--fallback">'
        f'{html.escape(initials)}'
        '</div>'
    )


# =========================================================
# LEADERBOARD
# =========================================================

def render_profile_leaderboard():

    try:
        leaders = get_leaderboard(limit=None)
    except Exception as error:
        print(f"Gagal mengambil leaderboard: {error}")
        return

    if not leaders:
        return

    rows = []

    for row in leaders:
        username = str(row.get("username") or "?")
        user_id = int(row.get("user_id"))
        rank = int(row.get("rank") or 0)
        stars = int(row.get("stars") or 0)

        avatar = ""
        photo = get_profile_photo_path(user_id)

        if photo:
            try:
                photo_data = base64.b64encode(
                    photo.read_bytes()
                ).decode("ascii")

                avatar = (
                    '<img '
                    f'src="data:image/png;base64,{photo_data}" '
                    f'alt="{html.escape(username, quote=True)}">'
                )
            except (OSError, AttributeError):
                pass

        if not avatar:
            initials = (
                "".join(part[0] for part in username.split()[:2]).upper()
                or "?"
            )
            avatar = html.escape(initials)

        rows.append(
            '<div class="biova-profile-leader-row">'
            f'<span class="biova-profile-leader-rank">{rank}</span>'
            f'<span class="biova-profile-leader-avatar">{avatar}</span>'
            f'<span class="biova-profile-leader-name">{html.escape(username)}</span>'
            f'<span class="biova-profile-leader-stars">'
            f'{render_icon("bintang", 18, "biova-icon--reward", "Bintang")} {stars}'
            f'</span>'
            '</div>'
        )

    st.markdown(
        '<section class="biova-profile-leaderboard">'
        f'<h3>{html.escape(t("leaderboard.title"))}</h3>'
        '<div class="biova-profile-leader-list">'
        + "".join(rows)
        + '</div>'
        '</section>',
        unsafe_allow_html=True,
    )


# =========================================================
# PROFILE PAGE
# =========================================================

def render_profile():

    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    user_id = int(user["id"])
    username = str(user.get("username") or "BIOVA")
    email = str(user.get("email") or "")

    stats = get_user_stats(user_id)

    # Sinkronisasi NesaMate mulai 5 bintang.
    if st.session_state.get("nesa_user") and stats["stars"] >= 5:
        sync_nesamate_completion(user_id, stats["stars"])

    render_home_nav(current_active="profile")

    # =====================================================
    # PROFILE CARD
    # =====================================================

    with st.container(key="biova-profile-card"):

        # PROFILE INFORMATION
        with st.container(key="biova-profile-top"):

            avatar_col, info_col, edit_col = st.columns(
                [1.1, 4.2, 1.7],
                vertical_alignment="center",
            )

            with avatar_col:
                st.html(get_avatar_html(user_id, username))

            with info_col:
                st.html(
                    '<div class="biova-profile-main">'
                    f'<h2>{html.escape(username)}</h2>'
                    f'<div class="biova-profile-email">{html.escape(email)}</div>'
                    '</div>'
                )

            with edit_col:
                if st.button(
                    "Ubah Foto Profil",
                    key="profile_photo_edit_toggle",
                    use_container_width=True,
                ):
                    st.session_state["profile_edit_photo"] = not st.session_state.get(
                        "profile_edit_photo", False
                    )
                    st.rerun()

        # PHOTO EDITOR
        if st.session_state.get("profile_edit_photo", False):

            with st.container(key="biova-profile-photo-editor"):

                current_photo = get_profile_photo_path(user_id)

                if current_photo:
                    try:
                        st.image(str(current_photo), width=180)
                    except Exception:
                        pass

                uploaded = st.file_uploader(
                    "Upload foto profil",
                    type=["png", "jpg", "jpeg", "webp"],
                    key="profile_photo_uploader",
                    label_visibility="collapsed",
                )

                save_col, delete_col = st.columns(2)

                with save_col:
                    if uploaded and st.button(
                        "Simpan Foto",
                        key="profile_photo_save",
                        use_container_width=True,
                    ):
                        ok, message, _ = validate_and_save_profile_photo(
                            user_id, uploaded
                        )

                        if ok:
                            st.session_state["profile_edit_photo"] = False
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

                with delete_col:
                    if st.button(
                        "Hapus Foto",
                        key="profile_photo_remove",
                        use_container_width=True,
                    ):
                        ok, message = remove_profile_photo(user_id)

                        if ok:
                            st.success(message)
                            st.rerun()
                        else:
                            st.error(message)

        # =================================================
        # TOTAL STARS
        # =================================================

        star_data = get_star_icon()

        star_icon = (
            '<img src="data:image/png;base64,'
            f'{star_data}" '
            'alt="Bintang" '
            'class="biova-icon--reward" '
            'style="width:30px;height:30px;object-fit:contain;">'
            if star_data else ""
        )

        st.html(
            '<section class="biova-profile-stats">'
            '<div class="biova-profile-stat-grid">'
            '<div class="biova-profile-stat">'
            '<div class="biova-profile-stat__icon">'
            f'{star_icon}'
            '</div>'
            '<div class="biova-profile-stat__copy">'
            f'<strong style="font-size:34px !important;line-height:1 !important;">'
            f'{int(stats.get("stars", 0))}'
            '</strong>'
            '</div>'
            '</div>'
            '</div>'
            '</section>'
        )

        # =================================================
        # LOGOUT
        # =================================================

        st.markdown(
            """
            <style>
            .st-key-biova-profile-logout {
                margin-top: -50px;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="biova-profile-logout"):

            if st.button(
                "Keluar dari Akun",
                key="btn_logout",
                use_container_width=True,
            ):
                st.session_state["authenticated_user"] = None
                st.session_state["is_authenticated"] = False
                st.session_state["user_stars"] = 0

                navigate_to("welcome")
                st.rerun()

        # BACK TO NESAMATE
        nesa_user = st.session_state.get("nesa_user")
        completed = st.session_state.get("nesa_completed_sent", False)

        if nesa_user and completed:
            st.link_button(
                "🌿  Kembali ke NesaMate",
                NESAMATE_HOME_URL,
                use_container_width=True,
                type="secondary",
            )

    # =====================================================
    # LEADERBOARD
    # =====================================================

    render_profile_leaderboard()

    # =====================================================
    # BOTTOM NAVIGATION
    # =====================================================

    render_bottom_nav(current_active="profile")
