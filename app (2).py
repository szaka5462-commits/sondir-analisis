
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
from datetime import date
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
import tempfile
import os

# ============================================================
# 1. KONFIGURASI APLIKASI
# ============================================================

st.set_page_config(
    page_title="SmartSondir | Geotechnical Engineering",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================
# 2. SESSION STATE
# ============================================================

if "started" not in st.session_state:
    st.session_state.started = False

if "page" not in st.session_state:
    st.session_state.page = "Beranda"

if "theme" not in st.session_state:
    st.session_state.theme = "Dark Engineering"

if "accent" not in st.session_state:
    st.session_state.accent = "#16C7B5"

if "data" not in st.session_state:
    st.session_state.data = pd.DataFrame({
        "Titik": ["S-01"] * 11,
        "Kedalaman (m)": np.arange(0, 5.5, 0.5),
        "qc (kg/cm²)": [5, 7, 10, 12, 15, 18, 22, 25, 30, 35, 40],
        "JHL (kg/cm)": [0, 4, 9, 15, 22, 30, 40, 52, 65, 80, 98]
    })

# ============================================================
# 3. DESAIN UI / UX
# ============================================================

dark = st.session_state.theme == "Dark Engineering"

if dark:
    background = "#0B1220"
    panel = "#131F32"
    text_color = "#F1F5F9"
    muted = "#94A3B8"
else:
    background = "#F1F5F9"
    panel = "#FFFFFF"
    text_color = "#172033"
    muted = "#64748B"

accent = st.session_state.accent

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {{
    font-family: 'Inter', sans-serif;
}}

.stApp {{
    background: {background};
    color: {text_color};
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stSidebar"] {{
    background: {panel};
}}

.block-container {{
    padding-top: 1.7rem;
    padding-bottom: 3rem;
    max-width: 1450px;
}}

h1, h2, h3, h4, p, label {{
    color: {text_color};
}}

.hero {{
    background: linear-gradient(120deg, #102B42, #124B55, #0E766E);
    border: 1px solid #287F80;
    border-radius: 24px;
    padding: 42px;
    color: white;
    margin-bottom: 25px;
}}

.hero h1 {{
    color: white;
    font-size: 43px;
    font-weight: 800;
    margin-bottom: 10px;
}}

.hero p {{
    color: #D4E9EA;
    font-size: 16px;
}}

.brand {{
    color: {accent};
    font-weight: 800;
    letter-spacing: 2px;
}}

.metric-card {{
    background: {panel};
    padding: 22px;
    border-radius: 17px;
    border: 1px solid #334155;
    min-height: 120px;
}}

.metric-label {{
    color: {muted};
    font-size: 13px;
}}

.metric-value {{
    color: {accent};
    font-size: 27px;
    font-weight: 800;
    margin-top: 8px;
}}

.section-title {{
    font-size: 23px;
    font-weight: 800;
    margin-top: 25px;
    margin-bottom: 15px;
}}

.nav-card {{
    background: {panel};
    border: 1px solid #334155;
    border-radius: 18px;
    padding: 22px;
    min-height: 125px;
}}

.nav-card:hover {{
    border: 1px solid {accent};
}}

.small-muted {{
    color: {muted};
    font-size: 13px;
}}

div.stButton > button {{
    border-radius: 12px;
    min-height: 43px;
    font-weight: 650;
    border: 1px solid {accent};
}}

div.stButton > button:hover {{
    border-color: {accent};
    color: {accent};
}}

[data-testid="stDataFrame"] {{
    border-radius: 12px;
}}

hr {{
    border-color: #334155;
}}

</style>
""", unsafe_allow_html=True)

# ============================================================
# 4. FUNGSI UMUM
# ============================================================

def rupiah_format(value):
    return f"{value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def validasi_data(data):
    data = data.copy()

    data.columns = [str(c).strip() for c in data.columns]

    required = ["Kedalaman (m)", "qc (kg/cm²)", "JHL (kg/cm)"]

    # Mendukung variasi penulisan kolom
    aliases = {
        "kedalaman": "Kedalaman (m)",
        "depth": "Kedalaman (m)",
        "qc": "qc (kg/cm²)",
        "qc (kg/cm2)": "qc (kg/cm²)",
        "jhl": "JHL (kg/cm)",
        "jhl (kg/cm)": "JHL (kg/cm)"
    }

    rename = {}
    for col in data.columns:
        key = col.lower().strip()
        if key in aliases:
            rename[col] = aliases[key]

    data = data.rename(columns=rename)

    for col in required:
        if col not in data.columns:
            raise ValueError(f"Kolom {col} tidak ditemukan.")

        data[col] = pd.to_numeric(
            data[col].astype(str).str.replace(",", ".", regex=False),
            errors="coerce"
        )

    data = data.dropna(subset=required)

    if data.empty:
        raise ValueError("Data tidak memiliki baris numerik yang valid.")

    if (data[required] < 0).any().any():
        raise ValueError("Data kedalaman, qc, dan JHL tidak boleh negatif.")

    data = data.sort_values("Kedalaman (m)").reset_index(drop=True)

    return data


def get_data():
    return st.session_state.data.copy()


def simpan_data(data):
    st.session_state.data = validasi_data(data)


def metric_card(label, value, unit=""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="small-muted">{unit}</div>
    </div>
    """, unsafe_allow_html=True)


def judul(heading, description=""):
    st.markdown(f'<div class="section-title">{heading}</div>',
                unsafe_allow_html=True)
    if description:
        st.markdown(
            f'<div class="small-muted">{description}</div>',
            unsafe_allow_html=True
        )


def pindah_halaman(page):
    st.session_state.page = page


# ============================================================
# 5. NAVIGASI DASHBOARD
# ============================================================

MENU = {
    "Beranda": ("⌂", "Ringkasan aplikasi"),
    "Input Data": ("▤", "Input dan pengelolaan data"),
    "Simulasi": ("◈", "Pembuatan data simulasi"),
    "Analisis": ("◉", "Analisis parameter sondir"),
    "Visualisasi 2D": ("⌁", "Grafik qc dan JHL"),
    "Visualisasi 3D": ("◇", "Model persebaran qc"),
    "Peta Lokasi": ("◎", "Lokasi pengujian"),
    "Pondasi Tiang": ("▥", "Estimasi kapasitas pondasi"),
    "Laporan": ("▧", "Ekspor hasil analisis"),
    "Panduan": ("ⓘ", "Panduan penggunaan")
}


def navigasi():
    st.markdown("### SMARTSONDIR")
    st.caption("GEOTECHNICAL ANALYSIS PLATFORM")

    cols = st.columns(5)

    for i, (name, info) in enumerate(MENU.items()):
        with cols[i % 5]:
            if st.button(
                f"{info[0]}  {name}",
                key=f"nav_{name}",
                use_container_width=True,
                type="primary" if st.session_state.page == name else "secondary"
            ):
                pindah_halaman(name)
                st.rerun()


# ============================================================
# 6. HALAMAN SELAMAT DATANG
# ============================================================

def halaman_welcome():
    st.markdown("""
    <div style="
        padding: 75px 35px;
        border-radius: 28px;
        background: linear-gradient(130deg,#081827,#124B55,#0C766E);
        text-align: center;
        border: 1px solid #398C89;
        margin-top: 35px;
    ">
        <div style="font-size:65px;">🏗️</div>
        <div style="
            color:#5DE0CC;
            letter-spacing:5px;
            font-size:14px;
            font-weight:800;
        ">GEOTECHNICAL ENGINEERING PLATFORM</div>
        <h1 style="
            color:white;
            font-size:55px;
            font-weight:850;
            margin-top:15px;
        ">SMARTSONDIR</h1>
        <p style="
            color:#D7E9EA;
            font-size:18px;
            max-width:700px;
            margin:auto;
        ">
            Solusi digital untuk pengolahan, analisis,
            dan visualisasi data Cone Penetration Test (CPT).
        </p>
        <br>
        <div style="color:#B8D7D8;font-size:13px;">
            DATA • ANALYSIS • VISUALIZATION • ENGINEERING
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    c1, c2, c3 = st.columns([1, 2, 1])

    with c2:
        if st.button(
            "MULAI MENGGUNAKAN SMARTSONDIR  →",
            type="primary",
            use_container_width=True
        ):
            st.session_state.started = True
            st.session_state.page = "Beranda"
            st.rerun()

    st.markdown(
        "<center><small>SmartSondir | Academic Engineering Application</small></center>",
        unsafe_allow_html=True
    )


# ============================================================
# 7. HALAMAN BERANDA
# ============================================================

def halaman_beranda():
    data = get_data()

    st.markdown(f"""
    <div class="hero">
        <div class="brand">SMARTSONDIR / ENGINEERING DASHBOARD</div>
        <h1>Geotechnical Data Center.</h1>
        <p>
        Kelola data sondir, lakukan analisis teknis,
        dan visualisasikan karakteristik tanah dalam satu platform.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## Overview Pengujian")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Jumlah Data", len(data), "Baris pengukuran")

    with c2:
        metric_card(
            "Kedalaman Maksimum",
            f"{data['Kedalaman (m)'].max():.2f}",
            "Meter"
        )

    with c3:
        metric_card(
            "qc Maksimum",
            f"{data['qc (kg/cm²)'].max():.2f}",
            "kg/cm²"
        )

    with c4:
        metric_card(
            "JHL Maksimum",
            f"{data['JHL (kg/cm)'].max():.2f}",
            "kg/cm"
        )

    judul("Engineering Workspace", "Pilih modul yang ingin digunakan.")

    menu_utama = [
        ("Input Data", "▤", "Masukkan atau ubah data pengujian."),
        ("Analisis", "◉", "Lihat statistik dan parameter tanah."),
        ("Visualisasi 2D", "⌁", "Lihat grafik hubungan kedalaman."),
        ("Visualisasi 3D", "◇", "Eksplorasi model nilai qc."),
        ("Peta Lokasi", "◎", "Kelola titik lokasi pengujian."),
        ("Pondasi Tiang", "▥", "Hitung estimasi kapasitas pondasi."),
    ]

    cols = st.columns(3)

    for i, (name, icon, desc) in enumerate(menu_utama):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="nav-card">
                <h2>{icon}</h2>
                <b>{name}</b>
                <p class="small-muted">{desc}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button("Buka Modul →", key=f"home_{name}",
                         use_container_width=True):
                pindah_halaman(name)
                st.rerun()

    judul("Preview Data Pengujian")
    st.dataframe(data.head(10), use_container_width=True, hide_index=True)


# ============================================================
# 8. INPUT DATA
# ============================================================

def halaman_input():
    st.title("Pengelolaan Data Sondir")
    st.caption("Masukkan, unggah, dan edit data pengujian.")

    tab1, tab2, tab3 = st.tabs([
        "Input Manual",
        "Upload Excel / CSV",
        "Data Aktif"
    ])

    with tab1:
        st.subheader("Input Pengukuran")

        data = get_data()

        edited = st.data_editor(
            data,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            key="manual_editor"
        )

        if st.button("Simpan Data Manual", type="primary"):
            try:
                simpan_data(edited)
                st.success("Data berhasil disimpan.")
                st.rerun()
            except Exception as e:
                st.error(str(e))

    with tab2:
        st.subheader("Unggah File Data")

        uploaded = st.file_uploader(
            "Pilih file Excel atau CSV",
            type=["xlsx", "xls", "csv"]
        )

        if uploaded:
            try:
                if uploaded.name.lower().endswith(".csv"):
                    imported = pd.read_csv(uploaded)
                else:
                    imported = pd.read_excel(uploaded)

                st.write("Preview file:")
                st.dataframe(imported.head(), use_container_width=True)

                if st.button("Gunakan Data Ini", type="primary"):
                    imported = validasi_data(imported)
                    simpan_data(imported)
                    st.success("Data berhasil dimuat.")
                    st.rerun()

            except Exception as e:
                st.error(f"Gagal membaca file: {e}")

    with tab3:
        st.subheader("Data Aktif")
        st.dataframe(get_data(), use_container_width=True)

        if st.button("Hapus Semua Data", type="secondary"):
            st.session_state.data = pd.DataFrame(columns=[
                "Titik", "Kedalaman (m)",
                "qc (kg/cm²)", "JHL (kg/cm)"
            ])
            st.rerun()


# ============================================================
# 9. SIMULASI DATA
# ============================================================

def halaman_simulasi():
    st.title("Simulasi Data Sondir")
    st.caption("Buat data contoh untuk pengujian fitur SmartSondir.")

    c1, c2, c3 = st.columns(3)

    with c1:
        titik = st.text_input("Nama titik", "S-02")

    with c2:
        kedalaman = st.number_input(
            "Kedalaman maksimum (m)", 1.0, 100.0, 20.0, 1.0
        )

    with c3:
        interval = st.selectbox(
            "Interval kedalaman (m)", [0.1, 0.25, 0.5, 1.0], index=2
        )

    qc_awal = st.number_input("qc awal (kg/cm²)", 1.0, 1000.0, 5.0)
    kenaikan = st.number_input("Kenaikan qc rata-rata", 0.1, 100.0, 2.5)
    jhl_faktor = st.number_input("Faktor kenaikan JHL", 0.1, 100.0, 4.0)

    if st.button("Buat Data Simulasi", type="primary"):
        depth = np.arange(0, kedalaman + interval / 2, interval)

        qc = qc_awal + depth * kenaikan + (
            np.sin(depth * 2) * kenaikan * 0.2
        )

        qc = np.maximum(qc, 0)

        delta_jhl = qc * jhl_faktor * interval
        jhl = np.cumsum(delta_jhl)
        jhl[0] = 0

        hasil = pd.DataFrame({
            "Titik": [titik] * len(depth),
            "Kedalaman (m)": depth,
            "qc (kg/cm²)": qc,
            "JHL (kg/cm)": jhl
        })

        simpan_data(hasil)
        st.success("Data simulasi berhasil dibuat.")
        st.dataframe(hasil, use_container_width=True)


# ============================================================
# 10. ANALISIS DATA
# ============================================================

def halaman_analisis():
    st.title("Analisis Data Sondir")

    data = get_data()

    if data.empty:
        st.warning("Belum ada data pengujian.")
        return

    titik_tersedia = data["Titik"].astype(str).unique().tolist()

    titik = st.selectbox("Pilih titik pengujian", titik_tersedia)

    d = data[data["Titik"].astype(str) == titik]

    avg_qc = d["qc (kg/cm²)"].mean()
    max_qc = d["qc (kg/cm²)"].max()
    min_qc = d["qc (kg/cm²)"].min()
    avg_jhl = d["JHL (kg/cm)"].mean()
    max_depth = d["Kedalaman (m)"].max()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("Rata-rata qc", f"{avg_qc:.2f}", "kg/cm²")

    with c2:
        metric_card("Maksimum qc", f"{max_qc:.2f}", "kg/cm²")

    with c3:
        metric_card("Minimum qc", f"{min_qc:.2f}", "kg/cm²")

    with c4:
        metric_card("Rata-rata JHL", f"{avg_jhl:.2f}", "kg/cm")

    judul("Ringkasan Pengujian")

    ringkasan = pd.DataFrame({
        "Parameter": [
            "Jumlah data",
            "Kedalaman maksimum",
            "qc minimum",
            "qc maksimum",
            "qc rata-rata",
            "JHL maksimum",
            "JHL rata-rata"
        ],
        "Nilai": [
            len(d),
            max_depth,
            min_qc,
            max_qc,
            avg_qc,
            d["JHL (kg/cm)"].max(),
            avg_jhl
        ]
    })

    st.dataframe(ringkasan, use_container_width=True, hide_index=True)

    judul("Klasifikasi qc Sederhana")

    def klasifikasi(qc):
        if qc < 10:
            return "Tanah dengan tahanan konus rendah"
        elif qc < 20:
            return "Tanah dengan tahanan konus sedang"
        elif qc < 40:
            return "Tanah dengan tahanan konus relatif tinggi"
        else:
            return "Tanah dengan tahanan konus tinggi"

    d["Interpretasi"] = d["qc (kg/cm²)"].apply(klasifikasi)

    st.dataframe(
        d[["Kedalaman (m)", "qc (kg/cm²)", "Interpretasi"]],
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Interpretasi ini merupakan pengelompokan sederhana berdasarkan qc, "
        "bukan klasifikasi jenis tanah yang definitif. "
        "Interpretasi geoteknik harus mempertimbangkan data pendukung."
    )


# ============================================================
# 11. VISUALISASI 2D
# ============================================================

def halaman_2d():
    st.title("Visualisasi Grafik Sondir")

    data = get_data()

    if data.empty:
        st.warning("Data belum tersedia.")
        return

    titik = st.selectbox(
        "Pilih titik pengujian",
        data["Titik"].astype(str).unique(),
        key="titik_2d"
    )

    d = data[data["Titik"].astype(str) == titik]

    tab1, tab2 = st.tabs(["Grafik qc", "Grafik JHL"])

    with tab1:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=d["qc (kg/cm²)"],
            y=d["Kedalaman (m)"],
            mode="lines+markers",
            name="qc",
            line=dict(color="#16C7B5", width=3),
            marker=dict(size=7)
        ))

        fig.update_layout(
            title=f"Hubungan qc terhadap Kedalaman - {titik}",
            xaxis_title="qc (kg/cm²)",
            yaxis_title="Kedalaman (m)",
            template="plotly_dark" if dark else "plotly_white",
            height=600
        )

        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=d["JHL (kg/cm)"],
            y=d["Kedalaman (m)"],
            mode="lines+markers",
            name="JHL",
            line=dict(color="#F0A64A", width=3),
            marker=dict(size=7)
        ))

        fig.update_layout(
            title=f"Hubungan JHL terhadap Kedalaman - {titik}",
            xaxis_title="JHL (kg/cm)",
            yaxis_title="Kedalaman (m)",
            template="plotly_dark" if dark else "plotly_white",
            height=600
        )

        fig.update_yaxes(autorange="reversed")
        st.plotly_chart(fig, use_container_width=True)


# ============================================================
# 12. VISUALISASI 3D
# ============================================================

def halaman_3d():
    st.title("Visualisasi Persebaran Nilai qc 3D")

    data = get_data()

    if data.empty:
        st.warning("Belum ada data.")
        return

    titik = data["Titik"].astype(str).unique().tolist()

    d = data.copy()
    d["Nomor Titik"] = pd.Categorical(
        d["Titik"].astype(str),
        categories=titik,
        ordered=True
    ).codes

    fig = go.Figure(data=[go.Scatter3d(
        x=d["Nomor Titik"],
        y=d["Kedalaman (m)"],
        z=d["qc (kg/cm²)"],
        mode="markers+lines",
        marker=dict(
            size=5,
            color=d["qc (kg/cm²)"],
            colorscale="Turbo",
            colorbar=dict(title="qc")
        ),
        line=dict(color="#16C7B5", width=3),
        text=d["Titik"],
        hovertemplate=(
            "Titik: %{text}<br>"
            "Kedalaman: %{y:.2f} m<br>"
            "qc: %{z:.2f} kg/cm²<extra></extra>"
        )
    )])

    fig.update_layout(
        title="Model Persebaran qc 3D",
        scene=dict(
            xaxis_title="Nomor Titik",
            yaxis_title="Kedalaman (m)",
            zaxis_title="qc (kg/cm²)",
            yaxis=dict(autorange="reversed")
        ),
        template="plotly_dark" if dark else "plotly_white",
        height=700
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Visualisasi ini menampilkan hubungan antar titik pengujian, "
        "kedalaman, dan nilai qc. Posisi horizontal menunjukkan nomor titik, "
        "bukan koordinat geografis."
    )


# ============================================================
# 13. PETA LOKASI DAN MULTI TITIK
# ============================================================

def halaman_peta():
    st.title("Peta Persebaran Lokasi Pengujian")

    st.write(
        "Masukkan koordinat setiap titik pengujian untuk "
        "menampilkan persebarannya pada peta."
    )

    data = get_data()
    titik = data["Titik"].astype(str).unique().tolist()

    if "lokasi_data" not in st.session_state:
        st.session_state.lokasi_data = pd.DataFrame({
            "Titik": titik,
            "Latitude": [ -7.5666 ] * len(titik),
            "Longitude": [ 110.8167 + i * 0.001 for i in range(len(titik))]
        })

    lokasi = st.session_state.lokasi_data.copy()

    st.subheader("Koordinat Titik Pengujian")

    edited = st.data_editor(
        lokasi,
        num_rows="dynamic",
        use_container_width=True,
        key="lokasi_editor"
    )

    if st.button("Simpan Koordinat"):
        try:
            edited["Latitude"] = pd.to_numeric(edited["Latitude"])
            edited["Longitude"] = pd.to_numeric(edited["Longitude"])

            if not edited["Latitude"].between(-90, 90).all():
                raise ValueError("Latitude harus antara -90 dan 90.")

            if not edited["Longitude"].between(-180, 180).all():
                raise ValueError("Longitude harus antara -180 dan 180.")

            st.session_state.lokasi_data = edited
            st.success("Koordinat berhasil disimpan.")
            st.rerun()
        except Exception as e:
            st.error(str(e))

    st.subheader("Peta Persebaran")

    peta = st.session_state.lokasi_data.copy()

    if not peta.empty:
        st.map(peta.rename(columns={
            "Latitude": "latitude",
            "Longitude": "longitude"
        }), latitude="latitude", longitude="longitude")

    st.markdown("### Buka GPS / Peta")

    lat = st.number_input("Latitude", value=-7.5666, format="%.7f")
    lon = st.number_input("Longitude", value=110.8167, format="%.7f")

    if st.button("Buka Lokasi di Google Maps"):
        url = f"https://www.google.com/maps?q={lat},{lon}"
        st.markdown(f"[Buka lokasi pada Google Maps]({url})")

    st.caption(
        "Koordinat dapat diperoleh dari GPS perangkat atau Google Maps. "
        "Peta menggunakan koordinat yang dimasukkan pengguna."
    )


# ============================================================
# 14. ANALISIS PONDASI TIANG
# ============================================================

def halaman_pondasi():
    st.title("Analisis Kapasitas Pondasi Tiang")

    st.warning(
        "Perhitungan berikut merupakan estimasi akademik sederhana "
        "berbasis data qc dan JHL. Ini bukan implementasi lengkap seluruh "
        "korelasi desain Meyerhof dan tidak boleh langsung digunakan "
        "sebagai dasar desain konstruksi."
    )

    data = get_data()

    if data.empty:
        st.warning("Masukkan data sondir terlebih dahulu.")
        return

    c1, c2 = st.columns(2)

    with c1:
        titik = st.selectbox(
            "Pilih titik sondir",
            data["Titik"].astype(str).unique(),
            key="titik_pondasi"
        )

        diameter = st.number_input(
            "Diameter tiang (m)",
            min_value=0.1,
            max_value=3.0,
            value=0.50,
            step=0.05
        )

        kedalaman_tiang = st.number_input(
            "Kedalaman tiang (m)",
            min_value=1.0,
            max_value=100.0,
            value=10.0
        )

    with c2:
        fs = st.number_input(
            "Faktor keamanan",
            min_value=1.0,
            max_value=10.0,
            value=2.5,
            step=0.1
        )

        panjang_pengaruh = st.number_input(
            "Panjang zona rata-rata qc ujung (m)",
            min_value=0.5,
            max_value=5.0,
            value=1.0
        )

    if st.button("HITUNG KAPASITAS PONDASI", type="primary"):
        d = data[data["Titik"].astype(str) == titik].copy()

        if kedalaman_tiang > d["Kedalaman (m)"].max():
            st.error("Kedalaman tiang melebihi kedalaman data sondir.")
            return

        area = np.pi * (diameter ** 2) / 4
        keliling = np.pi * diameter

        # Konversi ke satuan cm
        area_cm2 = area * 10000
        keliling_cm = keliling * 100

        # qc ujung menggunakan rata-rata data di sekitar ujung
        lower = max(0, kedalaman_tiang - panjang_pengaruh)
        upper = kedalaman_tiang + panjang_pengaruh

        zona = d[
            (d["Kedalaman (m)"] >= lower) &
            (d["Kedalaman (m)"] <= upper)
        ]

        if zona.empty:
            zona = d.iloc[[(d["Kedalaman (m)"] - kedalaman_tiang).abs().argmin()]]

        qc_ujung = zona["qc (kg/cm²)"].mean()

        # Mengambil JHL pada kedalaman tiang terdekat
        idx = (d["Kedalaman (m)"] - kedalaman_tiang).abs().idxmin()
        jhl = d.loc[idx, "JHL (kg/cm)"]

        # Pendekatan estimasi sederhana:
        # Qp = qc x luas ujung
        # Qs = JHL x keliling
        Qp = qc_ujung * area_cm2
        Qs = jhl * keliling_cm

        Qult = Qp + Qs
        Qallow = Qult / fs

        st.subheader("Hasil Perhitungan")

        a, b, c = st.columns(3)

        with a:
            metric_card("Daya Dukung Ujung", rupiah_format(Qp), "kg")

        with b:
            metric_card("Daya Dukung Selimut", rupiah_format(Qs), "kg")

        with c:
            metric_card("Daya Dukung Ultimate", rupiah_format(Qult), "kg")

        st.markdown("### Kapasitas Izin")

        st.success(
            f"Estimasi kapasitas izin = **{rupiah_format(Qallow)} kg**"
        )

        st.markdown("### Detail Rumus")

        st.latex(r"Q_p = q_c \\times A_p")
        st.latex(r"Q_s = JHL \\times K")
        st.latex(r"Q_{ult} = Q_p + Q_s")
        st.latex(r"Q_{allow} = \\frac{Q_{ult}}{FS}")

        hasil = pd.DataFrame({
            "Parameter": [
                "Diameter tiang",
                "Kedalaman tiang",
                "Luas ujung",
                "Keliling",
                "qc rata-rata ujung",
                "JHL",
                "Qp",
                "Qs",
                "Q ultimate",
                "Faktor keamanan",
                "Q izin"
            ],
            "Nilai": [
                diameter,
                kedalaman_tiang,
                area_cm2,
                keliling_cm,
                qc_ujung,
                jhl,
                Qp,
                Qs,
                Qult,
                fs,
                Qallow
            ]
        })

        st.dataframe(hasil, use_container_width=True, hide_index=True)

        st.session_state.hasil_pondasi = hasil


# ============================================================
# 15. GENERATOR EXCEL
# ============================================================

def buat_excel():
    data = get_data()

    output = BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        data.to_excel(writer, sheet_name="Data Sondir", index=False)

        if "lokasi_data" in st.session_state:
            st.session_state.lokasi_data.to_excel(
                writer, sheet_name="Koordinat", index=False
            )

        ringkasan = data.groupby("Titik").agg({
            "Kedalaman (m)": ["min", "max"],
            "qc (kg/cm²)": ["min", "max", "mean"],
            "JHL (kg/cm)": ["min", "max", "mean"]
        })

        ringkasan.to_excel(writer, sheet_name="Ringkasan")

        if "hasil_pondasi" in st.session_state:
            st.session_state.hasil_pondasi.to_excel(
                writer, sheet_name="Pondasi", index=False
            )

    output.seek(0)
    return output


# ============================================================
# 16. GENERATOR PDF DENGAN GRAFIK
# ============================================================

def buat_pdf():
    data = get_data()

    if data.empty:
        raise ValueError("Data tidak tersedia.")

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="SmartTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#087E79"),
        fontSize=22,
        spaceAfter=10
    ))

    elements = []

    elements.append(Paragraph("SMARTSONDIR", styles["SmartTitle"]))
    elements.append(Paragraph(
        "LAPORAN HASIL PENGOLAHAN DATA SONDIR",
        styles["Heading2"]
    ))

    elements.append(Spacer(1, 10))

    elements.append(Paragraph(
        f"Tanggal laporan: {date.today().strftime('%d-%m-%Y')}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 15))

    # Ringkasan
    summary = [
        ["Titik", "Jumlah Data", "Kedalaman Maks. (m)",
         "qc Maks. (kg/cm²)", "JHL Maks. (kg/cm)"]
    ]

    for titik, d in data.groupby("Titik"):
        summary.append([
            str(titik),
            str(len(d)),
            f"{d['Kedalaman (m)'].max():.2f}",
            f"{d['qc (kg/cm²)'].max():.2f}",
            f"{d['JHL (kg/cm)'].max():.2f}"
        ])

    table = Table(summary, repeatRows=1)

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#087E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    # Grafik untuk setiap titik
    for titik, d in data.groupby("Titik"):

        elements.append(Paragraph(
            f"Grafik Pengujian {titik}",
            styles["Heading2"]
        ))

        fig, ax = plt.subplots(figsize=(8, 4))

        ax.plot(
            d["qc (kg/cm²)"],
            d["Kedalaman (m)"],
            marker="o",
            label="qc"
        )

        ax.set_xlabel("qc (kg/cm²)")
        ax.set_ylabel("Kedalaman (m)")
        ax.invert_yaxis()
        ax.grid(True, alpha=0.3)
        ax.legend()

        img1 = BytesIO()
        fig.savefig(img1, format="png", dpi=140, bbox_inches="tight")
        plt.close(fig)
        img1.seek(0)

        elements.append(Image(img1, width=17*cm, height=8*cm))
        elements.append(Spacer(1, 10))

        fig, ax = plt.subplots(figsize=(8, 4))

        ax.plot(
            d["JHL (kg/cm)"],
            d["Kedalaman (m)"],
            marker="o",
            color="orange",
            label="JHL"
        )

        ax.set_xlabel("JHL (kg/cm)")
        ax.set_ylabel("Kedalaman (m)")
        ax.invert_yaxis()
        ax.grid(True, alpha=0.3)
        ax.legend()

        img2 = BytesIO()
        fig.savefig(img2, format="png", dpi=140, bbox_inches="tight")
        plt.close(fig)
        img2.seek(0)

        elements.append(Image(img2, width=17*cm, height=8*cm))
        elements.append(Spacer(1, 15))

    # Tabel data
    elements.append(PageBreak())
    elements.append(Paragraph("DATA PENGUJIAN", styles["Heading1"]))

    table_data = [[
        "Titik", "Kedalaman (m)", "qc (kg/cm²)", "JHL (kg/cm)"
    ]]

    for _, row in data.iterrows():
        table_data.append([
            str(row["Titik"]),
            f"{row['Kedalaman (m)']:.2f}",
            f"{row['qc (kg/cm²)']:.2f}",
            f"{row['JHL (kg/cm)']:.2f}"
        ])

    t = Table(table_data, repeatRows=1)

    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#087E79")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 5)
    ]))

    elements.append(t)

    if "hasil_pondasi" in st.session_state:
        elements.append(Spacer(1, 20))
        elements.append(Paragraph(
            "HASIL ANALISIS PONDASI",
            styles["Heading1"]
        ))

        pondasi = st.session_state.hasil_pondasi

        pdata = [["Parameter", "Nilai"]]

        for _, row in pondasi.iterrows():
            pdata.append([str(row.iloc[0]), str(row.iloc[1])])

        pt = Table(pdata, repeatRows=1)

        pt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#087E79")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 6)
        ]))

        elements.append(pt)

    doc.build(elements)

    buffer.seek(0)
    return buffer


# ============================================================
# 17. HALAMAN LAPORAN
# ============================================================

def halaman_laporan():
    st.title("Ekspor dan Laporan")
    st.caption("Unduh hasil pengolahan data SmartSondir.")

    data = get_data()

    if data.empty:
        st.warning("Belum ada data untuk dibuat laporan.")
        return

    st.subheader("Preview Data")
    st.dataframe(data, use_container_width=True)

    st.markdown("### Download Excel")

    st.download_button(
        "⬇ Download Laporan Excel",
        data=buat_excel(),
        file_name=f"SmartSondir_{date.today()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

    st.markdown("### Download PDF")

    try:
        pdf = buat_pdf()

        st.download_button(
            "⬇ Download Laporan PDF",
            data=pdf,
            file_name=f"SmartSondir_{date.today()}.pdf",
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as e:
        st.error(f"Gagal membuat PDF: {e}")


# ============================================================
# 18. HALAMAN PANDUAN
# ============================================================

def halaman_panduan():
    st.title("Panduan Penggunaan SmartSondir")

    st.markdown("""
    SmartSondir merupakan aplikasi akademik untuk membantu
    pengolahan dan visualisasi data Cone Penetration Test (CPT).

    ### Alur Penggunaan

    **01 — Persiapkan Data**

    <div style="background:#142A3A;padding:15px;border-radius:12px;">
    ▤ Siapkan data kedalaman, qc, dan JHL dari hasil pengujian.
    </div>

    **02 — Input Data**

    Masukkan data secara manual atau unggah file Excel/CSV.

    **03 — Simulasi**

    Gunakan modul simulasi untuk membuat data contoh.

    **04 — Analisis**

    Lihat nilai maksimum, minimum, dan rata-rata parameter sondir.

    **05 — Visualisasi**

    Gunakan grafik 2D dan model 3D untuk memahami karakteristik data.

    **06 — Lokasi Pengujian**

    Masukkan koordinat latitude dan longitude setiap titik.

    **07 — Pondasi Tiang**

    Gunakan modul perhitungan untuk memperoleh estimasi kapasitas pondasi.

    **08 — Laporan**

    Ekspor hasil pengolahan ke format Excel atau PDF.

    ---
    ### Format Data

    | Kolom | Satuan |
    |---|---|
    | Kedalaman (m) | meter |
    | qc (kg/cm²) | kg/cm² |
    | JHL (kg/cm) | kg/cm |

    ### Catatan Teknis

    - Pastikan data yang dimasukkan berasal dari pengujian yang benar.
    - Periksa satuan sebelum melakukan analisis.
    - Interpretasi tanah memerlukan data pendukung.
    - Hasil estimasi pondasi harus diverifikasi dengan metode desain
      yang sesuai dan data geoteknik lengkap.
    """, unsafe_allow_html=True)


# ============================================================
# 19. PENGATURAN TAMPILAN
# ============================================================

def pengaturan():
    st.title("Pengaturan Tampilan")

    theme = st.selectbox(
        "Tema aplikasi",
        ["Dark Engineering", "Light Engineering"],
        index=0 if st.session_state.theme == "Dark Engineering" else 1
    )

    accent = st.selectbox(
        "Warna aksen",
        {
            "Turquoise": "#16C7B5",
            "Blue": "#3B82F6",
            "Green": "#22C55E",
            "Orange": "#F59E0B",
            "Purple": "#A78BFA"
        }.keys()
    )

    if st.button("Terapkan Pengaturan", type="primary"):
        st.session_state.theme = theme

        color_map = {
            "Turquoise": "#16C7B5",
            "Blue": "#3B82F6",
            "Green": "#22C55E",
            "Orange": "#F59E0B",
            "Purple": "#A78BFA"
        }

        st.session_state.accent = color_map[accent]
        st.success("Pengaturan berhasil diterapkan.")
        st.rerun()


# ============================================================
# 20. ROUTER APLIKASI
# ============================================================

if not st.session_state.started:

    halaman_welcome()

else:

    with st.sidebar:
        st.markdown("## SMARTSONDIR")
        st.caption("Engineering Control Center")
        st.divider()

        st.markdown("### Navigasi")

        for name, info in MENU.items():
            if st.button(
                f"{info[0]}  {name}",
                key=f"side_{name}",
                use_container_width=True,
                type="primary" if st.session_state.page == name else "secondary"
            ):
                pindah_halaman(name)
                st.rerun()

        st.divider()

        if st.button("⚙ Pengaturan Tampilan", use_container_width=True):
            pindah_halaman("Pengaturan")
            st.rerun()

        st.caption("SmartSondir Academic Edition")

    st.markdown(
        f"""
        <div class="brand">
        SMARTSONDIR / {st.session_state.page.upper()}
        </div>
        """,
        unsafe_allow_html=True
    )

    navigasi()

    st.divider()

    page = st.session_state.page

    if page == "Beranda":
        halaman_beranda()

    elif page == "Input Data":
        halaman_input()

    elif page == "Simulasi":
        halaman_simulasi()

    elif page == "Analisis":
        halaman_analisis()

    elif page == "Visualisasi 2D":
        halaman_2d()

    elif page == "Visualisasi 3D":
        halaman_3d()

    elif page == "Peta Lokasi":
        halaman_peta()

    elif page == "Pondasi Tiang":
        halaman_pondasi()

    elif page == "Laporan":
        halaman_laporan()

    elif page == "Panduan":
        halaman_panduan()

    elif page == "Pengaturan":
        pengaturan()

    st.divider()

    st.markdown(
        """
        <center>
        <small style="color:#94A3B8;">
        SMARTSONDIR © 2026 | Geotechnical Engineering Platform
        </small>
        </center>
        """,
        unsafe_allow_html=True
    )
