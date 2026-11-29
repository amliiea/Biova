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


def render_dashboard():
    """Renders the primary Dashboard screen."""
    # Route protection
    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    # Top header with user greeting and live star counter
    render_header(show_stars=True)
    if st.session_state.pop("upload_star_awarded", False):
        st.toast("Kamu mendapatkan 1 bintang dari hasil identifikasi!", icon="⭐")
    if st.session_state.pop("upload_star_error", False):
        st.toast("Bintang gagal disimpan. Periksa koneksi lalu coba lagi.", icon="⚠️")

    # Main Headline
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

    def explore_category(category: str):
        st.session_state["selected_category"] = category
        st.session_state["learning_category"] = category
        # Every fresh visit starts in gallery/example mode; camera only opens
        # after the user presses the Ambil Foto button on this page.
        st.session_state["scan_input_method"] = ""
        st.session_state["scan_widget_generation"] = st.session_state.get("scan_widget_generation", 0) + 1
        navigate_to("scan")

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

    # Panorama Banner
    def on_panorama_click():
        navigate_to("panorama")

    render_panorama_banner(on_click_callback=on_panorama_click)

