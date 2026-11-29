"""Database tiruan di memori yang meniru bagian kecil dari klien Supabase.

Dipakai HANYA untuk menguji backend tanpa internet/login (uji_backend.py dan
tests/). Bukan data simulasi untuk pengguna: data hilang saat program selesai.
"""


class _Hasil:
    def __init__(self, data, count=None):
        self.data, self.count = data, count


class _Query:
    def __init__(self, db, nama):
        self.db, self.nama = db, nama
        self.aksi, self.payload = "select", None
        self.filter, self.urut, self.batas = [], [], None
        self.tunggal, self.hitung, self.kolom = False, False, None

    def select(self, kolom="*", count=None, **_k):
        self.aksi, self.hitung = "select", count == "exact"
        self.kolom = None if kolom.strip() == "*" else [k.strip() for k in kolom.split(",")]
        return self

    def insert(self, data):
        self.aksi, self.payload = "insert", data
        return self

    def upsert(self, data):
        self.aksi, self.payload = "upsert", data
        return self

    def update(self, data):
        self.aksi, self.payload = "update", data
        return self

    def eq(self, k, v):
        self.filter.append((k, "eq", v)); return self

    def gt(self, k, v):
        self.filter.append((k, "gt", v)); return self

    def order(self, k, desc=False):
        self.urut.append((k, desc)); return self

    def limit(self, n):
        self.batas = n; return self

    def single(self):
        self.tunggal = True; return self

    def _cocok(self, r):
        for k, op, v in self.filter:
            if op == "eq" and r.get(k) != v:
                return False
            if op == "gt" and not r.get(k, 0) > v:
                return False
        return True

    def execute(self):
        tabel = self.db.tabel.setdefault(self.nama, [])
        if self.aksi == "insert":
            baru = dict(self.payload)
            for kunci in self.db.unik.get(self.nama, []):
                if any(all(r.get(x) == baru.get(x) for x in kunci) for r in tabel):
                    raise Exception("duplicate key value violates unique constraint 23505")
            tabel.append(baru)
            return _Hasil([baru])
        if self.aksi == "upsert":
            baru = dict(self.payload)
            kunci = self.db.kunci.get(self.nama, [])
            for r in tabel:
                if all(r.get(x) == baru.get(x) for x in kunci):
                    r.update(baru)
                    return _Hasil([r])
            tabel.append(baru)
            return _Hasil([baru])
        baris = [r for r in tabel if self._cocok(r)]
        if self.aksi == "update":
            for r in baris:
                r.update(self.payload)
            return _Hasil(baris)
        for k, desc in reversed(self.urut):
            baris.sort(key=lambda r: (r.get(k) is None, r.get(k)), reverse=desc)
        total = len(baris)
        if self.batas is not None:
            baris = baris[: self.batas]
        baris = [({k: r[k] for k in self.kolom if k in r} if self.kolom else dict(r)) for r in baris]
        if self.tunggal:
            return _Hasil(baris[0] if baris else None)
        return _Hasil(baris, count=total if self.hitung else None)


class DBMemori:
    def __init__(self):
        self.tabel = {}
        self.unik = {"riwayat_upload": [("user_id", "hash_foto")]}
        self.kunci = {
            "soal_terjawab": ["user_id", "soal_id"],
            "progres_bab": ["user_id", "kategori", "bab"],
        }

    def table(self, nama):
        return _Query(self, nama)

    def tambah_profil(self, user_id, username):
        self.tabel.setdefault("profiles", []).append({
            "id": user_id, "username": username, "total_bintang": 0,
            "total_upload": 0, "tier": "Bronze", "dibuat_pada": len(self.tabel["profiles"]) if "profiles" in self.tabel else 0,
        })
