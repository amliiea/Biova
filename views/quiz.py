"""BIOVA category quiz with session-stable randomized questions and options."""

import html
import time

import streamlit as st

from services.nesamate_service import (
    send_nesamate_event,
    generate_event_id,
)

from components.i18n import localize_quiz_question, t
from components.icons import render_icon
from components.navigation import (
    navigate_to,
    render_back_icon_button,
    render_bottom_nav,
)
from components.theme import apply_theme
from components.sfx import play_sfx
from services.config import COLOR_ERROR, COLOR_PRIMARY
from services.game_service import (
    award_quiz_rewards,
    is_quiz_completed,
    mark_quiz_completed,
)
from services.quiz_service import (
    check_answer,
    get_question_by_id,
    initialize_quiz_session,
)


def _save_quiz_session(category: str, quiz_session: dict) -> None:
    sessions = dict(st.session_state.get("quiz_sessions", {}))
    sessions[category] = quiz_session
    st.session_state["quiz_sessions"] = sessions


def _render_quiz_header(category: str) -> None:
    """Render the quiz back/title row consistently for both categories."""
    category_title = (
        t("category.animals")
        if category == "hewan"
        else t("category.plants")
    )

    st.markdown(
        '<div class="biova-edukasi-page-marker" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )

    with st.container(key="biova-scan-title-row"):
        back_col, title_col, spacer_col = st.columns(
            [0.9, 5, 0.9],
            vertical_alignment="center",
        )

        with back_col:
            with st.container(key="back-edukasi"):
                render_back_icon_button(
                    "learn",
                    "btn_quiz_back",
                    t("quiz.exit"),
                )

        with title_col:
            st.markdown(
                f'<div class="biova-scan-title">Kuis {html.escape(category_title)}</div>',
                unsafe_allow_html=True,
            )

        with spacer_col:
            st.markdown(
                '<div class="biova-quiz-title-spacer" aria-hidden="true"></div>',
                unsafe_allow_html=True,
            )


def render_quiz():
    apply_theme()

    pending_sfx = st.session_state.pop("_pending_sfx", None)

    if pending_sfx:
        play_sfx(str(pending_sfx))

    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    st.markdown(
        '<div class="biova-quiz-page-marker" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )

    category = st.session_state.get("quiz_category", "hewan")

    if category not in ("hewan", "tumbuhan"):
        category = "hewan"

    local_completed = st.session_state.get("completed_quizzes", {})

    try:
        already_completed = is_quiz_completed(user["id"], category)
    except Exception:
        already_completed = bool(
            local_completed.get(f"{int(user['id'])}:{category}")
        )

    if already_completed or local_completed.get(
        f"{int(user['id'])}:{category}"
    ):
        navigate_to("learn")
        return

    _render_quiz_header(category)

    sessions = st.session_state.get("quiz_sessions", {})
    quiz_session = sessions.get(category)

    if not quiz_session:
        if st.session_state.get("quiz_start_error") or not initialize_quiz_session(
            category,
            st.session_state,
        ):
            st.error(t("quiz.unavailable"))
            render_bottom_nav(current_active="learn")
            return

        quiz_session = st.session_state["quiz_sessions"][category]

    question_ids = quiz_session["question_ids"]
    total_questions = len(question_ids)

    question_index = int(st.session_state.get("quiz_q_index", 0))

    if question_index >= total_questions:
        navigate_to("quiz_result")
        return

    question_id = question_ids[question_index]
    question = get_question_by_id(category, question_id)

    if question is None:
        st.error(t("quiz.unavailable"))
        render_bottom_nav(current_active="learn")
        return

    display_question = localize_quiz_question(question)
    language = st.session_state.get("language", "id")

    answers = dict(quiz_session.get("answers", {}))
    checked_ids = set(quiz_session.get("checked_ids", []))

    is_checked = question_id in checked_ids
    option_order = quiz_session["option_orders"][question_id]

    displayed_options = display_question["options"]
    option_labels = {
        option_id: text
        for option_id, text in displayed_options.items()
    }

    widget_key = f"quiz_{quiz_session['session_id']}_{question_id}"
    selection_key = f"quiz_selected_{quiz_session['session_id']}_{question_id}"

    with st.container(key="biova-quiz-question"):

        st.markdown(
            f'<div class="quiz-question-kicker">{t("quiz.question").format(current=question_index + 1, total=total_questions)}</div>',
            unsafe_allow_html=True,
        )

        dots_html = '<div class="quiz-dot-row">'

        for index in range(total_questions):
            dot_class = "quiz-dot"

            if index == question_index:
                dot_class += " active"
            elif index < question_index:
                dot_class += " done"

            dots_html += f'<div class="{dot_class}">{index + 1}</div>'

        st.markdown(
            dots_html + "</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="quiz-question-text">{html.escape(display_question["question"])}</div>',
            unsafe_allow_html=True,
        )

        with st.container(key="biova-quiz-answer-options"):

            selected_option_id = answers.get(
                question_id,
                st.session_state.get(selection_key),
            )

            for option_index, option_id in enumerate(option_order):

                selected_class = (
                    "selected"
                    if option_id == selected_option_id
                    else ""
                )

                option_position = option_index + 1

                with st.container(
                    key=f"biova-quiz-option-{option_position}-{selected_class or 'idle'}"
                ):

                    if st.button(
                        option_labels[option_id],
                        key=f"{widget_key}_option_{option_id}",
                        use_container_width=True,
                        disabled=is_checked,
                    ):
                        st.session_state[selection_key] = option_id
                        st.rerun()

    if not is_checked:

        with st.container(key="biova-quiz-actions"):

            action_spacer, action_col = st.columns([1, 1])

            with action_col:
                check_clicked = st.button(
                    t("quiz.check"),
                    key=f"btn_check_{widget_key}",
                    use_container_width=True,
                )

        if check_clicked:

            if selected_option_id is None:
                st.warning(t("quiz.choose_warning"))

            else:
                is_correct, _, _ = check_answer(
                    category,
                    question_id,
                    selected_option_id,
                )

                st.session_state["_pending_sfx"] = (
                    "correct" if is_correct else "wrong"
                )

                answers[question_id] = selected_option_id
                checked_ids.add(question_id)

                quiz_session["answers"] = answers
                quiz_session["checked_ids"] = list(checked_ids)

                _save_quiz_session(category, quiz_session)

                st.rerun()

    else:

        selected_answer = answers[question_id]

        is_correct, correct_option_id, explanation = check_answer(
            category,
            question_id,
            selected_answer,
        )

        explanation_text = explanation.get(
            language,
            explanation.get("id", ""),
        )

        if is_correct:

            st.markdown(
                f"""
                <div style="background:#D1E7DD;border-left:4px solid #198754;border-radius:10px;padding:10px 14px;margin-bottom:12px;font-weight:700;color:#0F5132;font-size:14px;">
                    {render_icon("cek", 22, "biova-icon--button", t("quiz.correct"))} {t("quiz.correct")}
                </div>
                """,
                unsafe_allow_html=True,
            )

        else:

            correct_text = html.escape(option_labels[correct_option_id])

            st.markdown(
                f"""
                <div style="background:#F8D7DA;border-left:4px solid {COLOR_ERROR};border-radius:10px;padding:10px 14px;margin-bottom:12px;font-weight:700;color:#842029;font-size:14px;">
                    {render_icon("info", 22, "biova-icon--button", t("quiz.incorrect"))}
                    {t("quiz.incorrect")} {t("quiz.correct_answer")} <strong>{correct_text}</strong>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="discussion-box">
                <div style="font-weight:800;font-size:14px;color:{COLOR_PRIMARY};margin-bottom:4px;">
                    {render_icon("info", 22, "biova-icon--button", t("quiz.discussion"))} {t("quiz.discussion")}
                </div>
                <div style="font-size:13px;color:#2E332F;line-height:1.5;">
                    {html.escape(explanation_text)}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        is_final_question = question_index + 1 == total_questions

        next_label = (
            t("quiz.result")
            if is_final_question
            else t("quiz.next")
        )

        if st.button(
            next_label,
            key=f"btn_next_{widget_key}",
            use_container_width=True,
        ):

            if not is_final_question:

                st.session_state["quiz_q_index"] = question_index + 1
                st.rerun()

            else:

                correct_question_ids = [
                    selected_id
                    for selected_id in question_ids
                    if check_answer(
                        category,
                        selected_id,
                        answers[selected_id],
                    )[0]
                ]

                score = len(correct_question_ids)

                reward_saved = True

                try:
                    stars_won = award_quiz_rewards(
                        user["id"],
                        category,
                        score=score,
                        max_questions=total_questions,
                        question_ids=correct_question_ids,
                        attempt_id=quiz_session["session_id"],
                    )

                except Exception:

                    # Do not strand the user on the last question if Supabase
                    # rejects reward writes under RLS.
                    stars_won = score
                    reward_saved = False

                st.session_state["last_quiz_reward_saved"] = reward_saved
                st.session_state["last_quiz_stars_won"] = stars_won
                st.session_state["last_quiz_final_score"] = score
                st.session_state["last_quiz_total_questions"] = total_questions

                completed_quizzes = dict(
                    st.session_state.get("completed_quizzes", {})
                )

                completion_key = f"{int(user['id'])}:{category}"

                completed_quizzes[completion_key] = True

                st.session_state["completed_quizzes"] = completed_quizzes

                try:
                    mark_quiz_completed(user["id"], category)

                except Exception:
                    # Keep the completed state for this app session
                    # if the database policy does not allow writing.
                    pass

                st.session_state["user_stars"] = int(
                    st.session_state.get(
                        "user_stars",
                        user.get("stars", 0),
                    )
                ) + stars_won

                user["stars"] = st.session_state["user_stars"]

                # ==========================================
                # NESAMATE: EVENT COMPLETED
                # ==========================================

                nesa_user = st.session_state.get("nesa_user")

                if (
                    nesa_user
                    and not st.session_state.get("nesa_completed_sent", False)
                ):

                    start_time = st.session_state.get(
                        "nesa_start_ts",
                        time.time(),
                    )

                    duration_s = max(
                        0,
                        int(time.time() - start_time),
                    )

                    # Score percentage: 0-100
                    final_score = round(
                        (score / total_questions) * 100
                    ) if total_questions > 0 else 0

                    event_id = generate_event_id("completed")

                    result = send_nesamate_event(
                        visitor_id=nesa_user["visitor_id"],
                        event_type="completed",
                        event_id=event_id,
                        score=final_score,
                        duration_s=duration_s,
                    )

                    if result is not None:

                        st.session_state["nesa_completed_sent"] = True
                        st.session_state["nesa_completed_event_id"] = event_id

                    else:

                        st.warning(
                            "Hasil kuis berhasil disimpan di BIOVA, "
                            "tetapi belum berhasil dikirim ke NesaMate."
                        )

                navigate_to("quiz_result")

    render_bottom_nav(current_active="learn")