"""Live leaderboard calculated from Supabase users and reward events."""

from typing import Any, Dict, List, Optional

import streamlit as st

from services.game_service import calculate_tier
from services.supabase_client import get_supabase_client


@st.cache_data(ttl=60, show_spinner=False)
def get_leaderboard(limit: Optional[int] = 50) -> List[Dict[str, Any]]:
    client = get_supabase_client()
    users = client.table("users").select("id,username,created_at,profile_photo_path").execute().data or []
    rewards = client.table("reward_events").select("user_id,reward_type,stars_awarded").execute().data or []
    totals: Dict[int, Dict[str, int]] = {}
    for reward in rewards:
        user_id = int(reward["user_id"])
        entry = totals.setdefault(user_id, {"stars": 0, "uploads": 0})
        entry["stars"] += int(reward.get("stars_awarded") or 0)
        entry["uploads"] += reward.get("reward_type") == "upload"

    users.sort(key=lambda user: (-totals.get(int(user["id"]), {}).get("stars", 0), user.get("created_at") or "", int(user["id"])))
    leaderboard = []
    for rank, user in enumerate(users[:limit] if limit is not None else users, start=1):
        stats = totals.get(int(user["id"]), {"stars": 0, "uploads": 0})
        tier = calculate_tier(stats["stars"], stats["uploads"])
        leaderboard.append({"rank": rank, "user_id": user["id"], "username": user["username"], "stars": stats["stars"],
                            "tier": tier["name"], "tier_icon": tier["icon"],
                            "profile_photo_path": user.get("profile_photo_path")})
    return leaderboard


def get_user_rank(user_id: int) -> Optional[int]:
    for entry in get_leaderboard(limit=None):
        if int(entry["user_id"]) == int(user_id):
            return entry["rank"]
    return None
