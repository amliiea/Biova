"""BIOVA Classification Result View
Displays detection outcome with success or failure states.
Uses placeholder where mascot was previously rendered.
"""

import streamlit as st
import uuid
from pathlib import Path
from components.theme import apply_theme
from components.icons import render_icon
from components.navigation import navigate_to, render_back_icon_button, render_bottom_nav
from components.scan_result_flip_card import build_scan_result_flip_card_html
from services.edukasi_service import get_education_info
from services.model3d_service import get_model3d_info
from services.game_service import award_upload_star, get_user_stats, record_nesamate_stars
from services.config import COLOR_ERROR
from components.sfx import play_sfx


@st.cache_data(show_spinner=False)
def _read_model_bytes(model_path_str: str, mtime_ns: int | None):
    return Path(model_path_str).read_bytes()


def render_scan_result():
    """Renders either the classification success or failure screen."""
    apply_theme()

    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    res = st.session_state.get("last_scan_result", None)
    img = st.session_state.get("last_scan_image", None)
    category = (res or {}).get(
        "category",
        st.session_state.get("selected_category", "hewan"),
    )
    cat_title = "Hewan" if category == "hewan" else "Tumbuhan"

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
                    "scan",
                    "btn_result_back",
                    "Kembali ke Pemindaian",
                )
        with title_col:
            st.markdown(
                f'<div class="biova-scan-title">{cat_title}</div>',
                unsafe_allow_html=True,
            )

    if res is None:
        st.warning("Belum ada data hasil pemindaian.")
        if st.button("Mulai Pindai", use_container_width=True):
            navigate_to("scan")
        return

    status = res.get("status", "error")
    category = res.get("category", category)

    if status == "success":
        # ===== SUCCESS STATE =====
        pending_sfx = st.session_state.pop("_pending_sfx", None)
        if pending_sfx:
            play_sfx(str(pending_sfx))
        pred_group = res.get("predicted_group", "Spesies")
        confidence = res.get("confidence", 0.0)
        backend_result = res.get("backend_result", {})
        species_name = backend_result.get("nama")
        edu_info = get_education_info(category, pred_group)
        backend_edukasi = backend_result.get("edukasi") or {}
        # Hewan: edukasi ada di backend_edukasi["khusus"].
        # Tumbuhan: edukasi langsung ada di backend_edukasi.
        specific_education = (
            backend_edukasi
            if category == "tumbuhan"
            else backend_edukasi.get("khusus")
        )
        class_label = (
            edu_info.get("class_badge", f"Kelas: {pred_group}")
            if edu_info
            else f"Kelas: {pred_group}"
        )
        backend_model = backend_result.get("model_3d", {})
        model_path = backend_model.get("path") if backend_model.get("tersedia") else None
        if not model_path:
            model_path = get_model3d_info(category, species_name or pred_group).get("model_path")
        model_bytes = None
        if model_path:
            model_path = Path(model_path)
            if not model_path.is_absolute():
                model_path = Path(__file__).resolve().parent.parent / model_path
            if model_path.is_file() and model_path.suffix.lower() in {".glb", ".gltf"}:
                try:
                    model_bytes = _read_model_bytes(
                        str(model_path),
                        model_path.stat().st_mtime_ns,
                    )
                except Exception:
                    model_bytes = model_path.read_bytes()

        object_name = (species_name or pred_group) if model_bytes else "-"
        description = (edu_info or {}).get("description", "")
        result_card = build_scan_result_flip_card_html(
            image=img,
            title=object_name,
            species=species_name or pred_group,
            class_label=class_label,
            description=description,
            confidence=confidence,
            model_bytes=model_bytes,
            additional_info=specific_education,
        )
        with st.container(key="biova-scan-result-card"):
            st.iframe(
                result_card,
                height="content",
                tab_index=0,
                alt=f"Kartu hasil identifikasi {pred_group}. Sentuh kartu untuk membaliknya.",
            )
        with st.container(key="biova-scan-result-actions"):
            if st.button(
                "Selesai",
                key="btn_result_finish",
                icon=":material/check_circle:",
                use_container_width=True,
            ):
                reward_id = st.session_state.get("last_scan_reward_id")
                if not reward_id:
                    # Supports a result that was already open during a hot reload.
                    reward_id = uuid.uuid4().hex
                awarded = False
                try:
                    awarded = award_upload_star(
                        user["id"],
                        reward_id,
                        category=category,
                    )
                except Exception:
                    st.session_state["upload_star_error"] = True
                    # NesaMate: bintang sesi tetap tercatat.
                    record_nesamate_stars(1, category=category)

                st.session_state["upload_star_awarded"] = awarded
                if st.session_state.get("mode") == "nesamate":
                    # Mode NesaMate: bintang sudah dicatat di session_state
                    # (record_nesamate_stars), bukan dari akun Supabase.
                    pass
                else:
                    try:
                        stats = get_user_stats(user["id"])
                        latest_stars = int(stats["stars"])
                        if awarded:
                            latest_stars = max(
                                latest_stars,
                                int(st.session_state.get("user_stars", user.get("stars", 0))) + 1,
                            )
                        user["stars"] = latest_stars
                        st.session_state["user_stars"] = latest_stars
                    except Exception:
                        if awarded:
                            current_stars = int(
                                st.session_state.get("user_stars", user.get("stars", 0))
                            )
                            user["stars"] = current_stars + 1
                            st.session_state["user_stars"] = current_stars + 1
                        else:
                            st.session_state["upload_star_error"] = True
                st.session_state["scan_widget_generation"] = (
                    int(st.session_state.get("scan_widget_generation", 0)) + 1
                )
                st.session_state["scan_input_method"] = ""
                for state_key in (
                    "scan_selected_bytes",
                    "scan_selected_name",
                    "scan_clear_pending",
                    "last_scan_result",
                    "last_scan_image",
                    "last_scan_hash",
                    "last_scan_reward_id",
                ):
                    st.session_state.pop(state_key, None)
                navigate_to("dashboard")

    else:
        # ===== FAILURE / UNRECOGNIZED STATE =====
        error_title = "Objek Belum Dapat Dikenali!"
        error_msg = res.get("message", "Kami belum dapat mengenali objek pada gambar ini.")

        with st.container(key="biova-scan-result-card"):
            st.markdown(
                f"""
                <div class="biova-scan-fail" style="text-align:center;">
                    <div style="margin:6px 0 6px;">
                        {render_icon("sedih.png", 88, "biova-icon--heading", "Belum dikenali", remove_bg=True)}
                    </div>
                    <h2 style="font-size: 15px; font-weight: 800; color: {COLOR_ERROR}; margin: 0 0 6px 0;">
                        {error_title}
                    </h2>
                    <p style="font-size: 13px; color: #444444; line-height: 1.45; margin: 0 10px 2px 10px;">
                        {error_msg}
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with st.container(key="biova-scan-result-actions"):
            st.markdown(
                f'<div class="biova-icon-action">{render_icon("kamera", 22, "biova-icon--button", "Ubah gambar", remove_bg=True)}</div>',
                unsafe_allow_html=True,
            )
            if st.button("Ubah Gambar", key="btn_res_change_fail", use_container_width=True):
                navigate_to("scan")

    render_bottom_nav(current_active="dashboard")
