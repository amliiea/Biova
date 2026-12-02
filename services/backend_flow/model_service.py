"""Pembungkus model AI (Keras) yang dipakai semua fitur.

Satu kelas, ModelKlasifikasi, dipakai untuk tiga model:
- model kelompok hewan (Mamalia, Aves, dst)
- model nama hewan (model_jenis.keras + label_jenis.json)
- model tumbuhan

Model baru dimuat saat pertama dipakai (lazy), jadi tes tanpa TensorFlow
tetap bisa jalan. Tidak ada prediksi acak atau data simulasi di sini: kalau
file model tidak ada, yang keluar adalah ModelUnavailableError.
"""
import json

import numpy as np

from . import config
from .image_service import siapkan_gambar


class ModelUnavailableError(RuntimeError):
    """File model atau label belum tersedia."""


def _pemuat_keras(path):
    import tensorflow as tf

    # Cache model objects across Streamlit reruns.
    # Keep this import inside the loader so unit tests without Streamlit can still run.
    try:
        import streamlit as st
    except Exception:
        return tf.keras.models.load_model(str(path), compile=False)

    @st.cache_resource(show_spinner=False)
    def _load_cached(path_str: str, mtime_ns: int | None):
        return tf.keras.models.load_model(path_str, compile=False)

    mtime_ns = None
    try:
        mtime_ns = path.stat().st_mtime_ns
    except OSError:
        mtime_ns = None

    return _load_cached(str(path), mtime_ns)


class ModelKlasifikasi:
    def __init__(self, nama, path_model, path_label, label_default=None, pemuat=None):
        self.nama = nama
        self.path_model = path_model
        self.path_label = path_label
        self.label_default = label_default
        self._pemuat = pemuat or _pemuat_keras
        self._model = None
        self._label = None
        self._model_mtime_ns = None
        self._label_mtime_ns = None

    def _mtime_ns(self, path):
        try:
            return path.stat().st_mtime_ns
        except OSError:
            return None

    # --- ketersediaan -----------------------------------------------------
    def tersedia(self):
        if self._model is not None:
            return True
        return self.path_model.is_file()

    def muat_label(self):
        # Kalau file label berubah (mis. user mengganti label_jenis.json),
        # reload supaya hasil langsung mengikuti tanpa perlu restart.
        if self._label is not None and self.path_label.is_file():
            mtime_ns = self._mtime_ns(self.path_label)
            if mtime_ns is not None and mtime_ns == self._label_mtime_ns:
                return self._label
            self._label = None
            self._label_mtime_ns = None

        if self._label is not None:
            return self._label

        if self.path_label.is_file():
            with self.path_label.open("r", encoding="utf-8") as f:
                label = json.load(f)
            self._label_mtime_ns = self._mtime_ns(self.path_label)
        elif self.label_default is not None:
            label = list(self.label_default)
        else:
            raise ModelUnavailableError(
                f"Daftar label {self.nama} tidak ditemukan: {self.path_label}"
            )

        if not isinstance(label, list) or not label or not all(
            isinstance(x, str) and x.strip() for x in label
        ):
            raise ValueError(f"Label {self.nama} harus berupa daftar nama kelas.")
        self._label = label
        return label

    def muat_model(self):
        # Sama seperti label: kalau file model berubah, reload.
        if self._model is not None and self.path_model.is_file():
            mtime_ns = self._mtime_ns(self.path_model)
            if mtime_ns is not None and mtime_ns == self._model_mtime_ns:
                return self._model
            self._model = None
            self._model_mtime_ns = None

        if self._model is None:
            if not self.path_model.is_file():
                raise ModelUnavailableError(
                    f"Model {self.nama} tidak ditemukan: {self.path_model}"
                )
            self._model = self._pemuat(self.path_model)
            self._model_mtime_ns = self._mtime_ns(self.path_model)
        return self._model

    # --- prediksi ---------------------------------------------------------
    def peluang(self, gambar_bytes):
        """Kembalikan dict {nama_kelas: peluang} untuk satu foto."""
        label = self.muat_label()
        model = self.muat_model()
        keluaran = np.asarray(model.predict(siapkan_gambar(gambar_bytes), verbose=0))
        nilai = keluaran.reshape(-1).astype(float)

        # Keras binary classifier (sigmoid) sering hanya mengeluarkan 1 nilai.
        # Kalau label berjumlah 2, kita konversi menjadi dua peluang.
        if nilai.size == 1 and len(label) == 2:
            p_pos = float(nilai[0])
            # jaga-jaga kalau model mengeluarkan nilai di luar [0,1]
            if p_pos < 0.0:
                p_pos = 0.0
            elif p_pos > 1.0:
                p_pos = 1.0
            return {label[0]: 1.0 - p_pos, label[1]: p_pos}

        if nilai.size != len(label):
            raise ValueError(
                f"Model {self.nama} menghasilkan {nilai.size} nilai, "
                f"tetapi label ada {len(label)}."
            )
        return dict(zip(label, nilai.tolist()))

    def prediksi(self, gambar_bytes):
        """Kembalikan (kelas_teratas, confidence, semua_peluang)."""
        semua = self.peluang(gambar_bytes)
        kelas = max(semua, key=semua.get)
        return kelas, float(semua[kelas]), semua


# Model bawaan project (dibuat sekali, dimuat saat dipakai).
model_kelompok = ModelKlasifikasi(
    "kelompok hewan",
    config.MODEL_KELOMPOK_PATH,
    config.LABEL_KELOMPOK_PATH,
    label_default=config.LABEL_KELOMPOK_DEFAULT,
)
model_jenis = ModelKlasifikasi(
    "nama hewan", config.MODEL_JENIS_PATH, config.LABEL_JENIS_PATH
)
model_tumbuhan = ModelKlasifikasi(
    "tumbuhan",
    config.MODEL_TUMBUHAN_PATH,
    config.LABEL_TUMBUHAN_PATH,
    label_default=config.LABEL_TUMBUHAN_DEFAULT,
)
