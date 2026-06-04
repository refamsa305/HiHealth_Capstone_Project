import plotly.express as px
import plotly.graph_objects as go

# Urutan tingkat keparahan agar rapi di grafik
GAD_ORDER = ["Minimal", "Mild", "Moderate", "Severe"]

def create_platform_mental_health_chart(df):
    """Pertanyaan 1: Stacked Bar Chart Tingkat Kecemasan per Platform"""
    platform_gad = df.groupby(["Primary_Platform", "GAD_7_Severity"]).size().reset_index(name="Total")
    fig = px.bar(
        platform_gad, 
        x="Primary_Platform", 
        y="Total", 
        color="GAD_7_Severity",
        category_orders={"GAD_7_Severity": GAD_ORDER},
        title="Distribusi Tingkat Keparahan Kecemasan (GAD-7) per Platform",
        barmode="stack",
        color_discrete_sequence=px.colors.sequential.Greens_r
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#E2EFE0")
    return fig

def create_screen_time_sleep_chart(df, selected_arch):
    """Pertanyaan 2: Scatter Plot Korelasi Screen Time vs Durasi Tidur berdasarkan Dropdown Lokal"""
    # Map warna konsisten untuk masing-masing arkotipe
    color_map = {
        "Hyper-Connected": "#E74C3C",      # Merah
        "Digital Minimalist": "#2ECC71",  # Hijau
        "Passive Scroller": "#F1C40F",    # Kuning
        "Average User": "#3498DB"          # Biru
    }
    
    # Filter data lokal berdasarkan dropdown di atas chart
    if selected_arch != "Semua Arkotipe":
        chart_df = df[df["User_Archetype"] == selected_arch]
        chart_color = [color_map.get(selected_arch, "#4E9F3D")]
    else:
        chart_df = df
        chart_color = px.colors.qualitative.G10

    fig = px.scatter(
        chart_df, 
        x="Daily_Screen_Time_Hours", 
        y="Sleep_Duration_Hours", 
        color="User_Archetype" if selected_arch == "Semua Arkotipe" else None,
        trendline="ols",
        title=f"Korelasi Waktu Layar Harian vs Durasi Tidur ({selected_arch})",
        color_discrete_sequence=chart_color
    )
    
    # Jika memfilter satu arkotipe, set warna titik dan garis tren agar seragam
    if selected_arch != "Semua Arkotipe" and len(fig.data) > 1:
        fig.data[0].marker.color = color_map.get(selected_arch)
        fig.data[1].line.color = "#FF8C00"  # Garis tren Oranye gelap agar kontras
        
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#E2EFE0")
    return fig

def create_behavioral_triggers_chart(df):
    """Pertanyaan 3: Bar Chart Dampak Late Night & Social Comparison"""
    trigger_df = df.groupby(["Late_Night_Usage", "Social_Comparison_Trigger"])[["GAD_7_Score", "PHQ_9_Score"]].mean().reset_index()
    trigger_df["Kondisi"] = trigger_df.apply(
        lambda r: f"Malam:{int(r['Late_Night_Usage'])} | Komparasi:{int(r['Social_Comparison_Trigger'])}", axis=1
    )
    
    fig = go.Figure()
    fig.add_trace(go.Bar(x=trigger_df["Kondisi"], y=trigger_df["GAD_7_Score"], name="Rerata GAD-7 (Cemas)", marker_color="#71B340"))
    fig.add_trace(go.Bar(x=trigger_df["Kondisi"], y=trigger_df["PHQ_9_Score"], name="Rerata PHQ-9 (Depresi)", marker_color="#194D18"))
    fig.update_layout(
        title="Dampak Late Night Usage & Social Comparison",
        barmode="group",
        paper_bgcolor="rgba(0,0,0,0)", 
        plot_bgcolor="rgba(0,0,0,0)", 
        font_color="#E2EFE0"
    )
    return fig

def create_content_activity_chart(df):
    """Pertanyaan 4: Box Plot Jenis Konten vs Skor PHQ-9 berdasarkan Aktivitas"""
    fig = px.box(
        df, 
        x="Dominant_Content_Type", 
        y="PHQ_9_Score", 
        color="Activity_Type",
        title="Skor Depresi Berdasarkan Jenis Konten & Tipe Aktivitas",
        color_discrete_sequence=["#A2E048", "#255924"]
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#E2EFE0", xaxis_tickangle=-30)
    return fig

def create_demographics_chart(df):
    """Pertanyaan 5: Histogram Usia & Gender untuk Kategori Risiko Tinggi"""
    high_risk_df = df[df["PHQ_9_Severity"].isin(["Severe", "Moderately Severe"])]
    if high_risk_df.empty:
        return None
        
    fig = px.histogram(
        high_risk_df, 
        x="Age", 
        color="Gender", 
        nbins=10,
        title="Demografi Pengguna Risiko Tinggi (Depresi Berat)",
        barmode="group",
        color_discrete_sequence=["#4E9F3D", "#1E5128"]
    )
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#E2EFE0")
    return fig

def create_archetype_radar_chart(base_df):
    """Pertanyaan 6: Radar Chart Makro Perbandingan Karakteristik Antar-Arkotipe"""
    radar_data = base_df.groupby("User_Archetype")[["Daily_Screen_Time_Hours", "Sleep_Duration_Hours", "GAD_7_Score"]].mean().reset_index()
    
    fig = go.Figure()
    for arch in radar_data["User_Archetype"].unique():
        arch_row = radar_data[radar_data["User_Archetype"] == arch]
        fig.add_trace(go.Scatterpolar(
            r=[arch_row["Daily_Screen_Time_Hours"].values[0]*2, 
               arch_row["Sleep_Duration_Hours"].values[0], 
               arch_row["GAD_7_Score"].values[0]],
            theta=["Screen Time (x2)", "Durasi Tidur", "Skor GAD-7"],
            fill='toself',
            name=arch
        ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 16], gridcolor="#4E9F3D"),
            angularaxis=dict(gridcolor="#4E9F3D")
        ),
        title="Komparasi Metrik Rata-Rata antar Arkotipe",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#E2EFE0"
    )
    return fig

