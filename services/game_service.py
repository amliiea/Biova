"""Supabase-backed stars, quiz rewards, and learning progress."""

from typing import Any, Dict, List, Optional
import time
import uuid

import streamlit as st

from services.nesamate_service import send_nesamate_event
from services.supabase_client import get_supabase_client


# =========================================================
# CONFIGURATION
# =========================================================

NESAMATE_COMPLETION_STARS = 5


# =========================================================
# DATABASE HELPERS
# =========================================================

def _rows(
    table: str,
    user_id: int,
    columns: str = "*",
) -> List[Dict[str, Any]]:
    return (
        get_supabase_client()
        .table(table)
        .select(columns)
        .eq("user_id", user_id)
        .execute()
        .data
        or []
    )


def _reward_exists(
    user_id: int,
    reward_type: str,
    reference_id: str,
) -> bool:
    rows = (
        get_supabase_client()
        .table("reward_events")
        .select("id")
        .eq("user_id", user_id)
        .eq("reward_type", reward_type)
        .eq("reference_id", reference_id)
        .limit(1)
        .execute()
        .data
        or []
    )

    return bool(rows)


def _add_reward(
    user_id: int,
    reward_type: str,
    reference_id: str,
    stars: int,
) -> bool:
    """Menambahkan reward dan mencegah reward ganda."""

    if _reward_exists(user_id, reward_type, reference_id):
        return False

    try:
        (
            get_supabase_client()
            .table("reward_events")
            .insert({
                "user_id": user_id,
                "reward_type": reward_type,
                "reference_id": reference_id,
                "stars_awarded": stars,
            })
            .execute()
        )

    except Exception:
        # Jika terjadi konflik karena data sudah tersimpan,
        # jangan memberikan reward untuk kedua kalinya.
        if _reward_exists(user_id, reward_type, reference_id):
            return False

        raise

    get_user_stats.clear()

    if reward_type == "quiz_completed":
        is_quiz_completed.clear()

    return True


# =========================================================
# QUIZ COMPLETION
# =========================================================

@st.cache_data(ttl=60, show_spinner=False)
def is_quiz_completed(
    user_id: int,
    category: str,
) -> bool:
    """Memeriksa apakah kuis kategori sudah diselesaikan."""

    reference_id = f"quiz_completed_{category.lower()}_v1"

    rows = (
        get_supabase_client()
        .table("reward_events")
        .select("id")
        .eq("user_id", user_id)
        .eq("reward_type", "quiz_completed")
        .eq("reference_id", reference_id)
        .limit(1)
        .execute()
        .data
        or []
    )

    return bool(rows)


def mark_quiz_completed(
    user_id: int,
    category: str,
) -> bool:
    """Menyimpan penanda penyelesaian kuis tanpa menambah bintang."""

    # Mode NesaMate: status kuis di session_state, juga disimpan permanen.
    if _nesa_visitor_id():
        _nesa_persist([{
            "user_id": user_id,
            "reward_type": _NESA_QUIZ_DONE_TYPE,
            "reference_id": category.lower(),
            "stars_awarded": 0,
        }])
        return True

    reference_id = f"quiz_completed_{category.lower()}_v1"

    return _add_reward(
        user_id,
        "quiz_completed",
        reference_id,
        0,
    )


# =========================================================
# USER STATISTICS
# =========================================================

@st.cache_data(ttl=60, show_spinner=False)
def get_user_stats(
    user_id: int,
) -> Dict[str, Any]:
    """Mengambil statistik reward dan progres pengguna."""

    rewards = _rows(
        "reward_events",
        user_id,
        "stars_awarded,reward_type",
    )

    quizzes = _rows(
        "quiz_attempts",
        user_id,
        "id",
    )

    materials = [
        row
        for row in _rows(
            "material_progress",
            user_id,
            "is_completed",
        )
        if row.get("is_completed")
    ]

    stars = sum(
        int(row.get("stars_awarded") or 0)
        for row in rewards
    )

    uploads = sum(
        row.get("reward_type") == "upload"
        for row in rewards
    )

    return {
        "stars": stars,
        "upload_count": uploads,
        "quiz_count": len(quizzes),
        "completed_material": len(materials),
    }


# =========================================================
# NESAMATE POS 2 (mode "nesamate")
# =========================================================

# Progres NesaMate disimpan permanen di reward_events dengan jenis khusus,
# terpisah dari bintang login biasa, agar tetap ada saat masuk lagi.
_NESA_STAR_TYPES = ("nesa_upload", "nesa_quiz_question")
_NESA_QUIZ_DONE_TYPE = "nesa_quiz_completed"


def _nesa_persist(rows: List[Dict[str, Any]]) -> None:
    """Simpan reward NesaMate; duplikat diabaikan, kegagalan tidak membuat error."""
    rows = [row for row in rows if int(row.get("user_id") or 0) > 0]
    if not rows:
        return
    try:
        (
            get_supabase_client()
            .table("reward_events")
            .upsert(
                rows,
                on_conflict="user_id,reward_type,reference_id",
                ignore_duplicates=True,
            )
            .execute()
        )
    except Exception as error:
        print(f"[BIOVA NESAMATE] Gagal menyimpan progres: {error}")


def load_nesamate_progress(user_id: int):
    """(total bintang NesaMate, kategori kuis selesai) dari sesi-sesi sebelumnya."""
    try:
        user_id = int(user_id or 0)
    except (TypeError, ValueError):
        user_id = 0
    if user_id <= 0:
        return 0, set()
    try:
        rows = (
            get_supabase_client()
            .table("reward_events")
            .select("reward_type,reference_id,stars_awarded")
            .eq("user_id", user_id)
            .in_("reward_type", list(_NESA_STAR_TYPES) + [_NESA_QUIZ_DONE_TYPE])
            .execute()
            .data
            or []
        )
    except Exception as error:
        print(f"[BIOVA NESAMATE] Gagal memuat progres: {error}")
        return 0, set()

    total = sum(
        int(row.get("stars_awarded") or 0)
        for row in rows
        if row.get("reward_type") in _NESA_STAR_TYPES
    )
    done = {
        str(row.get("reference_id"))
        for row in rows
        if row.get("reward_type") == _NESA_QUIZ_DONE_TYPE
    }
    return total, done

def _nesa_visitor_id() -> Optional[str]:
    """visitor_id bila sesi ini masuk lewat NesaMate, selain itu None."""
    if st.session_state.get("mode") != "nesamate":
        return None
    nesa_user = st.session_state.get("nesa_user") or {}
    return nesa_user.get("visitor_id") or None


def _nesa_session_id() -> str:
    session_id = st.session_state.get("nesa_session_id")
    if not session_id:
        session_id = uuid.uuid4().hex
        st.session_state["nesa_session_id"] = session_id
    return session_id


def _nesa_send(visitor_id, event_type, event_id, **kwargs) -> bool:
    """Kirim event; kegagalan apa pun tidak membuat app error."""
    try:
        result = send_nesamate_event(
            visitor_id=visitor_id,
            event_type=event_type,
            event_id=event_id,
            **kwargs,
        )
    except Exception as error:
        print(f"Gagal mengirim event NesaMate {event_type}: {error}")
        return False
    if result is None:
        return False
    if isinstance(result, dict) and result.get("success") is False:
        return False
    return True


def ensure_nesamate_started(
    category: Optional[str] = None,
    chapter_id: Optional[int] = None,
) -> bool:
    """
    Mengirim event started satu kali per sesi, saat bintang pertama
    sesi itu didapat. event_id: biova-start-<session_id>.
    """
    visitor_id = _nesa_visitor_id()
    if not visitor_id:
        return False

    if st.session_state.get("nesa_started_sent"):
        return True

    session_id = _nesa_session_id()
    event_id = f"biova-start-{session_id}"

    if "nesa_start_ts" not in st.session_state or not st.session_state.get(
        "nesa_start_attempted"
    ):
        # Durasi sesi dihitung sejak bintang pertama.
        st.session_state["nesa_start_ts"] = time.time()
        st.session_state["nesa_start_attempted"] = True

    if not _nesa_send(
        visitor_id,
        "started",
        event_id,
        payload={"category": category, "chapter_id": chapter_id},
    ):
        return False

    st.session_state["nesa_started_sent"] = True
    st.session_state["nesa_started_event_id"] = event_id
    return True


def record_nesamate_stars(
    stars_gained: int,
    category: Optional[str] = None,
    chapter_id: Optional[int] = None,
    quiz_score: Optional[int] = None,
) -> None:
    """Catat bintang sesi per visitor_id lalu kirim event bila perlu."""
    visitor_id = _nesa_visitor_id()
    stars_gained = int(stars_gained or 0)
    if not visitor_id or stars_gained <= 0:
        return

    try:
        nesa_stars = dict(st.session_state.get("nesa_stars", {}))
        nesa_stars[visitor_id] = int(nesa_stars.get(visitor_id, 0)) + stars_gained
        st.session_state["nesa_stars"] = nesa_stars
        # Total bintang NesaMate (tidak di-reset setelah completed),
        # untuk ditampilkan di Profil.
        totals = dict(st.session_state.get("nesa_total_stars", {}))
        totals[visitor_id] = int(totals.get(visitor_id, 0)) + stars_gained
        st.session_state["nesa_total_stars"] = totals
        st.session_state["user_stars"] = totals[visitor_id]
        st.session_state["nesa_last_activity"] = {
            "category": category,
            "chapter_id": chapter_id,
            "quiz_score": quiz_score,
        }

        ensure_nesamate_started(category, chapter_id)
        sync_nesamate_completion(None)
    except Exception as error:
        print(f"Gagal memproses bintang NesaMate: {error}")


def sync_nesamate_completion(
    user_id: Optional[int] = None,
    stars: Optional[int] = None,
) -> bool:
    """
    Mengirim event completed ketika total bintang sesi NesaMate
    mencapai 5. event_id: biova-done-<session_id>. Setelah terkirim,
    sesi baru dimulai (session_id baru, hitungan bintang dari 0).
    """
    visitor_id = _nesa_visitor_id()
    if not visitor_id:
        return False

    session_stars = int(st.session_state.get("nesa_stars", {}).get(visitor_id, 0))
    if session_stars < NESAMATE_COMPLETION_STARS:
        return bool(st.session_state.get("nesa_completed_sent"))

    # Event started harus terkirim sebelum completed.
    activity = st.session_state.get("nesa_last_activity") or {}
    ensure_nesamate_started(activity.get("category"), activity.get("chapter_id"))

    session_id = _nesa_session_id()
    event_id = f"biova-done-{session_id}"

    start_ts = st.session_state.get("nesa_start_ts")
    duration = (
        max(0, int(time.time() - float(start_ts)))
        if start_ts is not None
        else None
    )

    if not _nesa_send(
        visitor_id,
        "completed",
        event_id,
        score=session_stars,
        duration_s=duration,
        payload={
            "category": activity.get("category"),
            "chapter_id": activity.get("chapter_id"),
            "quiz_score": activity.get("quiz_score"),
            "stars_awarded": session_stars,
        },
    ):
        return False

    st.session_state["nesa_completed_sent"] = True
    # Tampilkan pop-up "Misi Selesai" (views/dashboard.py) di halaman berikutnya.
    st.session_state["nesa_done_popup_pending"] = True
    st.session_state["nesa_completed_event_id"] = event_id

    # Mulai sesi baru.
    nesa_stars = dict(st.session_state.get("nesa_stars", {}))
    nesa_stars[visitor_id] = 0
    st.session_state["nesa_stars"] = nesa_stars
    st.session_state["nesa_session_id"] = uuid.uuid4().hex
    st.session_state["nesa_started_sent"] = False
    st.session_state.pop("nesa_start_attempted", None)
    st.session_state.pop("nesa_start_ts", None)
    return True


# =========================================================
# UPLOAD REWARD
# =========================================================

def award_upload_star(
    user_id: int,
    image_hash: str,
    category: Optional[str] = None,
) -> bool:
    """Memberikan satu bintang untuk upload yang valid."""

    # Mode NesaMate: bintang hanya di session_state, tanpa Supabase.
    if _nesa_visitor_id():
        seen = set(st.session_state.get("nesa_upload_rewards", ()))
        if image_hash in seen:
            return False
        seen.add(image_hash)
        st.session_state["nesa_upload_rewards"] = seen
        record_nesamate_stars(1, category=category)
        _nesa_persist([{
            "user_id": user_id,
            "reward_type": "nesa_upload",
            "reference_id": str(image_hash),
            "stars_awarded": 1,
        }])
        return True

    awarded = _add_reward(
        user_id,
        "upload",
        image_hash,
        1,
    )

    # NesaMate: catat bintang sesi dan kirim event bila perlu.
    if awarded:
        record_nesamate_stars(1, category=category)

    return awarded


# =========================================================
# QUIZ REWARDS
# =========================================================

def award_quiz_rewards(
    user_id: int,
    category: str,
    chapter_id: int = 1,
    score: int = 0,
    max_questions: int = 5,
    question_ids: Optional[List[str]] = None,
    attempt_id: Optional[str] = None,
) -> int:
    """Memberikan bintang berdasarkan jawaban kuis yang benar."""

    category = category.lower()
    score = max(0, min(int(score), max_questions))

    # Mode NesaMate: 1 bintang per jawaban benar, disimpan di session_state
    # dan permanen (reward_events, jenis nesa_quiz_question).
    if _nesa_visitor_id():
        record_nesamate_stars(
            score,
            category=category,
            chapter_id=chapter_id,
            quiz_score=score,
        )
        attempt = attempt_id or uuid.uuid4().hex
        ids = (
            [str(question_id) for question_id in question_ids][:score]
            if question_ids
            else [str(index) for index in range(1, score + 1)]
        )
        _nesa_persist([
            {
                "user_id": user_id,
                "reward_type": "nesa_quiz_question",
                "reference_id": f"{attempt}_{category}_q{question_id}",
                "stars_awarded": 1,
            }
            for question_id in ids
        ])
        return score

    legacy = question_ids is None

    question_ids = (
        [str(index) for index in range(1, score + 1)]
        if legacy
        else list(
            dict.fromkeys(
                str(question_id)
                for question_id in question_ids
            )
        )[:score]
    )

    score = len(question_ids)

    client = get_supabase_client()

    # Riwayat percobaan kuis bersifat opsional.
    try:
        (
            client.table("quiz_attempts")
            .insert({
                "user_id": user_id,
                "category": category,
                "chapter_id": chapter_id,
                "score": score,
            })
            .execute()
        )

    except Exception as exc:
        if str(getattr(exc, "code", "")) != "42501":
            raise

    get_user_stats.clear()

    new_stars = 0

    for question_id in question_ids:

        if legacy:
            reference_id = (
                f"{category}_{chapter_id}_q{question_id}"
            )

        elif attempt_id:
            reference_id = (
                f"quiz-attempt_{attempt_id}_{category}_q{question_id}"
            )

        else:
            reference_id = (
                f"bank-v2_{category}_{question_id}"
            )

        awarded = _add_reward(
            user_id,
            "quiz_question",
            reference_id,
            1,
        )

        if awarded:
            new_stars += 1

    # NesaMate: catat bintang sesi dan kirim event bila perlu.
    record_nesamate_stars(
        new_stars,
        category=category,
        chapter_id=chapter_id,
        quiz_score=score,
    )

    return new_stars


# =========================================================
# LEARNING MATERIAL PROGRESS
# =========================================================

def get_material_progress(
    user_id: int,
    category: str,
) -> set:
    """Mengambil daftar materi yang sudah diselesaikan."""

    rows = (
        get_supabase_client()
        .table("material_progress")
        .select("material_id")
        .eq("user_id", user_id)
        .eq("category", category.lower())
        .eq("is_completed", True)
        .execute()
        .data
        or []
    )

    return {
        str(row["material_id"])
        for row in rows
    }


def mark_material_completed(
    user_id: int,
    category: str,
    material_id: str,
) -> bool:
    """Menyimpan progres penyelesaian materi."""

    existing = (
        get_supabase_client()
        .table("material_progress")
        .select("material_id")
        .eq("user_id", user_id)
        .eq("category", category.lower())
        .eq("material_id", material_id)
        .limit(1)
        .execute()
        .data
        or []
    )

    if existing:
        return False

    (
        get_supabase_client()
        .table("material_progress")
        .insert({
            "user_id": user_id,
            "category": category.lower(),
            "material_id": material_id,
            "is_completed": True,
        })
        .execute()
    )

    get_user_stats.clear()

    return True


# =========================================================
# CHAPTER PROGRESS
# =========================================================

def get_chapter_progress(
    user_id: int,
    category: str,
) -> Dict[int, Dict[str, Any]]:
    """Mengambil progres setiap chapter."""

    rows = (
        get_supabase_client()
        .table("chapter_progress")
        .select(
            "chapter_id,best_score,is_unlocked,is_completed"
        )
        .eq("user_id", user_id)
        .eq("category", category.lower())
        .execute()
        .data
        or []
    )

    progress = {
        int(row["chapter_id"]): {
            "best_score": row["best_score"],
            "is_unlocked": bool(row["is_unlocked"]),
            "is_completed": bool(row["is_completed"]),
        }
        for row in rows
    }

    progress.setdefault(
        1,
        {
            "best_score": 0,
            "is_unlocked": True,
            "is_completed": False,
        },
    )

    for chapter in (2, 3):
        progress.setdefault(
            chapter,
            {
                "best_score": 0,
                "is_unlocked": False,
                "is_completed": False,
            },
        )

    return progress
