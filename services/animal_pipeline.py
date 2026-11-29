"""Nama lama untuk kompatibilitas. Logika sebenarnya ada di hewan_service."""
from services.hewan_service import identifikasi_hewan


def proses_identifikasi_hewan(gambar_bytes):
    return identifikasi_hewan(gambar_bytes)
