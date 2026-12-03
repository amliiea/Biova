"""BIOVA Image Upload & Scanning View
Allows user to upload an image or take a photo with camera for AI classification.
"""

import io
import uuid
import streamlit as st
from pathlib import Path
from components.theme import apply_theme
from components.header import render_header
from components.icons import render_icon
from components.navigation import navigate_to, render_back_icon_button, render_bottom_nav
from services.upload_service import validate_and_process_upload
from services.backend_flow.classification import (
    check_model_availability,
    classify_image,
)
from services.config import COLOR_SECONDARY, COLOR_CARD, COLOR_BORDER
from components.sfx import play_sfx


_PREVIEW_MAX_PX = 1200  # preview box is at most ~584px tall; 2x for sharp retina screens


def _to_display_jpeg(img) -> bytes:
    from PIL import Image

    display = img.copy()
    display.thumbnail((_PREVIEW_MAX_PX, _PREVIEW_MAX_PX), Image.LANCZOS)
    if display.mode != "RGB":
        background = Image.new("RGB", display.size, (249, 247, 235))
        rgba = display.convert("RGBA")
        background.paste(rgba, mask=rgba.split()[-1])
        display = background
    buf = io.BytesIO()
    display.save(buf, format="JPEG", quality=86, optimize=True)
    return buf.getvalue()


@st.cache_data(show_spinner=False, max_entries=4)
def _placeholder_preview(path_str: str, mtime_ns: int) -> bytes:
    """Example photo (contoh.png is 20 MB) downscaled once for display."""
    from PIL import Image

    with Image.open(path_str) as img:
        return _to_display_jpeg(img)


@st.cache_data(show_spinner=False, max_entries=4)
def _uploaded_preview(image_hash: str, _image) -> bytes:
    """Display-size copy of the uploaded photo; the original is kept for identification."""
    return _to_display_jpeg(_image)


def render_scan():
    """Renders the image upload/camera scanning interface."""
    apply_theme()

    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    st.markdown('<div class="biova-edukasi-page-marker" aria-hidden="true"></div>', unsafe_allow_html=True)

    category = st.session_state.get("selected_category", "hewan")
    cat_title = "Hewan" if category == "hewan" else "Tumbuhan"

    with st.container(key="biova-scan-title-row"):
        back_col, title_col, spacer_col = st.columns([0.9, 5, 0.9], vertical_alignment="center")
        with back_col:
            with st.container(key="back-edukasi"):
                render_back_icon_button(
                    "dashboard",
                    "btn_login_back",
                    "Kembali ke Beranda",
                    state_updates={
                        "scan_input_method": "",
                        "scan_widget_generation": st.session_state.get("scan_widget_generation", 0) + 1,
                    },
                )
        with title_col:
            st.markdown(
                f'<div class="biova-scan-title">{cat_title}</div>',
                unsafe_allow_html=True,
            )
    if "scan_input_method" not in st.session_state:
        st.session_state["scan_input_method"] = ""
    # Kamera dihapus; pastikan state lama tidak mengaktifkan mode kamera.
    if st.session_state.get("scan_input_method") == "camera":
        st.session_state["scan_input_method"] = ""
    if "scan_widget_generation" not in st.session_state:
        st.session_state["scan_widget_generation"] = 0

    if st.session_state.pop("scan_clear_pending", False):
        st.session_state["scan_widget_generation"] += 1
        st.session_state["scan_input_method"] = ""
        st.session_state.pop("scan_selected_bytes", None)
        st.session_state.pop("scan_selected_name", None)

    upload_widget_key = f"file_uploader_scan_{st.session_state['scan_widget_generation']}"

    preview_source = st.session_state.get(upload_widget_key)
    if preview_source is None and st.session_state.get("scan_selected_bytes"):
        preview_source = io.BytesIO(st.session_state["scan_selected_bytes"])
        preview_source.name = st.session_state.get("scan_selected_name", "foto.jpg")

    preview_valid = False
    preview_image = None
    preview_hash = ""
    if preview_source is not None:
        preview_valid, _, preview_image, preview_hash = validate_and_process_upload(preview_source)
        if not preview_valid:
            preview_image = None
        else:
            st.session_state["scan_selected_bytes"] = preview_source.getvalue()
            st.session_state["scan_selected_name"] = getattr(preview_source, "name", "foto.jpg")

    uploaded_file = None
    identify_clicked = False
    clear_clicked = False

    preview_filename = "tumbuhan.png" if category == "tumbuhan" else "contoh.png"
    preview_path = Path(__file__).resolve().parent.parent / "icon" / preview_filename
    with st.container(key="biova-scan-card"):
        st.markdown(
            f'<div class="biova-scan-card-heading">{render_icon("smile.png", 56, "biova-scan-title-icon", "Maskot BIOVA")}'
            f'<h2>Deteksi Objek {cat_title}</h2></div>',
            unsafe_allow_html=True,
        )
        with st.container(key="biova-scan-preview"):
            if preview_image is not None:
                st.image(
                    _uploaded_preview(preview_hash, preview_image),
                    use_container_width=True,
                )
            elif preview_path.is_file():
                st.image(
                    _placeholder_preview(str(preview_path), preview_path.stat().st_mtime_ns),
                    use_container_width=True,
                )
            else:
                st.markdown(
                    f'<div class="biova-scan-preview-placeholder" role="img" '
                    f'aria-label="Pratinjau objek {cat_title.lower()}"></div>',
                    unsafe_allow_html=True,
                )

        with st.container(key="biova-scan-gallery-control"):
            if preview_valid:
                identify_clicked = st.button(
                    "Identifikasi Objek",
                    key="btn_do_identify",
                    icon=":material/add_photo_alternate:",
                    use_container_width=True,
                )
            else:
                st.button(
                    "Unggah Gambar",
                    key="btn_scan_gallery",
                    icon=":material/add_photo_alternate:",
                    use_container_width=True,
                )
                with st.container(key="scan-gallery-picker-overlay"):
                    uploaded_file = st.file_uploader(
                        f"Pilih file foto {cat_title.lower()}",
                        type=[
                            "jpg", "jpeg", "jpe", "jfif", "png", "webp", "bmp", "gif",
                            "tif", "tiff", "heic", "heif", "avif", "ico", "pbm", "pgm",
                            "ppm", "pnm",
                        ],
                        key=upload_widget_key,
                        help="Format gambar umum, maksimal 10 MB",
                        label_visibility="collapsed",
                    )

        with st.container(key="biova-scan-camera-control"):
            if preview_valid:
                clear_clicked = st.button(
                    "Ganti Foto",
                    key="btn_clear_scan",
                    icon=":material/add_a_photo:",
                    use_container_width=True,
                )

    # Check model readiness status
    is_model_ready, model_msg = check_model_availability(category)
    if not is_model_ready:
        st.markdown(
            f"""
            <div class="biova-card" style="border-left: 4px solid #D4AF37; padding: 12px 14px; margin-bottom: 16px;">
                <div style="display:flex;align-items:center;gap:6px;font-weight:700;font-size:13px;color:#7B6200;">
                    {render_icon("info", 22, "biova-icon--button", "Informasi")}
                    <span>Status Model AI</span>
                </div>
                <div style="font-size: 12px; color: #555555; margin-top: 2px;">
                    {model_msg}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    image_source = uploaded_file

    # ------- PROCESS THE IMAGE (from either source) -------
    if clear_clicked:
        st.session_state["scan_widget_generation"] += 1
        st.session_state["scan_input_method"] = ""
        st.session_state.pop("scan_selected_bytes", None)
        st.session_state.pop("scan_selected_name", None)
        st.session_state.pop("scan_clear_pending", None)
        st.rerun()

    if preview_valid and identify_clicked:
        with st.spinner("Sedang memproses dan mengidentifikasi..."):
            selected_bytes = st.session_state["scan_selected_bytes"]
            res = classify_image(category, selected_bytes)

            st.session_state["last_scan_image"] = preview_image
            st.session_state["last_scan_result"] = res
            st.session_state["last_scan_hash"] = preview_hash
            # Each completed identification gets its own idempotent reward key.
            # Reusing the same photo in a later scan can earn a new completion star.
            st.session_state["last_scan_reward_id"] = uuid.uuid4().hex

            st.session_state["_pending_sfx"] = "success"
            navigate_to("scan_result")

    if image_source is not None and not preview_valid:
        is_valid, msg, _, _ = validate_and_process_upload(image_source)
        if not is_valid:
            st.error(msg)

    render_bottom_nav(current_active="dashboard")
