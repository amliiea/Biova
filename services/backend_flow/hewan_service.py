"""Identifikasi hewan: nama + kelompok + edukasi + status model 3D.

Alur (dua model):
1. model_jenis   -> nama hewan (Angsa, Ayam, Bebek, Iguana, Merak, Merpati,
                    Rusa, atau "Lainnya" untuk hewan di luar daftar).
2. model_kelompok -> kelompok biologis (Mamalia, Aves, Reptil, Amfibi,
                    Invertebrata). Dipakai untuk hewan yang namanya tidak
                    dikenali, supaya tetap dapat edukasi.

Hasil selalu berbentuk dict yang sama (lihat `proses`), tanpa login/database.
"""
from . import config
from .edukasi_service import KELOMPOK_PER_HEWAN, ambil_edukasi_lengkap
from .model3d_service import lokasi_model_hewan
from .model_service import ModelUnavailableError, model_jenis, model_kelompok


def _kosong(status, catatan):
    return {
        "status": status,
        "tingkat": None,
        "nama": None,
        "kelompok": None,
        "confidence": 0.0,
        "confidence_kelompok": 0.0,
        "edukasi": None,
        "model_3d": {"tersedia": False, "path": None},
        "reward": {"bintang": 0},
        "catatan": catatan,
    }


def _coba(model, gambar_bytes):
    """Jalankan model.

    Mengembalikan (hasil, error). Kalau file model belum ada -> (None, None).
    Kalau model/label bermasalah -> (None, pesan_error).
    """
    try:
        return model.prediksi(gambar_bytes), None
    except ModelUnavailableError:
        return None, None
    except Exception as e:
        return None, f"Model {model.nama} bermasalah: {e}"


def identifikasi_hewan(gambar_bytes, jenis=None, kelompok=None):
    """Identifikasi satu foto hewan.

    `jenis` dan `kelompok` boleh diisi model lain (untuk pengujian); bawaannya
    memakai model asli dari folder models/.
    """
    jenis = jenis or model_jenis
    kelompok = kelompok or model_kelompok

    hasil_jenis, err_jenis = _coba(jenis, gambar_bytes)
    hasil_kelompok, err_kelompok = _coba(kelompok, gambar_bytes)
    err_model = " | ".join(x for x in (err_jenis, err_kelompok) if x)

    if hasil_jenis is None and hasil_kelompok is None:
        return _kosong(
            "model_tidak_tersedia",
            (
                err_model
                or "Model hewan belum ada di folder models/ "
                "(model_jenis.keras dan model_hewan_ft.keras)."
            ),
        )

    nama, conf_nama = None, 0.0
    if hasil_jenis is not None:
        kelas, conf, _ = hasil_jenis
        if kelas != config.KELAS_LAINNYA and conf >= config.THRESHOLD_JENIS:
            nama, conf_nama = kelas, conf

    kel, conf_kel = None, 0.0
    if hasil_kelompok is not None:
        kelas_k, conf_k, _ = hasil_kelompok
        if conf_k >= config.THRESHOLD_KELOMPOK:
            kel, conf_kel = kelas_k, conf_k

    # Nama dan kelompok bertentangan (mis. nama=Rusa tapi kelompok=Aves).
    if nama is not None and kel is not None and KELOMPOK_PER_HEWAN.get(nama) != kel:
        if conf_nama < config.AMBANG_KONFLIK:
            nama = None  # ragu: pakai kelompok saja

    if nama is not None:
        kelompok_final = KELOMPOK_PER_HEWAN.get(nama)
        if kelompok_final is None:
            # Nama terdeteksi tapi belum ada di katalog edukasi.
            # Jangan error; fallback ke kelompok jika tersedia.
            if kel is not None:
                nama_asli = nama
                nama = None
                kelompok_final = kel
                tingkat, confidence = "kelompok", conf_kel
                catatan = (
                    f"Nama hewan '{nama_asli}' belum ada di katalog, jadi yang ditampilkan "
                    f"adalah informasi umum kelompok {kel}."
                )
            else:
                return _kosong(
                    "tidak_dikenali",
                    f"Nama hewan '{nama}' belum ada di katalog pembelajaran.",
                )
        else:
            tingkat, confidence = "nama", conf_nama
            catatan = ""
    elif kel is not None:
        kelompok_final = kel
        tingkat, confidence = "kelompok", conf_kel
        catatan = (
            "Nama hewan belum bisa dipastikan, jadi yang ditampilkan "
            f"adalah informasi umum kelompok {kel}."
        )
    else:
        hasil = _kosong(
            "tidak_dikenali",
            "Foto belum cukup jelas atau hewannya di luar jangkauan model.",
        )
        hasil["confidence"] = float(
            max(
                (hasil_jenis[1] if hasil_jenis else 0.0),
                (hasil_kelompok[1] if hasil_kelompok else 0.0),
            )
        )
        return hasil

    path_3d = lokasi_model_hewan(nama) if nama else None
    return {
        "status": "berhasil",
        "tingkat": tingkat,
        "nama": nama,
        "kelompok": kelompok_final,
        "confidence": float(confidence),
        "confidence_kelompok": float(conf_kel),
        "edukasi": ambil_edukasi_lengkap(nama, kelompok_final),
        "model_3d": {"tersedia": path_3d is not None, "path": path_3d},
        "reward": {"bintang": config.BINTANG_IDENTIFIKASI},
        "catatan": catatan,
    }
