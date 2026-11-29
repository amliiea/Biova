"""Supabase-backed stars, quiz rewards, and learning progress."""

from typing import Any, Dict, List, Optional

from services.supabase_client import get_supabase_client


def calculate_tier(stars: int, valid_upload_count: int = 0) -> Dict[str, str]:
    if stars >= 100 and valid_upload_count >= 20:
        return {"name": "Platinum", "icon": "💎", "color": "#795290", "next_threshold": None, "stars_needed": 0}
    if stars >= 60:
        return {"name": "Gold", "icon": "🥇", "color": "#D4AF37", "next_threshold": 100, "stars_needed": max(0, 100 - stars)}
    if stars >= 20:
        return {"name": "Silver", "icon": "🥈", "color": "#A0A0A0", "next_threshold": 60, "stars_needed": max(0, 60 - stars)}
    return {"name": "Bronze", "icon": "🥉", "color": "#CD7F32", "next_threshold": 20, "stars_needed": max(0, 20 - stars)}


def _rows(table: str, user_id: int, columns: str = "*") -> List[Dict[str, Any]]:
    return get_supabase_client().table(table).select(columns).eq("user_id", user_id).execute().data or []


def _reward_exists(user_id: int, reward_type: str, reference_id: str) -> bool:
    rows = (get_supabase_client().table("reward_events").select("id")
            .eq("user_id", user_id).eq("reward_type", reward_type)
            .eq("reference_id", reference_id).limit(1).execute().data or [])
    return bool(rows)


def _add_reward(user_id: int, reward_type: str, reference_id: str, stars: int) -> bool:
    if _reward_exists(user_id, reward_type, reference_id):
        return False
    try:
        get_supabase_client().table("reward_events").insert({
            "user_id": user_id,
            "reward_type": reward_type,
            "reference_id": reference_id,
            "stars_awarded": stars,
        }).execute()
    except Exception:
        # A repeated finish event can race with the unique constraint. Treat it
        # as already awarded only if the exact reward now exists; surface other
        # database failures to the caller instead of silently dropping stars.
        if _reward_exists(user_id, reward_type, reference_id):
            return False
        raise
    return True


def is_quiz_completed(user_id: int, category: str) -> bool:
    """Check the durable completion marker for one user's category quiz."""
    reference_id = f"quiz_completed_{category.lower()}_v1"
    rows = (get_supabase_client().table("reward_events").select("id")
            .eq("user_id", user_id).eq("reward_type", "quiz_completed")
            .eq("reference_id", reference_id).limit(1).execute().data or [])
    return bool(rows)


def mark_quiz_completed(user_id: int, category: str) -> bool:
    """Persist a zero-star completion marker without affecting the star total."""
    reference_id = f"quiz_completed_{category.lower()}_v1"
    return _add_reward(user_id, "quiz_completed", reference_id, 0)


def get_user_stats(user_id: int) -> Dict[str, Any]:
    rewards = _rows("reward_events", user_id, "stars_awarded,reward_type")
    quizzes = _rows("quiz_attempts", user_id, "id")
    materials = [row for row in _rows("material_progress", user_id, "is_completed") if row.get("is_completed")]
    stars = sum(int(row.get("stars_awarded") or 0) for row in rewards)
    uploads = sum(row.get("reward_type") == "upload" for row in rewards)
    tier = calculate_tier(stars, uploads)
    return {"stars": stars, "tier": tier["name"], "tier_icon": tier["icon"], "tier_color": tier["color"],
            "stars_needed": tier["stars_needed"], "upload_count": uploads, "quiz_count": len(quizzes),
            "completed_material": len(materials)}


def award_upload_star(user_id: int, image_hash: str) -> bool:
    return _add_reward(user_id, "upload", image_hash, 1)


def award_quiz_rewards(user_id: int, category: str, chapter_id: int = 1, score: int = 0,
                       max_questions: int = 5, question_ids: Optional[List[str]] = None,
                       attempt_id: Optional[str] = None) -> int:
    category = category.lower()
    score = max(0, min(int(score), max_questions))
    legacy = question_ids is None
    question_ids = ([str(index) for index in range(1, score + 1)] if legacy else list(dict.fromkeys(str(q) for q in question_ids))[:score])
    score = len(question_ids)
    client = get_supabase_client()
    # Quiz attempt history is optional for awarding per-question stars. Some
    # Supabase projects intentionally deny inserts to this table via RLS; that
    # must not prevent the separately authorized reward_events from being saved.
    try:
        client.table("quiz_attempts").insert({
            "user_id": user_id,
            "category": category,
            "chapter_id": chapter_id,
            "score": score,
        }).execute()
    except Exception as exc:
        if str(getattr(exc, "code", "")) != "42501":
            raise
    new_stars = 0
    for question_id in question_ids:
        if legacy:
            ref = f"{category}_{chapter_id}_q{question_id}"
        elif attempt_id:
            ref = f"quiz-attempt_{attempt_id}_{category}_q{question_id}"
        else:
            ref = f"bank-v2_{category}_{question_id}"
        if _add_reward(user_id, "quiz_question", ref, 1):
            new_stars += 1
    return new_stars


def get_material_progress(user_id: int, category: str) -> set:
    rows = (get_supabase_client().table("material_progress").select("material_id")
            .eq("user_id", user_id).eq("category", category.lower()).eq("is_completed", True).execute().data or [])
    return {str(row["material_id"]) for row in rows}


def mark_material_completed(user_id: int, category: str, material_id: str) -> bool:
    existing = (get_supabase_client().table("material_progress").select("material_id")
                .eq("user_id", user_id).eq("category", category.lower()).eq("material_id", material_id)
                .limit(1).execute().data or [])
    if existing:
        return False
    get_supabase_client().table("material_progress").insert({"user_id": user_id, "category": category.lower(), "material_id": material_id, "is_completed": True}).execute()
    return True


def get_chapter_progress(user_id: int, category: str) -> Dict[int, Dict[str, Any]]:
    rows = (get_supabase_client().table("chapter_progress").select("chapter_id,best_score,is_unlocked,is_completed")
            .eq("user_id", user_id).eq("category", category.lower()).execute().data or [])
    progress = {int(row["chapter_id"]): {"best_score": row["best_score"], "is_unlocked": bool(row["is_unlocked"]), "is_completed": bool(row["is_completed"])} for row in rows}
    progress.setdefault(1, {"best_score": 0, "is_unlocked": True, "is_completed": False})
    for chapter in (2, 3):
        progress.setdefault(chapter, {"best_score": 0, "is_unlocked": False, "is_completed": False})
    return progress
