"""BIOVA Leaderboard View
Displays global rankings of real registered users with tier indicators and star totals.
"""

import base64
import html
from pathlib import Path

import streamlit as st
from components.header import render_header
from components.icons import render_icon
from components.navigation import navigate_to, render_bottom_nav, render_home_nav
from services.leaderboard_service import get_leaderboard
from components.i18n import t


def _leader_avatar(row, size_class=""):
    username = str(row.get("username") or "?")
    image_html = ""
    photo_path = row.get("profile_photo_path")
    if photo_path:
        try:
            photo_data = base64.b64encode(Path(photo_path).read_bytes()).decode("ascii")
            image_html = (
                f'<img src="data:image/png;base64,{photo_data}" '
                f'alt="Foto profil {html.escape(username, quote=True)}">'
            )
        except (OSError, TypeError, ValueError):
            image_html = ""
    initials = "".join(part[0] for part in username.split()[:2]).upper() or "?"
    avatar_content = image_html or html.escape(initials)
    return f'<span class="biova-leaderboard-avatar {size_class}">{avatar_content}</span>'


def render_leaderboard():
    """Renders the full leaderboard screen."""
    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    render_header(show_stars=True, show_nav=False)
    render_home_nav(current_active="leaderboard")

    leaders = get_leaderboard(limit=None)

    if not leaders:
        st.info(t("leaderboard.empty"))
    else:
        leaders_by_rank = {int(row["rank"]): row for row in leaders}
        podium_cards = []
        for rank in (3, 1, 2):
            row = leaders_by_rank.get(rank)
            slot_class = f"biova-leaderboard-podium-slot biova-leaderboard-podium-slot--{rank}"
            place = {1: "1st", 2: "2nd", 3: "3rd"}[rank]
            crown = (
                '<span class="biova-leaderboard-crown" aria-hidden="true">👑</span>'
                if rank == 1 else
                '<span class="biova-leaderboard-crown biova-leaderboard-crown--placeholder" aria-hidden="true"></span>'
            )
            if row is None:
                podium_cards.append(
                    f'<div class="{slot_class} biova-leaderboard-podium-slot--empty">'
                    f'{crown}<span class="biova-leaderboard-place">{place}</span>'
                    '<span class="biova-leaderboard-avatar biova-leaderboard-avatar--podium">·</span>'
                    f'<strong class="biova-leaderboard-podium-name">{html.escape(t("leaderboard.waiting"))}</strong>'
                    '<span class="biova-leaderboard-podium-stand"></span></div>'
                )
                continue

            is_me = int(row["user_id"]) == int(user["id"])
            if is_me:
                slot_class += " biova-leaderboard-podium-slot--me"
            podium_cards.append(
                f'<div class="{slot_class}">'
                f'{crown}<span class="biova-leaderboard-place">{place}</span>'
                f'{_leader_avatar(row, "biova-leaderboard-avatar--podium")}'
                f'<strong class="biova-leaderboard-podium-name">{html.escape(str(row["username"]))}</strong>'
                '<span class="biova-leaderboard-podium-stand"><span class="biova-leaderboard-podium-score">'
                f'{render_icon("bintang", 18, "biova-icon--reward", "Bintang")} {int(row["stars"])}</span></span>'
                '</div>'
            )
        podium_html = '<div class="biova-leaderboard-podium">' + "".join(podium_cards) + "</div>"

        ranking_rows = []
        for page_index, row in enumerate(leaders):
            is_me = int(row["user_id"]) == int(user["id"])
            rank = int(row["rank"])
            row_class = "biova-leaderboard-row"
            if page_index % 2:
                row_class += " biova-leaderboard-row--alternate"
            if is_me:
                row_class += " biova-leaderboard-row--me"

            ranking_rows.append(
                f"""
                <div class="{row_class}">
                    <span class="biova-leaderboard-rank">{rank}</span>
                    {_leader_avatar(row, "biova-leaderboard-avatar--list")}
                    <span class="biova-leaderboard-name">
                        {html.escape(str(row['username']))}
                    </span>
                    <div class="biova-leaderboard-stars">
                        {render_icon("bintang", 22, "biova-icon--reward", "Bintang")}
                        <span>{row['stars']}</span>
                    </div>
                </div>
                """.strip()
            )
        if not ranking_rows:
            ranking_rows.append(
                '<p class="biova-leaderboard-no-others">'
                f'{html.escape(t("leaderboard.no_others"))}</p>'
            )
        st.markdown(
            '<div class="biova-leaderboard-stage">' + podium_html
            + '<section class="biova-leaderboard-panel biova-leaderboard-panel--list">'
            '<h3>PAPAN PERINGKAT</h3>'
            '<div class="biova-leaderboard-list">' + "".join(ranking_rows)
            + "</div></section></div>",
            unsafe_allow_html=True,
        )

    render_bottom_nav(current_active="leaderboard")
