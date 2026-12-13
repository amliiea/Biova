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
from components.icons import render_icon


NESAMATE_CHALLENGE_URL = "https://nesamate.vercel.app/?screen=challenge"


_MISSION_POPUP_CSS = """
<style>
@keyframes biovaMissionPop {
    0%   { opacity: 0; transform: translateY(40px) scale(0.86); }
    60%  { opacity: 1; transform: translateY(-6px) scale(1.02); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes biovaMissionItem {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}
div[role="dialog"]:has(.st-key-biova-mission-popup) {
    background: #F9F7EB !important;
    border-radius: 28px !important;
    border: 1.5px solid #C8D7C6 !important;
    box-shadow: 0 18px 48px rgba(32, 62, 48, 0.18) !important;
    padding: 6px 6px 10px !important;
    /* Animasi pop-up saat muncul */
    animation: biovaMissionPop 520ms cubic-bezier(0.22, 1, 0.36, 1) both !important;
    transform-origin: center bottom;
}
.biova-mission__item,
.biova-mission__target {
    animation: biovaMissionItem 380ms ease-out both;
}
.biova-mission__item:nth-child(1) { animation-delay: 260ms; }
.biova-mission__item:nth-child(2) { animation-delay: 360ms; }
.biova-mission__item:nth-child(3) { animation-delay: 460ms; }
.biova-mission__target { animation-delay: 580ms; }
@media (prefers-reduced-motion: reduce) {
    div[role="dialog"]:has(.st-key-biova-mission-popup),
    .biova-mission__item,
    .biova-mission__target {
        animation: none !important;
    }
}
div[role="dialog"]:has(.st-key-biova-mission-popup) h2,
div[role="dialog"]:has(.st-key-biova-mission-popup) [data-testid="stDialogHeader"] div {
    color: #203E30 !important;
    font-size: 26px !important;
    font-weight: 800 !important;
    line-height: 1.2 !important;
}
div[role="dialog"]:has(.st-key-biova-mission-popup) button[aria-label="Close"] {
    color: #50654B !important;
}
.biova-mission {
    color: #4A5A47;
    font-size: 15px;
    line-height: 1.5;
}
.biova-mission__intro {
    margin: 0 0 18px;
}
.biova-mission__subtitle {
    color: #203E30;
    font-size: 16px;
    font-weight: 800;
    margin: 0 0 12px;
}
.biova-mission__list {
    list-style: none;
    margin: 0 0 18px;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 14px;
}
.biova-mission__item {
    display: flex;
    align-items: flex-start;
    gap: 12px;
}
.biova-mission__check {
    flex: 0 0 28px;
    width: 28px;
    height: 28px;
    border-radius: 999px;
    background: #50654B;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
}
.biova-mission__check svg {
    width: 16px;
    height: 16px;
}
.biova-mission__item strong {
    display: block;
    color: #203E30;
    font-size: 16px;
    font-weight: 800;
    line-height: 1.3;
}
.biova-mission__item span {
    display: block;
    font-size: 14px;
}
.biova-mission__target {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px 14px;
    border-radius: 16px;
    background: rgba(80, 101, 75, 0.1);
    color: #203E30;
    font-size: 16px;
    font-weight: 800;
}
</style>
"""

_CHECK_ICON = (
    '<span class="biova-mission__check" aria-hidden="true">'
    '<svg viewBox="0 0 24 24" fill="none" stroke="#F9F7EB" stroke-width="3" '
    'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
    "</span>"
)


def _mark_mission_popup_seen():
    # Dicatat saat pengguna menutup pop-up (✕, klik di luar, atau Esc),
    # sehingga rerun otomatis tidak membuat pop-up hilang sebelum terlihat.
    st.session_state["nesa_mission_popup_shown"] = True


@st.dialog(
    "Yuk, Kumpulkan 5 Bintang!",
    width="small",
    position="center",
    on_dismiss=_mark_mission_popup_seen,
)
def _show_nesamate_mission_popup():
    """Pop-up misi untuk pengguna yang masuk melalui NesaMate."""
    steps = [
        ("Identifikasi Hewan", "Unggah foto hewan untuk mengenali jenis dan karakteristiknya."),
        ("Identifikasi Tumbuhan", "Unggah foto tumbuhan untuk mengetahui jenis dan karakteristiknya."),
        ("Kerjakan Kuis", "Jawab pertanyaan seputar flora dan fauna untuk menguji pengetahuanmu."),
    ]
    items = "".join(
        f'<li class="biova-mission__item">{_CHECK_ICON}'
        f"<div><strong>{title}</strong><span>{desc}</span></div></li>"
        for title, desc in steps
    )
    with st.container(key="biova-mission-popup"):
        st.html(_MISSION_POPUP_CSS)
        st.html(
            '<div class="biova-mission">'
            '<p class="biova-mission__intro">Jelajahi dunia flora dan fauna bersama BIOVA! '
            "Selesaikan berbagai aktivitas menarik untuk mendapatkan bintang dan "
            "tuntaskan tantanganmu.</p>"
            '<div class="biova-mission__subtitle">Cara Mendapatkan Bintang</div>'
            f'<ul class="biova-mission__list">{items}</ul>'
            '<div class="biova-mission__target">'
            f'{render_icon("bintang", 24, "", "Bintang")} Target Misi: 5 Bintang</div>'
            "</div>"
        )


_DONE_POPUP_CSS = """
<style>
.biova-mission__target--done {
    margin: 0 0 18px;
}
.biova-mission__choices {
    list-style: none;
    margin: 0 0 18px;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 14px;
}
.biova-mission-done__home {
    display: flex !important;
    align-items: center;
    justify-content: center;
    width: 100%;
    min-height: 48px;
    box-sizing: border-box;
    border-radius: 14px;
    background: #50654B;
    color: #FFFFFF !important;
    font-size: 16px;
    font-weight: 800;
    text-decoration: none !important;
}
.biova-mission-done__home:hover {
    background: #5E7658;
}
div[role="dialog"]:has(.st-key-biova-mission-popup) .st-key-btn_nesa_done_stay button {
    min-height: 48px !important;
    border-radius: 14px !important;
    background: transparent !important;
    color: #50654B !important;
    border: 1.5px solid #C8D7C6 !important;
    font-size: 16px !important;
    font-weight: 800 !important;
}
</style>
"""


def _mark_done_popup_seen():
    st.session_state["nesa_done_popup_pending"] = False


@st.dialog(
    "Hore, Misi Selesai!",
    width="small",
    position="center",
    on_dismiss=_mark_done_popup_seen,
)
def _show_nesamate_done_popup():
    """Pop-up saat pengguna NesaMate mengumpulkan 5 bintang."""
    choices = [
        ("Kembali ke NesaMate", "Lanjutkan petualanganmu ke tantangan berikutnya di NesaMate."),
        ("Tetap di BIOVA", "Terus jelajahi flora dan fauna. Bintang berikutnya dihitung untuk misi baru."),
    ]
    items = "".join(
        f'<li class="biova-mission__item">{_CHECK_ICON}'
        f"<div><strong>{title}</strong><span>{desc}</span></div></li>"
        for title, desc in choices
    )
    with st.container(key="biova-mission-popup"):
        st.html(_MISSION_POPUP_CSS + _DONE_POPUP_CSS)
        st.html(
            '<div class="biova-mission">'
            '<p class="biova-mission__intro">Selamat! Kamu berhasil mengumpulkan 5 bintang '
            "dan menuntaskan misi BIOVA. Pencapaianmu sudah tercatat di NesaMate.</p>"
            '<div class="biova-mission__target biova-mission__target--done">'
            f'{render_icon("bintang", 24, "", "Bintang")} 5 Bintang Terkumpul</div>'
            '<div class="biova-mission__subtitle">Mau lanjut ke mana?</div>'
            f'<ul class="biova-mission__choices">{items}</ul>'
            f'<a class="biova-mission-done__home" href="{NESAMATE_CHALLENGE_URL}" '
            'target="_top" rel="noopener">Kembali ke NesaMate</a>'
            "</div>"
        )
        if st.button(
            "Tetap di BIOVA",
            key="btn_nesa_done_stay",
            use_container_width=True,
        ):
            _mark_done_popup_seen()
            st.rerun()


def show_nesamate_done_popup_if_pending() -> None:
    """Dipanggil app.py setelah halaman dirender (mode NesaMate saja)."""
    if (
        st.session_state.get("mode") == "nesamate"
        and st.session_state.get("nesa_done_popup_pending")
        and st.session_state.get("authenticated_user")
        and not st.session_state.get("_biova_mission_popup_open")
    ):
        _show_nesamate_done_popup()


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

    # Pop-up misi: untuk semua cara masuk (NesaMate maupun login biasa),
    # sekali saat pertama masuk dashboard di setiap sesi.
    if not st.session_state.get("nesa_mission_popup_shown"):
        # Satu dialog per rerun: pop-up misi didahulukan.
        st.session_state["_biova_mission_popup_open"] = True
        _show_nesamate_mission_popup()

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