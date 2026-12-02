"""BIOVA welcome and nature explorer landing screen."""

import streamlit as st
import streamlit.components.v1 as components
from components.navigation import navigate_to
from components.i18n import t
from components.theme import apply_theme
from pathlib import Path
import base64


def render_welcome():
    """Renders the landing Welcome screen."""

    apply_theme()

    is_authenticated = bool(
        st.session_state.get("authenticated_user")
    )

    is_nesamate_user = bool(
        st.session_state.get("nesa_user")
    )

    # Pengguna BIOVA biasa yang sudah login langsung ke dashboard.
    if is_authenticated and not is_nesamate_user:
        navigate_to("dashboard")
        return

    # Pengguna NesaMate yang sudah menyelesaikan onboarding ke dashboard.
    if (
        is_authenticated
        and is_nesamate_user
        and st.session_state.get("welcome_onboarded")
    ):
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

        # Pilih ilustrasi berdasarkan tahap onboarding.
        if step == 1:
            art_name = "bagian1.png"
        elif step == 2:
            art_name = "bagian2.png"
        else:
            art_name = "bagian3.png"

        art_path = (
            Path(__file__).resolve().parent.parent
            / "icon"
            / art_name
        )

        art_data = (
            base64.b64encode(art_path.read_bytes()).decode("ascii")
            if art_path.is_file()
            else ""
        )

        # Pilih teks berdasarkan tahap onboarding.
        if step == 1:
            title_key = "onboarding.part1.title"
            desc_key = "onboarding.part1.desc"
        elif step == 2:
            title_key = "onboarding.part2.title"
            desc_key = "onboarding.part2.desc"
        else:
            title_key = "onboarding.part3.title"
            desc_key = "onboarding.part3.desc"

        # CSS onboarding.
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

            /* Skip button */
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

            /* Slide animation */
            .biova-onboarding-slide {
                width: 100%;
            }

    .biova-onboarding-slide--in {
        animation: biovaSlideIn 180ms ease-out;
        will-change: transform, opacity;
    }

@keyframes biovaSlideIn {
    from {
        transform: translateX(12px);
        opacity: 0.75;
    }
    to {
        transform: translateX(0);
        opacity: 1;
    }
}
            @keyframes biovaSlideIn {
                from {
                    transform: translateX(26px);
                    opacity: 0.0;
                }
                to {
                    transform: translateX(0);
                    opacity: 1.0;
                }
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

            /* Next button */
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

            /* Remove inherited borders and outlines */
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

        # Container utama onboarding.
        with st.container(key="biova-onboarding"):

            st.markdown(
                '<div class="biova-onboarding-slide "'
                + ("biova-onboarding-slide--in" if step > 1 else "")
                + '">',
                unsafe_allow_html=True,
            )

            # Bagian atas: tombol Lewati.
            top = st.container()

            with top:
                st.markdown(
                    '<div class="biova-onboarding-top">',
                    unsafe_allow_html=True,
                )

                with st.container(key="onboarding-skip"):

                    if st.button(
                        "Lewati",
                        key="btn_onboarding_skip",
                    ):
                        st.session_state["welcome_onboarded"] = True
                        st.session_state["onboarding_step"] = 1

                        if st.session_state.get("nesa_user"):
                            navigate_to("dashboard")
                        else:
                            st.rerun()

                st.markdown(
                    "</div>",
                    unsafe_allow_html=True,
                )
            # Ilustrasi onboarding.
            if art_data:
                components.html(
                    f"""
                    <style>
                      html, body {{
                        margin: 0;
                        padding: 0;
                        background: transparent;
                      }}

                      .wrap {{
                        width: 100%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        padding: 0;
                        transform: translateY(-15px);
                      }}

                      img {{
                        width: min(520px, 100%);
                        height: auto;
                        display: block;
                      }}
                    </style>

                    <div class="biova-onboarding-art">
                      <div class="wrap">
                        <canvas
                            id="biova_onboarding_canvas"
                            style="display:none">
                        </canvas>

                        <img
                            id="biova_onboarding_img"
                            alt="BIOVA onboarding"
                        />
                      </div>
                    </div>

                    <script>
                      (function() {{

                        const src = "data:image/png;base64,{art_data}";
                        const img = new Image();

                        img.onload = function() {{

                          const canvas = document.getElementById(
                            'biova_onboarding_canvas'
                          );

                          const out = document.getElementById(
                            'biova_onboarding_img'
                          );

                          const ctx = canvas.getContext('2d');

                          canvas.width = img.naturalWidth;
                          canvas.height = img.naturalHeight;

                          ctx.clearRect(
                            0,
                            0,
                            canvas.width,
                            canvas.height
                          );

                          ctx.drawImage(img, 0, 0);

                          const imageData = ctx.getImageData(
                            0,
                            0,
                            canvas.width,
                            canvas.height
                          );

                          const data = imageData.data;

                          // Chroma-key: make near-white pixels transparent.
                          const threshold = 245;

                          for (
                            let i = 0;
                            i < data.length;
                            i += 4
                          ) {{

                            const r = data[i];
                            const g = data[i + 1];
                            const b = data[i + 2];

                            if (
                              r >= threshold &&
                              g >= threshold &&
                              b >= threshold
                            ) {{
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
                    height=392 if step == 1 else 296,
                )

            # Kartu informasi onboarding.
            with st.container(key="onboarding-card-wrap"):

                st.markdown(
                    f"""
                    <h1 class="biova-onboarding-title">
                        {t(title_key)}
                    </h1>

                    <p class="biova-onboarding-desc">
                        {t(desc_key)}
                    </p>

                    <div class="biova-dots" aria-hidden="true">
                        <span class="biova-dot {'biova-dot--active' if step == 1 else ''}"></span>
                        <span class="biova-dot {'biova-dot--active' if step == 2 else ''}"></span>
                        <span class="biova-dot {'biova-dot--active' if step == 3 else ''}"></span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                # Tombol Lanjut.
                with st.container(key="onboarding-next"):

                    if st.button(
                        "Lanjut",
                        key="btn_onboarding_next",
                        use_container_width=True,
                    ):

                        if step == 1:
                            st.session_state["onboarding_step"] = 2
                            st.rerun()

                        elif step == 2:
                            st.session_state["onboarding_step"] = 3
                            st.rerun()

                        else:
                            st.session_state["welcome_onboarded"] = True
                            st.session_state["onboarding_step"] = 1

                            # Pengguna NesaMate langsung ke dashboard.
                            if st.session_state.get("nesa_user"):
                                navigate_to("dashboard")
                            else:
                                st.rerun()

            # Penutup animasi slide.
            st.markdown(
                "</div>",
                unsafe_allow_html=True,
            )

        # Jangan render halaman Welcome sebelum onboarding selesai.
        return

    # Halaman Welcome setelah onboarding selesai.
        # CSS khusus halaman Welcome
    st.markdown(
        """
        <style>
        .st-key-biova-welcome-content .biova-welcome-copy {
            display: flex;
            flex-direction: column;
            gap: 0;
        }

        .st-key-biova-welcome-content .biova-welcome-copy h1 {
            margin: 0 0 6px 0 !important;
            padding: 0 !important;
            line-height: 1.2 !important;
        }
        .st-key-biova-welcome-content .biova-welcome-copy p {
            margin: 0 0 14px 0 !important;
            padding: 0 !important;
            line-height: 1.5 !important;
        }

        .st-key-biova-welcome-content .biova-mobile-greeting {
            margin-top: 4px !important;
            line-height: 1.4 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    mascot_path = (
        Path(__file__).resolve().parent.parent
        / "icon"
        / "utama.png"
    )

    mascot_data = (
        base64.b64encode(mascot_path.read_bytes()).decode("ascii")
        if mascot_path.is_file()
        else ""
    )

    with st.container(key="biova-welcome-content"):

        left, right = st.columns(
            [0.92, 1.08],
            gap="large",
            vertical_alignment="center",
        )

        with left:

            if mascot_data:
                st.markdown(
                    f'<div class="biova-welcome-mascot">'
                    f'<img src="data:image/png;base64,{mascot_data}" '
                    f'alt="Maskot kodok BIOVA"></div>',
                    unsafe_allow_html=True,
                )

        with right:
            st.html(
                f"""
<div class="biova-welcome-copy">
    <div class="biova-kicker">
        BIOVA <span>Nature Explorer</span>
    </div>

    <h1>{t("welcome.headline")}</h1>
    <h2 style="display:block !important; margin-top:12px !important; line-height:1.25 !important;">
    {t("welcome.subtitle")}
</h2>
    <p>{t("welcome.description")}</p>

    <div class="biova-mobile-greeting">
        Selamat datang di BIOVA!
    </div>
</div>
                """,
            )

            if st.button(
                t("welcome.start"),
                key="btn_welcome_login",
                use_container_width=True,
            ):
                navigate_to("login")

            if st.button(
                t("welcome.register"),
                key="btn_welcome_register",
                use_container_width=True,
                type="secondary",
            ):
                navigate_to("register")
