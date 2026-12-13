import requests
import streamlit as st


def _cfg():
    s = st.secrets
    return s["NESAMATE_BASE_URL"].rstrip("/"), s["NESAMATE_POS_KEY"]


def verify_token(token: str):
    """Kembalikan dict (visitor_id, display_name) atau None kalau gagal."""
    base, key = _cfg()
    try:
        r = requests.post(
            f"{base}/api/pos/verify",
            headers={"x-pos-key": key},
            json={"token": token},
            timeout=10,
        )
        if r.status_code != 200:
            return None
        return r.json()
    except requests.RequestException:
        return None


def send_event(visitor_id, event_id, event_type, payload=None,
               score=None, duration_s=None):
    """Kirim event started/completed. Gagal kirim tidak membuat app error."""
    base, key = _cfg()
    body = {
        "visitor_id": visitor_id,
        "event_id": event_id,
        "event_type": event_type,
        "payload": payload or {},
    }
    if score is not None:
        body["score"] = score
    if duration_s is not None:
        body["duration_s"] = duration_s
    try:
        r = requests.post(
            f"{base}/api/pos/event",
            headers={"x-pos-key": key},
            json=body,
            timeout=10,
        )
        return r.json() if r.status_code == 200 else None
    except requests.RequestException:
        return None


def get_leaderboard(aggregate="sum", limit=50):
    """Kembalikan list peringkat, atau [] kalau gagal."""
    try:
        base, key = _cfg()
        r = requests.get(
            f"{base}/api/pos/leaderboard",
            headers={"x-pos-key": key},
            params={"aggregate": aggregate, "limit": limit},
            timeout=10,
        )
        if r.status_code != 200:
            return []
        return r.json().get("leaderboard", []) or []
    except Exception:
        return []