
# ============================================================
# SMARTSONDIR
# Aplikasi Pengolahan dan Visualisasi Data Sondir
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io
import math
import json
import base64
from datetime import datetime

# ============================================================
# KONFIGURASI APLIKASI
# ============================================================

st.set_page_config(
    page_title="SmartSondir",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# DATA DASAR
# ============================================================

KOLOM = [
    "Kedalaman (m)",
    "qc (kg/cm2)",
    "JHL (kg/cm)"
]

DATA_CONTOH = pd.DataFrame({
    "Kedalaman (m)": [
        0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5,
        5, 5.5, 6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5, 10
    ],
    "qc (kg/cm2)": [
        5, 7, 9, 12, 15, 18, 20, 22, 25, 28,
        30, 32, 35, 38, 40, 42, 45, 48, 50, 53, 55
    ],
    "JHL (kg/cm)": [
        0, 3, 7, 12, 18, 25, 33, 42, 52, 63,
        75, 88, 102, 117, 133, 150, 168, 187, 207, 228, 250
    ]
})

# ============================================================
# PENGATURAN WARNA
# ============================================================

if "warna_latar" not in st.session_state:
    st.session_state.warna_latar = "#F2F6FC"

if "warna_aksen" not in st.session_state:
    st.session_state.warna_aksen = "#087EA4"

if "warna_teks" not in st.session_state:
    st.session_state.warna_teks = "#172B4D"

if "tema" not in st.session_state:
    st.session_state.tema = "Ocean Engineering"

# ============================================================
# CSS TAMPILAN
# ============================================================

def terapkan_tampilan():
    latar = st.session_state.warna_latar
    aksen = st.session_state.warna_aksen
    teks = st.session_state.warna_teks

    st.markdown(f"""
    <style>
    .stApp {{
        background: {latar};
        color: {teks};
    }}

    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #10243D, #173B5E);
    }}

    [data-testid="stSidebar"] * {{
        color: white;
    }}

    .hero {{
        padding: 35px;
        border-radius: 20px;
        background: linear-gradient(120deg, #10243D, {aksen});
        color: white;
        margin-bottom: 25px;
    }}

    .hero h1 {{
        color: white;
        font-size: 42px;
        font-weight: 800;
    }}

    .hero p {{
        color: #E7F5FF;
        font-size: 17px;
    }}

    .kartu {{
        background: white;
        padding: 20px;
        border-radius: 15px;
        border: 1px solid #DCE5EF;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 12px;
        color: #172B4D;
    }}

    .kartu h3 {{
        color: #10243D;
    }}

    .judul-bagian {{
        color: {aksen};
        font-size: 25px;
        font-weight: 800;
        margin-top: 15px;
    }}

    div.stButton > button {{
        background: {aksen};
        color: white;
        border: none;
        border-radius: 9px;
        padding: 9px 20px;
        font-weight: 600;
    }}

    div.stButton > button:hover {{
        background: #075B7A;
        color: white;
    }}

    [data-testid="stMetric"] {{
        background: white;
        padding: 15px;
        border-radius: 12px;
        border: 1px solid #DCE5EF;
    }}
    </style>
    """, unsafe_allow_html=True)


terapkan_tampilan()

# ============================================================
# INISIALISASI SESSION STATE
# ============================================================

STATE_DEFAULT = {
    "halaman": "Beranda",
    "data_sondir": DATA_CONTOH.copy(),
    "nama_proyek": "Proyek Sondir 01",
    "lokasi": "Lokasi belum ditentukan",
    "latitude": None,
    "longitude": None,
    "titik_sondir": [],
    "simulasi_aktif": False,
    "kedalaman_simulasi": 0.0,
    "hasil_pondasi": None,
    "detail_alat": None,
    "detail_prosedur": None
}

for key, value in STATE_DEFAULT.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# FUNGSI NAVIGASI
# ============================================================

def pindah_halaman(nama):
    st.session_state.halaman = nama


# ============================================================
# ILUSTRASI VEKTOR ALAT SONDlR
# ============================================================

def ilustrasi_alat(nama, besar=False):
    ukuran = "230px" if besar else "125px"

    gambar = {
        "Mesin sondir": """
        <svg viewBox="0 0 220 160">
          <rect x="60" y="25" width="100" height="100"
                rx="8" fill="#DCE8F2" stroke="#183B5B" stroke-width="5"/>
          <rect x="85" y="8" width="50" height="20"
                rx="4" fill="#F4B942"/>
          <rect x="105" y="30" width="10" height="105" fill="#183B5B"/>
          <rect x="25" y="125" width="170" height="12"
                rx="4" fill="#183B5B"/>
          <circle cx="110" cy="75" r="18" fill="#F4B942"/>
          <path d="M110 58 L110 92 M93 75 L127 75"
                stroke="#183B5B" stroke-width="4"/>
        </svg>
        """,
        "Manometer": """
        <svg viewBox="0 0 220 160">
          <circle cx="110" cy="75" r="55"
                  fill="#F8FAFC" stroke="#183B5B" stroke-width="7"/>
          <path d="M75 95 A40 40 0 0 1 145 95"
                fill="none" stroke="#087EA4" stroke-width="5"/>
          <path d="M110 75 L140 45"
                stroke="#D97706" stroke-width="5"/>
          <circle cx="110" cy="75" r="7" fill="#183B5B"/>
          <text x="110" y="120" font-size="13"
                text-anchor="middle" fill="#183B5B">PRESSURE</text>
        </svg>
        """,
        "Stang sondir": """
        <svg viewBox="0 0 220 160">
          <rect x="100" y="15" width="20" height="120"
                rx="5" fill="#9AA9B7" stroke="#183B5B" stroke-width="4"/>
          <rect x="87" y="35" width="46" height="9" fill="#F4B942"/>
          <rect x="87" y="85" width="46" height="9" fill="#F4B942"/>
          <path d="M110 135 L100 150 L120 150 Z" fill="#183B5B"/>
        </svg>
        """,
        "Stang dalam": """
        <svg viewBox="0 0 220 160">
          <rect x="102" y="15" width="16" height="120"
                rx="4" fill="#B7C5D1" stroke="#183B5B" stroke-width="3"/>
          <rect x="93" y="30" width="34" height="7" fill="#F4B942"/>
          <rect x="93" y="60" width="34" height="7" fill="#F4B942"/>
          <rect x="93" y="90" width="34" height="7" fill="#F4B942"/>
        </svg>
        """,
        "Konus": """
        <svg viewBox="0 0 220 160">
          <rect x="100" y="15" width="20" height="60" fill="#AAB7C4"/>
          <path d="M100 75 L120 75 L110 140 Z"
                fill="#F4B942" stroke="#183B5B" stroke-width="4"/>
        </svg>
        """,
        "Bikonus": """
        <svg viewBox="0 0 220 160">
          <rect x="100" y="8" width="20" height="35" fill="#AAB7C4"/>
          <path d="M85 43 L135 43 L110 85 Z"
                fill="#F4B942" stroke="#183B5B" stroke-width="3"/>
          <rect x="90" y="85" width="40" height="25"
                fill="#AAB7C4" stroke="#183B5B" stroke-width="3"/>
          <path d="M90 110 L130 110 L110 150 Z"
                fill="#F4B942" stroke="#183B5B" stroke-width="3"/>
        </svg>
        """,
        "Jangkar spiral": """
        <svg viewBox="0 0 220 160">
          <path d="M110 10 L110 145"
                stroke="#183B5B" stroke-width="7"/>
          <path d="M110 45 C55 45 55 85 110 85
                   C165 85 165 125 110 125"
                fill="none" stroke="#F4B942" stroke-width="8"/>
        </svg>
        """,
        "Ambang penekan": """
        <svg viewBox="0 0 220 160">
          <rect x="40" y="60" width="140" height="20"
                rx="5" fill="#F4B942" stroke="#183B5B" stroke-width="4"/>
          <rect x="65" y="80" width="15" height="55" fill="#183B5B"/>
          <rect x="140" y="80" width="15" height="55" fill="#183B5B"/>
        </svg>
        """,
        "Engkol pemutar": """
        <svg viewBox="0 0 220 160">
          <circle cx="110" cy="80" r="35"
                  fill="#DCE8F2" stroke="#183B5B" stroke-width="7"/>
          <path d="M110 80 L160 35"
                stroke="#F4B942" stroke-width="9"/>
          <circle cx="165" cy="30" r="12" fill="#183B5B"/>
        </svg>
        """,
        "Waterpass": """
        <svg viewBox="0 0 220 160">
          <rect x="25" y="55" width="170" height="48"
                rx="10" fill="#F4B942" stroke="#183B5B" stroke-width="5"/>
          <rect x="75" y="65" width="70" height="28"
                rx="14" fill="#E8F5FC" stroke="#183B5B" stroke-width="3"/>
          <circle cx="110" cy="79" r="8" fill="#087EA4"/>
        </svg>
        """
    }

    svg = gambar.get(nama, "")
    st.markdown(
        f"""
        <div style="text-align:center;background:#F0F5FA;
                    border-radius:15px;padding:12px;">
            <div style="width:{ukuran};max-width:100%;
                        margin:auto;">{svg}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# MATERI PUSAT PEMBELAJARAN
# ============================================================

MATERI_ALAT = {
    "Mesin sondir": {
        "fungsi": "Mesin utama yang memberikan gaya tekan untuk mendorong rangkaian stang dan konus ke dalam tanah.",
        "cara": "Tempatkan mesin pada posisi stabil, pastikan rangka terpasang kuat, lalu operasikan sistem penekan sesuai petunjuk alat."
    },
    "Manometer": {
        "fungsi": "Menunjukkan tekanan pada sistem hidrolik atau tekanan yang dibaca oleh instrumen.",
        "cara": "Periksa kondisi manometer, sambungan, dan rentang pembacaan. Interpretasi tekanan menjadi nilai qc harus mengikuti prosedur kalibrasi alat."
    },
    "Stang sondir": {
        "fungsi": "Rangkaian batang yang meneruskan gaya tekan menuju ujung konus.",
        "cara": "Sambungkan batang secara bertahap dan pastikan sambungan terpasang dengan baik serta segaris."
    },
    "Stang dalam": {
        "fungsi": "Bagian batang dalam pada sistem sondir yang meneruskan gerakan atau gaya sesuai konstruksi alat.",
        "cara": "Pasang sesuai urutan dan tipe alat, lalu periksa kelancaran geraknya."
    },
    "Konus": {
        "fungsi": "Ujung penetrasi yang digunakan untuk mengukur tahanan penetrasi ujung tanah.",
        "cara": "Pasang pada ujung rangkaian batang dan periksa kondisi permukaan serta sambungannya."
    },
    "Bikonus": {
        "fungsi": "Sistem konus ganda yang pada konfigurasi tertentu digunakan untuk memperoleh tahanan konus dan hambatan lekat selimut.",
        "cara": "Pasang sesuai konfigurasi alat dan prosedur pembacaan yang berlaku."
    },
    "Jangkar spiral": {
        "fungsi": "Membantu menahan rangka mesin agar tidak terangkat atau bergeser saat pengujian.",
        "cara": "Pasang jangkar pada tanah yang memadai dan hubungkan dengan sistem penahan mesin."
    },
    "Ambang penekan": {
        "fungsi": "Bagian rangka yang membantu menyalurkan dan menahan gaya dari sistem penekan.",
        "cara": "Pastikan posisinya terpasang kokoh dan tidak miring."
    },
    "Engkol pemutar": {
        "fungsi": "Membantu memutar bagian mekanis tertentu pada peralatan sondir.",
        "cara": "Gunakan sesuai mekanisme alat, tanpa memberikan gaya berlebihan."
    },
    "Waterpass": {
        "fungsi": "Memeriksa kerataan posisi rangka mesin.",
        "cara": "Letakkan pada bidang acuan rangka dan sesuaikan posisi mesin sampai gelembung berada di posisi yang ditentukan."
    }
}

# ============================================================
# PROSEDUR PEMASANGAN
# ============================================================

PROSEDUR = [
    ("Persiapan lokasi", "Bersihkan area pengujian dan pastikan lokasi aman serta cukup stabil."),
    ("Pemasangan jangkar", "Pasang jangkar atau sistem penahan sesuai kondisi tanah dan konstruksi alat."),
    ("Penempatan mesin", "Tempatkan mesin pada titik pengujian dan pastikan rangka stabil."),
    ("Pemeriksaan kerataan", "Gunakan waterpass untuk memeriksa posisi rangka."),
    ("Pemasangan stang dan konus", "Rangkai stang dan pasang konus atau bikonus sesuai tipe alat."),
    ("Pemeriksaan sistem", "Periksa sambungan hidrolik, manometer, dan komponen pengaman sebelum pengujian.")
]

# ============================================================
# HEADER APLIKASI
# ============================================================

def tampilkan_header():
    st.markdown("""
    <div class="hero">
        <h1>SmartSondir</h1>
        <p>Smart Geotechnical Analysis & Visualization</p>
        <p>Platform pembelajaran, pengolahan, dan visualisasi data sondir.</p>
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HALAMAN BERANDA
# ============================================================

def halaman_beranda():
    tampilkan_header()

    st.markdown("## Selamat Datang di SmartSondir")
    st.write(
        "SmartSondir membantu pengguna memahami proses pengujian sondir, "
        "mengolah data lapangan, dan menyajikan hasil analisis geoteknik "
        "dalam bentuk tabel, grafik, serta visualisasi."
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("""
        <div class="kartu">
        <h3>📚 Learning Center</h3>
        <p>Pelajari komponen alat dan prosedur pengujian sondir.</p>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown("""
        <div class="kartu">
        <h3>📊 Data Analysis</h3>
        <p>Masukkan dan analisis data qc serta JHL.</p>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown("""
        <div class="kartu">
        <h3>🌐 Visualization</h3>
        <p>Lihat profil tanah, grafik, peta, dan visualisasi 3D.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### Mulai menggunakan SmartSondir")

    if st.button("Mulai Pembelajaran →", use_container_width=True):
        pindah_halaman("Pusat Pembelajaran")
        st.rerun()


# ============================================================
# HALAMAN PUSAT PEMBELAJARAN
# ============================================================

def halaman_pembelajaran():
    tampilkan_header()

    st.markdown("## Pusat Pembelajaran Alat Sondir")
    st.write(
        "Pilih salah satu komponen untuk melihat ilustrasi, fungsi, "
        "dan cara penggunaannya."
    )

    if st.session_state.detail_alat:
        nama = st.session_state.detail_alat
        materi = MATERI_ALAT[nama]

        if st.button("← Kembali ke daftar alat"):
            st.session_state.detail_alat = None
            st.rerun()

        st.markdown(f"### {nama}")
        c1, c2 = st.columns([1, 2])

        with c1:
            ilustrasi_alat(nama, besar=True)

        with c2:
            st.markdown("**Fungsi alat**")
            st.write(materi["fungsi"])
            st.markdown("**Cara pemasangan atau penggunaan**")
            st.write(materi["cara"])

        return

    daftar = list(MATERI_ALAT.keys())

    for awal in range(0, len(daftar), 2):
        kolom = st.columns(2)

        for posisi, nama in enumerate(daftar[awal:awal+2]):
            with kolom[posisi]:
                with st.container(border=True):
                    ilustrasi_alat(nama)
                    st.markdown(f"### {nama}")
                    st.write(MATERI_ALAT[nama]["fungsi"])

                    if st.button(
                        f"Pelajari {nama}",
                        key=f"alat_{awal}_{posisi}",
                        use_container_width=True
                    ):
                        st.session_state.detail_alat = nama
                        st.rerun()

    st.markdown("---")
    st.markdown("## Prosedur Pemasangan Alat Sondir")

    if st.session_state.detail_prosedur is not None:
        nomor = st.session_state.detail_prosedur
        judul, uraian = PROSEDUR[nomor]

        if st.button("← Kembali ke prosedur"):
            st.session_state.detail_prosedur = None
            st.rerun()

        st.markdown(f"### Tahap {nomor + 1}: {judul}")
        st.info(uraian)

    else:
        for i, (judul, uraian) in enumerate(PROSEDUR):
            with st.container(border=True):
                st.markdown(f"**Tahap {i+1} — {judul}**")
                st.write(uraian)

                if st.button("Lihat tahap", key=f"prosedur_{i}"):
                    st.session_state.detail_prosedur = i
                    st.rerun()

    st.warning(
        "Catatan: susunan komponen dan urutan pemasangan dapat berbeda "
        "menurut jenis alat sondir. Selalu ikuti manual alat dan prosedur "
        "pengujian yang berlaku."
    )


# ============================================================
# SIDEBAR NAVIGASI
# ============================================================

with st.sidebar:
    st.markdown("# 🏗️ SmartSondir")
    st.caption("Geotechnical Engineering Platform")
    st.markdown("---")

    MENU = [
        "Beranda",
        "Pusat Pembelajaran",
        "Lokasi Pengujian",
        "Input Data Sondir",
        "Simulasi Sondir",
        "Analisis Data",
        "Perhitungan Pondasi",
        "Grafik Visualisasi",
        "Peta Lokasi",
        "Peta Persebaran qc 3D",
        "Multi Titik Sondir",
        "Laporan PDF & Excel"
    ]

    for item in MENU:
        if st.button(
            item,
            key=f"menu_{item}",
            use_container_width=True
        ):
            pindah_halaman(item)
            st.rerun()

    st.markdown("---")
    st.markdown("### 🎨 Pengaturan Tampilan")

    tema = st.selectbox(
        "Pilih tema",
        [
            "Ocean Engineering",
            "Forest Engineering",
            "Clean Light",
            "Dark Engineering",
            "Custom"
        ],
        key="pilihan_tema"
    )

    if tema == "Ocean Engineering":
        st.session_state.warna_latar = "#F2F6FC"
        st.session_state.warna_aksen = "#087EA4"
        st.session_state.warna_teks = "#172B4D"

    elif tema == "Forest Engineering":
        st.session_state.warna_latar = "#F0F5F0"
        st.session_state.warna_aksen = "#28734D"
        st.session_state.warna_teks = "#183B2A"

    elif tema == "Clean Light":
        st.session_state.warna_latar = "#FFFFFF"
        st.session_state.warna_aksen = "#475569"
        st.session_state.warna_teks = "#172033"

    elif tema == "Dark Engineering":
        st.session_state.warna_latar = "#17212F"
        st.session_state.warna_aksen = "#16A6C9"
        st.session_state.warna_teks = "#F1F5F9"

    elif tema == "Custom":
        st.session_state.warna_latar = st.color_picker(
            "Warna latar", st.session_state.warna_latar
        )
        st.session_state.warna_aksen = st.color_picker(
            "Warna aksen", st.session_state.warna_aksen
        )

    st.caption("Logo resmi akan ditambahkan pada tahap berikutnya.")
    # ============================================================
# MENAMPILKAN HALAMAN SESUAI MENU YANG DIPILIH
# ============================================================

halaman = st.session_state.halaman

if halaman == "Beranda":
    halaman_beranda()

elif halaman == "Pusat Pembelajaran":
    halaman_pembelajaran()

else:
    st.markdown("# " + halaman)
    st.info(
        "Halaman ini sedang dalam tahap pengembangan. "
        "Fitur lengkap akan ditambahkan pada bagian kode berikutnya."
    )
