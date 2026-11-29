import streamlit as st
from services.db import get_db

db = get_db()
hasil = db.table("profiles").select("*").execute()
st.success("Terhubung ke database!")
st.write(hasil.data)