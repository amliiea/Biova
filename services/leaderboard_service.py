"""Live leaderboard calculated from Supabase users and reward events."""

from typing import Any, Dict, List, Optional

import streamlit as st

from services.supabase_client import get_supabase_client


@st.cache_data(ttl=60, show_spinner=False)
def get_leaderboard(limit: Optional[int] = 50) -> List[Dict[str, Any]]:
    client = get_supabase_client()

    users = (
        client.table("users")
        .select("id,username,created_at,profile_photo_path")
        .execute().data or []
    )

    rewards = (
        client.table("reward_events")
        .select("user_id,stars_awarded")
        .execute().data or []
    )

    totals: Dict[int, int] = {}

    for reward in rewards:
        user_id = int(reward["user_id"])
        totals[user_id] = (
            totals.get(user_id, 0)
            + int(reward.get("stars_awarded") or 0)
        )

    users.sort(
        key=lambda user: (
            -totals.get(int(user["id"]), 0),
            user.get("created_at") or "",
            int(user["id"]),
        )
    )

    leaderboard = []

    for rank, user in enumerate(
        users[:limit] if limit is not None else users,
        start=1,
    ):
        stars = totals.get(int(user["id"]), 0)

        leaderboard.append({
            "rank": rank,
            "user_id": user["id"],
            "username": user["username"],
            "stars": stars,
            "profile_photo_path": user.get("profile_photo_path"),
        })

    return leaderboard


def get_user_rank(user_id: int) -> Optional[int]:
    for entry in get_leaderboard(limit=None):
        if int(entry["user_id"]) == int(user_id):
            return entry["rank"]

    return None