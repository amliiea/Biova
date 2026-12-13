"""BIOVA — AI-Powered Interactive Flora & Fauna Learning Platform
Main application entry point and centralized routing controller.
"""

import re
import streamlit as st
import time
def log_performance(label: str, start_time: float):
    elapsed = time.perf_counter() - start_time
    print(f"[BIOVA PERF] {label}: {elapsed:.4f} detik")
# Konfigurasi Integrasi NesaMate
NESAMATE_API = "https://nesamate.vercel.app/api"

NESAMATE_POS_KEY = st.secrets.get("NESAMATE_POS_KEY", "")

NESAMATE_HOME_URL = "https://nesamate.vercel.app"

from components.icons import get_icon_path

from services.nesamate_service import (
    verify_nesamate_token,
    send_nesamate_event,
    generate_event_id,
)

# Streamlit Page Configuration must be the first Streamlit command
st.set_page_config(
    page_title="BIOVA – Belajar dari Alam",
    page_icon=str(get_icon_path("hewan") or "BIOVA"),
    layout="wide",
    initial_sidebar_state="collapsed",
)

import streamlit.components.v1 as _components


def _early_phone_frame_redirect() -> None:
    """Desktop/iPad: pindah ke bingkai HP SEBELUM app memuat apa pun.

    Tanpa ini app dimuat dua kali (di luar lalu di dalam bingkai) dan token
    NesaMate bisa terpakai oleh pemuatan pertama. HP tidak terpengaruh.
    """
    if st.query_params.get("biova_framed") == "1":
        st.session_state["_biova_framed"] = True
    if st.session_state.get("_biova_framed"):
        return
    try:
        user_agent = str(st.context.headers.get("User-Agent") or "")
    except Exception:
        user_agent = ""
    if not user_agent or re.search(r"Mobi|Android|iPhone|iPod", user_agent):
        return

    _components.html(
        """
        <script>
        (function () {
          try {
            var app = window.parent;
            var frame = app.frameElement;
            var target;
            if (frame && frame.id === "biova-phone") {
              // Sudah di dalam bingkai: tandai saja agar app langsung dimuat.
              var url = new URL(app.location.href);
              url.searchParams.set("biova_framed", "1");
              target = url.href;
            } else {
              var base = app.location.pathname.replace(/[^/]*$/, "");
              target = base + "app/static/phone.html" + app.location.search + app.location.hash;
            }
            var s = app.document.createElement("script");
            s.textContent = "window.location.replace(" + JSON.stringify(target) + ");";
            app.document.head.appendChild(s);
          } catch (e) { /* abaikan */ }
        })();
        </script>
        """,
        height=0,
    )
    st.stop()


def _redirect_wide_screens_to_phone_frame() -> None:
    """Di desktop/iPad, buka aplikasi di dalam bingkai selebar HP (static/phone.html).

    Tidak mengubah tampilan apa pun: di HP (lebar <= 500px) dan di dalam bingkai,
    skrip ini tidak melakukan apa-apa. Elemennya disembunyikan agar tidak memakan ruang.
    """
    st.html(
        "<style>.st-key-biova-phone-frame-redirect,"
        ".element-container:has(> .st-key-biova-phone-frame-redirect)"
        "{display:none !important;}</style>"
    )
    with st.container(key="biova-phone-frame-redirect"):
        _components.html(
            """
            <script>
            (function () {
              // Tombol "Kembali ke NesaMate" (st.link_button) dibuka di tab yang
              // sama (keluar dari bingkai HP), bukan tab baru. Tampilan tidak berubah.
              try {
                var doc = window.parent.document;
                if (!window.parent.__biovaNesaLinks) {
                  window.parent.__biovaNesaLinks = true;
                  var fix = function () {
                    var links = doc.querySelectorAll('a[href^="https://nesamate.vercel.app"]');
                    for (var i = 0; i < links.length; i++) {
                      if (links[i].target !== "_top") {
                        links[i].target = "_top";
                        links[i].removeAttribute("rel");
                      }
                    }
                  };
                  fix();
                  new window.parent.MutationObserver(fix).observe(doc.body, { childList: true, subtree: true });
                }
              } catch (e) { /* abaikan */ }

              try {
                var app = window.parent;  // jendela aplikasi Streamlit
                var frame = app.frameElement;
                if (frame && frame.id === "biova-phone") return;  // sudah di dalam bingkai HP
                if (app.innerWidth <= 500) return;                // HP: biarkan seperti biasa
                var base = app.location.pathname.replace(/[^/]*$/, "");
                var target = base + "app/static/phone.html" + app.location.search + app.location.hash;
                var s = app.document.createElement("script");
                s.textContent = "window.location.replace(" + JSON.stringify(target) + ");";
                app.document.head.appendChild(s);
              } catch (e) { /* abaikan: tetap tampil seperti biasa */ }
            })();
            </script>
            """,
            height=0,
        )


from components.theme import apply_theme
from components.i18n import init_language, set_language
from services.db import init_db
from services.game_service import load_nesamate_progress
from services.auth_service import (
    get_or_create_oauth_user,
    get_or_create_nesamate_user,
)
from views.welcome import render_welcome
from views.auth import render_login, render_register
from views.dashboard import render_dashboard
from views.scan import render_scan
from views.scan_result import render_scan_result
from views.learn import render_learn
from views.lesson import render_lesson
from views.quiz import render_quiz
from views.quiz_result import render_quiz_result
from views.leaderboard import render_leaderboard
from views.profile import render_profile
from views.panorama import render_panorama


def _preload_app_shell() -> None:
    """Inject minimal CSS early to avoid white flash during reruns."""
    st.markdown(
        """
        <style>
          html, body, .stApp, [data-testid="stAppViewContainer"] {
            background: #E6E3D7 !important;
          }
          /* Saat pindah halaman, Streamlit memudarkan elemen lama (stale) sehingga
             layar tampak putih. Biarkan tetap utuh sampai halaman baru siap. */
          [data-stale="true"],
          [data-stale="true"] * {
            opacity: 1 !important;
            transition: none !important;
            filter: none !important;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.cache_resource(show_spinner=False)
def _warm_up_models() -> bool:
    """Muat TensorFlow + model identifikasi di latar belakang sekali per server,
    supaya unggah foto pertama tidak menunggu model dimuat (~7 detik)."""
    import io
    import threading

    def _run():
        # Beri waktu halaman pertama tampil dulu sebelum TensorFlow dimuat.
        time.sleep(3)
        try:
            from PIL import Image
            from services.backend_flow.classification import classify_image

            buf = io.BytesIO()
            Image.new("RGB", (224, 224), (120, 160, 110)).save(buf, "JPEG")
            for category in ("hewan", "tumbuhan"):
                try:
                    classify_image(category, buf.getvalue())
                except Exception as error:
                    print(f"[BIOVA WARMUP] {category}: {error}")
        except Exception as error:
            print(f"[BIOVA WARMUP] {error}")

    threading.Thread(target=_run, name="biova-model-warmup", daemon=True).start()
    return True


@st.cache_resource
def _init_db_cached() -> bool:
    init_db()
    return True


def _read_query_page() -> str | None:
    try:
        value = st.query_params.get("page")
        return str(value) if value else None
    except Exception:
        params = st.experimental_get_query_params()
        values = params.get("page")
        return values[0] if values else None


def _write_query_page(page: str) -> None:
    try:
        if st.query_params.get("page") != page:
            st.query_params["page"] = page
    except Exception:
        params = st.experimental_get_query_params()
        current = (params.get("page") or [None])[0]
        if current != page:
            st.experimental_set_query_params(page=page)

# Key sesi login yang dibersihkan setiap kali masuk lewat token NesaMate,
# agar sesi login manual/akun lama tidak ikut terpakai.
_LOGIN_SESSION_KEYS = (
    "authenticated_user", "is_authenticated", "user_stars",
    "user_id", "email", "username",
    "mode", "visitor_id", "display_name",
    "nesa_user", "nesa_stars", "nesa_total_stars", "nesa_session_id",
    "nesa_start_attempted", "nesa_start_ts", "nesa_last_activity",
    "nesa_started_sent", "nesa_started_event_id",
    "nesa_completed_sent", "nesa_completed_event_id",
    "nesa_mission_popup_shown", "nesa_token_failed", "nesa_done_popup_pending",
    "completed_quizzes", "quiz_sessions", "quiz_q_index", "quiz_start_error",
    "last_quiz_reward_saved", "last_quiz_stars_won",
    "last_quiz_final_score", "last_quiz_total_questions",
    "profile_edit_photo",
)


def _clear_login_session() -> None:
    for key in _LOGIN_SESSION_KEYS:
        st.session_state.pop(key, None)
    st.session_state["authenticated_user"] = None
    st.session_state["is_authenticated"] = False
    st.session_state["user_stars"] = 0


def handle_nesamate_login():
    """Menangani auto-login pengguna dari NesaMate.

    Setiap ada ?t=<token>, sesi lama (login manual atau sesi NesaMate
    sebelumnya) selalu ditimpa.
    """

    token = st.query_params.get("t")

    if not token:
        return

    # Token yang sama sudah diverifikasi di sesi ini: jangan panggil API lagi.
    if (
        token == st.session_state.get("nesa_verified_token")
        and st.session_state.get("mode") == "nesamate"
    ):
        st.query_params.pop("t", None)
        return

    # Verifikasi token ke NesaMate
    visitor = verify_nesamate_token(token)

    # Hapus token dari URL tanpa menghapus parameter page
    st.query_params.pop("t", None)

    # Sesi lama tidak boleh dipakai, baik token berhasil maupun gagal.
    _clear_login_session()

    if not visitor or not visitor.get("visitor_id"):
        st.session_state["nesa_token_failed"] = True
        return

    visitor_id = str(visitor["visitor_id"])
    display_name = str(
        visitor.get("display_name") or "Penjelajah BIOVA"
    ).strip() or "Penjelajah BIOVA"

    # Akun BIOVA tetap dibutuhkan halaman lain (kuis, scan) untuk menyimpan
    # progres. Identitas yang ditampilkan tetap milik NesaMate.
    success, user_data, message = get_or_create_nesamate_user(
        visitor_id=visitor_id,
        email=visitor.get("email"),
        display_name=display_name,
    )

    if not success or not user_data:
        print(f"[BIOVA NESAMATE] {message}")
        user_data = {"id": 0, "language": "id"}

    # Riwayat NesaMate dari kunjungan sebelumnya (bintang & kuis selesai).
    saved_stars, saved_quizzes = load_nesamate_progress(user_data.get("id"))

    # Sinkron dengan skor di server NesaMate (leaderboard): kalau server
    # mencatat lebih banyak (mis. dari kunjungan sebelum riwayat disimpan),
    # mulai dari angka server agar header/profil = leaderboard, lalu bintang
    # baru ditambahkan di atasnya (5 + 1 = 6).
    try:
        from views.leaderboard import _nesamate_leaders

        server_row = next(
            (
                row for row in _nesamate_leaders()
                if str(row.get("user_id")) == visitor_id
            ),
            None,
        )
        server_stars = int(server_row.get("stars") or 0) if server_row else 0
    except Exception as error:
        print(f"[BIOVA NESAMATE] Gagal membaca skor server: {error}")
        server_stars = 0
    saved_stars = max(int(saved_stars or 0), server_stars)

    # Simpan identitas NesaMate
    st.session_state["nesa_verified_token"] = token
    st.session_state["mode"] = "nesamate"
    st.session_state["visitor_id"] = visitor_id
    st.session_state["display_name"] = display_name
    st.session_state["nesa_user"] = {**visitor, "visitor_id": visitor_id,
                                     "display_name": display_name}
    st.session_state["nesa_stars"] = {visitor_id: 0}
    st.session_state["nesa_total_stars"] = {visitor_id: saved_stars}
    st.session_state["completed_quizzes"] = {
        f"{int(user_data.get('id') or 0)}:{category}": True
        for category in saved_quizzes
    }
    st.session_state["nesa_session_id"] = None
    st.session_state["nesa_started_sent"] = False
    st.session_state["nesa_completed_sent"] = False

    # Sinkronisasi sesi login BIOVA (tanpa email/bintang akun lama).
    st.session_state["authenticated_user"] = {
        **user_data,
        "username": display_name,
        "email": "",
        "stars": saved_stars,
    }
    st.session_state["is_authenticated"] = True
    st.session_state["user_stars"] = saved_stars
    # Pengguna NesaMate tetap harus melewati onboarding.
    st.session_state["welcome_onboarded"] = False
    st.session_state["onboarding_step"] = 1

    # Arahkan ke halaman onboarding.
    st.session_state["current_page"] = "welcome"

    set_language(user_data.get("language", "id"))
    _write_query_page("welcome")

    # Event started dikirim saat aktivitas pertama yang menghasilkan
    # bintang (services.game_service.ensure_nesamate_started).

    st.rerun()

def main():
    """Main routing and state management loop."""
    # New run: allow the theme stylesheet to be sent once again.
    st.session_state["_biova_theme_applied"] = False
    st.session_state["_biova_mission_popup_open"] = False
    _preload_app_shell()
    _early_phone_frame_redirect()
    _redirect_wide_screens_to_phone_frame()

    # Ensure database is initialized
    # Performance monitoring: initialization
    perf_start = time.perf_counter()
    _init_db_cached()
    log_performance("init_db", perf_start)
    _warm_up_models()

    perf_start = time.perf_counter()
    init_language()
    log_performance("init_language", perf_start)

    perf_start = time.perf_counter()
    apply_theme()
    log_performance("apply_theme", perf_start)

    # Session State Initialization
    if "authenticated_user" not in st.session_state:
        st.session_state["authenticated_user"] = None
    if "is_authenticated" not in st.session_state:
        st.session_state["is_authenticated"] = False
    if st.session_state["authenticated_user"] is not None:
        st.session_state["is_authenticated"] = True
    query_page = _read_query_page()
    if query_page and st.session_state.get("current_page") != query_page:
        st.session_state["current_page"] = query_page
    if "current_page" not in st.session_state:
        st.session_state["current_page"] = query_page or "welcome"
    _write_query_page(st.session_state["current_page"])
    if "user_stars" not in st.session_state:
        st.session_state["user_stars"] = 0

    perf_start = time.perf_counter()
    handle_nesamate_login()
    log_performance("nesamate_login", perf_start)

    # Token NesaMate ada tapi gagal diverifikasi: jangan pakai sesi lama.
    if st.session_state.get("nesa_token_failed"):
        if st.session_state.get("authenticated_user"):
            # Pengguna sudah login manual setelahnya.
            st.session_state.pop("nesa_token_failed", None)
        else:
            st.error("Buka BIOVA lewat NesaMate")

    # Streamlit returns from the identity provider to the app homepage in a new
    # session, so synchronize the OIDC identity before dispatching the route.
    oauth_user = st.user
    if (
        getattr(oauth_user, "is_logged_in", False)
        and not st.session_state.get("authenticated_user")
        and not st.session_state.get("nesa_token_failed")
    ):
        provider_subject = oauth_user.get("sub")
        if not provider_subject:
            st.error("Identitas Google tidak memiliki subject ID yang valid.")
            st.session_state["current_page"] = "login"
        else:
            success, user_data, message = get_or_create_oauth_user(
                "google",
                provider_subject,
                oauth_user.get("email", ""),
                oauth_user.get("name", ""),
            )
            if success:
                st.session_state["authenticated_user"] = user_data
                st.session_state["user_stars"] = user_data["stars"]
                st.session_state["mode"] = "manual"
                selected_language = st.session_state.get("language")
                if not st.session_state.get("_language_explicit"):
                    selected_language = user_data.get("language", "id")
                set_language(selected_language)
                st.session_state["is_authenticated"] = True
                st.session_state["current_page"] = "dashboard"
                _write_query_page("dashboard")
            else:
                st.error(message)
                st.session_state["current_page"] = "login"
                _write_query_page("login")

    current_page = st.session_state["current_page"]
    user = st.session_state["authenticated_user"]
    # Protected routes check
    public_pages = {"welcome", "login", "register"}
    if current_page not in public_pages and (
        user is None or not st.session_state.get("is_authenticated", False)
    ):
        st.session_state["current_page"] = "login"
        _write_query_page("login")
        current_page = "login"

    # View Router Dispatch
    routes = {
        "welcome": render_welcome,
        "login": render_login,
        "register": render_register,
        "dashboard": render_dashboard,
        "scan": render_scan,
        "scan_result": render_scan_result,
        "learn": render_learn,
        "lesson": render_lesson,
        "quiz": render_quiz,
        "quiz_result": render_quiz_result,
        "leaderboard": render_leaderboard,
        "profile": render_profile,
        "panorama": render_panorama,
    }

    view_func = routes.get(current_page, render_welcome)

    perf_start = time.perf_counter()
    view_func()
    log_performance(f"render_{current_page}", perf_start)

    # Siapkan data Peringkat/Profil di latar belakang (tidak menunda halaman ini).
    if st.session_state.get("authenticated_user"):
        from views.leaderboard import prefetch_leaderboard_in_background
        prefetch_leaderboard_in_background(
            (st.session_state.get("authenticated_user") or {}).get("id")
        )

    # Pop-up "Misi Selesai" untuk pengguna NesaMate yang baru mencapai 5 bintang.
    from views.dashboard import show_nesamate_done_popup_if_pending
    show_nesamate_done_popup_if_pending()


if __name__ == "__main__":
    main()
