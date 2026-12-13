"""BIOVA profile view."""

import base64
import html
from pathlib import Path

import streamlit as st

from components.navigation import navigate_to, render_bottom_nav, render_home_nav
from components.i18n import t
from components.icons import render_icon

from services.game_service import (
    get_user_stats,
    sync_nesamate_completion,
)
from services.leaderboard_service import get_leaderboard
from views.leaderboard import _leaders_for_mode, _prefetch_avatars
from services.profile_service import (
    get_profile_photo_base64,
    get_profile_photo_path,
    remove_profile_photo,
    validate_and_save_profile_photo,
)


NESAMATE_HOME_URL = "https://nesamate.vercel.app/?screen=challenge"
STAR_ICON_PATH = Path(__file__).resolve().parent.parent / "icon" / "icon_bintang.png"


# =========================================================
# STAR ICON
# =========================================================

@st.cache_data(show_spinner=False)
def get_star_icon():
    # Ikon ditampilkan 30px; pakai versi kecil (~3 KB) dari components.icons,
    # bukan file asli 56 KB.
    try:
        from components.icons import _filename, _read_icon_data

        data = _read_icon_data(_filename("bintang"), False, 120)
        if data:
            return data
    except Exception:
        pass
    try:
        if STAR_ICON_PATH.is_file():
            return base64.b64encode(
                STAR_ICON_PATH.read_bytes()
            ).decode("ascii")
    except OSError:
        pass

    return ""


# =========================================================
# AVATAR
# =========================================================

def get_avatar_html(user_id: int, username: str) -> str:
    photo_data = get_profile_photo_base64(user_id)

    if photo_data:
        try:
            return (
                '<div class="biova-profile-avatar">'
                f'<img src="data:image/png;base64,{photo_data}" '
                f'alt="{html.escape(username, quote=True)}">'
                '</div>'
            )
        except (OSError, AttributeError):
            pass

    initials = (
        "".join(part[0] for part in username.split()[:2]).upper()
        or "?"
    )

    return (
        '<div class="biova-profile-avatar biova-profile-avatar--fallback">'
        f'{html.escape(initials)}'
        '</div>'
    )


# =========================================================
# LEADERBOARD
# =========================================================

def render_profile_leaderboard():

    try:
        leaders = _leaders_for_mode()
    except Exception as error:
        print(f"Gagal mengambil leaderboard: {error}")
        return

    if not leaders:
        return

    rows = []

    # Semua foto diambil paralel & diperkecil (sama seperti halaman Peringkat),
    # bukan satu per satu dalam ukuran penuh.
    current_user = st.session_state.get("authenticated_user") or {}
    try:
        avatars = _prefetch_avatars(leaders, int(current_user.get("id") or 0))
    except Exception:
        avatars = {}

    for row in leaders:
        username = str(row.get("username") or "?")
        user_id = row.get("user_id")
        rank = int(row.get("rank") or 0)
        stars = int(row.get("stars") or 0)

        avatar = ""
        try:
            photo_data = avatars.get(int(user_id))
        except (TypeError, ValueError):
            photo_data = None

        if photo_data:
            avatar = (
                '<img '
                f'src="data:image/png;base64,{photo_data}" '
                f'alt="{html.escape(username, quote=True)}">'
            )

        if not avatar:
            initials = (
                "".join(part[0] for part in username.split()[:2]).upper()
                or "?"
            )
            avatar = html.escape(initials)

        rows.append(
            '<div class="biova-profile-leader-row">'
            f'<span class="biova-profile-leader-rank">{rank}</span>'
            f'<span class="biova-profile-leader-avatar">{avatar}</span>'
            f'<span class="biova-profile-leader-name">{html.escape(username)}</span>'
            f'<span class="biova-profile-leader-stars">'
            f'{render_icon("bintang", 18, "biova-icon--reward", "Bintang")} {stars}'
            f'</span>'
            '</div>'
        )

    st.markdown(
        '<section class="biova-profile-leaderboard">'
        f'<h3>{html.escape(t("leaderboard.title"))}</h3>'
        '<div class="biova-profile-leader-list">'
        + "".join(rows)
        + '</div>'
        '</section>',
        unsafe_allow_html=True,
    )


# =========================================================
# PROFILE PAGE
# =========================================================

_PHOTO_EDITOR_CSS = """
<style>
.st-key-biova-profile-photo-editor {
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    padding: 0 !important;
}

/* Uploader tampil sebagai tombol "Pilih Foto Baru" */
.st-key-biova-profile-photo-editor [data-testid="stFileUploader"] {
    width: 100% !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploader"] section,
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] {
    background: transparent !important;
    border: 0 !important;
    box-shadow: none !important;
    padding: 0 !important;
    min-height: 0 !important;
    width: 100% !important;
    display: flex !important;
    justify-content: center !important;
    align-items: center !important;
}
/* Wrapper tombol di dalam dropzone ikut selebar kolom */
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] > div,
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] > span {
    width: 100% !important;
    flex: 1 1 auto !important;
    justify-content: center !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzoneInstructions"],
.st-key-biova-profile-photo-editor [data-testid="stFileUploader"] small,
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderFile"] {
    display: none !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] button {
    width: 100% !important;
    min-height: 44px !important;
    border-radius: 12px !important;
    background: #50654B !important;
    border: 0 !important;
    box-shadow: none !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    padding: 0 12px !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] button:hover {
    background: #5E7658 !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] button * {
    display: none !important;
}
.st-key-biova-profile-photo-editor [data-testid="stFileUploaderDropzone"] button::after {
    content: "Pilih Foto Baru";
    width: 100%;
    text-align: center;
    color: #F9F7EB;
    font-size: 15px;
    font-weight: 700;
    white-space: nowrap;
}

/* Hapus Foto */
.st-key-biova-profile-photo-actions div.stButton > button {
    min-height: 44px !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    box-shadow: none !important;
    background: transparent !important;
    color: #A13D2D !important;
    border: 1.5px solid rgba(161, 61, 45, 0.35) !important;
}
.st-key-biova-profile-photo-actions div.stButton > button:hover {
    border-color: #A13D2D !important;
    background: rgba(161, 61, 45, 0.05) !important;
}
.st-key-biova-profile-photo-actions div.stButton > button p {
    color: inherit !important;
}
/* Dua tombol tetap berdampingan di layar HP */
.st-key-biova-profile-photo-actions [data-testid="stHorizontalBlock"] {
    flex-wrap: nowrap !important;
    gap: 10px !important;
    align-items: center !important;
}
.st-key-biova-profile-photo-actions [data-testid="stColumn"] {
    min-width: 0 !important;
    width: auto !important;
    flex: 1 1 0 !important;
}
</style>
"""


def render_profile():

    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    user_id = int(user.get("id") or 0)
    is_nesamate = st.session_state.get("mode") == "nesamate"

    if is_nesamate:
        # Mode NesaMate: hanya display_name dan bintang dari session_state,
        # tanpa email, foto, atau query ke Supabase.
        visitor_id = str(st.session_state.get("visitor_id") or "")
        username = str(st.session_state.get("display_name") or "BIOVA")
        email = ""
        stats = {
            "stars": int(
                st.session_state.get("nesa_total_stars", {}).get(visitor_id, 0)
            )
        }
        # Kirim ulang completed bila sebelumnya gagal (pakai hitungan sesi).
        sync_nesamate_completion(None)
    else:
        username = str(user.get("username") or "BIOVA")
        email = str(user.get("email") or "")

        stats = get_user_stats(user_id)

    render_home_nav(current_active="profile")

    # =====================================================
    # PROFILE CARD
    # =====================================================

    with st.container(key="biova-profile-card"):

        # PROFILE INFORMATION
        with st.container(key="biova-profile-top"):

            avatar_col, info_col, edit_col = st.columns(
                [1.1, 4.2, 1.7],
                vertical_alignment="center",
            )

            with avatar_col:
                if is_nesamate:
                    initials = (
                        "".join(part[0] for part in username.split()[:2]).upper()
                        or "?"
                    )
                    st.html(
                        '<div class="biova-profile-avatar biova-profile-avatar--fallback">'
                        f'{html.escape(initials)}'
                        '</div>'
                    )
                else:
                    st.html(get_avatar_html(user_id, username))

            with info_col:
                st.html(
                    '<div class="biova-profile-main">'
                    f'<h2>{html.escape(username)}</h2>'
                    f'<div class="biova-profile-email">{html.escape(email)}</div>'
                    '</div>'
                )

            with edit_col:
                if not is_nesamate and st.button(
                    "Ubah Foto Profil",
                    key="profile_photo_edit_toggle",
                    use_container_width=True,
                ):
                    st.session_state["profile_edit_photo"] = not st.session_state.get(
                        "profile_edit_photo", False
                    )
                    st.rerun()

        # PHOTO EDITOR
        if not is_nesamate and st.session_state.get("profile_edit_photo", False):

            st.html(_PHOTO_EDITOR_CSS)

            with st.container(key="biova-profile-photo-editor"):

                has_photo = get_profile_photo_path(user_id) is not None
                uploader_gen = st.session_state.get("profile_photo_uploader_gen", 0)

                with st.container(key="biova-profile-photo-actions"):
                    columns = st.columns(2 if has_photo else 1, gap="small")

                    with columns[0]:
                        uploaded = st.file_uploader(
                            "Pilih foto profil",
                            type=["png", "jpg", "jpeg", "webp"],
                            key=f"profile_photo_uploader_{uploader_gen}",
                            label_visibility="collapsed",
                        )

                    if has_photo:
                        with columns[1]:
                            if st.button(
                                "Hapus Foto",
                                key="profile_photo_remove",
                                use_container_width=True,
                            ):
                                ok, message = remove_profile_photo(user_id)

                                if ok:
                                    st.session_state["profile_edit_photo"] = False
                                    st.toast(message)
                                    st.rerun()
                                else:
                                    st.error(message)

                # Foto langsung disimpan begitu dipilih (tanpa pratinjau/tombol simpan).
                if uploaded:
                    with st.spinner("Menyimpan foto..."):
                        ok, message, _ = validate_and_save_profile_photo(
                            user_id, uploaded
                        )
                    # Kosongkan uploader agar file yang sama tidak tersimpan berulang.
                    st.session_state["profile_photo_uploader_gen"] = uploader_gen + 1

                    if ok:
                        st.session_state["profile_edit_photo"] = False
                        st.toast(message)
                        st.rerun()
                    else:
                        st.error(message)

        # =================================================
        # TOTAL STARS
        # =================================================

        star_data = get_star_icon()

        star_icon = (
            '<img src="data:image/png;base64,'
            f'{star_data}" '
            'alt="Bintang" '
            'class="biova-icon--reward" '
            'style="width:30px;height:30px;object-fit:contain;">'
            if star_data else ""
        )

        st.html(
            '<section class="biova-profile-stats">'
            '<div class="biova-profile-stat-grid">'
            '<div class="biova-profile-stat">'
            '<div class="biova-profile-stat__icon">'
            f'{star_icon}'
            '</div>'
            '<div class="biova-profile-stat__copy">'
            f'<strong style="font-size:34px !important;line-height:1 !important;">'
            f'{int(stats.get("stars", 0))}'
            '</strong>'
            '</div>'
            '</div>'
            '</div>'
            '</section>'
        )

        # =================================================
        # LOGOUT
        # =================================================

        st.markdown(
            """
            <style>
            .st-key-biova-profile-logout {
                margin-top: -50px;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="biova-profile-logout"):

            if st.button(
                "Keluar dari Akun",
                key="btn_logout",
                use_container_width=True,
            ):
                st.session_state["authenticated_user"] = None
                st.session_state["is_authenticated"] = False
                st.session_state["user_stars"] = 0
                # Tampilkan lagi pop-up misi saat login berikutnya.
                st.session_state.pop("nesa_mission_popup_shown", None)

                navigate_to("welcome")

        # BACK TO NESAMATE: selalu tersedia untuk pengguna NesaMate,
        # agar bisa kembali kapan saja (tidak harus menunggu 5 bintang).
        nesa_user = st.session_state.get("nesa_user")

        if nesa_user and st.session_state.get("mode") == "nesamate":
            # Bentuk sama dengan tombol "Keluar dari Akun", warna hijau BIOVA.
            st.markdown(
                """
                <style>
                .st-key-biova-profile-nesamate a {
                    position: relative !important;
                    display: flex !important;
                    align-items: center !important;
                    justify-content: flex-start !important;
                    width: 100% !important;
                    min-height: 58px !important;
                    margin: 10px 0 4px !important;
                    padding: 10px 18px 10px 72px !important;
                    border: 0 !important;
                    border-radius: 999px !important;
                    background: #E3ECDD !important;
                    color: #263B28 !important;
                    font-size: 25px !important;
                    font-weight: 800 !important;
                    text-align: left !important;
                    text-decoration: none !important;
                    box-shadow: none !important;
                }
                .st-key-biova-profile-nesamate a:hover {
                    background: #D6E4CE !important;
                }
                .st-key-biova-profile-nesamate a::before {
                    content: "";
                    position: absolute !important;
                    left: 22px !important;
                    top: 50% !important;
                    width: 24px !important;
                    height: 24px !important;
                    transform: translateY(-50%) !important;
                    background: center / contain no-repeat url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%2350654B' stroke-width='1.8' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M11 4H5v16h6'/%3E%3Cpath d='M21 12H9m4-4-4 4 4 4'/%3E%3C/svg%3E") !important;
                }
                .st-key-biova-profile-nesamate a p {
                    position: absolute !important;
                    left: 72px !important;
                    top: 50% !important;
                    width: calc(100% - 88px) !important;
                    margin: 0 !important;
                    transform: translateY(-50%) !important;
                    text-align: left !important;
                    color: #263B28 !important;
                    font-size: inherit !important;
                    font-weight: 800 !important;
                }
                @media (max-width: 360px) {
                    .st-key-biova-profile-nesamate a { padding-left: 60px !important; }
                    .st-key-biova-profile-nesamate a p {
                        left: 60px !important;
                        width: calc(100% - 72px) !important;
                    }
                }
                </style>
                """,
                unsafe_allow_html=True,
            )
            with st.container(key="biova-profile-nesamate"):
                st.link_button(
                    "Kembali ke NesaMate",
                    NESAMATE_HOME_URL,
                    use_container_width=True,
                    type="secondary",
                )

    # =====================================================
    # LEADERBOARD
    # =====================================================

    render_profile_leaderboard()

    # =====================================================
    # BOTTOM NAVIGATION
    # =====================================================

    render_bottom_nav(current_active="profile")
