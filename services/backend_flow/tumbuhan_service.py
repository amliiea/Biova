"""Identifikasi tumbuhan. Memakai model_tumbuhan.keras bila sudah ada.

Kalau file model belum ada, hasilnya status "model_tidak_tersedia"
(bukan tebakan acak).
"""
from . import config
from .edukasi_service import ambil_edukasi_tumbuhan
from .model_service import ModelUnavailableError, model_tumbuhan


def identifikasi_tumbuhan(gambar_bytes, model=None):
    model = model or model_tumbuhan
    dasar = {
        "status": None, "nama": None, "confidence": 0.0, "edukasi": None,
        "reward": {"bintang": 0}, "catatan": "",
    }
    try:
        kelas, conf, _ = model.prediksi(gambar_bytes)
    except ModelUnavailableError as e:
        return {**dasar, "status": "model_tidak_tersedia", "catatan": str(e)}
    except Exception as e:
        return {
            **dasar,
            "status": "model_tidak_tersedia",
            "catatan": f"Model tumbuhan bermasalah: {e}",
        }

    if conf < config.THRESHOLD_TUMBUHAN:
        return {**dasar, "status": "tidak_dikenali", "confidence": float(conf),
                "catatan": "Foto belum cukup jelas."}

    return {
        **dasar, "status": "berhasil", "nama": kelas, "confidence": float(conf),
        "edukasi": ambil_edukasi_tumbuhan(kelas),
        "reward": {"bintang": config.BINTANG_IDENTIFIKASI},
    }
