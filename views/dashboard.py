"""BIOVA Dashboard View
Matches DASHBOARD.png with user greeting, star counter, Hewan and Tumbuhan category cards,
Panorama banner, and bottom navigation.
"""

import streamlit as st

from components.header import render_header
from components.navigation import navigate_to
from components.cards import render_category_card, render_panorama_banner
from services.config import COLOR_PRIMARY
from components.i18n import t


NESAMATE_CHALLENGE_URL = "https://nesamate.vercel.app/?screen=challenge"


def render_dashboard():
    """Renders the primary Dashboard screen."""

    # ==========================================
    # ROUTE PROTECTION
    # ==========================================
    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    # ==========================================
    # HEADER
    # ==========================================
    render_header(show_stars=True)

    if st.session_state.pop("upload_star_awarded", False):
        st.toast(
            "Kamu mendapatkan 1 bintang dari hasil identifikasi!",
            icon="⭐"
        )

    if st.session_state.pop("upload_star_error", False):
        st.toast(
            "Bintang gagal disimpan. Periksa koneksi lalu coba lagi.",
            icon="⚠️"
        )

    # ==========================================
    # MAIN HEADLINE
    # ==========================================
    st.html(
        f"""
        <div class="biova-home-heading">
            <h2 style="color: {COLOR_PRIMARY};">
                Yuk, {t("welcome.headline")}
            </h2>
            <p>
                {t("welcome.category_prompt")}
            </p>
        </div>
        """
    )

    # ==========================================
    # CATEGORY NAVIGATION
    # ==========================================
    def explore_category(category: str):
        st.session_state["selected_category"] = category
        st.session_state["learning_category"] = category

        # Reset scan input when opening a new category
        st.session_state["scan_input_method"] = ""
        st.session_state["scan_widget_generation"] = (
            st.session_state.get("scan_widget_generation", 0) + 1
        )

        navigate_to("scan")

    # ==========================================
    # ANIMAL AND PLANT CARDS
    # ==========================================
    with st.container(key="biova-home-categories"):

        animal_col, plant_col = st.columns(2, gap="small")

        with animal_col:
            render_category_card(
                category_id="hewan",
                title=t("category.animals"),
                description=t("home.animal_card_description"),
                on_explore_callback=explore_category,
            )

        with plant_col:
            render_category_card(
                category_id="tumbuhan",
                title=t("category.plants"),
                description=t("home.plant_card_description"),
                on_explore_callback=explore_category,
            )

    # ==========================================
    # PANORAMA BANNER
    # ==========================================
    def on_panorama_click():
        navigate_to("panorama")

    render_panorama_banner(
        on_click_callback=on_panorama_click
    )

    # ==========================================
    # RETURN TO NESAMATE
    # ==========================================
    nesa_user = st.session_state.get("nesa_user")
    completed = st.session_state.get(
        "nesa_completed_sent",
        False
    )

    if nesa_user and completed:
        st.link_button(
            "Kembali ke NesaMate",
            NESAMATE_CHALLENGE_URL,
            use_container_width=True,
            type="secondary",
            icon=":material/arrow_back:",
        )