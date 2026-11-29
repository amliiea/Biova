"""Uji backend lewat terminal, TANPA login dan database.

Contoh:
  python uji_backend.py hewan foto.jpg
  python uji_backend.py tumbuhan daun.jpg
  python uji_backend.py stitching a.jpg b.jpg c.jpg   (hasil: panorama.jpg)
  python uji_backend.py materi hewan 1
  python uji_backend.py kuis hewan 1                  (menjawab semua dengan benar)
  python uji_backend.py game                          (bintang, tier, leaderboard)
"""
import json
import sys
from pathlib import Path

from services import materi_service
from services.db_memori import DBMemori
from services.game_service import hitung_tier, tambah_bintang
from services.hewan_service import identifikasi_hewan
from services.leaderboard_service import ambil_leaderboard, posisi_user
from services.quiz_service import kirim_jawaban_bab
from services.stitching_service import gabungkan_foto
from services.tumbuhan_service import identifikasi_tumbuhan


def cetak(data):
    print(json.dumps(data, indent=2, ensure_ascii=False))


def baca(path):
    return Path(path).read_bytes()


def main(argv):
    if not argv:
        print(__doc__)
        return 1
    perintah, arg = argv[0], argv[1:]

    if perintah == "hewan" and arg:
        cetak(identifikasi_hewan(baca(arg[0])))
    elif perintah == "tumbuhan" and arg:
        cetak(identifikasi_tumbuhan(baca(arg[0])))
    elif perintah == "stitching" and len(arg) >= 2:
        hasil = gabungkan_foto([baca(p) for p in arg])
        if hasil["hasil_jpeg"]:
            Path("panorama.jpg").write_bytes(hasil.pop("hasil_jpeg"))
            print("Tersimpan: panorama.jpg")
        cetak({k: v for k, v in hasil.items() if k != "hasil_jpeg"})
    elif perintah == "materi" and arg:
        kategori = arg[0]
        if len(arg) > 1:
            cetak(materi_service.ambil_materi(kategori, int(arg[1])))
        else:
            cetak(materi_service.daftar_bab(kategori))
    elif perintah == "kuis" and len(arg) >= 2:
        kategori, bab = arg[0], int(arg[1])
        db = DBMemori()
        db.tambah_profil("u1", "tes")
        kunci = {s["id"]: s["jawaban"] for s in materi_service.ambil_soal(kategori, bab, True)}
        cetak(kirim_jawaban_bab(db, "u1", kategori, bab, kunci))
    elif perintah == "game":
        db = DBMemori()
        for i, (nama, b) in enumerate([("ani", 5), ("budi", 25), ("citra", 70)]):
            db.tambah_profil(f"u{i}", nama)
            tambah_bintang(db, f"u{i}", b)
        cetak({"leaderboard": ambil_leaderboard(db), "posisi_ani": posisi_user(db, "ani"),
               "tier_100_bintang_20_upload": hitung_tier(100, 20)})
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
