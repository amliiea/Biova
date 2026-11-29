import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest import mock

import numpy as np
from PIL import Image

from services import config, hewan_service, materi_service, model3d_service, stitching_service
from services.db_memori import DBMemori
from services.game_service import hitung_tier, tambah_bintang
from services.hewan_service import identifikasi_hewan
from services.image_service import siapkan_gambar
from services.leaderboard_service import ambil_leaderboard, posisi_user
from services.model_service import ModelKlasifikasi, ModelUnavailableError
from services.quiz_service import kirim_jawaban_bab, nilai_jawaban
from services.tumbuhan_service import identifikasi_tumbuhan
from services.upload_service import proses_upload


def foto(warna=(120, 80, 40), ukuran=(300, 200), seed=None):
    if seed is None:
        img = Image.new("RGB", ukuran, warna)
    else:
        rng = np.random.default_rng(seed)
        img = Image.fromarray(rng.integers(0, 255, (ukuran[1], ukuran[0], 3), dtype=np.uint8))
    buf = BytesIO()
    img.save(buf, "JPEG")
    return buf.getvalue()


class ModelStub:
    """Model buatan untuk menguji logika (bukan untuk pengguna)."""

    def __init__(self, hasil=None, tidak_ada=False):
        self.hasil, self.tidak_ada = hasil, tidak_ada

    def prediksi(self, _bytes):
        if self.tidak_ada:
            raise ModelUnavailableError("tidak ada")
        kelas, conf = self.hasil
        return kelas, conf, {kelas: conf}


class TestGambar(unittest.TestCase):
    def test_bentuk_dan_tipe(self):
        arr = siapkan_gambar(foto())
        self.assertEqual(arr.shape, (1, 224, 224, 3))
        self.assertEqual(arr.dtype, np.float32)

    def test_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            siapkan_gambar(b"")


class TestModelKlasifikasi(unittest.TestCase):
    def test_file_tidak_ada(self):
        m = ModelKlasifikasi("x", Path("/tidak/ada.keras"), Path("/tidak/ada.json"))
        self.assertFalse(m.tersedia())
        with self.assertRaises(ModelUnavailableError):
            m.prediksi(foto())

    def test_prediksi_dengan_model_palsu_keras(self):
        with tempfile.TemporaryDirectory() as d:
            mp, lp = Path(d, "m.keras"), Path(d, "l.json")
            mp.write_bytes(b"x")
            lp.write_text('["A","B"]')

            class K:
                def predict(self, x, verbose=0):
                    self.bentuk = x.shape
                    return np.array([[0.2, 0.8]])

            k = K()
            m = ModelKlasifikasi("x", mp, lp, pemuat=lambda p: k)
            kelas, conf, semua = m.prediksi(foto())
            self.assertEqual((kelas, conf), ("B", 0.8))
            self.assertEqual(k.bentuk, (1, 224, 224, 3))

    def test_jumlah_label_tidak_cocok(self):
        with tempfile.TemporaryDirectory() as d:
            mp, lp = Path(d, "m.keras"), Path(d, "l.json")
            mp.write_bytes(b"x")
            lp.write_text('["A","B","C"]')

            class K:
                def predict(self, x, verbose=0):
                    return np.array([[0.5, 0.5]])

            with self.assertRaises(ValueError):
                ModelKlasifikasi("x", mp, lp, pemuat=lambda p: K()).prediksi(foto())


class TestHewan(unittest.TestCase):
    def test_nama_dikenali_dengan_3d_tersedia(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "merak.glb").write_bytes(b"glb")
            with mock.patch.object(model3d_service, "ASSET_DIR", Path(d)), \
                 mock.patch.object(model3d_service, "PROJECT_DIR", Path(d)):
                h = identifikasi_hewan(foto(), ModelStub(("Merak", 0.95)), ModelStub(("Aves", 0.9)))
        self.assertEqual(h["status"], "berhasil")
        self.assertEqual((h["nama"], h["kelompok"], h["tingkat"]), ("Merak", "Aves", "nama"))
        self.assertTrue(h["model_3d"]["tersedia"])
        self.assertIsNotNone(h["edukasi"]["khusus"])

    def test_nama_dikenali_tanpa_file_3d(self):
        with tempfile.TemporaryDirectory() as d:
            with mock.patch.object(model3d_service, "ASSET_DIR", Path(d)):
                h = identifikasi_hewan(foto(), ModelStub(("Rusa", 0.9)), ModelStub(("Mamalia", 0.9)))
        self.assertEqual(h["nama"], "Rusa")
        self.assertFalse(h["model_3d"]["tersedia"])
        self.assertIsNotNone(h["edukasi"])

    def test_hewan_lain_tetap_dapat_edukasi_kelompok(self):
        h = identifikasi_hewan(foto(), ModelStub(("Lainnya", 0.9)), ModelStub(("Mamalia", 0.88)))
        self.assertEqual(h["status"], "berhasil")
        self.assertEqual((h["nama"], h["kelompok"], h["tingkat"]), (None, "Mamalia", "kelompok"))
        self.assertIsNone(h["edukasi"]["khusus"])
        self.assertFalse(h["model_3d"]["tersedia"])

    def test_konflik_nama_dan_kelompok(self):
        h = identifikasi_hewan(foto(), ModelStub(("Rusa", 0.75)), ModelStub(("Aves", 0.9)))
        self.assertIsNone(h["nama"])
        self.assertEqual(h["kelompok"], "Aves")

    def test_tidak_yakin(self):
        h = identifikasi_hewan(foto(), ModelStub(("Ayam", 0.4)), ModelStub(("Aves", 0.3)))
        self.assertEqual(h["status"], "tidak_dikenali")
        self.assertIsNone(h["edukasi"])

    def test_model_kelompok_hilang_nama_tetap_jalan(self):
        h = identifikasi_hewan(foto(), ModelStub(("Bebek", 0.9)), ModelStub(tidak_ada=True))
        self.assertEqual(h["nama"], "Bebek")

    def test_semua_model_hilang(self):
        h = identifikasi_hewan(foto(), ModelStub(tidak_ada=True), ModelStub(tidak_ada=True))
        self.assertEqual(h["status"], "model_tidak_tersedia")

    def test_kunci_hasil_stabil(self):
        h = identifikasi_hewan(foto(), ModelStub(("Ayam", 0.9)), ModelStub(("Aves", 0.9)))
        for k in ("status", "nama", "kelompok", "confidence", "edukasi", "model_3d", "reward"):
            self.assertIn(k, h)


class TestTumbuhan(unittest.TestCase):
    def test_model_belum_ada(self):
        self.assertEqual(identifikasi_tumbuhan(foto(), ModelStub(tidak_ada=True))["status"], "model_tidak_tersedia")

    def test_berhasil(self):
        h = identifikasi_tumbuhan(foto(), ModelStub(("Monokotil", 0.9)))
        self.assertEqual(h["status"], "berhasil")
        self.assertIn("padi", h["edukasi"]["contoh"])

    def test_rendah(self):
        self.assertEqual(identifikasi_tumbuhan(foto(), ModelStub(("Dikotil", 0.3)))["status"], "tidak_dikenali")


class TestStitching(unittest.TestCase):
    def test_kurang_foto(self):
        self.assertEqual(stitching_service.gabungkan_foto([foto()])["status"], "gagal")

    def test_foto_polos_gagal_dengan_pesan(self):
        h = stitching_service.gabungkan_foto([foto(), foto()])
        self.assertEqual(h["status"], "gagal")
        self.assertTrue(h["catatan"])

    def test_foto_rusak(self):
        self.assertEqual(stitching_service.gabungkan_foto([b"x", b"y"])["status"], "gagal")


class TestMateriKuis(unittest.TestCase):
    def test_konten_valid(self):
        self.assertEqual(materi_service.validasi_konten("hewan"), [])
        self.assertGreaterEqual(len(materi_service.daftar_bab("hewan")), 1)

    def test_soal_tanpa_kunci(self):
        for s in materi_service.ambil_soal("hewan", 1):
            self.assertNotIn("jawaban", s)

    def test_nilai_semua_benar(self):
        kunci = {s["id"]: s["jawaban"] for s in materi_service.ambil_soal("hewan", 1, True)}
        n = nilai_jawaban("hewan", 1, kunci)
        self.assertTrue(n["lulus"] and n["sempurna"])
        self.assertEqual(n["bintang_soal"], 5)

    def test_nilai_semua_salah(self):
        n = nilai_jawaban("hewan", 1, {})
        self.assertFalse(n["lulus"])
        self.assertEqual(n["bintang_soal"], 0)

    def test_bab_tidak_ada(self):
        with self.assertRaises(ValueError):
            nilai_jawaban("hewan", 99, {})

    def test_kuis_db_bintang_tidak_ganda(self):
        db = DBMemori(); db.tambah_profil("u", "a")
        kunci = {s["id"]: s["jawaban"] for s in materi_service.ambil_soal("hewan", 1, True)}
        r1 = kirim_jawaban_bab(db, "u", "hewan", 1, kunci)
        r2 = kirim_jawaban_bab(db, "u", "hewan", 1, kunci)
        self.assertEqual(r1["bintang_didapat"], 5 + 3)
        self.assertEqual(r2["bintang_didapat"], 0)

    def test_bab_terkunci(self):
        db = DBMemori(); db.tambah_profil("u", "a")
        self.assertIn("error", kirim_jawaban_bab(db, "u", "hewan", 2, {}))


class TestGameLeaderboardUpload(unittest.TestCase):
    def test_tier(self):
        self.assertEqual(hitung_tier(0, 0), "Bronze")
        self.assertEqual(hitung_tier(20, 0), "Silver")
        self.assertEqual(hitung_tier(60, 0), "Gold")
        self.assertEqual(hitung_tier(100, 19), "Gold")
        self.assertEqual(hitung_tier(100, 20), "Platinum")

    def test_leaderboard(self):
        db = DBMemori()
        for i, (n, b) in enumerate([("a", 5), ("b", 30), ("c", 10)]):
            db.tambah_profil(i, n); tambah_bintang(db, i, b)
        lb = ambil_leaderboard(db)
        self.assertEqual([x["username"] for x in lb], ["b", "c", "a"])
        self.assertEqual(set(lb[0]), {"username", "total_bintang", "tier"})
        self.assertEqual(posisi_user(db, "a"), 3)

    def test_upload_valid_lalu_duplikat(self):
        db = DBMemori(); db.tambah_profil("u", "a")
        h = identifikasi_hewan(foto(seed=1), ModelStub(("Ayam", 0.9)), ModelStub(("Aves", 0.9)))
        data = foto(seed=1)
        r1 = proses_upload(db, "u", "hewan", data, hasil=h)
        r2 = proses_upload(db, "u", "hewan", data, hasil=h)
        self.assertEqual((r1["status_upload"], r1["bintang"]), ("valid", 1))
        self.assertEqual(r2["status_upload"], "duplikat")
        riwayat = db.tabel["riwayat_upload"]
        self.assertEqual(len(riwayat), 1)
        self.assertTrue(all(not isinstance(v, (bytes, bytearray)) for v in riwayat[0].values()))

    def test_upload_tidak_dikenali_tanpa_bintang(self):
        db = DBMemori(); db.tambah_profil("u", "a")
        h = identifikasi_hewan(foto(), ModelStub(("Ayam", 0.2)), ModelStub(("Aves", 0.2)))
        self.assertEqual(proses_upload(db, "u", "hewan", foto(), hasil=h)["status_upload"], "tidak_dikenali")
        self.assertEqual(db.tabel["profiles"][0]["total_bintang"], 0)


if __name__ == "__main__":
    unittest.main()
