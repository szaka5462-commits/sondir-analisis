# ============================================================
# SMARTSONDIR - Aplikasi Pengolahan dan Analisis Data Sondir
# Versi: 5.0 | Single-file Streamlit application
# Jalankan: streamlit run app.py
# ============================================================

import io
import base64
import math
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# PDF/report dependencies
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image as RLImage, PageBreak, KeepTogether
)

APP_NAME = "SmartSondir"
VERSION = "5.0"

st.set_page_config(
    page_title="SmartSondir | Analisis Data Sondir",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------------- STYLE & ANIMATION --------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --navy:#10243A; --navy2:#183B56; --teal:#20C6B5; --ice:#EAF4F5; --ink:#172B3A; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:#F4F7FA; color:var(--ink); }
section[data-testid="stSidebar"] { background:#10243A; }
section[data-testid="stSidebar"] * { color:#F4FAFC !important; }
section[data-testid="stSidebar"] .stRadio label { background:rgba(255,255,255,.07); border-radius:10px; padding:7px 10px; margin:3px 0; }
h1,h2,h3 { color:#10243A; font-family:'Manrope',sans-serif; }
p, label, span { color:inherit; }
div.stButton > button {
  border:0; border-radius:12px; background:linear-gradient(110deg,#20C6B5,#159D9B);
  color:#062B36; font-weight:800; padding:.65rem 1.2rem; transition:all .22s ease;
}
div.stButton > button:hover { transform:translateY(-2px); box-shadow:0 8px 22px #20C6B544; color:#062B36; }
.hero {
  background:radial-gradient(circle at 85% 15%,#287B8A 0,#183B56 35%,#10243A 75%);
  border-radius:26px; padding:38px 42px; color:white; min-height:310px;
  position:relative; overflow:hidden; box-shadow:0 18px 50px #10243A22;
}
.hero h1 { color:white; font-size:clamp(2.2rem,5vw,4rem); line-height:1.05; margin:8px 0 12px; }
.hero p { color:#D7E9EE; font-size:1.05rem; max-width:650px; }
.eyebrow { color:#71E2D5; font-weight:800; letter-spacing:2px; font-size:.78rem; }
.hero-art { position:absolute; right:4%; top:8%; width:34%; min-width:210px; opacity:.96; animation:floaty 4s ease-in-out infinite; }
@keyframes floaty { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-12px)} }
@keyframes fadeUp { from{opacity:0;transform:translateY(18px)} to{opacity:1;transform:translateY(0)} }
@keyframes pulseGlow { 0%,100%{box-shadow:0 0 0 0 #20C6B555} 50%{box-shadow:0 0 0 13px #20C6B500} }
@keyframes drill { 0%,100%{transform:translateY(0)} 50%{transform:translateY(9px)} }
@keyframes arm { 0%,100%{transform:rotate(-8deg)} 50%{transform:rotate(8deg)} }
@keyframes progress { from{width:0} to{width:100%} }
.fade-up { animation:fadeUp .7s ease both; }
.feature-card {
 background:white; border:1px solid #E3EBF0; border-radius:18px; padding:20px;
 min-height:155px; box-shadow:0 8px 24px #183B560A; transition:.25s ease;
}
.feature-card:hover { transform:translateY(-5px); box-shadow:0 14px 30px #183B5618; border-color:#20C6B5; }
.feature-icon { font-size:2rem; margin-bottom:8px; }
.feature-card h3 { font-size:1.05rem; margin:0 0 7px; color:#10243A; }
.feature-card p { color:#587080; font-size:.9rem; margin:0; }
.metric-card { background:white; border:1px solid #E3EBF0; border-radius:16px; padding:17px 18px; }
.metric-label { color:#6A7D8A; font-size:.82rem; font-weight:600; }
.metric-value { color:#10243A; font-size:1.7rem; font-weight:800; margin-top:4px; }
.section-kicker { color:#159D9B; font-size:.76rem; font-weight:800; letter-spacing:1.5px; }
.light-panel { background:#FFFFFF; border:1px solid #E2EAF0; padding:20px; border-radius:16px; }
.note { background:#E8F7F5; border-left:4px solid #20C6B5; padding:12px 15px; border-radius:8px; color:#173B45; }
.small-muted { color:#6A7D8A; font-size:.85rem; }
.dashboard-choice {
 background:white; color:#10243A; border:1px solid #DCE7ED; border-radius:18px;
 padding:20px; min-height:155px; box-shadow:0 8px 24px #183B560A;
}
div[data-testid="stDataFrame"] { border-radius:12px; overflow:hidden; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# -------------------------- INLINE ILLUSTRATIONS --------------------------
WELCOME_SVG = """
<svg viewBox="0 0 440 300" xmlns="http://www.w3.org/2000/svg">
 <defs><linearGradient id="g" x1="0" x2="1"><stop stop-color="#20C6B5"/><stop offset="1" stop-color="#A4F2E8"/></linearGradient></defs>
 <circle cx="280" cy="130" r="112" fill="#FFFFFF" opacity=".07"/>
 <path d="M65 255H390" stroke="#A4D8D9" stroke-width="5" stroke-linecap="round"/>
 <path d="M115 255L160 65L205 255M137 165H185M128 205H195" stroke="#D8F2F2" stroke-width="9" fill="none" stroke-linecap="round"/>
 <path d="M160 65L255 65L330 255M255 65L190 255" stroke="url(#g)" stroke-width="8" fill="none" stroke-linecap="round"/>
 <path d="M160 65L255 65M184 112H273M202 160H291M218 208H310" stroke="#8DE6DC" stroke-width="5"/>
 <rect x="245" y="62" width="24" height="38" rx="6" fill="#20C6B5"/>
 <path d="M257 100V218" stroke="#F1FFFF" stroke-width="7" stroke-dasharray="8 7"/>
 <path d="M238 218H276L267 246H247Z" fill="#20C6B5"/>
 <circle cx="350" cy="68" r="16" fill="#20C6B5" opacity=".8"/>
 <path d="M343 68h14M350 61v14" stroke="#10243A" stroke-width="3"/>
 <path d="M70 255l-12 18h24zM385 255l-12 18h24z" fill="#20C6B5"/>
</svg>
"""

DASH_ILLUSTRATIONS = {
    "Pengolahan Data": "📊",
    "Analisis & Visualisasi": "📈",
    "Simulasi Pengujian": "🏗️",
    "Fondasi Tiang": "🧱",
    "Laporan": "📑",
    "Panduan": "🧭",
}

def operator_svg():
    return """
    <div style="background:linear-gradient(135deg,#10243A,#1B5264);border-radius:20px;padding:15px;color:white;">
    <div style="font-weight:800;color:#7DE5D9;letter-spacing:1px;font-size:12px">SIMULASI LAPANGAN SMARTSONDIR</div>
    <svg viewBox="0 0 620 300" width="100%" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 260H600" stroke="#A7D7D5" stroke-width="4"/>
      <path d="M210 260L260 40L310 260M235 150H285M225 205H300" stroke="#D6F1F0" stroke-width="9" fill="none"/>
      <path d="M260 40H410L485 260M410 40L310 260" stroke="#4ED6C8" stroke-width="8" fill="none"/>
      <path d="M260 40H410M282 90H427M300 140H445M318 190H464" stroke="#8DE8DF" stroke-width="4"/>
      <g style="animation:drill 1.1s ease-in-out infinite">
       <rect x="397" y="34" width="28" height="43" rx="6" fill="#20C6B5"/>
       <path d="M411 77V223" stroke="#FFFFFF" stroke-width="7" stroke-dasharray="8 6"/>
       <path d="M394 223H428L421 252H401Z" fill="#20C6B5"/>
      </g>
      <g transform="translate(90 125)">
       <circle cx="35" cy="22" r="18" fill="#F1B88E"/>
       <path d="M17 20Q35 -5 53 20" fill="#F5C84C"/>
       <path d="M16 47Q35 35 54 47L62 112H8Z" fill="#F2B83F"/>
       <path d="M14 53L-3 93M54 53L72 92" stroke="#F1B88E" stroke-width="10" stroke-linecap="round" style="transform-origin:54px 53px;animation:arm 1.5s ease-in-out infinite"/>
       <path d="M20 112L13 145M45 112L53 145" stroke="#DCEAF0" stroke-width="12" stroke-linecap="round"/>
       <path d="M8 145H22M47 145H62" stroke="#152F43" stroke-width="9" stroke-linecap="round"/>
      </g>
      <g fill="#7DE5D9"><circle cx="520" cy="70" r="5"/><circle cx="550" cy="105" r="3"/><circle cx="500" cy="130" r="4"/></g>
    </svg>
    <div style="font-size:12px;color:#D6E9ED">Ilustrasi animasi konseptual alat dan operator. Bukan rekaman atau kendali alat lapangan.</div>
    </div>
    """

def equipment_svg():
    return """
    <div style="background:#10243A;padding:18px;border-radius:18px;color:white">
    <h3 style="color:#7DE5D9">KOMPONEN UTAMA ALAT SONDIR</h3>
    <svg viewBox="0 0 700 390" width="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="steel" x2="1">
          <stop stop-color="#DDE8EC"/>
          <stop offset="1" stop-color="#829BA9"/>
        </linearGradient>
      </defs>
      <!-- Rangka -->
      <path d="M230 325 L290 45 L350 325 M260 190 H320 M250 245 H335"
        fill="none" stroke="#DDE8EC" stroke-width="13"/>
      <path d="M290 45 H460 L535 325 M460 45 L350 325"
        fill="none" stroke="#20C6B5" stroke-width="11"/>
      <path d="M290 45 H460 M310 105 H480 M325 165 H500 M340 225 H520"
        stroke="#8DE5DC" stroke-width="6"/>
      <!-- Sistem penekan -->
      <rect x="410" y="35" width="65" height="55" rx="8"
        fill="#E3A43B" stroke="#FFF" stroke-width="3"/>
      <rect x="434" y="90" width="18" height="190" fill="url(#steel)"/>
      <!-- Pipa sondir -->
      <rect x="438" y="145" width="10" height="180" fill="#DDE8EC"/>
      <!-- Konus -->
      <path d="M430 325 H456 L443 365 Z" fill="#20C6B5"/>
      <!-- Permukaan tanah -->
      <path d="M70 325 H630" stroke="#A6C6B7" stroke-width="5"/>
      <path d="M70 330 H630 V380 H70Z" fill="#A77B50" opacity=".35"/>
      <!-- Label -->
      <g font-family="Arial" font-size="15" fill="#FFFFFF">
        <path d="M475 55 L555 35 H665" stroke="#F3C66A" stroke-width="2" fill="none"/>
        <text x="555" y="25">Sistem penekan</text>
        <path d="M450 175 L555 145 H665" stroke="#7DE5D9" stroke-width="2" fill="none"/>
        <text x="555" y="137">Batang sondir</text>
        <path d="M450 345 L555 345 H665" stroke="#7DE5D9" stroke-width="2" fill="none"/>
        <text x="555" y="338">Konus</text>
        <path d="M270 210 L160 175 H35" stroke="#FFFFFF" stroke-width="2" fill="none"/>
        <text x="35" y="165">Rangka alat</text>
        <path d="M280 325 L160 355 H35" stroke="#FFFFFF" stroke-width="2" fill="none"/>
        <text x="35" y="350">Permukaan tanah</text>
      </g>
    </svg>
    </div>
    """

# -------------------------- SESSION STATE --------------------------
defaults = {
    "started": False,
    "page": "Dashboard",
    "data": pd.DataFrame({
        "Kedalaman (m)": [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5],
        "qc (kg/cm²)": [5, 7, 10, 12, 15, 18, 21, 25, 29, 32, 36],
        "JHL (kg/cm)": [0, 4, 9, 15, 22, 30, 40, 52, 65, 80, 97],
    }),
    "location": "",
    "latitude": "",
    "longitude": "",
    "test_name": "Pengujian Sondir 01",
    "operator_progress": 65,
    "pile_diameter": 0.5,
    "pile_depth": 10.0,
    "safety_factor": 2.5,
    "dashboard_choice": "Dashboard",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# -------------------------- HELPERS --------------------------
REQUIRED_COLS = ["Kedalaman (m)", "qc (kg/cm²)", "JHL (kg/cm)"]

def normalize_data(df):
    df = df.copy()
    df.columns = [str(c).strip() for c in df.columns]
    aliases = {
        "kedalaman": "Kedalaman (m)", "depth": "Kedalaman (m)", "kedalaman (m)": "Kedalaman (m)",
        "qc": "qc (kg/cm²)", "qc (kg/cm2)": "qc (kg/cm²)", "qc (kg/cm²)": "qc (kg/cm²)",
        "jhl": "JHL (kg/cm)", "jhl (kg/cm)": "JHL (kg/cm)",
    }
    rename = {}
    for c in df.columns:
        key = c.lower().replace("_", " ").strip()
        if key in aliases:
            rename[c] = aliases[key]
    df = df.rename(columns=rename)
    missing = [c for c in REQUIRED_COLS if c not in df.columns]
    if missing:
        raise ValueError("Kolom belum lengkap. Dibutuhkan: " + ", ".join(REQUIRED_COLS))
    for c in REQUIRED_COLS:
        df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ".", regex=False), errors="coerce")
    df = df.dropna(subset=REQUIRED_COLS)
    if df.empty:
        raise ValueError("Tidak ada baris numerik yang valid.")
    if (df[REQUIRED_COLS] < 0).any().any():
        raise ValueError("Kedalaman, qc, dan JHL tidak boleh bernilai negatif.")
    df = df.sort_values("Kedalaman (m)").drop_duplicates("Kedalaman (m)", keep="last").reset_index(drop=True)
    return df

def make_qc_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["qc (kg/cm²)"], y=df["Kedalaman (m)"], mode="lines+markers",
                             name="qc", line=dict(color="#159D9B", width=3), marker=dict(size=7)))
    fig.update_layout(title="Profil Nilai qc terhadap Kedalaman", xaxis_title="qc (kg/cm²)",
                      yaxis_title="Kedalaman (m)", template="plotly_white", height=430,
                      margin=dict(l=20,r=20,t=55,b=20))
    fig.update_yaxes(autorange="reversed")
    return fig

def make_jhl_chart(df):
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["JHL (kg/cm)"], y=df["Kedalaman (m)"], mode="lines+markers",
                             name="JHL", line=dict(color="#E39A38", width=3), marker=dict(size=7)))
    fig.update_layout(title="Profil JHL terhadap Kedalaman", xaxis_title="JHL (kg/cm)",
                      yaxis_title="Kedalaman (m)", template="plotly_white", height=430,
                      margin=dict(l=20,r=20,t=55,b=20))
    fig.update_yaxes(autorange="reversed")
    return fig

def make_3d_chart(df):
    # Visualisasi 3D titik data sepanjang lintasan kedalaman; bukan interpolasi spasial.
    fig = go.Figure(data=[go.Scatter3d(
        x=df["Kedalaman (m)"], y=df["qc (kg/cm²)"], z=df["JHL (kg/cm)"],
        mode="lines+markers", marker=dict(size=5, color=df["qc (kg/cm²)"], colorscale="Teal"),
        line=dict(color="#159D9B", width=5), text=[f"Kedalaman {x:.2f} m" for x in df["Kedalaman (m)"]],
        hovertemplate="%{text}<br>qc: %{y}<br>JHL: %{z}<extra></extra>"
    )])
    fig.update_layout(title="Visualisasi 3D Data Sondir", scene=dict(
        xaxis_title="Kedalaman (m)", yaxis_title="qc (kg/cm²)", zaxis_title="JHL (kg/cm)"
    ), height=520, margin=dict(l=0,r=0,t=50,b=0))
    return fig

def make_qc_3d_map(df):
    # Permukaan 3D berbasis satu lintasan: sumbu X=urutan titik, Y=kedalaman, Z=qc.
    # Ini bukan peta koordinat geografis jika koordinat beberapa titik tidak tersedia.
    x = np.zeros(len(df))
    y = df["Kedalaman (m)"].to_numpy()
    z = df["qc (kg/cm²)"].to_numpy()
    fig = go.Figure(data=[go.Scatter3d(
        x=x, y=y, z=z, mode="markers+lines",
        marker=dict(size=6, color=z, colorscale="Viridis", colorbar=dict(title="qc")),
        line=dict(color="#20A99E", width=5)
    )])
    fig.update_layout(title="Sebaran qc 3D pada Satu Titik Pengujian",
        scene=dict(xaxis_title="Lintasan (relatif)", yaxis_title="Kedalaman (m)",
                   zaxis_title="qc (kg/cm²)", yaxis=dict(autorange="reversed")),
        height=500, margin=dict(l=0,r=0,t=50,b=0))
    return fig

def stats_data(df):
    return {
        "Jumlah data": len(df),
        "Kedalaman maksimum": float(df["Kedalaman (m)"].max()),
        "qc maksimum": float(df["qc (kg/cm²)"].max()),
        "qc rata-rata": float(df["qc (kg/cm²)"].mean()),
        "JHL maksimum": float(df["JHL (kg/cm)"].max()),
        "JHL rata-rata": float(df["JHL (kg/cm)"].mean()),
    }

def excel_bytes(df):
    out = io.BytesIO()
    with pd.ExcelWriter(out, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Data Sondir")
        pd.DataFrame([stats_data(df)]).to_excel(writer, index=False, sheet_name="Ringkasan")
    out.seek(0)
    return out.getvalue()

def chart_png(df, which="qc"):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    if which == "qc":
        ax.plot(df["qc (kg/cm²)"], df["Kedalaman (m)"], marker="o", linewidth=2)
        ax.set_xlabel("qc (kg/cm²)")
        ax.set_title("Profil qc terhadap Kedalaman")
    else:
        ax.plot(df["JHL (kg/cm)"], df["Kedalaman (m)"], marker="o", linewidth=2)
        ax.set_xlabel("JHL (kg/cm)")
        ax.set_title("Profil JHL terhadap Kedalaman")
    ax.set_ylabel("Kedalaman (m)")
    ax.invert_yaxis()
    ax.grid(True, alpha=.25)
    fig.tight_layout()
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    buf.seek(0)
    return buf

def pdf_bytes(df, location, test_name, latitude="", longitude=""):
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, rightMargin=1.6*cm, leftMargin=1.6*cm,
                            topMargin=1.5*cm, bottomMargin=1.5*cm)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="NavyTitle", parent=styles["Title"], textColor=colors.HexColor("#10243A"),
                              fontSize=22, leading=27, spaceAfter=8))
    styles.add(ParagraphStyle(name="Subtle", parent=styles["Normal"], textColor=colors.HexColor("#607787"),
                              fontSize=9, leading=13))
    story = [
        Paragraph("SMARTSONDIR", styles["NavyTitle"]),
        Paragraph("Laporan Pengolahan dan Analisis Data Sondir", styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(f"<b>Nama pengujian:</b> {test_name}", styles["Normal"]),
        Paragraph(f"<b>Lokasi:</b> {location or '-'}", styles["Normal"]),
        Paragraph(f"<b>Koordinat:</b> {latitude or '-'}, {longitude or '-'}", styles["Normal"]),
        Paragraph(f"<b>Tanggal laporan:</b> {datetime.now().strftime('%d-%m-%Y %H:%M')}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("1. Ringkasan Data", styles["Heading2"])
    ]
    s = stats_data(df)
    summary = [["Parameter", "Nilai"]] + [[k, f"{v:.2f}" if isinstance(v, float) else str(v)] for k,v in s.items()]
    t = Table(summary, colWidths=[8*cm, 7*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#10243A")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),.4,colors.HexColor("#CBD7DE")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F1F6F8")]),
        ("PADDING",(0,0),(-1,-1),7), ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold")
    ]))
    story += [t, Spacer(1, 12), Paragraph("2. Grafik Hasil Pengujian", styles["Heading2"])]
    story.append(RLImage(chart_png(df,"qc"), width=16.5*cm, height=8.7*cm))
    story.append(RLImage(chart_png(df,"jhl"), width=16.5*cm, height=8.7*cm))
    story += [PageBreak(), Paragraph("3. Tabel Data Sondir", styles["Heading2"])]
    table_data = [REQUIRED_COLS]
    for _, row in df.iterrows():
        table_data.append([f"{row[c]:.3f}" for c in REQUIRED_COLS])
    data_table = Table(table_data, repeatRows=1, colWidths=[5*cm,5*cm,5*cm])
    data_table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#10243A")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#CAD6DC")),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#F3F7F9")]),
        ("PADDING",(0,0),(-1,-1),5)
    ]))
    story.append(data_table)
    story += [Spacer(1,12), Paragraph("Catatan: Laporan ini merupakan keluaran pengolahan data. Interpretasi geoteknik dan desain fondasi harus diverifikasi oleh tenaga ahli berdasarkan standar dan kondisi lapangan.", styles["Subtle"])]
    doc.build(story)
    buf.seek(0)
    return buf.getvalue()

def pile_estimate(df, diameter, depth, fs):
    # Estimasi awal yang disederhanakan, bukan desain final.
    # qc pada kedalaman target diinterpolasi dari data.
    qc_tip = float(np.interp(depth, df["Kedalaman (m)"], df["qc (kg/cm²)"]))
    area_tip = math.pi * diameter**2 / 4
    perimeter = math.pi * diameter
    q_tip_kg = qc_tip * area_tip * 1000.0  # kgf, qc kgf/cm2 -> perlu konversi luas cm2
    # Konversi benar: area m2 * 10,000 cm2/m2 * qc kgf/cm2
    q_tip_kg = qc_tip * area_tip * 10000.0
    # Gesekan selimut indikatif dari perubahan kumulatif JHL (kg/cm) dikalikan keliling cm.
    jhl_tip = float(np.interp(depth, df["Kedalaman (m)"], df["JHL (kg/cm)"]))
    q_skin_kg = jhl_tip * (perimeter * 100.0)
    ultimate = q_tip_kg + q_skin_kg
    allowable = ultimate / fs
    return qc_tip, q_tip_kg, q_skin_kg, ultimate, allowable

# -------------------------- WELCOME --------------------------
def welcome_page():
    st.markdown(f"""
    <div class="hero fade-up">
      <div class="eyebrow">GEOTECHNICAL DATA • ENGINEERING • VISUALIZATION</div>
      <h1>Selamat Datang di<br>{APP_NAME}</h1>
      <p>Platform pengolahan, visualisasi, dan analisis data sondir untuk mendukung pembelajaran teknik sipil.</p>
      <div style="color:#7DE5D9;font-weight:700;margin-top:20px">“Understand the Soil. Build with Confidence.”</div>
      <div class="hero-art">{WELCOME_SVG}</div>
    </div>
    """, unsafe_allow_html=True)
    st.write("")
    a,b = st.columns([1,2])
    with a:
        if st.button("🚀 MULAI MENGGUNAKAN SMARTSONDIR", use_container_width=True):
            st.session_state.started = True
            st.session_state.page = "Pemilihan Dashboard"
            st.rerun()
    with b:
        st.markdown("<div class='small-muted' style='padding:12px'>Kelola data pengujian, lihat profil tanah, lakukan estimasi awal fondasi, dan susun laporan dalam satu aplikasi.</div>", unsafe_allow_html=True)
    st.write("")
    cols = st.columns(3)
    cards = [
        ("📥","Input Fleksibel","Masukkan data secara manual atau unggah Excel/CSV."),
        ("📊","Visualisasi Interaktif","Amati profil qc, JHL, serta tampilan 2D dan 3D."),
        ("📄","Laporan Terintegrasi","Ekspor data dan ringkasan hasil ke Excel maupun PDF.")
    ]
    for c, item in zip(cols,cards):
        with c:
            st.markdown(f"<div class='feature-card fade-up'><div class='feature-icon'>{item[0]}</div><h3>{item[1]}</h3><p>{item[2]}</p></div>",unsafe_allow_html=True)

# -------------------------- DASHBOARD SELECTOR --------------------------
def dashboard_selector():
    st.markdown("<div class='section-kicker'>SMARTSONDIR WORKSPACE</div><h1>Pilih Area Kerja</h1><p class='small-muted'>Pilih modul yang ingin kamu gunakan. Setiap modul memiliki fungsi dan alur kerja yang berbeda.</p>", unsafe_allow_html=True)
    pages = [
        ("Pengolahan Data","📊","Masukkan, unggah, periksa, dan edit data sondir."),
        ("Analisis & Visualisasi","📈","Baca profil qc dan JHL melalui grafik interaktif."),
        ("Simulasi Pengujian","🏗️","Lihat ilustrasi animasi proses pengujian sondir."),
        ("Fondasi Tiang","🧱","Lakukan estimasi awal kapasitas fondasi tiang."),
        ("Laporan","📑","Pratinjau dan unduh laporan PDF atau Excel."),
        ("Panduan","🧭","Pelajari langkah penggunaan SmartSondir.")
    ]
    grid = st.columns(3)
    for i,(name,icon,desc) in enumerate(pages):
        with grid[i%3]:
            st.markdown(f"<div class='feature-card fade-up'><div class='feature-icon'>{icon}</div><h3>{name}</h3><p>{desc}</p></div>",unsafe_allow_html=True)
            if st.button(f"Buka {name} →", key=f"open_{i}", use_container_width=True):
                st.session_state.page = name
                st.rerun()
            st.write("")
    st.markdown("<div class='note'>Mulai dari <b>Pengolahan Data</b> jika kamu belum memiliki data pengujian. Modul analisis dan laporan akan menggunakan data aktif yang sama.</div>",unsafe_allow_html=True)

# -------------------------- SIDEBAR --------------------------
def sidebar():
    with st.sidebar:
        st.markdown("<div style='padding:10px 4px 18px'><div style='font-size:12px;letter-spacing:2px;color:#71E2D5;font-weight:800'>GEOTECH DATA PLATFORM</div><div style='font-size:28px;font-weight:800;color:white'>🏗️ SmartSondir</div><div style='color:#A9C1CD;font-size:12px'>Engineering workspace · v5.0</div></div>",unsafe_allow_html=True)
        if st.button("⌂ Beranda",use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()
        st.markdown("---")
        selected = st.radio("NAVIGASI MODUL",[
            "Dashboard","Pemilihan Dashboard","Pengolahan Data","Simulasi Pengujian",
            "Analisis & Visualisasi","Fondasi Tiang","Laporan","Panduan"
        ], index=[
            "Dashboard","Pemilihan Dashboard","Pengolahan Data","Simulasi Pengujian",
            "Analisis & Visualisasi","Fondasi Tiang","Laporan","Panduan"
        ].index(st.session_state.page) if st.session_state.page in [
            "Dashboard","Pemilihan Dashboard","Pengolahan Data","Simulasi Pengujian",
            "Analisis & Visualisasi","Fondasi Tiang","Laporan","Panduan"
        ] else 0)
        if selected != st.session_state.page:
            st.session_state.page = selected
            st.rerun()
        st.markdown("---")
        st.caption("DATA AKTIF")
        st.write(f"📍 {st.session_state.location or 'Lokasi belum diisi'}")
        st.write(f"📋 {len(st.session_state.data)} baris data")
        st.caption("SmartSondir · Academic prototype")

# -------------------------- MODULES --------------------------
def page_dashboard():
    df=st.session_state.data
    st.markdown("<div class='section-kicker'>OVERVIEW</div><h1>Dashboard Utama</h1><p class='small-muted'>Ringkasan kondisi data pengujian yang sedang aktif.</p>",unsafe_allow_html=True)
    s=stats_data(df)
    cols=st.columns(4)
    metrics=[
        ("Jumlah titik data",f"{s['Jumlah data']}","baris tervalidasi"),
        ("Kedalaman maksimum",f"{s['Kedalaman maksimum']:.2f} m","kedalaman tercatat"),
        ("qc maksimum",f"{s['qc maksimum']:.2f}","kg/cm²"),
        ("JHL maksimum",f"{s['JHL maksimum']:.2f}","kg/cm")
    ]
    for c,(lab,val,sub) in zip(cols,metrics):
        with c:
            st.markdown(f"<div class='metric-card'><div class='metric-label'>{lab}</div><div class='metric-value'>{val}</div><div class='small-muted'>{sub}</div></div>",unsafe_allow_html=True)
    st.write("")
    left,right=st.columns([1.3,1])
    with left:
        st.plotly_chart(make_qc_chart(df),use_container_width=True)
    with right:
        st.markdown("<div class='light-panel'><div class='section-kicker'>INFORMASI PENGUJIAN</div><h3>Data Aktif</h3></div>",unsafe_allow_html=True)
        st.write("**Nama pengujian:**",st.session_state.test_name)
        st.write("**Lokasi:**",st.session_state.location or "Belum diisi")
        st.write("**Jumlah data:**",len(df))
        st.write("**qc rata-rata:**",f"{s['qc rata-rata']:.2f} kg/cm²")
        st.write("**JHL rata-rata:**",f"{s['JHL rata-rata']:.2f} kg/cm")
        if st.button("Pilih Modul →",use_container_width=True):
            st.session_state.page="Pemilihan Dashboard"; st.rerun()
    st.markdown("<div class='note'>Catatan: nilai pada dashboard berasal dari data aktif. Data contoh awal hanya untuk mencoba fitur dan harus diganti dengan hasil pengujian sebenarnya.</div>",unsafe_allow_html=True)

def page_data():
    st.markdown("<div class='section-kicker'>DATA MANAGEMENT</div><h1>Pengolahan Data Sondir</h1>",unsafe_allow_html=True)
    st.markdown("Lengkapi identitas pengujian dan lokasi sebelum melakukan pengolahan.")
    c1,c2=st.columns(2)
    with c1:
        st.session_state.test_name=st.text_input("Nama pengujian",st.session_state.test_name)
        st.session_state.location=st.text_input("Lokasi pengujian",st.session_state.location,placeholder="Contoh: Area Laboratorium Teknik Sipil")
    with c2:
        st.session_state.latitude=st.text_input("Latitude (opsional)",st.session_state.latitude,placeholder="-7.xxxxxx")
        st.session_state.longitude=st.text_input("Longitude (opsional)",st.session_state.longitude,placeholder="110.xxxxxx")
    st.markdown("<div class='note'>Lokasi dapat diisi dengan nama tempat dan koordinat secara manual. Pastikan koordinat sesuai titik pengujian; aplikasi tidak mengambil GPS secara otomatis.</div>",unsafe_allow_html=True)
    st.divider()
    tab1,tab2=st.tabs(["✍️ Input Manual","📁 Upload Excel / CSV"])
    with tab1:
        st.caption("Isi tabel berikut. Kamu dapat menambah atau menghapus baris.")
        edited=st.data_editor(st.session_state.data,num_rows="dynamic",use_container_width=True,key="manual_editor")
        if st.button("Validasi & Terapkan Data",key="apply_manual"):
            try:
                st.session_state.data=normalize_data(edited)
                st.success(f"Berhasil menerapkan {len(st.session_state.data)} baris data.")
                st.rerun()
            except Exception as e:
                st.error(str(e))
    with tab2:
        file=st.file_uploader("Pilih file Excel atau CSV",type=["xlsx","xls","csv"])
        if file is not None:
            try:
                raw=pd.read_csv(file) if file.name.lower().endswith(".csv") else pd.read_excel(file)
                st.write("Pratinjau file:",raw.head(10))
                if st.button("Gunakan Data dari File"):
                    st.session_state.data=normalize_data(raw)
                    st.success(f"Berhasil memuat {len(st.session_state.data)} baris data.")
                    st.rerun()
            except Exception as e:
                st.error(f"Gagal membaca file: {e}")
    st.markdown("#### Data aktif saat ini")
    st.dataframe(st.session_state.data,use_container_width=True)

def page_simulation():
    st.markdown("<div class='section-kicker'>FIELD SIMULATION</div><h1>Simulasi Pengujian Sondir</h1>",unsafe_allow_html=True)
    st.markdown(operator_svg(),unsafe_allow_html=True)
    st.write("")
    df=st.session_state.data
    c1,c2=st.columns([1,1])
    with c1:
        st.markdown("#### Kontrol simulasi")
        st.session_state.operator_progress=st.slider("Posisi simulasi (%)",0,100,st.session_state.operator_progress,5)
        idx=min(len(df)-1,round((st.session_state.operator_progress/100)*(len(df)-1)))
        row=df.iloc[idx]
        st.metric("Kedalaman simulasi",f"{row['Kedalaman (m)']:.2f} m")
        st.metric("qc pada titik",f"{row['qc (kg/cm²)']:.2f} kg/cm²")
        st.metric("JHL pada titik",f"{row['JHL (kg/cm)']:.2f} kg/cm")
    with c2:
        st.markdown("#### Progres berdasarkan data aktif")
        st.markdown(f"""<div style='background:#E3ECEF;border-radius:20px;height:15px;overflow:hidden;margin:15px 0'>
        <div style='width:{st.session_state.operator_progress}%;height:15px;border-radius:20px;background:linear-gradient(90deg,#20C6B5,#168D9A);animation:pulseGlow 2s infinite'></div></div>
        <div style='font-size:28px;font-weight:800;color:#10243A'>{st.session_state.operator_progress}%</div>
        <div class='small-muted'>Titik data ke-{idx+1} dari {len(df)} titik</div>""",unsafe_allow_html=True)
        st.info("Animasi ini adalah ilustrasi edukatif. Slider menelusuri baris data yang benar-benar tersedia; aplikasi tidak mengendalikan alat sondir atau mengukur kondisi lapangan secara langsung.")
    st.plotly_chart(make_qc_chart(df),use_container_width=True)

def page_analysis():
    df=st.session_state.data
    st.markdown("<div class='section-kicker'>ENGINEERING ANALYSIS</div><h1>Analisis & Visualisasi</h1>",unsafe_allow_html=True)
    tab1,tab2,tab3=st.tabs(["Grafik 2D","Visualisasi 3D","Peta Persebaran qc 3D"])
    with tab1:
        a,b=st.columns(2)
        with a: st.plotly_chart(make_qc_chart(df),use_container_width=True)
        with b: st.plotly_chart(make_jhl_chart(df),use_container_width=True)
        st.markdown("#### Statistik data")
        st.dataframe(pd.DataFrame(list(stats_data(df).items()),columns=["Parameter","Nilai"]),use_container_width=True)
    with tab2:
        st.plotly_chart(make_3d_chart(df),use_container_width=True)
        st.caption("Visualisasi 3D menampilkan hubungan kedalaman, qc, dan JHL dari satu rangkaian pengujian.")
    with tab3:
        st.plotly_chart(make_qc_3d_map(df),use_container_width=True)
        st.warning("Peta 3D ini adalah visualisasi profil qc satu titik pengujian, bukan peta geografis multi-titik. Untuk peta spasial beberapa titik diperlukan data koordinat dan data sondir untuk setiap titik.")
        st.markdown("#### Data koordinat beberapa titik (opsional)")
        st.caption("Masukkan satu baris per titik pengujian. Koordinat dan qc maksimum diperlukan untuk peta lokasi.")
        sample=pd.DataFrame({"Nama Titik":["S-01","S-02"],"Latitude":[-7.56,-7.57],"Longitude":[110.82,110.83],"qc Maksimum (kg/cm²)":[35,42]})
        points=st.data_editor(sample,num_rows="dynamic",use_container_width=True,key="multi_points")
        if st.button("Tampilkan Peta Titik"):
            try:
                points["Latitude"]=pd.to_numeric(points["Latitude"])
                points["Longitude"]=pd.to_numeric(points["Longitude"])
                points["qc Maksimum (kg/cm²)"]=pd.to_numeric(points["qc Maksimum (kg/cm²)"])
                if points.empty: st.error("Data titik kosong.")
                else:
                    fig=px.scatter_mapbox(points,lat="Latitude",lon="Longitude",color="qc Maksimum (kg/cm²)",
                        size="qc Maksimum (kg/cm²)",hover_name="Nama Titik",zoom=12,
                        mapbox_style="open-street-map",color_continuous_scale="Teal")
                    fig.update_layout(height=480,margin=dict(l=0,r=0,t=20,b=0))
                    st.plotly_chart(fig,use_container_width=True)
            except Exception as e: st.error(f"Periksa koordinat dan nilai qc: {e}")

def page_pile():
    df=st.session_state.data
    st.markdown("<div class='section-kicker'>PRELIMINARY FOUNDATION CHECK</div><h1>Analisis Fondasi Tiang</h1>",unsafe_allow_html=True)
    st.warning("Perhitungan berikut merupakan estimasi akademik awal yang disederhanakan, bukan implementasi lengkap seluruh korelasi Meyerhof dan bukan dasar tunggal desain konstruksi. Verifikasi dengan data tanah, jenis tiang, metode instalasi, standar yang berlaku, dan insinyur geoteknik.")
    c1,c2,c3=st.columns(3)
    with c1: st.session_state.pile_diameter=st.number_input("Diameter tiang (m)",min_value=.1,max_value=3.0,value=float(st.session_state.pile_diameter),step=.05)
    with c2: st.session_state.pile_depth=st.number_input("Kedalaman ujung tiang (m)",min_value=0.1,max_value=float(max(100,df["Kedalaman (m)"].max())),value=float(st.session_state.pile_depth),step=.5)
    with c3: st.session_state.safety_factor=st.number_input("Faktor keamanan",min_value=1.0,max_value=5.0,value=float(st.session_state.safety_factor),step=.1)
    if st.session_state.pile_depth>df["Kedalaman (m)"].max():
        st.error("Kedalaman ujung tiang melebihi kedalaman data sondir. Tambahkan data hingga kedalaman tersebut agar tidak terjadi ekstrapolasi.")
    elif st.button("Hitung Estimasi Daya Dukung"):
        qc_tip,qtip,qskin,qu,qa=pile_estimate(df,st.session_state.pile_diameter,st.session_state.pile_depth,st.session_state.safety_factor)
        st.markdown("#### Hasil estimasi")
        x1,x2,x3=st.columns(3)
        x1.metric("qc ujung (interpolasi)",f"{qc_tip:.2f} kg/cm²")
        x2.metric("Daya dukung ultimit",f"{qu:,.0f} kgf")
        x3.metric("Daya dukung izin",f"{qa:,.0f} kgf")
        st.write(f"- Komponen ujung indikatif: **{qtip:,.0f} kgf**")
        st.write(f"- Komponen selimut indikatif: **{qskin:,.0f} kgf**")
        st.write(f"- Faktor keamanan: **{st.session_state.safety_factor:.2f}**")
        st.caption("Rumus estimasi yang dipakai: Qult = qc ujung × luas ujung + JHL pada kedalaman target × keliling tiang. Pastikan definisi satuan JHL pada laporan laboratorium sesuai sebelum memakai hasil.")
    st.markdown("**Parameter awal yang pernah digunakan:** diameter 0,50 m, kedalaman 10 m, faktor keamanan 2,5. Ubah sesuai kebutuhan analisis.")

def page_reports():
    df=st.session_state.data
    st.markdown("<div class='section-kicker'>REPORT CENTER</div><h1>Laporan & Ekspor</h1>",unsafe_allow_html=True)
    st.markdown("Periksa data dan ringkasan sebelum mengunduh.")
    st.write("**Nama pengujian:**",st.session_state.test_name)
    st.write("**Lokasi:**",st.session_state.location or "-")
    st.dataframe(df,use_container_width=True)
    with st.expander("Pratinjau grafik qc"):
        st.plotly_chart(make_qc_chart(df),use_container_width=True)
    with st.expander("Pratinjau grafik JHL"):
        st.plotly_chart(make_jhl_chart(df),use_container_width=True)
    with st.expander("Pratinjau visualisasi 3D"):
        st.plotly_chart(make_3d_chart(df),use_container_width=True)
    c1,c2=st.columns(2)
    with c1:
        st.download_button("⬇️ Download Excel",data=excel_bytes(df),
            file_name="SmartSondir_Data_dan_Ringkasan.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
    with c2:
        st.download_button("⬇️ Download PDF",data=pdf_bytes(df,st.session_state.location,st.session_state.test_name,
            st.session_state.latitude,st.session_state.longitude),
            file_name="Laporan_SmartSondir.pdf",mime="application/pdf",use_container_width=True)
    st.info("PDF memuat identitas pengujian, ringkasan statistik, grafik qc, grafik JHL, dan tabel data. Visualisasi 3D interaktif ditampilkan di aplikasi dan belum ditanam sebagai objek 3D interaktif di PDF.")

def page_guide():
    st.markdown("<div class='section-kicker'>QUICK START</div><h1>Panduan Penggunaan SmartSondir</h1>",unsafe_allow_html=True)
    steps=[
        ("01","Mulai dari halaman pembuka","Klik tombol Mulai, kemudian pilih modul yang dibutuhkan pada halaman pemilihan dashboard."),
        ("02","Isi identitas dan lokasi","Buka Pengolahan Data. Isi nama pengujian, lokasi, serta koordinat jika tersedia."),
        ("03","Masukkan data","Ketik data secara manual atau unggah file Excel/CSV. Gunakan kolom Kedalaman (m), qc (kg/cm²), dan JHL (kg/cm)."),
        ("04","Validasi data","Klik Validasi & Terapkan Data. Pastikan tidak ada nilai kosong, teks yang tidak dapat dibaca sebagai angka, atau nilai negatif."),
        ("05","Lihat simulasi dan analisis","Buka Simulasi Pengujian untuk ilustrasi animasi. Buka Analisis & Visualisasi untuk grafik 2D, visualisasi 3D, dan tampilan qc."),
        ("06","Estimasi fondasi","Masuk ke Fondasi Tiang, masukkan diameter, kedalaman, dan faktor keamanan. Periksa batas kedalaman data."),
        ("07","Buat laporan","Buka Laporan untuk memeriksa pratinjau, kemudian unduh file PDF atau Excel.")
    ]
    for n,title,desc in steps:
        st.markdown(f"""<div class='feature-card' style='display:flex;gap:18px;align-items:flex-start;margin:10px 0;min-height:0'>
        <div style='background:#DDF7F3;color:#087F79;border-radius:13px;padding:12px 15px;font-weight:900'>{n}</div>
        <div><h3>{title}</h3><p>{desc}</p></div></div>""",unsafe_allow_html=True)
    st.markdown("#### Format data yang benar")
    st.dataframe(pd.DataFrame({
        "Kedalaman (m)":[0,0.5,1.0],
        "qc (kg/cm²)":[5,7,10],
        "JHL (kg/cm)":[0,4,9]
    }),use_container_width=True)
    st.markdown("<div class='note'><b>Tips:</b> gunakan satuan yang konsisten, simpan salinan data asli, dan periksa kembali hasil pengujian sebelum membuat kesimpulan teknis.</div>",unsafe_allow_html=True)
    with st.expander("Troubleshooting"):
        st.markdown("""
        - **Kolom tidak terbaca:** samakan nama kolom dengan format contoh.
        - **Data gagal divalidasi:** periksa sel kosong, teks, koma desimal, dan nilai negatif.
        - **Grafik kosong:** pastikan data sudah diterapkan dan kolom qc/JHL berisi angka.
        - **Estimasi fondasi ditolak:** kedalaman ujung tiang tidak boleh melebihi kedalaman data.
        - **Peta multi-titik tidak tampil:** pastikan latitude dan longitude berupa angka desimal yang benar.
        """)

# -------------------------- PENGENALAN ALAT SONDIR --------------------------
def page_equipment():
    st.markdown(
        "<div class='section-kicker'>SONDIR EQUIPMENT</div>"
        "<h1>Pengenalan Peralatan Sondir</h1>"
        "<p class='small-muted'>Mengenal komponen alat sondir, fungsi, dan prinsip kerjanya.</p>",
        unsafe_allow_html=True
    )

    st.markdown("### Ilustrasi rangkaian alat sondir")

    st.markdown("""
    <div style="background:#F0F5F7;padding:22px;border-radius:16px;text-align:center;color:#17324D">
        <div style="font-size:42px">🏗️</div>
        <h3 style="color:#17324D">Sistem Penetrasi Sondir</h3>
        <p>Rangka penekan → Dongkrak hidrolik → Batang sondir → Konus</p>
        <p style="font-size:13px;color:#526777">
        Ilustrasi skematis komponen utama alat sondir
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.write("")

    equipment = [
        (
            "01",
            "Rangka sondir (Dutch cone apparatus)",
            "🏗️",
            "Merupakan struktur utama yang menopang seluruh rangkaian alat selama pengujian.",
            "Menjaga kestabilan alat dan menjadi tempat pemasangan sistem penekan."
        ),
        (
            "02",
            "Angkur (Anchor)",
            "⚓",
            "Komponen yang ditanam atau dipasang pada tanah di sekitar alat.",
            "Menahan rangka agar tidak terangkat atau bergeser akibat gaya penetrasi."
        ),
        (
            "03",
            "Dongkrak hidrolik",
            "🔩",
            "Sistem penekan yang menggunakan tekanan fluida untuk menghasilkan gaya.",
            "Mendorong batang sondir dan konus masuk ke dalam tanah secara bertahap."
        ),
        (
            "04",
            "Manometer",
            "📟",
            "Alat ukur tekanan yang terhubung dengan sistem hidrolik.",
            "Menunjukkan tekanan yang digunakan dalam proses penetrasi. Pembacaan perlu dikonversi sesuai kalibrasi alat."
        ),
        (
            "05",
            "Batang sondir (Sondir Rod)",
            "📏",
            "Batang baja yang disambungkan secara bertahap selama pengujian.",
            "Meneruskan gaya tekan dari sistem hidrolik menuju konus di dalam tanah."
        ),
        (
            "06",
            "Konus (Cone)",
            "🔻",
            "Ujung berbentuk kerucut yang bersentuhan langsung dengan tanah.",
            "Mengukur tahanan penetrasi ujung tanah yang digunakan dalam penentuan nilai qc."
        ),
        (
            "07",
            "Selimut geser (Friction Sleeve)",
            "⭕",
            "Bagian selubung yang berada di belakang konus pada konfigurasi sondir mekanis tertentu.",
            "Mengukur hambatan lekat atau gesekan tanah pada permukaan selimut."
        ),
        (
            "08",
            "Sambungan batang",
            "🔗",
            "Komponen penghubung antarbatang sondir.",
            "Menjaga rangkaian batang tetap tersambung selama penetrasi berlangsung."
        )
    ]

    for number, name, emoji, description, function in equipment:
        st.markdown(f"""
        <div style="
            display:flex;
            gap:16px;
            align-items:flex-start;
            background:white;
            border:1px solid #DCE5EA;
            border-radius:14px;
            padding:18px;
            margin:10px 0;
            color:#17324D;">
            <div style="font-size:32px;min-width:42px">{emoji}</div>
            <div>
                <div style="font-size:12px;color:#168D9A;font-weight:800">
                    KOMPONEN {number}
                </div>
                <h3 style="margin:4px 0;color:#17324D">{name}</h3>
                <p style="margin:5px 0;color:#526777">{description}</p>
                <p style="margin:5px 0;color:#17324D">
                    <b>Fungsi:</b> {function}
                </p>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    st.markdown("### Parameter yang diperoleh dari pengujian")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        <div class="light-panel">
            <h3 style="color:#087F79">qc — Tahanan Konus</h3>
            <p>Nilai tahanan yang diberikan tanah terhadap penetrasi ujung konus.</p>
            <p><b>Satuan:</b> kg/cm²</p>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="light-panel">
            <h3 style="color:#087F79">JHL — Jumlah Hambatan Lekat</h3>
            <p>Akumulasi hambatan lekat sepanjang kedalaman pengujian.</p>
            <p><b>Satuan:</b> kg/cm</p>
        </div>
        """, unsafe_allow_html=True)

    st.warning(
        "Catatan: konfigurasi alat sondir dapat berbeda. "
        "Komponen dan prosedur pembacaan harus disesuaikan dengan "
        "jenis alat, kapasitas, serta petunjuk pabrikan."
    )

# -------------------------- APP ROUTER --------------------------
if not st.session_state.started:
    welcome_page()
else:
    sidebar()
    if st.session_state.page == "Dashboard":
        page_dashboard()
    elif st.session_state.page == "Pemilihan Dashboard":
        dashboard_selector()
    elif st.session_state.page == "Pengolahan Data":
        page_data()
    elif st.session_state.page == "Simulasi Pengujian":
        page_simulation()
    elif st.session_state.page == "Analisis & Visualisasi":
        page_analysis()
    elif st.session_state.page == "Fondasi Tiang":
        page_pile()
    elif st.session_state.page == "Laporan":
        page_reports()
    elif st.session_state.page == "Panduan":
        page_guide()
    st.markdown("<div style='text-align:center;color:#8295A1;font-size:12px;padding:28px 0 8px'>SMARTSONDIR · Aplikasi akademik pengolahan data sondir · v5.0</div>",unsafe_allow_html=True)
