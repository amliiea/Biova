"""BIOVA Panorama View (Image Stitching)
Three states: Upload/Select, Review Grid, and Panorama Output / Failure
Uses OpenCV Stitcher for image compositing.
"""

import streamlit as st
from PIL import Image
from components.theme import apply_theme
from components.icons import render_icon
from components.navigation import navigate_to, render_back_icon_button, render_bottom_nav
from services.upload_service import validate_and_process_upload
from services.stitching_service import stitch_images, get_image_download_bytes
from services.config import COLOR_PRIMARY, COLOR_SECONDARY, COLOR_CARD, COLOR_BORDER, COLOR_ERROR


def render_panorama():
    """Renders the three-state OpenCV image stitching workflow."""
    apply_theme()

    user = st.session_state.get("authenticated_user")
    if not user:
        navigate_to("login")
        return

    # Panorama state
    if "panorama_images" not in st.session_state:
        st.session_state["panorama_images"] = []
    if "panorama_result" not in st.session_state:
        st.session_state["panorama_result"] = None
    if "panorama_error" not in st.session_state:
        st.session_state["panorama_error"] = None
    if "panorama_processed_files" not in st.session_state:
        st.session_state["panorama_processed_files"] = set()
    if "panorama_result_bytes" not in st.session_state:
        st.session_state["panorama_result_bytes"] = None

    st.markdown(
        '<div class="biova-edukasi-page-marker" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )

    # ===== Header (samakan dengan halaman scan) =====
    with st.container(key="biova-scan-title-row"):
        back_col, title_col, spacer_col = st.columns(
            [0.9, 5, 0.9],
            vertical_alignment="center",
        )
        with back_col:
            with st.container(key="back-edukasi"):
                render_back_icon_button(
                    "dashboard",
                    "btn_panorama_back",
                    "Kembali ke Beranda",
                )
        with title_col:
            st.markdown(
                '<div class="biova-scan-title">Panorama</div>',
                unsafe_allow_html=True,
            )

    # Styling khusus panorama (scoped), supaya UI mirip desain referensi.
    st.markdown(
        """
        <style>
        .biova-panorama-instruction {
            margin: 6px 2px 18px;
            color: #4A6648;
            font-size: 16px;
            line-height: 1.4;
            font-weight: 600;
            text-align: left;
        }
        .st-key-biova-panorama-empty-card {
            border: 1.5px solid rgba(38, 59, 40, 0.55) !important;
            border-radius: 46px !important;
            background: rgba(249, 247, 235, 0.55) !important;
            width: min(350px, 100%) !important;
            max-width: 350px !important;
            height: 343px !important;
            padding: 24px 18px !important;
            margin: 0 auto !important;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 16px;
            overflow: hidden;
        }
        .biova-panorama-empty {
            width: 100%;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            gap: 14px;
            text-align: center;
        }
        .biova-panorama-empty-svg {
            width: 108px;
            height: 108px;
            color: #A6A6A6;
        }
        .biova-panorama-empty-title {
            margin: 0;
            color: #4A6648;
            font-size: 20px;
            font-weight: 600;
            line-height: 1.15;
        }
        /* File uploader: tampilkan hanya tombol "+ Pilih Gambar" */
        .st-key-biova-panorama-empty-card [data-testid="stFileUploader"] {
            width: 100% !important;
            display: flex !important;
            justify-content: center !important;
            margin-top: 12px !important;
        }
        .st-key-biova-panorama-empty-card [data-testid="stFileUploader"] section,
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] {
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            padding: 0 !important;
        }
        .st-key-biova-panorama-empty-card [data-testid="stFileUploader"] small,
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzoneInstructions"] {
            display: none !important;
        }
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button {
            width: min(210px, 100%) !important;
            min-height: 48px !important;
            border-radius: 12px !important;
            background: #4A6648 !important;
            box-shadow: none !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            gap: 10px !important;
            padding: 0 18px !important;
            line-height: 1 !important;
            position: relative;
        }
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button [data-testid="stIconMaterial"],
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button span[class*="material"],
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button span[aria-hidden="true"] {
            display: none !important;
        }
        /* Hilangkan konten default Streamlit di dalam button */
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button * {
            display: none !important;
        }
        /* Ikon upload */
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button::before {
            content: "";
            width: 18px;
            height: 18px;
            background: #F9F7EB;
            display: block;
            flex: 0 0 18px;
            transform: translateY(0.5px);
            -webkit-mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='black' d='M5 20q-.825 0-1.412-.587T3 18V8q0-.825.588-1.412T5 6h4l1-1h4l1 1h4q.825 0 1.413.588T21 8v10q0 .825-.587 1.413T19 20zm7-3l5-5h-3V9h-4v3H7z'/></svg>") no-repeat center / contain;
            mask: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path fill='black' d='M5 20q-.825 0-1.412-.587T3 18V8q0-.825.588-1.412T5 6h4l1-1h4l1 1h4q.825 0 1.413.588T21 8v10q0 .825-.587 1.413T19 20zm7-3l5-5h-3V9h-4v3H7z'/></svg>") no-repeat center / contain;
        }
        /* Label tombol */
        .st-key-biova-panorama-empty-card [data-testid="stFileUploaderDropzone"] button::after {
            content: "Unggah Gambar";
            font-size: 20px;
            font-weight: 600;
            color: #F9F7EB;
            letter-spacing: -0.2px;
            display: block;
            white-space: nowrap;
        }

        /* ===== Preview card (setelah user upload foto) ===== */
        .biova-panorama-step-title {
            margin: 8px 2px 2px;
            color: #203E30;
            font-size: 28px;
            font-weight: 900;
            line-height: 1.08;
            text-align: left;
        }
        .biova-panorama-step-subtitle {
            margin: 0 2px 18px;
            color: #4A6648;
            font-size: 16px;
            font-weight: 500;
            line-height: 1.35;
            text-align: left;
        }
        .st-key-biova-panorama-preview-card {
            border: 1.5px solid rgba(32, 62, 48, 0.6) !important;
            border-radius: 44px !important;
            background: rgba(249, 247, 235, 0.55) !important;
            padding: 22px 18px 26px !important;
            margin: 0 auto 18px !important;
            max-width: 520px !important;
        }
        .biova-panorama-preview-heading {
            font-size: 30px;
            font-weight: 900;
            color: #000000;
            margin: 6px 2px 18px;
            text-align: left;
        }
        .st-key-biova-panorama-preview-card [data-testid="stImage"] {
            border-radius: 18px !important;
            overflow: hidden !important;
            height: 180px !important;
        }
        .st-key-biova-panorama-preview-card [data-testid="stImage"] img {
            border-radius: 18px !important;
            border: 1.5px solid rgba(32, 62, 48, 0.45) !important;
            object-fit: cover;
            width: 100% !important;
            height: 180px !important;
            display: block !important;
        }
        .st-key-biova-panorama-preview-card [data-testid="stImage"] [data-testid="stCaptionContainer"] {
            display: none !important;
        }

        /* Tombol hapus foto (overlay) */
        [class*="st-key-biova-panorama-thumb-"] {
            position: relative;
        }
        [class*="st-key-biova-panorama-thumb-"] div.stButton {
            position: absolute;
            top: 8px;
            right: 8px;
            z-index: 20;
            width: auto !important;
            margin: 0 !important;
        }
        [class*="st-key-biova-panorama-thumb-"] div.stButton > button {
            width: 30px !important;
            height: 30px !important;
            min-width: 30px !important;
            min-height: 30px !important;
            padding: 0 !important;
            border-radius: 999px !important;
            background: rgba(249, 247, 235, 0.92) !important;
            color: #203E30 !important;
            border: 1.5px solid rgba(32, 62, 48, 0.55) !important;
            box-shadow: none !important;
            font-size: 18px !important;
            font-weight: 700 !important;
            line-height: 1 !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            box-sizing: border-box !important;
        }
        [class*="st-key-biova-panorama-thumb-"] div.stButton > button p {
            margin: 0 !important;
            padding: 0 !important;
            line-height: 1 !important;
        }
        [class*="st-key-biova-panorama-thumb-"] div.stButton > button:hover {
            background: rgba(249, 247, 235, 1) !important;
            border-color: rgba(32, 62, 48, 0.75) !important;
        }

        /* Tile tambah foto (kotak +) */
        .st-key-biova-panorama-add-tile [data-testid="stFileUploader"] {
            width: 100% !important;
        }
        .st-key-biova-panorama-add-tile [data-testid="stFileUploader"] section,
        .st-key-biova-panorama-add-tile [data-testid="stFileUploaderDropzone"] {
            background: transparent !important;
            border: 0 !important;
            box-shadow: none !important;
            padding: 0 !important;
        }
        .st-key-biova-panorama-add-tile [data-testid="stFileUploader"] small,
        .st-key-biova-panorama-add-tile [data-testid="stFileUploaderDropzoneInstructions"] {
            display: none !important;
        }
        .st-key-biova-panorama-add-tile [data-testid="stFileUploaderDropzone"] {
            border: 3px solid #1E88E5 !important;
            border-radius: 18px !important;
            background: rgba(249, 247, 235, 0.35) !important;
            height: 180px !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
        }
        .st-key-biova-panorama-add-tile [data-testid="stFileUploaderDropzone"] button {
            display: none !important;
        }
        .st-key-biova-panorama-add-tile [data-testid="stFileUploaderDropzone"]::before {
            content: "+";
            font-size: 96px;
            font-weight: 400;
            line-height: 1;
            color: #203E30;
            transform: translateY(-4px);
        }

        .st-key-biova-panorama-preview-card div.stButton > button {
            min-height: 64px !important;
            border-radius: 14px !important;
            font-size: 22px !important;
            font-weight: 700 !important;
        }

        /* ===== Result card (setelah panorama berhasil dibuat) ===== */
        .st-key-biova-panorama-result-card {
            border: 1.5px solid rgba(32, 62, 48, 0.6) !important;
            border-radius: 44px !important;
            background: rgba(249, 247, 235, 0.55) !important;
            padding: 22px 18px 28px !important;
            margin: 6px auto 18px !important;
            max-width: 520px !important;
        }
        .biova-panorama-result-emoji {
            display: flex;
            justify-content: center;
            margin: 4px 0 10px;
        }
        .biova-panorama-result-emoji img {
            width: 120px !important;
            height: 120px !important;
            object-fit: contain;
        }
        .biova-panorama-result-title {
            text-align: center;
            font-size: 24px;
            font-weight: 900;
            color: #4A6648;
            margin: -14px 0 10px;
            line-height: 1.1;
        }
        .st-key-biova-panorama-result-card [data-testid="stImage"] {
            border-radius: 18px !important;
            overflow: hidden !important;
            margin-bottom: 0 !important;
        }
        .st-key-biova-panorama-result-card [data-testid="stImage"] img {
            border-radius: 18px !important;
            border: 2px solid #4A6648 !important;
            object-fit: cover;
        }
        .st-key-biova-panorama-result-card [data-testid="stImage"] [data-testid="stCaptionContainer"] {
            display: none !important;
        }
        .st-key-biova-panorama-result-card div.stButton > button,
        .st-key-biova-panorama-result-card div.stDownloadButton > button {
            min-height: 64px !important;
            border-radius: 14px !important;
            font-size: 26px !important;
            font-weight: 700 !important;
        }
        .st-key-biova-panorama-result-card div.stDownloadButton > button {
            background: #4A6648 !important;
        }
        .st-key-biova-panorama-result-card div.stDownloadButton {
            margin-top: -8px !important;
        }
        .st-key-biova-panorama-result-card div.stButton > button[kind="secondary"] {
            background: rgba(249, 247, 235, 0.55) !important;
            color: #203E30 !important;
            border: 1px solid rgba(32, 62, 48, 0.55) !important;
            box-shadow: none !important;
        }

        /* ===== Error card (penggabungan gagal) ===== */
        .st-key-biova-panorama-error-card {
            max-width: 520px !important;
            margin: 10px auto 14px !important;
        }
        .biova-panorama-error-wrap {
            border-left: 4px solid #B23B2B;
            border-radius: 16px;
            background: rgba(249, 247, 235, 0.55);
            padding: 10px 12px;
        }
        .biova-panorama-error-title {
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 900;
            font-size: 12px;
            color: #B23B2B;
            margin: 0;
            line-height: 1.2;
        }
        .biova-panorama-error-msg {
            font-size: 12px;
            color: #444444;
            margin: 4px 0 0;
            line-height: 1.25;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # ===== STATE 3: RESULT VIEW =====
    if st.session_state["panorama_result"] is not None:
        stitched_img = st.session_state["panorama_result"]

        with st.container(key="biova-panorama-result-card"):
            st.markdown(
                f'<div class="biova-panorama-result-emoji">{render_icon("smile.png", 120, "", "Berhasil", remove_bg=True)}</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div class="biova-panorama-result-title">Foto Berhasil Digabungkan</div>',
                unsafe_allow_html=True,
            )

            st.image(stitched_img, use_container_width=True)
            st.markdown("<div style='height: 0px;'></div>", unsafe_allow_html=True)

            img_bytes = st.session_state.get("panorama_result_bytes")
            if not img_bytes:
                img_bytes = get_image_download_bytes(stitched_img, format="JPEG")
                st.session_state["panorama_result_bytes"] = img_bytes
            st.download_button(
                label="Unduh Gambar",
                data=img_bytes,
                file_name="biova_panorama.jpg",
                mime="image/jpeg",
                key="btn_panorama_download",
                use_container_width=True,
            )
            st.markdown("<div style='height: 4px;'></div>", unsafe_allow_html=True)
            if st.button(
                "Buat Panorama Baru",
                key="btn_reset_panorama",
                type="secondary",
                use_container_width=True,
            ):
                st.session_state["panorama_images"] = []
                st.session_state["panorama_result"] = None
                st.session_state["panorama_result_bytes"] = None
                st.session_state["panorama_error"] = None
                st.session_state["panorama_processed_files"] = set()
                st.rerun()

        render_bottom_nav(current_active="dashboard")
        return

    if len(st.session_state.get("panorama_images", [])) == 0:
        st.markdown(
            '<p class="biova-panorama-instruction">Pilih beberapa foto dengan bagian gambar yang saling tumpang tindih.</p>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="biova-panorama-step-title">Buat Panorama</div>
            <div class="biova-panorama-step-subtitle">Periksa foto pilihanmu sebelum digabungkan.</div>
            """,
            unsafe_allow_html=True,
        )

    # Stitching failure message
    if st.session_state["panorama_error"]:
        raw_error = str(st.session_state["panorama_error"])
        summary, *details = raw_error.split("\n")
        detail_text = "\n".join(details).strip()

        with st.container(key="biova-panorama-error-card"):
            st.markdown(
                f"""
                <div class="biova-panorama-error-wrap">
                    <div class="biova-panorama-error-title">
                        {render_icon("info", 18, "biova-icon--button", "Info")}
                        Penggabungan Belum Berhasil
                    </div>
                    <div class="biova-panorama-error-msg">{summary}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            # Detail error dihapus sesuai permintaan (biar UI tetap ringkas).

    images = st.session_state["panorama_images"]

    # ===== STATE 1: Empty =====
    if len(images) == 0:
        with st.container(key="biova-panorama-empty-card"):
            st.markdown(
                f"""
                <div class="biova-panorama-empty">
                    <svg class="biova-panorama-empty-svg" viewBox="0 0 64 64" aria-hidden="true">
                      <rect x="10" y="12" width="44" height="40" rx="6" fill="none" stroke="currentColor" stroke-width="4" />
                      <path d="M14 42 L26 30 L34 38 L44 28 L50 34" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" />
                      <circle cx="42" cy="24" r="3" fill="currentColor" />
                    </svg>
                    <div class="biova-panorama-empty-title">Belum ada foto dipilih</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            uploaded_files = st.file_uploader(
                "Pilih gambar panorama",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=True,
                key="uploader_multi_panorama",
                label_visibility="collapsed",
            )

        if uploaded_files:
            valid_images = []
            for uf in uploaded_files:
                file_id = f"{uf.name}-{getattr(uf, 'size', '')}"
                st.session_state["panorama_processed_files"].add(file_id)
                is_valid, msg, img, _ = validate_and_process_upload(uf)
                if is_valid and img:
                    valid_images.append(img)
                else:
                    st.warning(f"{uf.name}: {msg}")
            if len(valid_images) > 3:
                st.warning("Maksimal 3 foto untuk panorama. Foto sisanya diabaikan.")
                valid_images = valid_images[:3]
            st.session_state["panorama_images"] = valid_images
            st.rerun()

    # ===== STATE 2: Preview Grid =====
    else:
        with st.container(key="biova-panorama-preview-card"):
            st.markdown(
                '<div class="biova-panorama-preview-heading">Foto Terpilih</div>',
                unsafe_allow_html=True,
            )

            # Render grid 2 kolom + tile tambah foto (kotak +)
            uploaded_files = None
            slots = [("image", idx, img) for idx, img in enumerate(images)] + [("uploader", None, None)]
            for start in range(0, len(slots), 2):
                c1, c2 = st.columns(2, gap="large")
                for col, (kind, idx, item) in zip((c1, c2), slots[start : start + 2]):
                    with col:
                        if kind == "uploader":
                            with st.container(key="biova-panorama-add-tile"):
                                uploaded_files = st.file_uploader(
                                    "Tambah foto panorama",
                                    type=["jpg", "jpeg", "png"],
                                    accept_multiple_files=True,
                                    key="uploader_multi_panorama",
                                    label_visibility="collapsed",
                                )
                        else:
                            with st.container(key=f"biova-panorama-thumb-{idx}"):
                                if st.button("✕", key=f"btn_panorama_delete_{idx}"):
                                    remaining = [im for j, im in enumerate(images) if j != idx]
                                    st.session_state["panorama_images"] = remaining
                                    # Allow re-uploading the same file name after removal.
                                    st.session_state["panorama_processed_files"] = set()
                                    st.rerun()
                                st.image(item, use_container_width=True)

            # Proses file baru (append) tanpa menghapus foto yang sudah dipilih
            if uploaded_files:
                updated = list(images)
                for uf in uploaded_files:
                    file_id = f"{uf.name}-{getattr(uf, 'size', '')}"
                    if file_id in st.session_state["panorama_processed_files"]:
                        continue
                    st.session_state["panorama_processed_files"].add(file_id)
                    is_valid, msg, img, _ = validate_and_process_upload(uf)
                    if is_valid and img:
                        if len(updated) >= 3:
                            st.warning("Maksimal 3 foto untuk panorama.")
                            break
                        updated.append(img)
                    else:
                        st.warning(f"{uf.name}: {msg}")
                if updated != images:
                    st.session_state["panorama_images"] = updated
                    st.rerun()

            st.markdown("<div style='height: 18px;'></div>", unsafe_allow_html=True)

            if st.button("Gabungkan Foto", key="btn_stitch_run", use_container_width=True):
                if len(images) < 2:
                    st.warning("Silakan pilih minimal 2 foto.")
                else:
                    with st.spinner("Sedang memproses homografi dan penggabungan panorama..."):
                        success, stitched, msg = stitch_images(images)
                        if success:
                            st.session_state["panorama_result"] = stitched
                            st.session_state["panorama_result_bytes"] = get_image_download_bytes(
                                stitched,
                                format="JPEG",
                            )
                            st.session_state["panorama_error"] = None
                            st.rerun()
                        else:
                            st.session_state["panorama_error"] = msg
                            st.rerun()

    render_bottom_nav(current_active="dashboard")
