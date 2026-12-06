
# ============================================================
# SMARTSONDIR
# Aplikasi Pengolahan, Visualisasi, dan Analisis Data Sondir
# ============================================================
# Jalankan:
# streamlit run app.py
#
# Library:
# streamlit, pandas, numpy, plotly, matplotlib, openpyxl,
# reportlab
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import io
import re
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image as PDFImage, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm

# ============================================================
# 1. KONFIGURASI
# ============================================================

st.set_page_config(
    page_title="SmartSondir | Civil Engineering",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

if "masuk" not in st.session_state:
    st.session_state.masuk = False

if "data_sondir" not in st.session_state:
    st.session_state.data_sondir = pd.DataFrame({
        "Kedalaman (m)": [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5],
        "qc (kg/cm2)": [5, 7, 10, 12, 15, 18, 20, 24, 28, 32, 35],
        "JHL (kg/cm)": [0, 4, 9, 15, 22, 30, 39, 49, 60, 72, 85]
    })

if "nama_proyek" not in st.session_state:
    st.session_state.nama_proyek = "Pengujian Sondir"

# ============================================================
# 2. STYLE DAN IDENTITAS VISUAL
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F4F7FC;
    color: #172B4D;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #123D70;
    letter-spacing: -1px;
}

.brand span {
    color: #16A6C9;
}

.subtitle {
    color: #718096;
    font-size: 13px;
}

.hero {
    background: linear-gradient(120deg,#092C54,#145A91,#168EAD);
    border-radius: 24px;
    padding: 48px;
    color: white;
    min-height: 320px;
    position: relative;
    overflow: hidden;
}

.hero h1 {
    font-size: 43px;
    font-weight: 800;
    color: white;
    line-height: 1.2;
}

.hero p {
    font-size: 15px;
    color: #D9EAF7;
    max-width: 600px;
    line-height: 1.8;
}

.hero-art {
    font-size: 115px;
    text-align: center;
    opacity: .95;
}

.section-title {
    color: #123D70;
    font-size: 23px;
    font-weight: 800;
    margin-top: 15px;
}

.section-sub {
    color: #718096;
    font-size: 13px;
    margin-bottom: 20px;
}

.feature-card {
    background: white;
    border: 1px solid #E4EAF2;
    border-radius: 17px;
    padding: 22px;
    min-height: 160px;
    box-shadow: 0 5px 18px rgba(20,50,90,.04);
}

.feature-icon {
    font-size: 31px;
    margin-bottom: 10px;
}

.feature-title {
    font-size: 16px;
    font-weight: 750;
    color: #123D70;
}

.feature-desc {
    color: #718096;
    font-size: 12px;
    line-height: 1.7;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border: 1px solid #E4EAF2;
    border-radius: 14px;
    box-shadow: 0 3px 12px rgba(20,50,90,.03);
}

div[data-testid="stMetricLabel"] {
    color: #718096;
}

div[data-testid="stMetricValue"] {
    color: #123D70;
    font-weight: 800;
}

.stButton > button {
    border-radius: 10px;
    border: 0;
    background: #116B9B;
    color: white;
    font-weight: 700;
    padding: 10px 20px;
    transition: .2s;
}

.stButton > button:hover {
    background: #0B456F;
    color: white;
}

div[data-testid="stTabs"] button {
    font-weight: 650;
}

div[data-testid="stDataFrame"] {
    border-radius: 12px;
}

.footer {
    color: #8A98AA;
    text-align: center;
    font-size: 11px;
    padding: 25px;
}
</style>
""", unsafe_allow_html=True)


def header():
    st.markdown("""
    <div style="display:flex;align-items:center;gap:12px;margin-bottom:20px">
        <div style="background:#DDF4FA;padding:12px;border-radius:13px;font-size:27px">
            🏗️
        </div>
        <div>
            <div class="brand">Smart<span>Sondir</span></div>
            <div class="subtitle">SMART GEOTECHNICAL DATA ANALYSIS</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# 3. HALAMAN WELCOME
# ============================================================

if not st.session_state.masuk:

    header()

    st.markdown("""
    <div class="hero">
        <div style="display:flex;align-items:center;flex-wrap:wrap;gap:25px">
            <div style="flex:1;min-width:250px">
                <div style="font-size:12px;letter-spacing:3px;color:#9CE7F5;font-weight:700">
                    GEOTECHNICAL ENGINEERING PLATFORM
                </div>
                <h1>Selamat Datang di<br>SmartSondir</h1>
                <p>
                    Platform digital untuk mengolah, memvisualisasikan,
                    dan menganalisis data pengujian sondir secara lebih
                    praktis, informatif, dan terstruktur.
                </p>
                <div style="font-size:13px;color:#C6E9F6">
                    ANALYZE · VISUALIZE · UNDERSTAND
                </div>
            </div>
            <div class="hero-art" style="flex:0.7;min-width:200px">
                🏗️
                <div style="font-size:14px;letter-spacing:2px;color:#B9E8F2">
                    SOIL INVESTIGATION
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.markdown('<div class="section-title">Satu Platform untuk Analisis Sondir</div>',
                unsafe_allow_html=True)
    st.markdown("""
    <div class="section-sub">
        Kenali fitur utama yang tersedia di SmartSondir.
    </div>
    """, unsafe_allow_html=True)

    cols = st.columns(3)
    features = [
        ("📊", "Pengolahan Data", "Unggah, masukkan, dan edit data hasil pengujian sondir."),
        ("📈", "Visualisasi Grafik", "Tampilkan grafik qc dan JHL berdasarkan kedalaman."),
        ("🧊", "Visualisasi 3D", "Eksplorasi distribusi nilai qc dalam tampilan tiga dimensi."),
        ("🧮", "Analisis Fondasi", "Estimasi kapasitas fondasi tiang dengan pendekatan Meyerhof."),
        ("📑", "Laporan PDF", "Susun laporan pengolahan data dan visualisasi."),
        ("📂", "Manajemen Data", "Kelola dataset pengujian secara praktis.")
    ]

    for i, item in enumerate(features):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{item[0]}</div>
                <div class="feature-title">{item[1]}</div>
                <div class="feature-desc">{item[2]}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        if st.button("MASUK KE SMARTSONDIR  →", use_container_width=True):
            st.session_state.masuk = True
            st.rerun()

    st.markdown('<div class="footer">SmartSondir © 2026 | Civil Engineering Academic Platform</div>',
                unsafe_allow_html=True)

    st.stop()


# ============================================================
# 4. HEADER DASHBOARD DAN NAVIGASI
# ============================================================

header()

st.markdown("""
<div style="background:linear-gradient(110deg,#0D3B68,#167DA6);
border-radius:16px;padding:23px;color:white;margin-bottom:20px">
    <div style="font-size:12px;letter-spacing:2px;color:#BDEBFA">
        SMARTSONDIR WORKSPACE
    </div>
    <div style="font-size:27px;font-weight:800;margin-top:5px">
        Dashboard Analisis Sondir
    </div>
    <div style="font-size:13px;color:#E0F3FC;margin-top:7px">
        Kelola data pengujian, analisis parameter tanah, dan hasil visualisasi.
    </div>
</div>
""", unsafe_allow_html=True)

if st.button("← Kembali ke halaman utama"):
    st.session_state.masuk = False
    st.rerun()

menu = st.selectbox(
    "PILIH MODUL SMARTSONDIR",
    [
        "🏠 Ringkasan Dashboard",
        "📂 Pengolahan Data Sondir",
        "📈 Grafik Analisis 2D",
        "🧊 Peta Persebaran qc 3D",
        "🧮 Analisis Fondasi Tiang",
        "📑 Laporan PDF"
    ]
)

# ============================================================
# 5. FUNGSI VALIDASI DATA
# ============================================================

def validasi_data(df):

    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]

    # Normalisasi beberapa nama kolom umum
    aliases = {
        "kedalaman": "Kedalaman (m)",
        "depth": "Kedalaman (m)",
        "qc": "qc (kg/cm2)",
        "qc (kg/cm²)": "qc (kg/cm2)",
        "jhl": "JHL (kg/cm)",
    }

    df = df.rename(columns={
        c: aliases.get(c.lower(), c)
        for c in df.columns
    })

    required = [
        "Kedalaman (m)",
        "qc (kg/cm2)",
        "JHL (kg/cm)"
    ]

    if not all(c in df.columns for c in required):
        raise ValueError(
            "Kolom wajib: Kedalaman (m), qc (kg/cm2), JHL (kg/cm)."
        )

    for col in required:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ".", regex=False),
            errors="coerce"
        )

    df = df.dropna(subset=required)

    if df.empty:
        raise ValueError("Data tidak memiliki baris numerik yang valid.")

    if (df[required] < 0).any().any():
        raise ValueError("Nilai kedalaman, qc, dan JHL tidak boleh negatif.")

    df = df.sort_values("Kedalaman (m)").reset_index(drop=True)

    if df["Kedalaman (m)"].duplicated().any():
        raise ValueError("Terdapat kedalaman duplikat. Periksa kembali data.")

    return df


# ============================================================
# 6. RINGKASAN DASHBOARD
# ============================================================

df = st.session_state.data_sondir

if menu == "🏠 Ringkasan Dashboard":

    st.markdown("### Ringkasan Data Pengujian")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Jumlah Data", f"{len(df)} titik")
    c2.metric("Kedalaman Maksimum", f"{df['Kedalaman (m)'].max():.2f} m")
    c3.metric("Nilai qc Maksimum", f"{df['qc (kg/cm2)'].max():.2f}")
    c4.metric("Nilai JHL Maksimum", f"{df['JHL (kg/cm)'].max():.2f}")

    st.write("")

    left, right = st.columns(2)

    with left:
        fig = px.line(
            df,
            x="qc (kg/cm2)",
            y="Kedalaman (m)",
            markers=True,
            title="Profil Nilai qc",
            template="plotly_white"
        )
        fig.update_yaxes(autorange="reversed")
        fig.update_traces(line_color="#1685B4")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.line(
            df,
            x="JHL (kg/cm)",
            y="Kedalaman (m)",
            markers=True,
            title="Profil Nilai JHL",
            template="plotly_white"
        )
        fig.update_yaxes(autorange="reversed")
        fig.update_traces(line_color="#16A6A0")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Data Terbaru")
    st.dataframe(df, use_container_width=True, hide_index=True)


# ============================================================
# 7. PENGOLAHAN DATA
# ============================================================

elif menu == "📂 Pengolahan Data Sondir":

    st.markdown("### Pengolahan Data Sondir")
    st.write("Masukkan data secara manual atau unggah file Excel/CSV.")

    uploaded = st.file_uploader(
        "Unggah data sondir",
        type=["csv", "xlsx", "xls"]
    )

    if uploaded is not None:
        try:
            if uploaded.name.lower().endswith(".csv"):
                try:
                    raw = pd.read_csv(uploaded, sep=None, engine="python")
                except Exception:
                    uploaded.seek(0)
                    raw = pd.read_csv(uploaded)
            else:
                raw = pd.read_excel(uploaded)

            new_df = validasi_data(raw)
            st.session_state.data_sondir = new_df
            st.success(f"Berhasil memuat {len(new_df)} baris data.")
            st.rerun()

        except Exception as e:
            st.error(f"Gagal membaca data: {e}")

    st.markdown("#### Editor Data")
    edited = st.data_editor(
        st.session_state.data_sondir,
        num_rows="dynamic",
        use_container_width=True,
        hide_index=True
    )

    if st.button("Simpan Perubahan Data"):
        try:
            st.session_state.data_sondir = validasi_data(edited)
            st.success("Perubahan data berhasil disimpan.")
            st.rerun()
        except Exception as e:
            st.error(str(e))

    a, b, c = st.columns(3)

    with a:
        csv = st.session_state.data_sondir.to_csv(index=False).encode("utf-8")
        st.download_button(
            "⬇️ Unduh CSV",
            csv,
            "data_sondir.csv",
            "text/csv",
            use_container_width=True
        )

    with b:
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
            st.session_state.data_sondir.to_excel(
                writer, index=False, sheet_name="Data Sondir"
            )

        st.download_button(
            "⬇️ Unduh Excel",
            excel_buffer.getvalue(),
            "data_sondir.xlsx",
            use_container_width=True
        )

    with c:
        if st.button("Reset Data Contoh", use_container_width=True):
            st.session_state.data_sondir = pd.DataFrame({
                "Kedalaman (m)": [0, 0.5, 1, 1.5, 2],
                "qc (kg/cm2)": [5, 7, 10, 12, 15],
                "JHL (kg/cm)": [0, 4, 9, 15, 22]
            })
            st.rerun()


# ============================================================
# 8. GRAFIK 2D
# ============================================================

elif menu == "📈 Grafik Analisis 2D":

    st.markdown("### Visualisasi Profil Sondir")

    left, right = st.columns(2)

    with left:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["qc (kg/cm2)"],
            y=df["Kedalaman (m)"],
            mode="lines+markers",
            name="qc",
            line=dict(color="#1386BB", width=3)
        ))
        fig.update_layout(
            title="Grafik qc terhadap Kedalaman",
            xaxis_title="qc (kg/cm²)",
            yaxis_title="Kedalaman (m)",
            template="plotly_white",
            height=520
        )
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df["JHL (kg/cm)"],
            y=df["Kedalaman (m)"],
            mode="lines+markers",
            name="JHL",
            line=dict(color="#13A69A", width=3)
        ))
        fig.update_layout(
            title="Grafik JHL terhadap Kedalaman",
            xaxis_title="JHL (kg/cm)",
            yaxis_title="Kedalaman (m)",
            template="plotly_white",
            height=520
        )
        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        df,
        x="Kedalaman (m)",
        y="qc (kg/cm2)",
        size="qc (kg/cm2)",
        color="qc (kg/cm2)",
        title="Distribusi Nilai qc",
        template="plotly_white"
    )
    st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 9. VISUALISASI 3D
# ============================================================

elif menu == "🧊 Peta Persebaran qc 3D":

    st.markdown("### Peta Persebaran Nilai qc 3D")
    st.info(
        "Data sondir standar hanya memiliki kedalaman, qc, dan JHL. "
        "Karena itu, visualisasi berikut menggunakan nomor titik sebagai "
        "sumbu posisi jika koordinat X dan Y belum tersedia. "
        "Untuk peta spasial sebenarnya, masukkan koordinat tiap titik sondir."
    )

    d3 = df.copy()

    col1, col2 = st.columns(2)

    with col1:
        if "X" in d3.columns:
            xcol = "X"
        else:
            xcol = None

    with col2:
        if "Y" in d3.columns:
            ycol = "Y"
        else:
            ycol = None

    if xcol and ycol:
        x = d3[xcol]
        y = d3[ycol]
        mode_3d = "Koordinat X dan Y"
    else:
        d3["Posisi Titik"] = np.arange(1, len(d3) + 1)
        x = d3["Posisi Titik"]
        y = d3["Kedalaman (m)"]
        mode_3d = "Nomor titik dan kedalaman"

    fig = go.Figure(data=[
        go.Scatter3d(
            x=x,
            y=y,
            z=d3["qc (kg/cm2)"],
            mode="markers+lines",
            marker=dict(
                size=7,
                color=d3["qc (kg/cm2)"],
                colorscale="Turbo",
                colorbar=dict(title="qc"),
                showscale=True
            ),
            line=dict(color="#1685B4", width=3),
            text=[
                f"Kedalaman: {k} m<br>qc: {q} kg/cm²"
                for k, q in zip(
                    d3["Kedalaman (m)"],
                    d3["qc (kg/cm2)"]
                )
            ],
            hovertemplate="%{text}<extra></extra>"
        )
    ])

    fig.update_layout(
        title=f"Visualisasi 3D ({mode_3d})",
        scene=dict(
            xaxis_title="Posisi / X",
            yaxis_title="Kedalaman / Y",
            zaxis_title="qc (kg/cm²)",
            yaxis=dict(autorange="reversed")
        ),
        template="plotly_white",
        height=650
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Sebaran Nilai qc")
    st.dataframe(
        d3[["Kedalaman (m)", "qc (kg/cm2)", "JHL (kg/cm)"]],
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 10. ANALISIS FONDASI TIANG - MEYERHOF
# ============================================================

elif menu == "🧮 Analisis Fondasi Tiang":

    st.markdown("### Analisis Fondasi Tiang")
    st.write("Parameter perhitungan awal fondasi tiang.")

    st.warning(
        "Perhitungan ini merupakan estimasi akademik berbasis data sondir, "
        "bukan desain final. Metode Meyerhof memerlukan pemilihan korelasi "
        "tahanan ujung dan gesekan selimut sesuai jenis tanah, tipe tiang, "
        "serta standar yang digunakan. Nilai JHL harus dipastikan merupakan "
        "akumulasi gesekan selimut dengan satuan yang benar."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        diameter = st.number_input(
            "Diameter tiang (m)",
            min_value=0.1,
            max_value=3.0,
            value=0.50,
            step=0.05
        )

    with c2:
        kedalaman_tiang = st.number_input(
            "Kedalaman ujung tiang (m)",
            min_value=0.5,
            max_value=float(df["Kedalaman (m)"].max()),
            value=min(10.0, float(df["Kedalaman (m)"].max())),
            step=0.5
        )

    with c3:
        fs = st.number_input(
            "Faktor keamanan",
            min_value=1.0,
            max_value=5.0,
            value=2.5,
            step=0.1
        )

    st.caption(
        "Pastikan data sondir mencapai kedalaman ujung tiang dan memiliki "
        "titik pengukuran yang memadai di sekitar ujung tiang."
    )

    if st.button("Hitung Estimasi Kapasitas", use_container_width=True):

        if kedalaman_tiang > df["Kedalaman (m)"].max():
            st.error("Kedalaman tiang melebihi kedalaman data sondir.")
        else:
            # Interpolasi qc pada ujung tiang
            qc_tip = float(np.interp(
                kedalaman_tiang,
                df["Kedalaman (m)"],
                df["qc (kg/cm2)"]
            ))

            # Rata-rata qc pada zona sekitar ujung tiang
            zona_atas = max(0, kedalaman_tiang - 4 * diameter)
            zona_bawah = min(
                float(df["Kedalaman (m)"].max()),
                kedalaman_tiang + 1 * diameter
            )

            zona = df[
                (df["Kedalaman (m)"] >= zona_atas) &
                (df["Kedalaman (m)"] <= zona_bawah)
            ]

            qc_avg = (
                float(zona["qc (kg/cm2)"].mean())
                if len(zona) > 0 else qc_tip
            )

            area = np.pi * diameter**2 / 4

            st.markdown("#### Parameter yang diperoleh")
            r1, r2, r3 = st.columns(3)
            r1.metric("qc ujung", f"{qc_tip:.2f} kg/cm²")
            r2.metric("qc rata-rata zona", f"{qc_avg:.2f} kg/cm²")
            r3.metric("Luas ujung tiang", f"{area:.4f} m²")

            # Konversi satuan kg/cm2 ke kN/m2
            # 1 kgf/cm2 = 98.0665 kN/m2
            q_kpa = qc_avg * 98.0665
            qp_kn = q_kpa * area

            # Estimasi tahanan ujung saja berdasarkan korelasi qc
            # BUKAN kapasitas Meyerhof lengkap
            q_allow_tip = qp_kn / fs

            st.markdown("#### Estimasi tahanan ujung")
            a, b = st.columns(2)
            a.metric("Tahanan ujung indikatif", f"{qp_kn:.2f} kN")
            b.metric("Tahanan ujung / FS", f"{q_allow_tip:.2f} kN")

            st.info(
                "Hasil di atas hanya estimasi indikatif tahanan ujung dari "
                "korelasi qc. Tahanan selimut, kapasitas ultimit total, "
                "dan kapasitas izin total belum dihitung. Jangan gunakan "
                "angka ini sebagai kapasitas desain fondasi final."
            )

            st.write(
                "Rumus estimasi yang ditampilkan: "
                "Qp = qc rata-rata × luas ujung tiang. "
                "Nilai qc dikonversi dari kgf/cm² ke kN/m²."
            )


# ============================================================
# 11. PEMBUATAN LAPORAN PDF
# ============================================================

elif menu == "📑 Laporan PDF":

    st.markdown("### Pembuatan Laporan PDF")

    nama = st.text_input(
        "Nama proyek / lokasi pengujian",
        value=st.session_state.nama_proyek
    )

    nama_penguji = st.text_input("Nama penguji / penyusun")
    tanggal = st.date_input("Tanggal laporan", value=datetime.now().date())

    if st.button("Buat Laporan PDF", use_container_width=True):

        try:
            st.session_state.nama_proyek = nama

            pdf_buffer = io.BytesIO()

            doc = SimpleDocTemplate(
                pdf_buffer,
                pagesize=A4,
                rightMargin=1.5*cm,
                leftMargin=1.5*cm,
                topMargin=1.5*cm,
                bottomMargin=1.5*cm
            )

            styles = getSampleStyleSheet()

            title_style = ParagraphStyle(
                "CustomTitle",
                parent=styles["Title"],
                textColor=colors.HexColor("#123D70"),
                fontSize=21,
                leading=26
            )

            subtitle_style = ParagraphStyle(
                "CustomSubtitle",
                parent=styles["Normal"],
                textColor=colors.HexColor("#52657A"),
                fontSize=10
            )

            elements = []

            elements.append(Paragraph("SMARTSONDIR", title_style))
            elements.append(Paragraph(
                "Laporan Pengolahan dan Analisis Data Sondir",
                subtitle_style
            ))
            elements.append(Spacer(1, 0.5*cm))

            elements.append(Paragraph(
                f"<b>Proyek:</b> {nama}", styles["Normal"]
            ))
            elements.append(Paragraph(
                f"<b>Penyusun:</b> {nama_penguji or '-'}",
                styles["Normal"]
            ))
            elements.append(Paragraph(
                f"<b>Tanggal:</b> {tanggal}",
                styles["Normal"]
            ))

            elements.append(Spacer(1, 0.5*cm))
            elements.append(Paragraph(
                "1. Ringkasan Data", styles["Heading2"]
            ))

            summary = [
                ["Parameter", "Nilai"],
                ["Jumlah titik data", str(len(df))],
                ["Kedalaman maksimum", f"{df['Kedalaman (m)'].max():.2f} m"],
                ["qc maksimum", f"{df['qc (kg/cm2)'].max():.2f} kg/cm²"],
                ["qc rata-rata", f"{df['qc (kg/cm2)'].mean():.2f} kg/cm²"],
                ["JHL maksimum", f"{df['JHL (kg/cm)'].max():.2f} kg/cm"]
            ]

            table = Table(summary, colWidths=[7*cm, 8*cm])
            table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#123D70")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#D6E0EB")),
                ("ROWBACKGROUNDS", (0,1), (-1,-1),
                 [colors.white, colors.HexColor("#F1F6FB")]),
                ("PADDING", (0,0), (-1,-1), 8)
            ]))

            elements.append(table)
            elements.append(Spacer(1, 0.5*cm))

            elements.append(Paragraph(
                "2. Tabel Data Sondir", styles["Heading2"]
            ))

            table_data = [
                ["Kedalaman (m)", "qc (kg/cm²)", "JHL (kg/cm)"]
            ]

            for _, row in df.iterrows():
                table_data.append([
                    f"{row['Kedalaman (m)']:.2f}",
                    f"{row['qc (kg/cm2)']:.2f}",
                    f"{row['JHL (kg/cm)']:.2f}"
                ])

            data_table = Table(
                table_data,
                colWidths=[5*cm, 5*cm, 5*cm],
                repeatRows=1
            )

            data_table.setStyle(TableStyle([
                ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#123D70")),
                ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#D6E0EB")),
                ("FONTSIZE", (0,0), (-1,-1), 8),
                ("PADDING", (0,0), (-1,-1), 6),
                ("ROWBACKGROUNDS", (0,1), (-1,-1),
                 [colors.white, colors.HexColor("#F1F6FB")])
            ]))

            elements.append(data_table)
            elements.append(PageBreak())

            # Grafik qc
            elements.append(Paragraph(
                "3. Grafik qc terhadap Kedalaman",
                styles["Heading2"]
            ))

            fig, ax = plt.subplots(figsize=(7, 5))
            ax.plot(
                df["qc (kg/cm2)"],
                df["Kedalaman (m)"],
                marker="o",
                linewidth=2
            )
            ax.invert_yaxis()
            ax.set_xlabel("qc (kg/cm²)")
            ax.set_ylabel("Kedalaman (m)")
            ax.grid(True, alpha=0.3)

            img1 = io.BytesIO()
            fig.savefig(img1, format="png", dpi=160, bbox_inches="tight")
            plt.close(fig)
            img1.seek(0)

            elements.append(PDFImage(img1, width=15*cm, height=10*cm))
            elements.append(Spacer(1, 0.5*cm))

            # Grafik JHL
            elements.append(Paragraph(
                "4. Grafik JHL terhadap Kedalaman",
                styles["Heading2"]
            ))

            fig, ax = plt.subplots(figsize=(7, 5))
            ax.plot(
                df["JHL (kg/cm)"],
                df["Kedalaman (m)"],
                marker="o",
                linewidth=2
            )
            ax.invert_yaxis()
            ax.set_xlabel("JHL (kg/cm)")
            ax.set_ylabel("Kedalaman (m)")
            ax.grid(True, alpha=0.3)

            img2 = io.BytesIO()
            fig.savefig(img2, format="png", dpi=160, bbox_inches="tight")
            plt.close(fig)
            img2.seek(0)

            elements.append(PDFImage(img2, width=15*cm, height=10*cm))

            elements.append(Spacer(1, 0.7*cm))
            elements.append(Paragraph(
                "Catatan: Laporan ini merupakan hasil pengolahan data "
                "akademik menggunakan SmartSondir. Interpretasi dan "
                "perencanaan fondasi harus diverifikasi oleh tenaga "
                "ahli geoteknik berdasarkan standar yang berlaku.",
                styles["Italic"]
            ))

            doc.build(elements)

            st.success("Laporan PDF berhasil dibuat.")

            st.download_button(
                "⬇️ DOWNLOAD LAPORAN PDF",
                data=pdf_buffer.getvalue(),
                file_name="Laporan_SmartSondir.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as e:
            st.error(f"Gagal membuat PDF: {e}")


# ============================================================
# 12. FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    <b>SmartSondir</b> | Smart Geotechnical Data Analysis<br>
    Academic Civil Engineering Application · 2026
</div>
""", unsafe_allow_html=True)
