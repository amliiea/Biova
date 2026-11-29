"""BIOVA Learning Selection View
Matches GAMIFIKASI.png with 'Ayo, Belajar Bersama!', Hewan & Tumbuhan cards, and Mater/Quiz buttons.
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
    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    render_header(show_stars=True)

    def quiz_is_done(category: str) -> bool:
        local_completed = st.session_state.get("completed_quizzes", {})
        if local_completed.get(f"{int(user['id'])}:{category}"):
            return True
        try:
            return is_quiz_completed(user["id"], category)
        except Exception:
            return False

    completed_animals = quiz_is_done("hewan")
    completed_plants = quiz_is_done("tumbuhan")

    st.markdown(
        f"""
        <div class="biova-page-heading">
            <h2>{t("learn.title")}</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )
    # Function to start lesson or quiz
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
            initialize_quiz_session(category, st.session_state)
            navigate_to("quiz")

    with st.container(key="biova-learning-categories"):
        animal_column, plant_column = st.columns(2, gap="small")
        with animal_column:
            render_learning_category_card(
                category_id="hewan",
                title=t("category.animals"),
                icon="maskot_BIOVA.png",
                description=t("learn.animal_description"),
                actions=(
                    ("ensiklopedia", t("learn.animal_material"), "btn_materi_hewan", lambda: start_learning("hewan", "materi")),
                    ("cek", t("learn.completed") if completed_animals else t("learn.animal_quiz"), "btn_kuis_hewan", lambda: start_learning("hewan", "kuis"), completed_animals),
                ),
            )
        with plant_column:
            render_learning_category_card(
                category_id="tumbuhan",
                title=t("category.plants"),
                icon="tumbuhan",
                description=t("learn.plant_description"),
                actions=(
                    ("ensiklopedia", t("learn.plant_material"), "btn_materi_tumbuhan", lambda: start_learning("tumbuhan", "materi")),
                    ("cek", t("learn.completed") if completed_plants else t("learn.plant_quiz"), "btn_kuis_tumbuhan", lambda: start_learning("tumbuhan", "kuis"), completed_plants),
                ),
            )

    render_bottom_nav(current_active="learn")
