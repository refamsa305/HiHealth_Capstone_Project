import pandas as pd
import streamlit as st

@st.cache_data
def load_base_data(file_path="data/social_media_mental_health.csv"):
    """Membaca file CSV utama dan menyimpan ke dalam cache Streamlit."""
    try:
        return pd.read_csv(file_path)
    except FileNotFoundError:
        st.error(f"File tidak ditemukan di path: {file_path}. Pastikan struktur folder Anda benar.")
        st.stop()

def filter_data(df, selected_archetype):
    """Memfilter dataframe berdasarkan arkotipe pengguna yang dipilih."""
    if selected_archetype != "Semua":
        return df[df["User_Archetype"] == selected_archetype]
    return df