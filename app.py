import streamlit as st
from src.data_loader import load_base_data, filter_data
import src.charts as charts
from src.calculator import render_calculator_ui, render_report_ui

# 1. INITIAL PAGE CONFIGURATION
st.set_page_config(
    page_title="Social Media & Mental Health Dashboard",
    layout="wide"
)

# 2. INJECT CSS & DYNAMIC BACKGROUND
def apply_custom_styles(css_path, bg_url):
    with open(css_path, "r") as f:
        css_content = f.read()
    full_style = f"""
    <style>
    .stApp {{
        background: linear-gradient(rgba(10, 35, 18, 0.85), rgba(10, 35, 18, 0.95)), url("{bg_url}");
    }}
    {css_content}
    </style>
    """
    st.markdown(full_style, unsafe_allow_html=True)

# 3. SIDEBAR BRANDING (Logo, Penjelasan Singkat & Menu Utama Navigasi)
try:
    st.sidebar.image("Logo_HiHealth.png", use_container_width=True)
except Exception:
    pass
st.sidebar.markdown("# DESKRIPSI") 
st.sidebar.markdown(
    """
    <div style='text-align: justify; font-size: 13px; color: #bbb; margin-bottom: 20px;'>
    Aplikasi asisten cerdas untuk menganalisis dan memantau dampak aktivitas penggunaan media sosial terhadap indikator gangguan kecemasan dan depresi mahasiswa.
    </div>
    """, 
    unsafe_allow_html=True
)

st.sidebar.subheader("Menu Navigasi")
page_mode = st.sidebar.radio(
    "Pilih Halaman:",
    ["Dashboard Analisis Data", "Kalkulator Prediksi AI", "Laporan Progres Historis"]
)

apply_custom_styles("assets/style.css", "https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?q=80&w=1600")

# Load Data Mentah Utama
base_df = load_base_data("data/social_media_mental_health.csv")

# =========================================================================
# HALAMAN 1: DASHBOARD ANALISIS DATA RESIDEN
# =========================================================================
if page_mode == "Dashboard Analisis Data":
    st.title("Dashboard Analisis Media Sosial & Kesehatan Mental")
    st.markdown("Dashboard interaktif bertema *Dark Green* berbasis pemisahan arsitektur komponen kode.")
    st.markdown("---")
    
    # Filter lokal penunjang eksplorasi grafik makro di halaman dashboard saja
    archetype_list = ["Semua"] + list(base_df["User_Archetype"].unique())
    selected_archetype = st.selectbox("Filter Global Berdasarkan Arkotipe Pengguna:", archetype_list)
    filtered_df = filter_data(base_df, selected_archetype)
    st.markdown("<div style='padding-top: 15px;'></div>", unsafe_allow_html=True)

    # Baris 1: Pertanyaan 1 & Pertanyaan 5
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(charts.create_platform_mental_health_chart(filtered_df), use_container_width=True, key="db_platform_chart")
    with col2:
        fig5 = charts.create_demographics_chart(filtered_df)
        if fig5:
            st.plotly_chart(fig5, use_container_width=True, key="db_demo_chart")
        else:
            st.info("Tidak ada data pengguna berisiko tinggi pada filter ini.")

    st.markdown("---")

    # Baris 2: Pertanyaan 2 & Pertanyaan 3
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Hubungan Screen Time, Durasi Tidur & Arkotipe")
        local_archetype_options = ["Semua Arkotipe"] + list(base_df["User_Archetype"].unique())
        selected_local_arch = st.selectbox("Pilih Tampilan Grid Perilaku:", local_archetype_options, key="db_local_arch")
        fig2 = charts.create_screen_time_sleep_chart(base_df, selected_local_arch)
        st.plotly_chart(fig2, use_container_width=True, key="db_screen_sleep_chart")
    with col4:
        st.subheader("Analisis Pemicu Perilaku Larut Malam & Komparasi")
        st.markdown("<div style='padding-top: 58px;'></div>", unsafe_allow_html=True)
        st.plotly_chart(charts.create_behavioral_triggers_chart(filtered_df), use_container_width=True, key="db_trigger_chart")

    st.markdown("---")

    # Baris 3: Pertanyaan 4 & Pertanyaan 6
    col5, col6 = st.columns(2)
    with col5:
        st.plotly_chart(charts.create_content_activity_chart(filtered_df), use_container_width=True, key="db_content_chart")
    with col6:
        st.subheader("Profiling Karakteristik Berdasarkan User Archetype")
        visualization_type = st.radio("Pilih Tipe Grafik Komparasi:", ["Radar Chart (Dashboard Model)", "Multi-Bar Chart (Notebook Model)"], horizontal=True, key="db_v6_selector")
        if visualization_type == "Radar Chart (Dashboard Model)":
            st.plotly_chart(charts.create_archetype_radar_chart(base_df), use_container_width=True, key="db_radar_chart")
        else:
            st.plotly_chart(charts.create_archetype_bar_chart(base_df), use_container_width=True, key="db_bar_chart")

    # Ringkasan Data Terfilter (KPI BOX BAWAH)
    st.markdown("---")
    st.subheader("Ringkasan Statistik Data Terfilter")
    st.markdown("""
    <style>
    div[data-testid="stMetric"] label { font-size: 14px !important; white-space: normal !important; word-break: break-word !important; }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] { font-size: 24px !important; }
    </style>
    """, unsafe_allow_html=True)

    kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
    with kpi_col1: st.metric(label="Total Sampel Responden", value=f"{len(filtered_df):,} Orang")
    with kpi_col2: st.metric(label="Rerata Waktu Layar", value=f"{filtered_df['Daily_Screen_Time_Hours'].mean().round(2)} Jam/Hari")
    with kpi_col3: st.metric(label="Rerata Durasi Tidur", value=f"{filtered_df['Sleep_Duration_Hours'].mean().round(2)} Jam/Hari")

    st.markdown("<div style='padding-top: 15px;'></div>", unsafe_allow_html=True)

    kpi_col4, kpi_col5, kpi_col6 = st.columns(3)
    with kpi_col4: st.metric(label="Rerata Skor Cemas (GAD-7)", value=f"{filtered_df['GAD_7_Score'].mean().round(2)} / 21")
    with kpi_col5: st.metric(label="Rerata Skor Depresi (PHQ-9)", value=f"{filtered_df['PHQ_9_Score'].mean().round(2)} / 27")
    with kpi_col6:
        if not filtered_df.empty:
            top_platform = filtered_df['Primary_Platform'].mode()[0]
            platform_count = filtered_df['Primary_Platform'].value_counts().max()
            value_text = f"{top_platform} ({platform_count} User)"
        else: value_text = "Tidak Ada Data"
        st.metric(label="Platform Paling Dominan", value=value_text)

# =========================================================================
# HALAMAN 2: KALKULATOR PREDIKSI AI INDEPENDEN
# =========================================================================
elif page_mode == "Kalkulator Prediksi AI":
    render_calculator_ui()

# =========================================================================
# HALAMAN 3: LAPORAN PROGRES HISTORIS INDEPENDEN
# =========================================================================
else:
    render_report_ui()