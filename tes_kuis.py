import streamlit as st
from services.db import get_db
from services.auth_service import masuk
from services.quiz_service import (
    muat_konten, ambil_progres, bab_terbuka, kirim_jawaban_bab,
)

db = get_db()
st.title("Tes kuis")

if "user" not in st.session_state:
    u = st.text_input("Username")
    s = st.text_input("Sandi", type="password")
    if st.button("Masuk"):
        user = masuk(db, u, s)
        if user:
            st.session_state["user"] = user
            st.rerun()
        else:
            st.error("Username atau sandi salah.")
    st.stop()

user = st.session_state["user"]
kategori = "hewan"
st.write(f"Masuk sebagai **{user['username']}**")

konten = muat_konten(kategori)
progres = ambil_progres(db, user["id"], kategori)

st.subheader("Jalur bab")
for i, b in enumerate(konten["bab"], start=1):
    if progres.get(i, {}).get("selesai"):
        status = "Selesai"
    elif bab_terbuka(db, user["id"], kategori, i):
        status = "Terbuka"
    else:
        status = "Terkunci"
    st.write(f"Bab {i}: {b['judul']} ({status})")

nomor = st.selectbox("Pilih bab", list(range(1, len(konten["bab"]) + 1)))
if not bab_terbuka(db, user["id"], kategori, nomor):
    st.warning("Bab ini masih terkunci. Selesaikan bab sebelumnya dulu.")
    st.stop()

bab = konten["bab"][nomor - 1]
st.subheader("Kartu materi")
for k in bab["kartu"]:
    st.markdown(f"**{k['judul']}**: {k['isi']}")

st.subheader("Kuis")
with st.form(f"kuis_{nomor}"):
    jawaban = {}
    for s in bab["soal"]:
        jawaban[s["id"]] = st.radio(
            s["pertanyaan"], list(range(len(s["opsi"]))),
            format_func=lambda i, s=s: s["opsi"][i],
            index=None, key=f"{s['id']}",
        )
    kirim = st.form_submit_button("Kirim jawaban")

if kirim:
    if any(v is None for v in jawaban.values()):
        st.warning("Jawab semua soal dulu.")
    else:
        hasil = kirim_jawaban_bab(db, user["id"], kategori, nomor, jawaban)
        if "error" in hasil:
            st.error(hasil["error"])
        else:
            st.success(f"Benar {hasil['benar']} dari {hasil['total']}. "
                       f"+{hasil['bintang_didapat']} bintang! "
                       f"Total: {hasil['bintang']} | Tier: {hasil['tier']}")
            if hasil["lulus"]:
                st.info("Bab ini lulus. Bab berikutnya terbuka.")
            else:
                st.warning("Belum lulus (minimal 3 benar). Coba lagi.")
        for s in bab["soal"]:
            st.caption(f"{s['pertanyaan']} {s['opsi'][s['jawaban']]}. {s['penjelasan']}")