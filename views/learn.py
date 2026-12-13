"""BIOVA Learning Selection View
Displays learning categories for Animals and Plants.
Optimized for BIOVA mobile-first layout.
"""

import streamlit as st

from components.header import render_header
from components.navigation import navigate_to, render_bottom_nav
from components.cards import render_learning_category_card

from services.quiz_service import initialize_quiz_session
from services.game_service import is_quiz_completed

from components.i18n import t


def render_learn():
    """Renders the Learning selection hub."""

    # ==========================================
    # AUTHENTICATION CHECK
    # ==========================================
    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    # ==========================================
    # HEADER
    # ==========================================
    render_header(show_stars=True)

    # ==========================================
    # CHECK QUIZ COMPLETION
    # ==========================================
    def quiz_is_done(category: str) -> bool:
        local_completed = st.session_state.get(
            "completed_quizzes", {}
        )

        if local_completed.get(f"{int(user['id'])}:{category}"):
            return True

        # Mode NesaMate: status kuis hanya dari sesi ini.
        if st.session_state.get("mode") == "nesamate":
            return False

        try:
            return is_quiz_completed(user["id"], category)
        except Exception:
            return False

    completed_animals = quiz_is_done("hewan")
    completed_plants = quiz_is_done("tumbuhan")

    # ==========================================
    # PAGE HEADING
    # ==========================================
    st.markdown(
        f"""
        <div class="biova-page-heading">
            <h2>{t("learn.title")}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ==========================================
    # START LEARNING FUNCTION
    # ==========================================
    def start_learning(category: str, mode: str):

        if mode == "materi":

            st.session_state["learning_category"] = category
            st.session_state["selected_category"] = category
            st.session_state["current_card_index"] = 0
            st.session_state["lesson_detail_mode"] = False

            navigate_to("lesson")

        elif mode == "kuis":

            if quiz_is_done(category):
                return

            initialize_quiz_session(
                category,
                st.session_state,
            )

            navigate_to("quiz")

    # ==========================================
    # LEARNING CATEGORY CARDS
    # VERTICAL LAYOUT FOR MOBILE FRAME
    # ==========================================
    with st.container(key="biova-learning-categories"):

        # --------------------------------------
        # ANIMAL CATEGORY
        # --------------------------------------
        render_learning_category_card(
            category_id="hewan",
            title=t("category.animals"),
            icon="maskot_BIOVA.png",
            description=t("learn.animal_description"),
            actions=(
                (
                    "ensiklopedia",
                    t("learn.animal_material"),
                    "btn_materi_hewan",
                    lambda: start_learning("hewan", "materi"),
                ),
                (
                    "cek",
                    (
                        t("learn.completed")
                        if completed_animals
                        else t("learn.animal_quiz")
                    ),
                    "btn_kuis_hewan",
                    lambda: start_learning("hewan", "kuis"),
                    completed_animals,
                ),
            ),
        )

        # --------------------------------------
        # PLANT CATEGORY
        # --------------------------------------
        render_learning_category_card(
            category_id="tumbuhan",
            title=t("category.plants"),
            icon="tumbuhan",
            description=t("learn.plant_description"),
            actions=(
                (
                    "ensiklopedia",
                    t("learn.plant_material"),
                    "btn_materi_tumbuhan",
                    lambda: start_learning("tumbuhan", "materi"),
                ),
                (
                    "cek",
                    (
                        t("learn.completed")
                        if completed_plants
                        else t("learn.plant_quiz")
                    ),
                    "btn_kuis_tumbuhan",
                    lambda: start_learning("tumbuhan", "kuis"),
                    completed_plants,
                ),
            ),
        )

    # ==========================================
    # BOTTOM NAVIGATION
    # ==========================================
    render_bottom_nav(current_active="learn")