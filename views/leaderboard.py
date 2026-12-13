"""BIOVA Leaderboard View.
Displays global rankings of registered users with podium,
profile photos, and total stars.
"""

import base64
import html
import io
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
import streamlit as st
from PIL import Image

from components.header import render_header
from components.icons import render_icon
from components.navigation import navigate_to, render_bottom_nav, render_home_nav
from components.i18n import t

from services.leaderboard_service import get_leaderboard
from services.profile_service import PROFILE_BUCKET, get_profile_photo_path
from services.supabase_client import get_supabase_client


_AVATAR_SIZE = 96


# =========================================================
# SUMBER DATA: mode "nesamate" -> NesaMate, mode "manual" -> Supabase
# =========================================================

def _is_nesamate_mode() -> bool:
    return st.session_state.get("mode") == "nesamate"


@st.cache_data(ttl=30, show_spinner=False)
def _nesamate_leaders() -> list:
    """Leaderboard NesaMate dalam format baris yang sama dengan Supabase."""
    from services.backend_flow.nesamate_client import (
        get_leaderboard as get_nesamate_leaderboard,
    )

    rows = []
    for index, entry in enumerate(get_nesamate_leaderboard() or [], start=1):
        if not isinstance(entry, dict):
            continue
        try:
            score = float(entry.get("score") or 0)
        except (TypeError, ValueError):
            score = 0
        rows.append({
            "rank": int(entry.get("rank") or index),
            "user_id": str(entry.get("visitor_id") or ""),
            "username": str(entry.get("display_name") or "?"),
            # Score NesaMate = jumlah bintang, tampil apa adanya.
            "stars": int(round(score)),
            "profile_photo_path": None,
        })
    return rows


def _leaders_for_mode() -> list:
    """Baris leaderboard sesuai mode login."""
    if _is_nesamate_mode():
        return _with_my_nesamate_row(_nesamate_leaders())
    return get_leaderboard(limit=None)


def _with_my_nesamate_row(rows: list) -> list:
    """Server NesaMate baru mencatat pengguna setelah event completed.
    Tampilkan juga baris milik sendiri dengan bintang sesi ini (header/profil),
    agar pengguna baru langsung terlihat di papan peringkat.
    """
    nesa_user = st.session_state.get("nesa_user") or {}
    my_id = str(nesa_user.get("visitor_id") or "")
    if not my_id:
        return rows

    my_stars = int(st.session_state.get("nesa_total_stars", {}).get(my_id, 0))
    rows = [dict(row) for row in rows]
    mine = next((row for row in rows if str(row.get("user_id")) == my_id), None)

    if mine is None:
        rows.append({
            "rank": 0,
            "user_id": my_id,
            "username": str(
                st.session_state.get("display_name")
                or nesa_user.get("display_name")
                or "?"
            ),
            "stars": my_stars,
            "profile_photo_path": None,
        })
    elif my_stars <= int(mine.get("stars") or 0):
        return rows
    else:
        mine["stars"] = my_stars

    rows.sort(key=lambda row: -int(row.get("stars") or 0))
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank
    return rows


def _my_leader_id(user) -> str:
    """Id pengguna sekarang, untuk menyorot barisnya (dibandingkan sebagai teks)."""
    if _is_nesamate_mode():
        nesa_user = st.session_state.get("nesa_user") or {}
        return str(nesa_user.get("visitor_id") or "")
    return str((user or {}).get("id") or "")


def _is_my_row(row, my_id: str) -> bool:
    return bool(my_id) and str(row.get("user_id")) == my_id


def _shrink_avatar(raw: bytes) -> str:
    """Downscale a profile photo to a small avatar and return base64 PNG."""
    try:
        img = Image.open(io.BytesIO(raw)).convert("RGBA")
        img.thumbnail((_AVATAR_SIZE, _AVATAR_SIZE), Image.LANCZOS)
        out = io.BytesIO()
        img.save(out, format="PNG", optimize=True)
        raw = out.getvalue()
    except Exception:
        pass
    return base64.b64encode(raw).decode("ascii")


def _fetch_avatar_base64(storage_path: str):
    """Download another user's photo straight from its storage path (no DB query)."""
    try:
        local_path = Path(storage_path)
        if local_path.is_file():
            return _shrink_avatar(local_path.read_bytes())
    except Exception:
        pass

    try:
        url = (
            storage_path
            if storage_path.startswith("http")
            else get_supabase_client().storage.from_(PROFILE_BUCKET).get_public_url(storage_path)
        )
        response = requests.get(url, timeout=8)
        response.raise_for_status()
        return _shrink_avatar(response.content)
    except Exception as error:
        print(f"[BIOVA LEADERBOARD] Gagal mengambil foto {storage_path}: {error}")
        return None


@st.cache_data(ttl=300, show_spinner=False)
def _fetch_avatars_parallel(jobs: tuple) -> dict:
    """Download (user_id, storage_path) pairs concurrently; cached for 5 minutes."""
    if not jobs:
        return {}
    with ThreadPoolExecutor(max_workers=min(8, len(jobs))) as pool:
        results = pool.map(_fetch_avatar_base64, [path for _, path in jobs])
        return dict(zip([user_id for user_id, _ in jobs], results))


def _prefetch_avatars(leaders, current_user_id: int) -> dict:
    """Fetch all avatars in parallel instead of one network round trip per row."""
    avatars: dict = {}

    # Mode NesaMate: tidak ada foto profil, avatar memakai inisial.
    if _is_nesamate_mode():
        return avatars

    # Foto pengguna sendiri tetap lewat get_profile_photo_path, yang cache-nya
    # dibersihkan saat foto diganti, agar perubahan langsung terlihat.
    try:
        photo = get_profile_photo_path(int(current_user_id))
        if photo and photo.exists():
            avatars[int(current_user_id)] = _shrink_avatar(photo.read_bytes())
    except Exception:
        pass

    jobs = tuple(sorted(
        (int(row["user_id"]), str(row["profile_photo_path"]))
        for row in leaders
        if row.get("profile_photo_path")
        and int(row["user_id"]) != int(current_user_id)
    ))
    avatars.update(_fetch_avatars_parallel(jobs))

    return avatars



def prefetch_leaderboard_in_background(user_id) -> None:
    """Isi cache leaderboard/foto di latar belakang (maks. sekali per 55 detik
    per sesi), agar kunjungan pertama ke Peringkat/Profil tidak menunggu jaringan."""
    import threading
    import time as _time

    now = _time.time()
    if now - float(st.session_state.get("_biova_prefetch_ts", 0)) < 55:
        return
    st.session_state["_biova_prefetch_ts"] = now
    nesamate = _is_nesamate_mode()

    def _run():
        try:
            if nesamate:
                _nesamate_leaders()
                return
            from services.game_service import get_user_stats, is_quiz_completed

            uid = int(user_id or 0)
            leaders = get_leaderboard(limit=None)
            jobs = tuple(sorted(
                (int(row["user_id"]), str(row["profile_photo_path"]))
                for row in leaders
                if row.get("profile_photo_path") and int(row["user_id"]) != uid
            ))
            _fetch_avatars_parallel(jobs)
            if uid:
                get_profile_photo_path(uid)
                get_user_stats(uid)
                for category in ("hewan", "tumbuhan"):
                    is_quiz_completed(uid, category)
        except Exception as error:
            print(f"[BIOVA PREFETCH] {error}")

    threading.Thread(target=_run, name="biova-prefetch", daemon=True).start()


def _leader_avatar(row, size_class="", avatars=None):
    """Render user avatar from the prefetched profile photos."""

    username = str(row.get("username") or "?")
    image_html = ""

    try:
        user_id = row.get("user_id")
        if user_id is not None and avatars:
            photo_data = avatars.get(int(user_id))
            if photo_data:
                image_html = (
                    f'<img src="data:image/png;base64,{photo_data}" '
                    f'alt="Foto profil {html.escape(username, quote=True)}" loading="lazy" decoding="async">'
                )
    except Exception:
        image_html = ""

    # Gunakan inisial jika foto belum tersedia.
    initials = "".join(
        part[0] for part in username.split()[:2]
    ).upper() or "?"

    avatar_content = image_html or html.escape(initials)

    return (
        f'<span class="biova-leaderboard-avatar {size_class}">'
        f'{avatar_content}'
        f'</span>'
    )


def render_leaderboard():
    """Render the full leaderboard screen."""

    user = st.session_state.get("authenticated_user")

    if not user:
        navigate_to("login")
        return

    # Header dan navigasi utama.
    render_header(show_stars=True, show_nav=False)
    render_home_nav(current_active="leaderboard")

    # Papan peringkat memperbarui dirinya sendiri (lihat fragment di bawah).
    st.session_state["_lb_fragment_runs"] = 0
    _render_leaderboard_board()

    render_bottom_nav(current_active="leaderboard")


# Hanya bagian papan peringkat yang dijalankan ulang setiap 10 detik selama
# halaman Peringkat terbuka; header, menu, dan bagian lain tidak dimuat ulang.
@st.fragment(run_every=10)
def _render_leaderboard_board():
    """Podium + daftar peringkat dengan data terbaru."""

    user = st.session_state.get("authenticated_user")

    if not user:
        return

    # Pembaruan otomatis (bukan pemuatan halaman): ambil data segar dari
    # server. Cache ikut terisi data terbaru, jadi halaman lain juga terbaru.
    runs = int(st.session_state.get("_lb_fragment_runs", 0))
    st.session_state["_lb_fragment_runs"] = runs + 1
    if runs > 0:
        try:
            if _is_nesamate_mode():
                _nesamate_leaders.clear()
            else:
                get_leaderboard.clear()
        except Exception:
            pass

    # Ambil data leaderboard.
    try:
        leaders = _leaders_for_mode()
    except Exception as error:
        st.error("Gagal memuat papan peringkat. Silakan coba kembali.")
        print(f"[BIOVA LEADERBOARD ERROR] {error}")
        render_bottom_nav(current_active="leaderboard")
        return

    if not leaders:
        st.info(t("leaderboard.empty"))
        render_bottom_nav(current_active="leaderboard")
        return

    avatars = _prefetch_avatars(leaders, int(user["id"]))
    my_id = _my_leader_id(user)

    leaders_by_rank = {
        int(row["rank"]): row
        for row in leaders
    }

    # =========================
    # PODIUM 3 BESAR
    # =========================

    podium_cards = []

    for rank in (3, 1, 2):

        row = leaders_by_rank.get(rank)

        slot_class = (
            "biova-leaderboard-podium-slot "
            f"biova-leaderboard-podium-slot--{rank}"
        )

        place = {
            1: "1st",
            2: "2nd",
            3: "3rd",
        }[rank]

        crown = (
            '<span class="biova-leaderboard-crown" '
            'aria-hidden="true">👑</span>'
            if rank == 1 else
            '<span class="biova-leaderboard-crown '
            'biova-leaderboard-crown--placeholder" '
            'aria-hidden="true"></span>'
        )

        if row is None:
            podium_cards.append(
                f'<div class="{slot_class} '
                'biova-leaderboard-podium-slot--empty">'
                f'{crown}'
                f'<span class="biova-leaderboard-place">{place}</span>'
                '<span class="biova-leaderboard-avatar '
                'biova-leaderboard-avatar--podium">·</span>'
                f'<strong class="biova-leaderboard-podium-name">'
                f'{html.escape(t("leaderboard.waiting"))}'
                '</strong>'
                '<span class="biova-leaderboard-podium-stand"></span>'
                '</div>'
            )
            continue

        is_me = _is_my_row(row, my_id)

        if is_me:
            slot_class += " biova-leaderboard-podium-slot--me"

        podium_cards.append(
            f'<div class="{slot_class}">'
            f'{crown}'
            f'<span class="biova-leaderboard-place">{place}</span>'
            f'{_leader_avatar(row, "biova-leaderboard-avatar--podium", avatars)}'
            f'<strong class="biova-leaderboard-podium-name">'
            f'{html.escape(str(row["username"]))}'
            '</strong>'
            '<span class="biova-leaderboard-podium-stand">'
            '<span class="biova-leaderboard-podium-score">'
            f'{render_icon("bintang", 18, "biova-icon--reward", "Bintang")}'
            f'{int(row["stars"])}'
            '</span></span>'
            '</div>'
        )

    podium_html = (
        '<div class="biova-leaderboard-podium">'
        + "".join(podium_cards)
        + '</div>'
    )

    # =========================
    # DAFTAR PERINGKAT
    # =========================

    ranking_rows = []

    for page_index, row in enumerate(leaders):

        is_me = _is_my_row(row, my_id)

        rank = int(row["rank"])

        row_class = "biova-leaderboard-row"

        if page_index % 2:
            row_class += " biova-leaderboard-row--alternate"

        if is_me:
            row_class += " biova-leaderboard-row--me"

        ranking_rows.append(
            f"""
            <div class="{row_class}">
                <span class="biova-leaderboard-rank">
                    {rank}
                </span>

                {_leader_avatar(row, "biova-leaderboard-avatar--list", avatars)}

                <span class="biova-leaderboard-name">
                    {html.escape(str(row["username"]))}
                </span>

                <div class="biova-leaderboard-stars">
                    {render_icon("bintang", 22, "biova-icon--reward", "Bintang")}
                    <span>{int(row["stars"])}</span>
                </div>
            </div>
            """.strip()
        )

    if not ranking_rows:
        ranking_rows.append(
            '<p class="biova-leaderboard-no-others">'
            f'{html.escape(t("leaderboard.no_others"))}'
            '</p>'
        )

    # =========================
    # TAMPILKAN LEADERBOARD
    # =========================

    leaderboard_html = (
        '<div class="biova-leaderboard-stage">'
        + podium_html
        + '<section class="biova-leaderboard-panel '
        'biova-leaderboard-panel--list">'
        '<h3>PAPAN PERINGKAT</h3>'
        '<div class="biova-leaderboard-list">'
        + "".join(ranking_rows)
        + '</div></section></div>'
    )

    if hasattr(st, "html"):
        st.html(leaderboard_html)
    else:
        st.markdown(leaderboard_html, unsafe_allow_html=True)
