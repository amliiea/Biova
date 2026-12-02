"""Supabase-backed authentication and local profile identity helpers."""

import hashlib
import hmac
import os
import re
from typing import Any, Dict, Optional, Tuple

from services.supabase_client import get_supabase_client


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100000)
    return f"{salt.hex()}:{key.hex()}"


def verify_password(stored_hash: str, password_attempt: str) -> bool:
    try:
        salt_hex, key_hex = stored_hash.split(":")
        expected_key = bytes.fromhex(key_hex)
        new_key = hashlib.pbkdf2_hmac("sha256", password_attempt.encode("utf-8"), bytes.fromhex(salt_hex), 100000)
        return hmac.compare_digest(expected_key, new_key)
    except Exception:
        return False


def validate_email(email: str) -> bool:
    return bool(re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email.strip()))


def _first(table: str, **filters: Any) -> Optional[Dict[str, Any]]:
    query = get_supabase_client().table(table).select("*")
    for column, value in filters.items():
        query = query.eq(column, value)
    rows = query.limit(1).execute().data or []
    return rows[0] if rows else None


def _stars(user_id: int) -> int:
    rows = get_supabase_client().table("reward_events").select("stars_awarded").eq("user_id", user_id).execute().data or []
    return sum(int(row.get("stars_awarded") or 0) for row in rows)


def _user_payload(row: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
        "created_at": row.get("created_at"),
        "stars": _stars(row["id"]),
        "language": row.get("language") or "id",
        "auth_provider": row.get("auth_provider") or "local",
    }


def register_user(username: str, email: str, password: str) -> Tuple[bool, str]:
    username = username.strip()
    email = email.strip().lower()
    if len(username) < 3:
        return False, "Nama pengguna minimal 3 karakter."
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Nama pengguna hanya boleh mengandung huruf, angka, dan garis bawah (_)."
    if not validate_email(email):
        return False, "Format email tidak valid."
    if len(password) < 6:
        return False, "Kata sandi minimal 6 karakter."

    try:
        client = get_supabase_client()
        if _first("users", username=username):
            return False, "Nama pengguna sudah terdaftar. Silakan pilih nama lain."
        if _first("users", email=email):
            return False, "Email sudah terdaftar. Silakan gunakan email lain."
        client.table("users").insert({
            "username": username,
            "email": email,
            "password_hash": hash_password(password),
            "auth_provider": "local",
        }).execute()
        return True, "Pendaftaran berhasil! Silakan masuk dengan akun barumu."
    except Exception as exc:
        return False, f"Terjadi kesalahan saat mendaftar: {exc}"


def authenticate_user(username: str, password: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    username = username.strip()
    if not username or not password:
        return False, None, "Nama pengguna dan kata sandi wajib diisi."
    try:
        row = _first("users", username=username)
        if not row:
            return False, None, "Nama pengguna tidak ditemukan."
        if not verify_password(row.get("password_hash") or "", password):
            return False, None, "Kata sandi salah. Silakan coba lagi."
        return True, _user_payload(row), "Login berhasil!"
    except Exception as exc:
        return False, None, f"Terjadi kesalahan saat login: {exc}"


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    try:
        row = _first("users", id=int(user_id))
        return _user_payload(row) if row else None
    except Exception:
        return None


def get_or_create_oauth_user(provider: str, provider_subject: str, email: str, display_name: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    provider_subject = (provider_subject or "").strip()
    email = (email or "").strip().lower()
    display_name = (display_name or "").strip()
    if not provider_subject:
        return False, None, "Identitas Google tidak memiliki subject ID yang stabil."
    try:
        client = get_supabase_client()
        row = _first("users", auth_provider=provider, provider_subject=provider_subject)
        if not row:
            base = re.sub(r"[^a-zA-Z0-9_]", "_", display_name or email.split("@")[0])
            username = (base or "biova_user")[:28]
            candidate = username
            suffix = 1
            while _first("users", username=candidate):
                candidate = f"{username[:24]}_{suffix}"
                suffix += 1
            if email and _first("users", email=email):
                return False, None, "Email Google ini belum ditautkan. Masuk dengan akun lokal atau hubungkan melalui profil."
            inserted = client.table("users").insert({
                "username": candidate,
                "email": email or f"{provider_subject}@provider.local",
                "password_hash": hash_password(os.urandom(16).hex()),
                "auth_provider": provider,
                "provider_subject": provider_subject,
            }).execute().data or []
            row = inserted[0] if inserted else _first("users", username=candidate)
        return True, _user_payload(row), "Login Google berhasil!"
    except Exception as exc:
        return False, None, f"Terjadi kesalahan saat memproses login Google: {exc}"
def get_or_create_nesamate_user(
    visitor_id: int,
    email: str,
    display_name: str,
) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """
    Menghubungkan identitas visitor NesaMate dengan akun BIOVA.
    Jika email sudah ada, gunakan akun BIOVA tersebut.
    Jika belum ada, buat akun baru.
    """

    visitor_id = str(visitor_id or "").strip()
    email = (email or "").strip().lower()
    display_name = (display_name or "").strip()

    if not visitor_id:
        return False, None, "Visitor ID NesaMate tidak valid."

    if not validate_email(email):
        return False, None, "Email dari NesaMate tidak valid."

    try:
        client = get_supabase_client()

        # 1. Cari akun NesaMate yang sudah pernah terhubung
        row = _first(
            "users",
            auth_provider="nesamate",
            provider_subject=visitor_id,
        )

        # 2. Jika belum ditemukan, cocokkan berdasarkan email
        if not row:
            row = _first("users", email=email)

        # 3. Jika akun sudah ada, gunakan akun tersebut
        if row:
            return (
                True,
                _user_payload(row),
                "Akun BIOVA berhasil dihubungkan dengan NesaMate.",
            )

        # 4. Jika belum ada, buat akun BIOVA baru
        base = re.sub(
            r"[^a-zA-Z0-9_]",
            "_",
            display_name or email.split("@")[0],
        )

        username = (base or "nesamate_user")[:28]
        candidate = username
        suffix = 1

        while _first("users", username=candidate):
            candidate = f"{username[:24]}_{suffix}"
            suffix += 1

        inserted = client.table("users").insert({
            "username": candidate,
            "email": email,
            "password_hash": None,
            "auth_provider": "nesamate",
            "provider_subject": visitor_id,
        }).execute().data or []

        row = inserted[0] if inserted else _first("users", email=email)

        if not row:
            return False, None, "Gagal membuat akun BIOVA dari NesaMate."

        return (
            True,
            _user_payload(row),
            "Akun BIOVA berhasil dibuat melalui NesaMate.",
        )

    except Exception as exc:
        return (
            False,
            None,
            f"Gagal menghubungkan akun NesaMate: {exc}",
        )