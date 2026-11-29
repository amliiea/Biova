import streamlit as st
from services.db import get_db
from services.auth_service import daftar, masuk

db = get_db()
st.title("Tes akun")
username = st.text_input("Username")
email = st.text_input("Email (khusus daftar)")
sandi = st.text_input("Sandi", type="password")
kiri, kanan = st.columns(2)

if kiri.button("Daftar"):
    st.info(daftar(db, username, email, sandi))
if kanan.button("Masuk"):
    user = masuk(db, username, sandi)
    if user:
        st.success(f"Halo, {user['username']}!")
    else:
        st.error("Username atau sandi salah.")
