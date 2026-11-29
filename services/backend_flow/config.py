"""Pengaturan terpusat: lokasi file dan ambang batas keyakinan.

Semua service membaca nilai dari sini, jadi kalau mau mengubah ambang batas
atau nama file model, cukup ubah di satu tempat.
"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
MODELS_DIR = BASE_DIR / "models" / "backend_flow"
CONTENT_DIR = BASE_DIR / "content"
ASSET_3D_DIR = MODELS_DIR / "3d"

# --- Model hewan tahap 1: kelompok (Mamalia, Aves, Reptil, Amfibi, Invertebrata)
MODEL_KELOMPOK_PATH = MODELS_DIR / "model_hewan_ft.keras"
LABEL_KELOMPOK_PATH = MODELS_DIR / "label_kelompok.json"
LABEL_KELOMPOK_DEFAULT = ["Amfibi", "Aves", "Invertebrata", "Mamalia", "Reptil"]

# --- Model hewan tahap 2: nama hewan (Angsa, Ayam, Bebek, Iguana, Lainnya, ...)
MODEL_JENIS_PATH = MODELS_DIR / "model_jenis.keras"
LABEL_JENIS_PATH = MODELS_DIR / "label_jenis.json"
KELAS_LAINNYA = "Lainnya"

# --- Model tumbuhan (belum dilatih; service sudah siap menunggu file ini)
MODEL_TUMBUHAN_PATH = MODELS_DIR / "model_tumbuhan.keras"
LABEL_TUMBUHAN_PATH = MODELS_DIR / "label_tumbuhan.json"
LABEL_TUMBUHAN_DEFAULT = ["Dikotil", "Monokotil"]

# --- Ambang batas keyakinan (0 sampai 1)
THRESHOLD_KELOMPOK = 0.6   # minimal agar kelompok dianggap dikenali
THRESHOLD_JENIS = 0.5      # minimal agar nama hewan ditampilkan
THRESHOLD_TUMBUHAN = 0.6
# Jika nama hewan dan kelompok saling bertentangan, nama hewan hanya dipakai
# kalau keyakinannya sangat tinggi.
AMBANG_KONFLIK = 0.85

# --- Gamifikasi
BINTANG_IDENTIFIKASI = 1
