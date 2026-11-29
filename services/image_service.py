"""Menyiapkan foto agar siap dibaca model.

Langkah: luruskan arah foto HP (EXIF), potong bagian tengah dengan proporsi
benar, ubah ke 224 x 224, jadikan array angka.

PENTING: jangan panggil preprocess_input di tempat lain. Normalisasi sudah
ada di dalam model yang dilatih di Colab.
"""
from io import BytesIO

import numpy as np
from PIL import Image, ImageOps

UKURAN_GAMBAR = (224, 224)


def buka_gambar(gambar_bytes):
    """Buka foto dari bytes, luruskan arahnya, kembalikan gambar RGB (PIL)."""
    if not isinstance(gambar_bytes, (bytes, bytearray, memoryview)) or not gambar_bytes:
        raise ValueError("Berkas gambar kosong atau tidak valid.")

    with Image.open(BytesIO(bytes(gambar_bytes))) as sumber:
        return ImageOps.exif_transpose(sumber).convert("RGB")


def siapkan_gambar(gambar_bytes):
    """Foto -> array float32 berbentuk (1, 224, 224, 3)."""
    gambar = buka_gambar(gambar_bytes)
    gambar = ImageOps.fit(gambar, UKURAN_GAMBAR, method=Image.Resampling.LANCZOS)
    return np.asarray(gambar, dtype=np.float32)[np.newaxis, ...]
