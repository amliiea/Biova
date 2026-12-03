"""Supabase-backed stars, quiz rewards, and learning progress."""

from typing import Any, Dict, List, Optional
import time

import streamlit as st

from services.nesamate_service import send_nesamate_event
from services.supabase_client import get_supabase_client


# =========================================================
# CONFIGURATION
# =========================================================

NESAMATE_COMPLETION_STARS = 10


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
# NESAMATE POS 2 COMPLETION
# =========================================================

def sync_nesamate_completion(
    user_id: int,
    stars: Optional[int] = None,
) -> bool:
    """
    Mengirim event completed ke NesaMate ketika pengguna
    NesaMate mencapai minimal 10 bintang BIOVA.

    Menggunakan event_id tetap agar pengiriman ulang
    dapat dikenali sebagai event yang sama oleh server.
    """

    nesa_user = st.session_state.get("nesa_user")

    # Hanya berlaku untuk pengguna yang masuk melalui NesaMate.
    if not nesa_user:
        return False

    # Jika sudah berhasil dikirim pada sesi ini, tidak perlu kirim lagi.
    if st.session_state.get("nesa_completed_sent"):
        return True

    # Ambil jumlah bintang terbaru jika belum diberikan.
    if stars is None:
        stats = get_user_stats(user_id)
        stars = stats["stars"]

    stars = int(stars)

    # Belum memenuhi syarat penyelesaian.
    if stars < NESAMATE_COMPLETION_STARS:
        return False

    visitor_id = nesa_user.get("visitor_id")

    if not visitor_id:
        return False

    # ID stabil untuk mencegah event completed ganda.
    event_id = f"biova-{visitor_id}-completed-10-stars"

    # Hitung durasi sejak pengguna masuk melalui NesaMate.
    start_ts = st.session_state.get("nesa_start_ts")

    if start_ts is not None:
        duration = max(
            0,
            int(time.time() - float(start_ts)),
        )
    else:
        duration = None

    try:
        result = send_nesamate_event(
            visitor_id=visitor_id,
            event_type="completed",
            event_id=event_id,
            score=NESAMATE_COMPLETION_STARS,
            duration_s=duration,
        )

        # Jangan menganggap respons gagal sebagai sukses.
        if result is None:
            return False

        if isinstance(result, dict) and result.get("success") is False:
            return False

        st.session_state["nesa_completed_sent"] = True
        st.session_state["nesa_completed_event_id"] = event_id

        return True

    except Exception as error:
        print(f"Gagal sinkronisasi completion NesaMate: {error}")
        return False


# =========================================================
# UPLOAD REWARD
# =========================================================

def award_upload_star(
    user_id: int,
    image_hash: str,
) -> bool:
    """Memberikan satu bintang untuk upload yang valid."""

    awarded = _add_reward(
        user_id,
        "upload",
        image_hash,
        1,
    )

    # Periksa pencapaian POS 2 setelah aktivitas upload.
    sync_nesamate_completion(user_id)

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

    # Periksa pencapaian POS 2 setelah seluruh reward kuis disimpan.
    sync_nesamate_completion(user_id)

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