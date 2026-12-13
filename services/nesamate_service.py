import os
import uuid
import requests
import streamlit as st


# Konfigurasi NesaMate
NESAMATE_BASE_URL = "https://nesamate.vercel.app"
NESAMATE_POST_ID = 2


def _get_api_key():
    """
    Mengambil API key dari Streamlit Secrets
    atau environment variable.
    """
    try:
        api_key = st.secrets["NESAMATE_POS_KEY"]
    except (KeyError, FileNotFoundError):
        api_key = os.getenv("NESAMATE_POS_KEY")

    if not api_key:
        raise ValueError(
            "NESAMATE_POS_KEY belum dikonfigurasi."
        )

    return api_key


def _get_headers():
    return {
        "x-pos-key": _get_api_key(),
        "Content-Type": "application/json",
    }


def verify_nesamate_token(token):
    """
    Memverifikasi JWT yang dikirim NesaMate.
    Mengembalikan data visitor jika token valid.
    """
    if not token:
        return None

    url = f"{NESAMATE_BASE_URL}/api/pos/verify"

    payload = {
        "token": token
    }

    try:
        response = requests.post(
            url,
            headers=_get_headers(),
            json=payload,
            timeout=15,
        )

        response.raise_for_status()
        result = response.json()

        if not result.get("valid"):
            return None

        # Pastikan token memang ditujukan untuk POS 2
        if result.get("post_id") != NESAMATE_POST_ID:
            return None

        return {
            "visitor_id": result.get("visitor_id"),
            "post_id": result.get("post_id"),
            "display_name": result.get("display_name"),
            "email": result.get("email"),
        }

    except requests.RequestException as error:
        print(f"Gagal verifikasi token NesaMate: {error}")
        return None

    except (ValueError, TypeError) as error:
        print(f"Respons verifikasi NesaMate tidak valid: {error}")
        return None


def generate_event_id(event_type):
    """
    Membuat ID unik untuk setiap event.
    Simpan hasilnya di session_state agar tidak berubah
    ketika event yang sama dikirim ulang.
    """
    return f"biova-{event_type}-{uuid.uuid4().hex}"


def send_nesamate_event(
    visitor_id,
    event_type,
    event_id,
    score=None,
    duration_s=None,
    payload=None,
):
    """
    Mengirim event ke NesaMate.

    event_type:
    - started
    - completed
    """

    if event_type not in ("started", "completed"):
        raise ValueError("Jenis event tidak dikenali.")

    url = f"{NESAMATE_BASE_URL}/api/pos/event"

    payload = {
        "visitor_id": visitor_id,
        "event_id": event_id,
        "event_type": event_type,
        "score": score,
        "duration_s": duration_s,
        "payload": {
            "source": "streamlit",
            **(payload or {}),
        },
    }

    try:
        response = requests.post(
            url,
            headers=_get_headers(),
            json=payload,
            timeout=15,
        )

        response.raise_for_status()

        try:
            return response.json()
        except ValueError:
            return {
                "success": True,
                "message": "Event berhasil dikirim."
            }

    except requests.RequestException as error:
        print(f"Gagal mengirim event NesaMate: {error}")
        return None