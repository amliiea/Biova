"""BIOVA Navigation Component
Manages routing, page switching, bottom navigation bar, and back buttons.
"""

import streamlit as st
from components.i18n import t


def navigate_to(page: str, **kwargs):
    """Sets session state for routing and reruns the Streamlit application."""
    st.session_state["current_page"] = page
    try:
        st.query_params["page"] = page
    except Exception:
        # Backward-compatibility for older Streamlit versions.
        st.experimental_set_query_params(page=page)
    for k, v in kwargs.items():
        st.session_state[k] = v
    st.rerun()


def _go_to_page(page: str, state_updates: dict[str, object] | None = None) -> None:
    """Callback tombol navigasi: pindah halaman SEBELUM script dijalankan,
    sehingga satu klik hanya merender halaman tujuan (tanpa st.rerun kedua)."""
    st.session_state["current_page"] = page
    try:
        st.query_params["page"] = page
    except Exception:
        pass
    for k, v in (state_updates or {}).items():
        st.session_state[k] = v


def render_back_icon_button(target_page: str, key: str, label: str, state_updates: dict[str, object] | None = None):
    """Render the shared icon-only back button and navigate on click."""
    with st.container(key="biova-back-icon"):
        if st.button(
            " ",
            key=key,
            help=label,
            icon=":material/chevron_left:",
            icon_position="left",
            use_container_width=False,
            on_click=_go_to_page,
            args=(target_page, state_updates),
        ):
            pass


def render_back_button(
    target_page: str = "dashboard",
    label: str | None = None,
    *,
    compact: bool = False,
    key: str | None = None,
    state_updates: dict[str, object] | None = None,
):
    """Renders the shared compact BIOVA back button."""
    label = label or t("nav.back")
    with st.container(key="biova-back-navigation"):
        render_back_icon_button(
            target_page,
            key or f"btn_back_to_{target_page}",
            label,
            state_updates=state_updates,
        )


_NAV_ITEMS = [
    {
        "key": "dashboard",
        "label": "Beranda",
        "icon": "beranda",
        "page": "dashboard",
        "matches": ("dashboard",),
    },
    {
        "key": "learn",
        "label": "Belajar",
        "icon": "belajar",
        "page": "learn",
        "matches": ("learn", "learning", "lesson", "quiz", "quiz_result"),
    },
    {
        "key": "leaderboard",
        "label": "Peringkat",
        "icon": "peringkat",
        "page": "leaderboard",
        "matches": ("leaderboard",),
    },
    {
        "key": "profile",
        "label": "Profil",
        "icon": "profil",
        "page": "profile",
        "matches": ("profile",),
    },
]


def render_bottom_nav(current_active: str = "dashboard"):
    """Compatibility shim: navigation now renders below the shared header."""
    return None


def render_home_nav(current_active: str = "dashboard"):
    """Compact horizontal navigation directly below the dashboard header."""
    current_page = st.session_state.get("current_page", current_active)
    items = (("dashboard", "Beranda", "dashboard", ("dashboard", "panorama")),
             ("learn", "Edukasi", "learn", ("learn", "lesson", "quiz", "quiz_result", "scan", "scan_result")),
             ("leaderboard", "Peringkat", "leaderboard", ("leaderboard",)),
             ("profile", "Profil", "profile", ("profile",)),)
    with st.container(key="biova-home-nav"):
        columns = st.columns(4, gap="small")
        for column, (key, label, page, matching_pages) in zip(columns, items):
            with column:
                active = current_page in matching_pages
                st.button(
                    label,
                    key=f"home_nav_{key}",
                    type="primary" if active else "secondary",
                    width="stretch",
                    on_click=None if active else _go_to_page,
                    args=None if active else (page,),
                )
