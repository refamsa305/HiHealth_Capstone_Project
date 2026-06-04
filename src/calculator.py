import streamlit as st
import pandas as pd
import joblib
import os
from datetime import datetime
import plotly.express as px

@st.cache_resource
def load_prediction_models():
    """Memuat model pkl regresi dari folder models/."""
    gad_path = "models/model_gad7.pkl"
    phq_path = "models/model_phq9.pkl"
    
    if not os.path.exists(gad_path) or not os.path.exists(phq_path):
        return None, None
        
    gad_model = joblib.load(gad_path)
    phq_model = joblib.load(phq_path)
    return gad_model, phq_model

def manual_preprocessor(input_df):
    """Logika transformasi manual OHE agar model regresi pkl tidak error."""
    encoded_columns = [
        'Age', 'Daily_Screen_Time_Hours', 'Late_Night_Usage', 'Social_Comparison_Trigger', 'Sleep_Duration_Hours',
        'Gender_Male', 
        'User_Archetype_Digital Minimalist', 'User_Archetype_Hyper-Connected', 'User_Archetype_Passive Scroller',
        'Primary_Platform_Instagram', 'Primary_Platform_LinkedIn', 'Primary_Platform_Snapchat', 
        'Primary_Platform_TikTok', 'Primary_Platform_Twitter/X', 'Primary_Platform_YouTube',
        'Dominant_Content_Type_Entertainment/Comedy', 'Dominant_Content_Type_Gaming', 
        'Dominant_Content_Type_Lifestyle/Fashion', 'Dominant_Content_Type_News/Politics', 
        'Dominant_Content_Type_Self-Help/Motivation',
        'Activity_Type_Passive'
    ]
    processed_df = pd.DataFrame(0, index=[0], columns=encoded_columns)
    row = input_df.iloc[0]
    processed_df['Age'] = row['Age']
    processed_df['Daily_Screen_Time_Hours'] = row['Daily_Screen_Time_Hours']
    processed_df['Sleep_Duration_Hours'] = row['Sleep_Duration_Hours']
    processed_df['Late_Night_Usage'] = row['Late_Night_Usage']
    processed_df['Social_Comparison_Trigger'] = row['Social_Comparison_Trigger']
    
    if row['Gender'] == 'Male': processed_df['Gender_Male'] = 1
    arch_col = f"User_Archetype_{row['User_Archetype']}"
    if arch_col in processed_df.columns: processed_df[arch_col] = 1
    platform_col = f"Primary_Platform_{row['Primary_Platform']}"
    if platform_col in processed_df.columns: processed_df[platform_col] = 1
    content_col = f"Dominant_Content_Type_{row['Dominant_Content_Type']}"
    if content_col in processed_df.columns: processed_df[content_col] = 1
    if row['Activity_Type'] == 'Passive': processed_df['Activity_Type_Passive'] = 1
    return processed_df

# =========================================================================
# FUNGSI HALAMAN: KALKULATOR PREDIKSI AI (DENGAN INPUT TANGGAL MANUAL)
# =========================================================================
def render_calculator_ui():
    st.title("Kalkulator Prediksi Kesehatan Mental AI")
    st.markdown("Silakan pilih tanggal dan simulasikan profil aktivitas harian Anda. Data perkembangan skor akan direkam secara kronologis ke halaman Laporan Progres.")
    st.markdown("---")
    
    gad_model, phq_model = load_prediction_models()
    if gad_model is None or phq_model is None:
        st.error("File `model_gad7.pkl` atau `model_phq9.pkl` tidak terdeteksi di folder `models/`.")
        return

    with st.form("calc_independent_form"):
        col1, col2, col3 = st.columns(3)
        with col1:
            # Wadah komponen input tanggal manual kalender
            input_date = st.date_input("Tanggal Update Progres:", datetime.now())
            age = st.number_input("Berapa Usia Anda?", min_value=15, max_value=60, value=19)
            gender = st.selectbox("Jenis Kelamin (Gender):", ['Male', 'Female'])
            archetype = st.selectbox("Kelompok Arkotipe Perilaku:", ['Hyper-Connected', 'Digital Minimalist', 'Passive Scroller', 'Average User'])
        with col2:
            platform = st.selectbox("Platform Media Sosial Utama:", ['Twitter/X', 'TikTok', 'Snapchat', 'LinkedIn', 'YouTube', 'Facebook', 'Instagram'])
            screen_time = st.slider("Rata-rata Waktu Layar (Jam/Hari):", 0.5, 16.0, 4.5, step=0.1)
            sleep_duration = st.slider("Rata-rata Waktu Tidur (Jam/Hari):", 2.0, 12.0, 6.5, step=0.1)
        with col3:
            content_type = st.selectbox("Jenis Tema Konten Dominan:", ['Gaming', 'Entertainment/Comedy', 'Lifestyle/Fashion', 'Educational/Tech', 'Self-Help/Motivation', 'News/Politics'])
            activity_type = st.selectbox("Gaya Aktivitas Interaksi:", ['Active', 'Passive'])
            late_night = st.checkbox("Sering Membuka Gadget Larut Malam (Late Night)")
            social_comp = st.checkbox("Sering Mengalami Tekanan Komparasi Sosial")
            
        submit_button = st.form_submit_button(label="Kalkulasi & Rekam Hasil Progres")

    if submit_button:
        raw_input = pd.DataFrame([{
            "Age": age, "Gender": gender, "User_Archetype": archetype, "Primary_Platform": platform,
            "Daily_Screen_Time_Hours": screen_time, "Dominant_Content_Type": content_type,
            "Activity_Type": activity_type, "Late_Night_Usage": 1 if late_night else 0,
            "Social_Comparison_Trigger": 1 if social_comp else 0, "Sleep_Duration_Hours": sleep_duration
        }])
        
        try:
            try:
                pred_gad = gad_model.predict(raw_input)[0]
                pred_phq = phq_model.predict(raw_input)[0]
            except Exception:
                final_features = manual_preprocessor(raw_input)
                pred_gad = gad_model.predict(final_features)[0]
                pred_phq = phq_model.predict(final_features)[0]
                
            pred_gad = max(0, min(21, round(pred_gad)))
            pred_phq = max(0, min(27, round(pred_phq)))
            
            # Konversi tanggal manual menjadi format string teks penanda sumbu X grafik
            date_str = input_date.strftime("%Y-%m-%d")
            
            # Formasi log data rekam medis baru
            new_log_entry = pd.DataFrame([{
                "Tanggal Pengetesan": date_str,
                "GAD-7 (Kecemasan)": pred_gad,
                "PHQ-9 (Depresi)": pred_phq,
                "Arkotipe": archetype,
                "Screen Time": f"{screen_time} Jam"
            }])
            
            # Menyimpan akumulasi progres ke dalam session state tanpa data palsu di awal
            if "mental_health_history" not in st.session_state:
                st.session_state.mental_health_history = new_log_entry
            else:
                st.session_state.mental_health_history = pd.concat([st.session_state.mental_health_history, new_log_entry], ignore_index=True)
                
            st.balloons()
            st.success(f"Kalkulasi Selesai! Data Rekam Medis Berhasil Disimpan untuk Tanggal: {date_str}")
            
            # Render Box Skor Ringkas Instan
            res_col1, res_col2 = st.columns(2)
            with res_col1:
                st.metric(label="Skor GAD-7 (Anxiety) Hasil Input", value=f"{pred_gad} / 21")
            with res_col2:
                st.metric(label="Skor PHQ-9 (Depression) Hasil Input", value=f"{pred_phq} / 27")
                
        except Exception as e:
            st.error(f"Kegagalan internal model: {str(e)}")

# =========================================================================
# FUNGSI HALAMAN: LAPORAN PROGRES HISTORIS (HALAMAN INDEPENDEN SEPENUHNYA)
# =========================================================================
def render_report_ui():
    st.title("Laporan Progres & Akumulasi Historis")
    st.markdown("Halaman analisis personal untuk memantau grafik perkembangan progres kesehatan mental Anda berdasarkan akumulasi riwayat tanggal pengetesan kalkulator.")
    st.markdown("---")
    
    if "mental_health_history" not in st.session_state or st.session_state.mental_health_history.empty:
        st.info("Belum Ada Riwayat Laporan Progres Terdeteksi. Silakan tentukan tanggal dan lakukan simulasi perhitungan skor terlebih dahulu di menu 'Kalkulator Prediksi AI'.")
    else:
        # Urutkan data berdasarkan sumbu tanggal agar grafik garis berjalan kronologis lurus ke depan
        history_df = st.session_state.mental_health_history.sort_values(by="Tanggal Pengetesan").reset_index(drop=True)
        
        # Pemecahan bentuk tabel agar kompatibel dengan line chart bercabang
        melted_history = pd.melt(
            history_df,
            id_vars=["Tanggal Pengetesan", "Arkotipe", "Screen Time"],
            value_vars=["GAD-7 (Kecemasan)", "PHQ-9 (Depresi)"],
            var_name="Indikator Klinis",
            value_name="Besaran Skor"
        )
        
        # Pembuatan Grafik Garis Akumulasi Progres Mengikuti Alur Tanggal Input Manual
        fig_trend = px.line(
            melted_history,
            x="Tanggal Pengetesan",
            y="Besaran Skor",
            color="Indikator Klinis",
            markers=True,
            title="Tren Grafik Perkembangan Akumulasi Skor GAD-7 & PHQ-9",
            color_discrete_sequence=["#71B340", "#E74C3C"]
        )
        fig_trend.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#E2EFE0")
        st.plotly_chart(fig_trend, use_container_width=True, key="independent_report_line_chart")
        
        st.markdown("<div style='padding-top: 20px;'></div>", unsafe_allow_html=True)
        st.subheader("Tabel Log Rekam Medis Akumulasi")
        st.dataframe(history_df, use_container_width=True)
        
        # Fitur Hapus Riwayat Log Akumulasi Laporan
        if st.button("Bersihkan Seluruh Riwayat Laporan Progres"):
            st.session_state.mental_health_history = pd.DataFrame()
            st.rerun()