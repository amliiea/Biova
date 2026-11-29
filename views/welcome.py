"""BIOVA welcome and nature explorer landing screen."""

import streamlit as st
import streamlit.components.v1 as components
from components.navigation import navigate_to
from components.i18n import t
from pathlib import Path
import base64


def render_welcome():
    """Renders the landing Welcome screen."""
    # If already logged in, redirect to dashboard
    if st.session_state.get("authenticated_user"):
        navigate_to("dashboard")
        return

    # Onboarding (before login/register)
    if "welcome_onboarded" not in st.session_state:
        st.session_state["welcome_onboarded"] = False

    if not st.session_state.get("welcome_onboarded"):
        if "onboarding_step" not in st.session_state:
            st.session_state["onboarding_step"] = 1

        step = int(st.session_state.get("onboarding_step", 1) or 1)
        step = 1 if step < 1 else step
        step = 3 if step > 3 else step

        if step == 1:
            art_name = "bagian1.png"
        elif step == 2:
            art_name = "bagian2.png"
        else:
            art_name = "bagian3.png"
        art_path = Path(__file__).resolve().parent.parent / "icon" / art_name
        art_data = base64.b64encode(art_path.read_bytes()).decode("ascii") if art_path.is_file() else ""

        if step == 1:
            title_key = "onboarding.part1.title"
            desc_key = "onboarding.part1.desc"
        elif step == 2:
            title_key = "onboarding.part2.title"
            desc_key = "onboarding.part2.desc"
        else:
            title_key = "onboarding.part3.title"
            desc_key = "onboarding.part3.desc"

        st.markdown(
            """
            <style>
            /* Full-bleed onboarding look (match BIOVA global theme). */
            .st-key-biova-onboarding {
                max-width: 680px;
                margin: 0 auto;
                padding: 14px 12px 22px;
                min-height: calc(100vh - 86px);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }

            .biova-onboarding-top {
                display: flex;
                justify-content: flex-end;
                align-items: center;
                padding-top: 8px;
            }

            /* Beat Streamlit's `div.stButton > button[kind="secondary"] { border: ... !important; }` */
            .st-key-onboarding-skip div.stButton > button[kind="secondary"],
            .st-key-onboarding-skip [data-testid="stButton"] > button[kind="secondary"] {
                background: #F9F7EB !important;
                border: 0 !important;
                border-width: 0 !important;
                border-style: none !important;
                border-color: transparent !important;
                color: #203E30 !important;
                font-weight: 700 !important;
                border-radius: 999px !important;
                padding: 10px 18px !important;
                min-height: 44px !important;
                box-shadow: none !important;
                outline: none !important;
            }

            .biova-onboarding-art {
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 6px 0 0;
                margin-top: -22px;
            }
            .biova-onboarding-art img {
                width: min(420px, 100%);
                height: auto;
                display: block;
                /* Remove white background visually without editing the asset */
                mix-blend-mode: darken;
            }

            .biova-onboarding-title {
                margin: 0;
                color: #111111;
                    font-size: 22px;
                font-weight: 900;
                line-height: 1.06;
                letter-spacing: -0.02em;
            }
                /* Override global theme: `.stMarkdown h1 { font-size: ... !important; }` */
                .stMarkdown h1.biova-onboarding-title {
                    font-size: 22px !important;
                    line-height: 1.06 !important;
                }
            .biova-onboarding-desc {
                margin: 10px 0 0;
                color: rgba(17,17,17,0.55);
                    font-size: 15px;
                font-weight: 600;
                    line-height: 1.45;
                    text-align: justify;
                    text-justify: inter-word;
            }
                /* Override global theme for paragraph sizing */
                .stMarkdown p.biova-onboarding-desc {
                    font-size: 15px !important;
                    line-height: 1.45 !important;
                    text-align: justify !important;
                }

            .st-key-onboarding-card-wrap {
                background: #F9F7EB;
                border-radius: 34px;
                padding: 22px 22px 18px;
                box-shadow: 0 12px 20px rgba(0,0,0,0.12);
                width: 100%;
                box-sizing: border-box;
                margin-top: -85px;
            }
            .st-key-onboarding-card-wrap .stMarkdown {
                margin-bottom: 0 !important;
            }

            /* Slide animation (geser). */
            .biova-onboarding-slide {
                width: 100%;
            }
            .biova-onboarding-slide--in {
                animation: biovaSlideIn 260ms ease-out;
            }
            @keyframes biovaSlideIn {
                from { transform: translateX(26px); opacity: 0.0; }
                to   { transform: translateX(0); opacity: 1.0; }
            }

            .biova-dots {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 10px;
                height: 18px;
                margin: 18px 0 14px;
            }
            .biova-dot {
                width: 10px;
                height: 10px;
                border-radius: 999px;
                background: rgba(0,0,0,0.14);
            }
            .biova-dot--active {
                width: 34px;
                background: rgba(0,0,0,0.88);
            }

            /* Beat Streamlit's `div.stButton > button[kind="secondary"] { border: ... !important; }` */
            .st-key-onboarding-next div.stButton > button[kind="secondary"],
            .st-key-onboarding-next [data-testid="stButton"] > button[kind="secondary"] {
                background: #4A6648 !important;
                border: 0 !important;
                border-width: 0 !important;
                border-style: none !important;
                border-color: transparent !important;
                color: #FFFFFF !important;
                font-weight: 700 !important;
                font-size: 16px !important;
                border-radius: 999px !important;
                min-height: 52px !important;
                box-shadow: none !important;
                width: 100% !important;
                outline: none !important;
            }

            /* Extra safety: remove any inherited strokes/borders (states). */
            .st-key-onboarding-skip div.stButton > button[kind="secondary"]:hover,
            .st-key-onboarding-skip div.stButton > button[kind="secondary"]:active,
            .st-key-onboarding-skip div.stButton > button[kind="secondary"]:focus,
            .st-key-onboarding-skip div.stButton > button[kind="secondary"]:focus-visible,
            .st-key-onboarding-next div.stButton > button[kind="secondary"]:hover,
            .st-key-onboarding-next div.stButton > button[kind="secondary"]:active,
            .st-key-onboarding-next div.stButton > button[kind="secondary"]:focus,
            .st-key-onboarding-next div.stButton > button[kind="secondary"]:focus-visible {
                border: 0 !important;
                border-width: 0 !important;
                border-style: none !important;
                border-color: transparent !important;
                outline: none !important;
                box-shadow: none !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        with st.container(key="biova-onboarding"):
            st.markdown(
                f'<div class="biova-onboarding-slide {"biova-onboarding-slide--in" if step > 1 else ""}">',
                unsafe_allow_html=True,
            )
            top = st.container()
            with top:
                st.markdown('<div class="biova-onboarding-top">', unsafe_allow_html=True)
                with st.container(key="onboarding-skip"):
                    if st.button("Lewati", key="btn_onboarding_skip"):
                        st.session_state["welcome_onboarded"] = True
                        st.session_state["onboarding_step"] = 1
                        st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

            if art_data:
                # Render a visually-transparent version by removing near-white pixels in-browser.
                # We can't reliably preprocess images server-side in this sandbox, so use JS.
                components.html(
                    f"""
                    <style>
                      html, body {{ margin:0; padding:0; background:transparent; }}
                      .wrap {{ width:100%; display:flex; align-items:center; justify-content:center; padding:0; }}
                      img {{ width:min(520px, 100%); height:auto; display:block; }}
                    </style>
                    <div class="biova-onboarding-art">
                      <div class="wrap">
                        <canvas id="biova_onboarding_canvas" style="display:none"></canvas>
                        <img id="biova_onboarding_img" alt="BIOVA onboarding" />
                      </div>
                    </div>
                    <script>
                      (function() {{
                        const src = "data:image/png;base64,{art_data}";
                        const img = new Image();
                        img.onload = function() {{
                          const canvas = document.getElementById('biova_onboarding_canvas');
                          const out = document.getElementById('biova_onboarding_img');
                          const ctx = canvas.getContext('2d');

                          canvas.width = img.naturalWidth;
                          canvas.height = img.naturalHeight;
                          ctx.clearRect(0, 0, canvas.width, canvas.height);
                          ctx.drawImage(img, 0, 0);

                          const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
                          const data = imageData.data;

                          // Chroma-key: make near-white pixels transparent.
                          // Tuned for illustration assets with white background.
                          const threshold = 245;
                          for (let i = 0; i < data.length; i += 4) {{
                            const r = data[i];
                            const g = data[i + 1];
                            const b = data[i + 2];
                            if (r >= threshold && g >= threshold && b >= threshold) {{
                              data[i + 3] = 0;
                            }}
                          }}

                          ctx.putImageData(imageData, 0, 0);
                          out.src = canvas.toDataURL('image/png');
                        }};
                        img.src = src;
                      }})();
                    </script>
                    """,
                    # Match the illustration height (per step) to avoid blank space below.
                    height=392 if step == 1 else 296,
                )

            with st.container(key="onboarding-card-wrap"):
                st.markdown(
                    f"""
                    <h1 class="biova-onboarding-title">{t(title_key)}</h1>
                    <p class="biova-onboarding-desc">{t(desc_key)}</p>
                    <div class="biova-dots" aria-hidden="true">
                        <span class="biova-dot {'biova-dot--active' if step == 1 else ''}"></span>
                        <span class="biova-dot {'biova-dot--active' if step == 2 else ''}"></span>
                        <span class="biova-dot {'biova-dot--active' if step == 3 else ''}"></span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                with st.container(key="onboarding-next"):
                    if st.button("Lanjut", key="btn_onboarding_next", use_container_width=True):
                        if step == 1:
                            st.session_state["onboarding_step"] = 2
                        elif step == 2:
                            st.session_state["onboarding_step"] = 3
                        else:
                            st.session_state["welcome_onboarded"] = True
                            st.session_state["onboarding_step"] = 1
                        st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)

        return

    mascot_path = Path(__file__).resolve().parent.parent / "icon" / "utama.png"
    mascot_data = base64.b64encode(mascot_path.read_bytes()).decode("ascii") if mascot_path.is_file() else ""

    with st.container(key="biova-welcome-content"):
        left, right = st.columns([0.92, 1.08], gap="large", vertical_alignment="center")
        with left:
            if mascot_data:
                st.markdown(
                    f'<div class="biova-welcome-mascot"><img src="data:image/png;base64,{mascot_data}" '
                    'alt="Maskot kodok BIOVA"></div>',
                    unsafe_allow_html=True,
                )
        with right:
            st.markdown(
                f"""
                <div class="biova-welcome-copy">
                    <div class="biova-kicker">BIOVA <span>Nature Explorer</span></div>
                    <h1>{t("welcome.headline")}</h1>
                    <h2>{t("welcome.subtitle")}</h2>
                    <p>{t("welcome.description")}</p>
                    <div class="biova-mobile-greeting">Selamat datang di BIOVA!</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(t("welcome.start"), key="btn_welcome_login", use_container_width=True):
                navigate_to("login")
            if st.button(t("welcome.register"), key="btn_welcome_register", use_container_width=True, type="secondary"):
                navigate_to("register")
