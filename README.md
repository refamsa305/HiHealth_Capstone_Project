# HiHealth Capstone Project - Social Media & Mental Health Dashboard

HiHealth adalah aplikasi asisten cerdas yang dirancang untuk menganalisis dan memantau dampak aktivitas penggunaan media sosial terhadap indikator gangguan kecemasan (anxiety) dan depresi pada mahasiswa. Aplikasi ini dibangun menggunakan antarmuka interaktif berbasis **Streamlit**.

## Fitur Utama
Aplikasi ini memiliki tiga fitur/halaman utama yang dapat diakses melalui menu navigasi samping:
1. **Dashboard Analisis Data**: Dashboard interaktif yang menampilkan visualisasi data secara makro mengenai platform yang digunakan, durasi waktu layar, durasi tidur, profil demografis, dan pemicu perilaku pengguna.
2. **Kalkulator Prediksi AI**: Fitur independen yang memanfaatkan model Machine Learning untuk memberikan prediksi skor kecemasan (GAD-7) dan depresi (PHQ-9) berdasarkan pola perilaku pengguna.
3. **Laporan Progres Historis**: Menampilkan laporan dan rekam jejak historis dari hasil evaluasi untuk memantau perkembangan kesehatan mental pengguna.

## Struktur Direktori
- `app.py`: File utama aplikasi Streamlit yang mengelola routing halaman dan konfigurasi UI.
- `src/`: Direktori kode sumber (source code) berisi fungsi pemrosesan data, pembuatan chart, dan logika antarmuka kalkulator.
- `assets/`: Menyimpan file statis seperti CSS untuk kustomisasi tampilan aplikasi.
- `data/`: Folder yang berisi dataset (`social_media_mental_health.csv`).
- `models/`: Folder penyimpanan file model Machine Learning yang telah dilatih.
- `requirements.txt`: Daftar dependensi atau library Python yang dibutuhkan aplikasi.
- `*.ipynb`: File Jupyter Notebook yang digunakan untuk tahapan eksperimen, analisis data eksploratif (EDA), dan pelatihan model regresi.

## Prasyarat & Instalasi
Pastikan Anda telah menginstal **Python 3.7+**. Ikuti langkah-langkah di bawah ini untuk menjalankan aplikasi:

1. **Clone Repository**
   ```bash
   git clone https://github.com/refamsa305/HiHealth_Capstone_Project.git
   cd HiHealth_Capstone_Project
   ```

2. **Instalasi Library/Dependensi**
   Sangat disarankan menggunakan virtual environment (venv) untuk menghindari konflik versi.
   ```bash
   pip install -r requirements.txt
   ```

3. **Menjalankan Aplikasi**
   Setelah semua library terinstal, jalankan perintah berikut di terminal:
   ```bash
   streamlit run app.py
   ```
   Aplikasi akan otomatis terbuka di browser melalui `http://localhost:8501`.

## Tampilan Visual
Aplikasi ini dirancang dengan tema gelap (Dark Green) yang modern dan menyajikan elemen visual yang intuitif berkat bantuan kustomisasi CSS di dalam folder `assets/`.

---
*Proyek Capstone ini dikembangkan untuk tujuan analitik dan prediktif pada bidang kesehatan mental terkait aktivitas digital.*
