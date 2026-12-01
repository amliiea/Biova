"""BIOVA reusable dashboard, learning, and panorama cards."""

import html
from collections.abc import Callable, Sequence

import streamlit as st

from components.icons import render_icon
from components.i18n import t


_LEARNING_BUTTON_ICONS = {
    "ensiklopedia": ":material/menu_book:",
    "cek": ":material/quiz:",
    "riset": ":material/travel_explore:",
}


def render_category_card(
    category_id: str,
    title: str,
    description: str,
    on_explore_callback=None,
):
    """Render a category upload card with a dedicated upload action."""
    with st.container(key=f"home-card-{category_id}"):
        illustration = "maskot_BIOVA.png" if category_id == "hewan" else "tumbuhan"
        illustration_alt = "Ilustrasi katak BIOVA" if category_id == "hewan" else "Ilustrasi tunas tanaman"
        illustration_size = 74 if category_id == "hewan" else 62
        st.html(
            render_icon(
                illustration,
                illustration_size,
                "biova-home-category-art",
                illustration_alt,
                remove_bg=illustration == "maskot_BIOVA.png",
            )
        )
        st.html(
            f'<div class="biova-home-category-copy">'
            f'<h3>{html.escape(title)}</h3>'
            f'<p style="min-height:4.6em">{html.escape(description)}</p>'
            "</div>"
        )
        if st.button(
            "Coba Sekarang",
            key=f"home_explore_{category_id}",
            icon=":material/upload:",
            width="content",
        ) and on_explore_callback:
            on_explore_callback(category_id)


def render_learning_category_card(
    category_id: str,
    title: str,
    icon: str,
    description: str,
    actions: Sequence[
        tuple[str, str, str, Callable[[], None]]
        | tuple[str, str, str, Callable[[], None], bool]
    ],
):
    """Render category learning actions."""

    with st.container(key=f"learn-card-{category_id}"):
        st.html(
            f"""
            <div class="biova-learn-card__header">
                <div class="biova-learn-card__illustration">
                    {render_icon(icon, 112, "biova-icon--category", title, remove_bg=icon == "maskot_BIOVA.png")}
                </div>
                <div class="biova-learn-card__copy">
                    <h3>{html.escape(title)}</h3>
                    <p>{html.escape(description)}</p>
                </div>
            </div>
            """
        )

        with st.container(key=f"learn-actions-{category_id}"):
            for action in actions:
                action_icon, label, key, callback = action[:4]
                disabled = bool(action[4]) if len(action) > 4 else False
                icon_name = _LEARNING_BUTTON_ICONS.get(
                    action_icon,
                    ":material/arrow_forward:",
                )

                if st.button(
                    label,
                    key=key,
                    width="stretch",
                    icon=icon_name,
                    disabled=disabled,
                ):
                    callback()


def render_panorama_banner(on_click_callback=None):
    """Render the simple, full-width panorama action button."""
    with st.container(key="biova-panorama-banner"):
        label = t("panorama.title")
        if st.button(
            label,
            key="btn_dash_panorama",
            width="stretch",
            icon=":material/image:",
        ) and on_click_callback:
            on_click_callback()
