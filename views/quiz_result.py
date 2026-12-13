"""BIOVA quiz completion screen with score, rewards, and leaderboard preview."""

import base64
import html
from pathlib import Path

import streamlit as st

from components.i18n import t
from components.icons import render_icon
from components.navigation import navigate_to, render_back_icon_button
from components.theme import apply_theme
from services.leaderboard_service import get_leaderboard
from services.profile_service import get_profile_photo_path
from views.leaderboard import (
    _is_my_row,
    _leaders_for_mode,
    _my_leader_id,
    _prefetch_avatars,
)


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
    """Return cached base64 profile photo bytes.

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


def _result_avatar(row, avatars=None):
    """Render the leaderboard user's saved avatar or a compact initials fallback."""
    username = str(row.get("username") or "?")

    try:
        user_id = row.get("user_id")
        if user_id is not None:
            # Foto sudah diambil paralel & diperkecil (lihat _prefetch_avatars).
            image = (avatars or {}).get(int(user_id))
            if image:
                return (
                    f'<span class="quiz-result-avatar"><img src="data:image/png;base64,{image}" '
                    f'alt="Foto profil {html.escape(username, quote=True)}"></span>'
                )
    except Exception:
        pass

    initials = "".join(part[0] for part in username.split()[:2]).upper() or "?"
    return f'<span class="quiz-result-avatar quiz-result-avatar--initials">{html.escape(initials)}</span>'


def render_quiz_result():
    apply_theme()
    st.markdown("""
        <style>
        /* Tombol kembali */
        .st-key-quiz-result-back-button button {
            width: 44px !important;
            height: 44px !important;
            min-height: 44px !important;
            padding: 0 !important;
            border: none !important;
            border-radius: 50% !important;
            background: #f8f7ed !important;
            box-shadow: none !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }

        /* Ukuran ikon panah */
        .st-key-quiz-result-back-button button [data-testid="stIconMaterial"] {
            font-size: 25px !important;
            color: #506b4d !important;
        }

        /* Judul benar-benar di tengah header */
        .st-key-biova-quiz-result-header {
            position: relative !important;
        }

        .quiz-result-page-title {
            width: 100% !important;
            text-align: center !important;
            font-size: 30px !important;
            font-weight: 700 !important;
            color: #506b4d !important;
        }
        </style>
    """, unsafe_allow_html=True)

    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    category = st.session_state.get("quiz_category", "hewan")
    category_label = t("category.animals") if category == "hewan" else t("category.plants")
    category_title = t("quiz.title").format(category=category_label)
    score = int(st.session_state.get("last_quiz_final_score", 0))
    total_questions = int(st.session_state.get("last_quiz_total_questions", 5))
    stars_won = int(st.session_state.get("last_quiz_stars_won", 0))
    leaderboard_error = False
    try:
        leaderboard = _leaders_for_mode()
    except Exception:
        leaderboard = []
        leaderboard_error = True
    user_id = int(user["id"])
    my_id = _my_leader_id(user)
    rank = next(
        (int(row["rank"]) for row in leaderboard if _is_my_row(row, my_id)),
        None,
    )
    user_row = next(
        (row for row in leaderboard if _is_my_row(row, my_id)),
        None,
    )
    shown_leaders = leaderboard

    st.markdown(
        '<div class="biova-quiz-result-page-marker" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )

    with st.container(key="biova-quiz-result-header"):
        back_col, title_col, right_spacer_col = st.columns(
            [0.9, 5, 0.9],
            vertical_alignment="center",
        )

        with back_col:
            with st.container(key="quiz-result-back-button"):
                if st.button(
                    "",
                    key="btn_quiz_result_back",
                    icon=":material/chevron_left:",
                    help=t("nav.back"),
):
                    navigate_to("learn")

        with title_col:
            st.markdown(
                f'<div class="quiz-result-page-title">{html.escape(category_title)}</div>',
                unsafe_allow_html=True,
            )

        with right_spacer_col:
            st.markdown(
                '<div class="biova-quiz-result-title-spacer" aria-hidden="true"></div>',
                unsafe_allow_html=True,
            )

    if not st.session_state.get("last_quiz_reward_saved", True):
        st.warning(
            "Bintang tetap dihitung untuk sesi ini, tetapi belum tersimpan ke akun. "
            "Periksa izin Row Level Security Supabase."
        )
    if leaderboard_error:
        st.caption("Papan peringkat sementara tidak dapat dimuat.")

    try:
        avatars = _prefetch_avatars(shown_leaders, user_id)
    except Exception:
        avatars = {}

    rows_html = "".join(
        f'<div class="quiz-result-leader-row{" is-me" if _is_my_row(row, my_id) else ""}">'
        f'<span class="quiz-result-rank-number">{int(row["rank"])}</span>'
        f'{_result_avatar(row, avatars)}'
        f'<strong>{html.escape(str(row["username"]))}</strong>'
        f'<span class="quiz-result-leader-stars">{render_icon("bintang", 22, "biova-icon--reward", "Bintang")} {int(row["stars"])}</span>'
        "</div>"
        for row in shown_leaders
    )
    if not rows_html:
        rows_html = f'<div class="quiz-result-empty">{html.escape(t("leaderboard.empty"))}</div>'

    st.markdown(
        f"""
        <section class="quiz-result-layout" style="margin-top:-900px !important;">
            <div class="quiz-result-hero">
                <div class="quiz-result-mascot">{render_icon("smile.png", 88, "quiz-result-mascot-image", "BIOVA")}</div>
                <h1>{html.escape(t("quiz.great"))}</h1>
                <p>{html.escape(t("quiz.result_caption"))}</p>
            </div>
            <div class="quiz-result-rank-card">
                <span>Rank</span>
                <strong>{rank if rank is not None else "—"}</strong>
                <small>dari {len(leaderboard)} orang</small>
            </div>
            <div class="quiz-result-stats">
                <div class="quiz-result-stat-card">
                    <strong>{score}/{total_questions}</strong>
                    <span>Benar</span>
                </div>
                <div class="quiz-result-stat-card">
                    <strong>+{stars_won}</strong>
                    <span>{html.escape(t("quiz.stars_won"))}</span>
                </div>
            </div>
            <div class="quiz-result-leaderboard-card">
                <h2>{html.escape(t("leaderboard.title")).upper()}</h2>
                {rows_html}
            </div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # Tombol kembali berdasarkan sumber login pengguna
    if st.session_state.get("nesa_user"):
        st.link_button(
            "Kembali ke NesaMate",
            "https://nesamate.vercel.app/?screen=challenge",
            icon=":material/arrow_back:",
            width="stretch",
        )
    else:
        # Tombol untuk pengguna BIOVA biasa
        if st.button(
            "Selesai",
            key="btn_quiz_result_done",
            icon=":material/check_circle:",
            width="stretch",
        ):
            navigate_to("learn")
