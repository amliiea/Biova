import streamlit as st
from services.db import get_db
from services.leaderboard_service import ambil_leaderboard, posisi_user

db = get_db()
st.title("Leaderboard")

data = ambil_leaderboard(db, 10)
if not data:
    st.info("Belum ada pemain.")
else:
    baris = [
        {"Peringkat": i + 1, "Username": d["username"],
         "Bintang": d["total_bintang"], "Tier": d["tier"]}
        for i, d in enumerate(data)
    ]
    st.dataframe(baris, hide_index=True, use_container_width=True)

    st.subheader("Cek peringkatmu")
    pilih = st.selectbox("Pilih username", [d["username"] for d in data])
    st.write(f"Peringkat **{pilih}**: **{posisi_user(db, pilih)}**")