
"""
FoodWaste Tracker - Sistem Monitoring Limbah Makanan dan Rekomendasi
Perencanaan Produksi Berbasis Web pada Kantin Kampus
Teknologi: Python, Streamlit, Pandas, SQLite, Plotly
"""
import datetime as dt
import html
import io
import os
import sqlite3

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


# =====================================================================
# BAGIAN 1. DATABASE (SQLite)
# =====================================================================
DB_PATH = os.environ.get("FOODWASTE_DB", "foodwaste.db")   # lokasi file database


def koneksi():
    return sqlite3.connect(DB_PATH)


def buat_tabel():
    """Membuat tabel operasional kalau belum ada."""
    with koneksi() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS operasional (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal   TEXT    NOT NULL,
                menu      TEXT    NOT NULL,
                produksi  INTEGER NOT NULL,
                terjual   INTEGER NOT NULL,
                dibuang   INTEGER NOT NULL,
                biaya     INTEGER DEFAULT 0
            )
        """)


def tambah_data(tanggal, menu, produksi, terjual, dibuang, biaya=0):
    """Menyimpan satu baris data operasional harian."""
    with koneksi() as con:
        con.execute(
            "INSERT INTO operasional (tanggal, menu, produksi, terjual, dibuang, biaya) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (str(tanggal), menu, int(produksi), int(terjual), int(dibuang), int(biaya)),
        )


def ambil_data():
    """Mengambil semua data sebagai tabel Pandas (DataFrame)."""
    with koneksi() as con:
        return pd.read_sql_query("SELECT * FROM operasional ORDER BY tanggal, menu", con)


def hapus_data(id_data):
    """Menghapus satu baris data berdasarkan id."""
    with koneksi() as con:
        con.execute("DELETE FROM operasional WHERE id = ?", (int(id_data),))


# =====================================================================
# BAGIAN 2. TAMPILAN (warna, font, dan kotak mengikuti PPT)
# =====================================================================
# Palet warna dari PPT Kelompok 9
HIJAU = "#3f936c"
HIJAU_TUA = "#2c7553"
KUNING = "#f7bd04"
KREM = "#f1e8ce"
TEKS = "#22352b"
MERAH_TAPLAK = "#f08a8a"

BINTANG = ("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'>"
           "<path fill='%23f7bd04' d='M50 0 L58 38 L95 20 L63 50 L100 62 L60 63 L68 100 L50 68 L30 98 "
           "L38 62 L0 60 L36 48 L8 18 L42 37 Z'/></svg>")

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Paytone+One&family=Poppins:wght@400;500;600;700&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button, .stApp li {{
    font-family: 'Poppins', sans-serif;
}}
/* Latar kertas krem */
.stApp {{
    background-color: {KREM};
    background-image:
        radial-gradient(rgba(120, 95, 50, .07) 1px, transparent 1.2px),
        linear-gradient(115deg, rgba(255,255,255,.35), rgba(255,255,255,0) 40%, rgba(160,130,80,.08) 70%, rgba(255,255,255,.25));
    background-size: 5px 5px, 100% 100%;
    color: {TEKS};
}}
/* Taplak kotak-kotak di pojok kanan atas */
.stApp::before {{
    content: ""; position: fixed; top: -46px; right: -70px; width: 300px; height: 150px; z-index: 0;
    transform: rotate(16deg); pointer-events: none; box-shadow: 0 6px 16px rgba(0,0,0,.12);
    background-color: #fff;
    background-image:
        linear-gradient(90deg, rgba(232, 90, 100, .55) 50%, transparent 50%),
        linear-gradient(rgba(232, 90, 100, .55) 50%, transparent 50%);
    background-size: 30px 30px;
}}
/* Bintang kuning di pojok kanan bawah */
.stApp::after {{
    content: ""; position: fixed; right: 18px; bottom: 14px; width: 92px; height: 92px; z-index: 0;
    pointer-events: none; background: url("{BINTANG}") no-repeat center / contain; opacity: .95;
}}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ padding-top: 2.2rem; max-width: 1200px; position: relative; z-index: 1; }}

/* Sidebar hijau */
[data-testid="stSidebar"] {{ background-color: {HIJAU}; }}
[data-testid="stSidebar"] * {{ color: #fff8e4 !important; }}
[data-testid="stSidebar"] [role="radiogroup"] label {{
    padding: 9px 12px; border-radius: 12px; margin-bottom: 4px; width: 100%;
}}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {{ background: rgba(255,255,255,.12); }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {{ background: {KUNING}; }}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) * {{ color: {TEKS} !important; font-weight: 700; }}

/* Tombol dan isian */
.stButton > button, [data-testid="stFormSubmitButton"] button, .stDownloadButton > button {{
    background: {HIJAU}; color: #fff; border: 0; border-radius: 12px; font-weight: 600; padding: .55rem 1.2rem;
    box-shadow: 0 3px 0 {HIJAU_TUA};
}}
.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {{ background: {HIJAU_TUA}; color: #fff; }}
.stTextInput input, .stNumberInput input, .stDateInput input, .stSelectbox > div > div {{
    border-radius: 10px !important; background: #fffaf0 !important;
}}
[data-testid="stForm"] {{ background: rgba(255,255,255,.55); border: 2px dashed {HIJAU}; border-radius: 18px; }}
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow: hidden; }}

/* Komponen tambahan */
.fw-brand {{ font-family: 'Paytone One', sans-serif; font-size: 26px; line-height: 1.05; color: {KUNING} !important; }}
.fw-brand small {{ display: block; font-family: 'Poppins', sans-serif; font-size: 11px; letter-spacing: .12em; color: #d9f0e2 !important; margin-top: 6px; }}
.fw-gingham {{
    height: 46px; border-radius: 8px; margin-top: 18px; background-color: #fff;
    background-image: linear-gradient(90deg, rgba(232, 90, 100, .55) 50%, transparent 50%),
                      linear-gradient(rgba(232, 90, 100, .55) 50%, transparent 50%);
    background-size: 22px 22px;
}}
.fw-hero {{ position: relative; margin: 0 0 22px; padding-left: 4px; }}
.fw-hero .tag {{ font-size: 12px; font-weight: 600; letter-spacing: .14em; color: {HIJAU}; text-transform: uppercase; }}
.fw-hero h1 {{
    font-family: 'Paytone One', sans-serif; font-weight: 400; text-transform: uppercase; letter-spacing: .02em;
    color: {HIJAU}; font-size: clamp(32px, 5vw, 54px); line-height: 1; margin: 4px 0 8px; padding: 0;
}}
.fw-hero p {{ margin: 0; max-width: 62ch; color: #4b5d52; }}
.fw-brand::after {{
    content: ""; display: inline-block; width: 30px; height: 30px; margin-left: 6px; vertical-align: -4px;
    background: url("{BINTANG}") no-repeat center / contain;
}}
.fw-card {{
    padding: 22px 20px 20px; min-height: 130px; color: {TEKS};
    -webkit-mask: radial-gradient(7px at 50% 0, #0000 97%, #000) top / 18px 51% repeat-x,
                  radial-gradient(7px at 50% 100%, #0000 97%, #000) bottom / 18px 51% repeat-x;
            mask: radial-gradient(7px at 50% 0, #0000 97%, #000) top / 18px 51% repeat-x,
                  radial-gradient(7px at 50% 100%, #0000 97%, #000) bottom / 18px 51% repeat-x;
}}
.fw-card.kuning {{ background: {KUNING}; }}
.fw-card.hijau {{ background: {HIJAU}; color: #fff8e4; }}
.fw-card .lbl {{ font-weight: 700; font-size: 14px; }}
.fw-card .val {{ font-family: 'Paytone One', sans-serif; font-size: clamp(28px, 3.2vw, 38px); line-height: 1.1; margin: 6px 0 2px; }}
.fw-card .ket {{ font-size: 13px; opacity: .85; }}
.fw-note {{
    position: relative; background: #fffaf0; border-radius: 6px; padding: 26px 24px 20px; margin: 18px 0;
    box-shadow: 0 8px 18px -10px rgba(60, 40, 10, .35); transform: rotate(-.4deg);
}}
.fw-note::before {{
    content: ""; position: absolute; top: -12px; left: 50%; width: 110px; height: 26px; transform: translateX(-50%) rotate(-3deg);
    background: rgba(247, 189, 4, .75);
}}
.fw-note h3 {{ font-family: 'Paytone One', sans-serif; font-weight: 400; color: {HIJAU}; margin: 0 0 6px; font-size: 22px; padding: 0; }}
.fw-note p {{ margin: 0; color: #4b5d52; }}
.fw-kraft {{
    background: #c59a68; color: #fff8e4; padding: 18px 26px; margin: 18px 0;
    clip-path: polygon(0 6%, 4% 0, 9% 5%, 15% 1%, 22% 6%, 30% 0, 38% 5%, 47% 1%, 55% 6%, 63% 0, 71% 5%, 79% 1%,
                       87% 6%, 94% 0, 100% 5%, 100% 95%, 95% 100%, 88% 95%, 80% 100%, 72% 94%, 64% 100%, 55% 95%,
                       46% 100%, 37% 94%, 28% 100%, 20% 95%, 12% 100%, 5% 94%, 0 100%);
}}
</style>
"""


def terapkan_gaya():
    st.markdown(CSS, unsafe_allow_html=True)


def sidebar_brand():
    st.sidebar.markdown(
        "<div class='fw-brand'>FOODWASTE<br>TRACKER<small>SMART ENVIRONMENT &amp; ENERGY</small></div>",
        unsafe_allow_html=True)


def sidebar_hiasan():
    st.sidebar.markdown("<div class='fw-gingham'></div>", unsafe_allow_html=True)


def judul_halaman(judul, keterangan=""):
    st.markdown(f"<div class='fw-hero'><div class='tag'>FoodWaste Tracker · Kantin Kampus</div>"
                f"<h1>{judul}</h1><p>{keterangan}</p></div>", unsafe_allow_html=True)


def kartu(label, nilai, keterangan="", warna="kuning"):
    st.markdown(f"<div class='fw-card {warna}'><div class='lbl'>{label}</div>"
                f"<div class='val'>{nilai}</div><div class='ket'>{keterangan}</div></div>",
                unsafe_allow_html=True)


def catatan(judul, isi):
    st.markdown(f"<div class='fw-note'><h3>{judul}</h3><p>{isi}</p></div>", unsafe_allow_html=True)


# =====================================================================
# BAGIAN 3. HALAMAN APLIKASI
# =====================================================================
st.set_page_config(page_title="FoodWaste Tracker", page_icon="♻️", layout="wide")
terapkan_gaya()

buat_tabel()
df = ambil_data()
df["tanggal"] = pd.to_datetime(df["tanggal"])

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
MERAH = "#e0605f"


# ---------- Fungsi bantu ----------
def angka(x):
    return f"{int(round(x)):,}".replace(",", ".")


def persen(x):
    return f"{x:.1f}%".replace(".", ",")


def rupiah(x):
    return "Rp " + angka(x)


def bulat(x):
    """Pembulatan setengah ke atas: 44,1 jadi 44, 44,5 jadi 45."""
    return int(x + 0.5)


def aman(teks):
    """Escape teks input pengguna sebelum ditampilkan sebagai HTML."""
    return html.escape(str(teks))


def tgl(t):
    return f"{HARI[t.weekday()]}, {t:%d/%m/%Y}"


def waste_rate(data):
    produksi = data["produksi"].sum()
    return 100 * data["dibuang"].sum() / produksi if produksi else 0


def kerugian(data):
    return (data["dibuang"] * data["biaya"]).sum()

def gaya_grafik(fig, tinggi=360):
    fig.update_layout(
        height=tinggi, margin=dict(l=10, r=10, t=40, b=60),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,250,240,0.7)",
        font=dict(family="Poppins, sans-serif", color=TEKS, size=13),
        legend=dict(orientation="h", y=-0.18, yanchor="top", x=0.5, xanchor="center"), hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="rgba(34,53,43,0.08)", rangemode="tozero")
    return fig


def penjualan_harian(menu):
    """Total porsi terjual per tanggal untuk satu menu (atau semua menu)."""
    data = df if menu == "Semua menu" else df[df["menu"] == menu]
    return data.groupby("tanggal")[["produksi", "terjual", "dibuang"]].sum().sort_index()


def moving_average(menu, n):
    """Prediksi permintaan = rata-rata penjualan n periode terakhir."""
    seri = penjualan_harian(menu)
    if len(seri) < n:
        return None
    terakhir = seri.tail(n)
    return {
        "prediksi": terakhir["terjual"].mean(),
        "data": terakhir,
        "seri": seri,
        "tanggal_berikut": seri.index[-1] + pd.Timedelta(days=1),
        "produksi_terakhir": int(seri["produksi"].iloc[-1]),
    }


def biaya_terakhir(menu):
    data = df if menu == "Semua menu" else df[df["menu"] == menu]
    data = data[data["biaya"] > 0]
    return int(data.sort_values("tanggal")["biaya"].iloc[-1]) if len(data) else 0


# Pesan dari aksi sebelumnya (simpan/hapus)
if "pesan" in st.session_state:
    st.toast(st.session_state.pop("pesan"), icon="✅")
if "form_id" not in st.session_state:
    st.session_state.form_id = 0

# ---------- Sidebar ----------
sidebar_brand()
halaman = st.sidebar.radio(
    "Menu",
    ["Dashboard", "Data Input", "Waste Analysis",
     "Demand Forecasting", "Production Recommendation", "Report"],
    label_visibility="collapsed",
)
st.sidebar.caption(f"{len(df)} baris data tersimpan")
sidebar_hiasan()

KETERANGAN = {
    "Dashboard": "Ringkasan produksi, penjualan, dan limbah makanan kantin.",
    "Data Input": "Catat jumlah produksi, penjualan, dan makanan yang dibuang setiap hari.",
    "Waste Analysis": "Analisis jumlah dan persentase limbah makanan serta estimasi kerugiannya.",
    "Demand Forecasting": "Perkiraan permintaan makanan periode berikutnya dengan Moving Average.",
    "Production Recommendation": "Rekomendasi jumlah produksi berdasarkan hasil prediksi dan safety buffer.",
    "Report": "Laporan dan evaluasi data operasional kantin.",
}
judul_halaman(halaman, KETERANGAN[halaman])

if df.empty and halaman != "Data Input":
    catatan("Belum ada data",
               "Isi data produksi, penjualan, dan makanan yang dibuang lewat menu Data Input.")
    st.stop()

MENU = sorted(df["menu"].unique()) if not df.empty else []

# ================= DASHBOARD =================
if halaman == "Dashboard":
    k = st.columns(5)
    with k[0]:
        kartu("Total produksi", angka(df["produksi"].sum()), "porsi", "kuning")
    with k[1]:
        kartu("Total terjual", angka(df["terjual"].sum()), "porsi", "hijau")
    with k[2]:
        kartu("Total dibuang", angka(df["dibuang"].sum()), "porsi", "kuning")
    with k[3]:
        kartu("Food waste rate", persen(waste_rate(df)), "dari total produksi", "hijau")
    with k[4]:
        kartu("Estimasi kerugian", rupiah(kerugian(df)), "biaya produksi terbuang", "kuning")

    harian = df.groupby("tanggal")[["produksi", "terjual", "dibuang"]].sum().sort_index()
    harian["waste_rate"] = 100 * harian["dibuang"] / harian["produksi"]
    label = [f"{HARI[t.weekday()][:3]} {t:%d/%m}" for t in harian.index]

    g1, g2 = st.columns(2)
    with g1:
        fig = go.Figure(go.Scatter(
            x=label, y=harian["waste_rate"].round(1), mode="lines+markers+text",
            text=[persen(v) for v in harian["waste_rate"]], textposition="top center",
            line=dict(color=MERAH, width=3), marker=dict(size=9), name="Food waste rate",
        ))
        fig.update_layout(title="Tren food waste rate (%)")
        st.plotly_chart(gaya_grafik(fig))
    with g2:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=label, y=harian["produksi"], name="Produksi", marker_color=HIJAU))
        fig.add_trace(go.Bar(x=label, y=harian["terjual"], name="Terjual", marker_color=KUNING))
        fig.update_layout(title="Perbandingan produksi dan penjualan (porsi)", barmode="group")
        st.plotly_chart(gaya_grafik(fig))

    hari_terburuk = harian["waste_rate"].idxmax()
    per_menu = df.groupby("menu")["dibuang"].sum().sort_values(ascending=False)
    catatan("Ringkasan limbah",
               f"Food waste rate tertinggi ada di {tgl(hari_terburuk)}, yaitu "
               f"{persen(harian.loc[hari_terburuk, 'waste_rate'])}. Menu paling banyak terbuang: "
               f"<b>{aman(per_menu.index[0])}</b> ({angka(per_menu.iloc[0])} porsi). Jumlah produksi "
               f"berikutnya bisa disesuaikan di menu Production Recommendation.")

# ================= DATA INPUT =================
elif halaman == "Data Input":
    fid = st.session_state.form_id
    with st.form(f"form_input_{fid}"):
        st.markdown("**Form input data harian**  ·  kolom bertanda * wajib diisi")
        c1, c2, c3 = st.columns(3)
        tanggal = c1.date_input("Tanggal *", value=dt.date.today(), format="DD/MM/YYYY", key=f"tgl_{fid}")
        menu = c2.text_input("Jenis makanan / menu *", placeholder="Contoh: Nasi Ayam", key=f"menu_{fid}")
        biaya = c3.number_input("Biaya produksi per porsi (Rp)", min_value=0, step=500, value=0, key=f"biaya_{fid}")
        c4, c5, c6 = st.columns(3)
        produksi = c4.number_input("Jumlah produksi (porsi) *", min_value=0, step=1, value=0, key=f"prod_{fid}")
        terjual = c5.number_input("Jumlah terjual (porsi) *", min_value=0, step=1, value=0, key=f"jual_{fid}")
        dibuang = c6.number_input("Jumlah dibuang (porsi) *", min_value=0, step=1, value=0, key=f"buang_{fid}")
        if MENU:
            st.caption("Menu yang sudah pernah dicatat: " + ", ".join(MENU))
        simpan = st.form_submit_button("Simpan data")

    if simpan:
        menu = menu.strip()
        if not menu:
            st.error("Nama menu belum diisi.")
        elif produksi <= 0:
            st.error("Jumlah produksi harus lebih dari 0.")
        elif terjual + dibuang > produksi:
            st.error(f"Terjual + dibuang ({terjual + dibuang}) tidak boleh melebihi produksi ({produksi}).")
        else:
            sama = [m for m in MENU if m.lower() == menu.lower()]
            if sama:
                menu = sama[0]
            sudah_ada = df[(df["tanggal"] == pd.Timestamp(tanggal)) & (df["menu"] == menu)]
            for id_lama in sudah_ada["id"]:
                hapus_data(id_lama)
            tambah_data(tanggal, menu, produksi, terjual, dibuang, biaya)
            catatan_ganti = " (data lama diganti)" if len(sudah_ada) else ""
            st.session_state.pesan = (f"Data {menu} {tanggal:%d/%m/%Y} tersimpan{catatan_ganti}. "
                                      f"Waste rate {persen(100 * dibuang / produksi)}")
            st.session_state.form_id += 1
            st.rerun()

    st.markdown("### Riwayat input data")
    if df.empty:
        catatan("Belum ada data", "Data yang kamu simpan akan muncul di tabel ini.")
    else:
        tabel = df.sort_values(["tanggal", "menu"], ascending=[False, True]).copy()
        tampil = pd.DataFrame({
            "Tanggal": tabel["tanggal"].dt.strftime("%d/%m/%Y"), "Menu": tabel["menu"],
            "Produksi": tabel["produksi"], "Terjual": tabel["terjual"], "Dibuang": tabel["dibuang"],
            "Biaya/porsi (Rp)": tabel["biaya"],
            "Waste rate (%)": (100 * tabel["dibuang"] / tabel["produksi"]).round(1),
        })
        st.dataframe(tampil, hide_index=True)

        with st.expander("Hapus data"):
            pilihan = {int(r.id): f"{r.tanggal:%d/%m/%Y} · {r.menu} · produksi {r.produksi}, "
                                  f"terjual {r.terjual}, dibuang {r.dibuang}" for r in tabel.itertuples()}
            id_hapus = st.selectbox("Pilih data yang akan dihapus", list(pilihan), format_func=pilihan.get)
            yakin = st.checkbox("Saya yakin ingin menghapus data ini")
            if st.button("Hapus data", disabled=not yakin):
                hapus_data(id_hapus)
                st.session_state.pesan = "Data berhasil dihapus"
                st.rerun()

# ================= WASTE ANALYSIS =================
elif halaman == "Waste Analysis":
    pilih = st.selectbox("Menu yang dianalisis", ["Semua menu"] + MENU)
    data = df if pilih == "Semua menu" else df[df["menu"] == pilih]

    k = st.columns(4)
    with k[0]:
        kartu("Total limbah", angka(data["dibuang"].sum()), "porsi makanan", "kuning")
    with k[1]:
        kartu("Food waste rate", persen(waste_rate(data)), "dari total produksi", "hijau")
    with k[2]:
        kartu("Estimasi kerugian", rupiah(kerugian(data)), "dibuang × biaya per porsi", "kuning")
    with k[3]:
        kartu("Menu tercatat", str(data["menu"].nunique()), "jenis menu", "hijau")

    per_menu = df.groupby("menu").agg(produksi=("produksi", "sum"), terjual=("terjual", "sum"),
                                      dibuang=("dibuang", "sum")).sort_values("dibuang", ascending=False)
    per_menu["waste_rate"] = 100 * per_menu["dibuang"] / per_menu["produksi"]
    per_menu["kerugian"] = [kerugian(df[df["menu"] == m]) for m in per_menu.index]

    g1, g2 = st.columns(2)
    with g1:
        urut = per_menu.sort_values("dibuang")
        fig = go.Figure(go.Bar(
            x=urut["dibuang"], y=urut.index, orientation="h", marker_color=KUNING,
            text=[f"{angka(d)} porsi · {persen(w)}" for d, w in zip(urut["dibuang"], urut["waste_rate"])],
            textposition="auto",
        ))
        fig.update_layout(title="Jumlah makanan terbuang per menu", hovermode="closest")
        st.plotly_chart(gaya_grafik(fig, 340))
    with g2:
        fig = go.Figure()
        warna = [HIJAU, MERAH, KUNING, "#6b8f7d", "#c59a68", "#8a6fb0"]
        for i, m in enumerate(MENU if pilih == "Semua menu" else [pilih]):
            d = df[df["menu"] == m].sort_values("tanggal")
            fig.add_trace(go.Scatter(x=d["tanggal"], y=(100 * d["dibuang"] / d["produksi"]).round(1),
                                     mode="lines+markers", name=m, line=dict(color=warna[i % len(warna)], width=3)))
        fig.update_layout(title="Food waste rate per tanggal (%)")
        fig.update_xaxes(tickformat="%d/%m")
        st.plotly_chart(gaya_grafik(fig, 340))

    st.markdown("### Rekap limbah per menu")
    st.dataframe(pd.DataFrame({
        "Menu": per_menu.index, "Produksi": per_menu["produksi"].values, "Terjual": per_menu["terjual"].values,
        "Dibuang": per_menu["dibuang"].values, "Waste rate (%)": per_menu["waste_rate"].round(1).values,
        "Estimasi kerugian (Rp)": per_menu["kerugian"].astype(int).values,
    }), hide_index=True)

    catatan("Interpretasi hasil",
               f"{angka(data['dibuang'].sum())} dari {angka(data['produksi'].sum())} porsi yang diproduksi "
               f"terbuang (<b>{persen(waste_rate(data))}</b>). Food waste rate = jumlah dibuang ÷ "
               f"jumlah produksi × 100%. Estimasi kerugian = jumlah dibuang × biaya produksi per porsi, yaitu "
               f"<b>{rupiah(kerugian(data))}</b>. Menu dengan limbah tertinggi adalah <b>{aman(per_menu.index[0])}</b>.")

# ================= DEMAND FORECASTING =================
elif halaman == "Demand Forecasting":
    c1, c2 = st.columns(2)
    pilih = c1.selectbox("Menu yang diramal", MENU + ["Semua menu"])
    n = c2.selectbox("Jumlah periode Moving Average (n)", [2, 3, 4, 5, 7], index=1)

    hasil = moving_average(pilih, n)
    if hasil is None:
        catatan("Data belum cukup", f"Moving Average {n} periode membutuhkan minimal {n} hari data "
                                       f"untuk {aman(pilih)}. Tambahkan data di menu Data Input.")
        st.stop()

    nilai = hasil["data"]["terjual"].tolist()
    k = st.columns(3)
    with k[0]:
        kartu("Prediksi permintaan", f"{angka(bulat(hasil['prediksi']))} porsi",
                 f"untuk {tgl(hasil['tanggal_berikut'])}", "kuning")
    with k[1]:
        kartu("Rata-rata penjualan", f"{hasil['prediksi']:.1f}".replace(".", ","),
                 f"{n} periode terakhir", "hijau")
    with k[2]:
        kartu("Data historis", f"{len(hasil['seri'])} hari", "tersedia untuk peramalan", "kuning")

    catatan("Perhitungan Moving Average",
               f"Prediksi = ({' + '.join(str(v) for v in nilai)}) ÷ {n} = "
               f"<b>{hasil['prediksi']:.1f} porsi</b>".replace(".", ",") +
               f". Permintaan {aman(pilih)} pada {tgl(hasil['tanggal_berikut'])} diperkirakan sekitar "
               f"{angka(bulat(hasil['prediksi']))} porsi.")

    seri = hasil["seri"]
    rolling = seri["terjual"].rolling(n).mean().shift(1)     # prediksi MA untuk tiap periode sebelumnya
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=seri.index, y=seri["terjual"], mode="lines+markers", name="Penjualan aktual",
                             line=dict(color=HIJAU, width=3)))
    fig.add_trace(go.Scatter(x=list(seri.index) + [hasil["tanggal_berikut"]],
                             y=list(rolling.round(1)) + [round(hasil["prediksi"], 1)],
                             mode="lines+markers", name=f"Moving Average ({n})",
                             line=dict(color=KUNING, width=3, dash="dash")))
    fig.add_trace(go.Scatter(x=[hasil["tanggal_berikut"]], y=[hasil["prediksi"]], mode="markers+text",
                             text=[f"Prediksi {angka(bulat(hasil['prediksi']))}"], textposition="top center",
                             marker=dict(color=MERAH, size=14, symbol="star"), name="Prediksi"))
    fig.update_layout(title="Penjualan aktual dan hasil Moving Average (porsi)")
    fig.update_xaxes(tickformat="%d/%m")
    st.plotly_chart(gaya_grafik(fig, 380))

    st.markdown(f"### Data penjualan yang dipakai ({n} periode terakhir)")
    d = hasil["data"]
    st.dataframe(pd.DataFrame({"Tanggal": [tgl(t) for t in d.index], "Terjual (porsi)": d["terjual"].values}),
                 hide_index=True)

    with st.expander("Akurasi peramalan (MAD dan MAPE)"):
        evaluasi = pd.DataFrame({"aktual": seri["terjual"], "prediksi": rolling}).dropna()
        if evaluasi.empty:
            st.write(f"Butuh minimal {n + 1} hari data untuk menghitung akurasi.")
        else:
            galat = (evaluasi["aktual"] - evaluasi["prediksi"]).abs()
            mad = galat.mean()
            mape = (galat / evaluasi["aktual"]).mean() * 100
            st.write(f"MAD (rata-rata selisih) = **{mad:.1f} porsi**, MAPE = **{persen(mape)}**. "
                     "Nilai yang lebih kecil berarti ramalan lebih dekat ke penjualan aktual.")

    st.caption("Moving Average memakai rata-rata penjualan pada periode terakhir, "
               "jadi prediksi ikut berubah setiap ada data baru.")

# ================= PRODUCTION RECOMMENDATION =================
elif halaman == "Production Recommendation":
    c1, c2, c3 = st.columns(3)
    pilih = c1.selectbox("Menu", MENU + ["Semua menu"])
    n = c2.selectbox("Periode Moving Average (n)", [2, 3, 4, 5, 7], index=1)
    buffer = c3.number_input("Safety buffer (%)", min_value=0, max_value=100, value=5, step=1)

    hasil = moving_average(pilih, n)
    if hasil is None:
        catatan("Data belum cukup", f"Dibutuhkan minimal {n} hari data untuk {aman(pilih)}.")
        st.stop()

    prediksi = hasil["prediksi"]
    tambahan = prediksi * buffer / 100
    rekomendasi = bulat(prediksi + tambahan)

    st.markdown(
        f"<div class='fw-kraft'><div style='font-size:14px'>Rekomendasi produksi {aman(pilih)} untuk "
        f"{tgl(hasil['tanggal_berikut'])}</div><div style='font-family:Paytone One,sans-serif;font-size:46px;"
        f"line-height:1.1'>{rekomendasi} porsi</div></div>", unsafe_allow_html=True)

    k = st.columns(3)
    with k[0]:
        kartu("Prediksi permintaan", f"{prediksi:.1f}".replace(".", ","), f"Moving Average {n} periode", "kuning")
    with k[1]:
        kartu("Safety buffer", f"+{tambahan:.1f}".replace(".", ","), f"{buffer}% × prediksi", "hijau")
    with k[2]:
        kartu("Produksi rekomendasi", f"{rekomendasi} porsi", "dibulatkan ke porsi utuh", "kuning")

    catatan("Cara menghitung rekomendasi",
               f"Rekomendasi = prediksi + (prediksi × safety buffer) = {prediksi:.1f} + ({prediksi:.1f} × "
               f"{buffer}%) = {prediksi + tambahan:.2f}".replace(".", ",") + f" ≈ <b>{rekomendasi} porsi</b>.")

    st.markdown("### Evaluasi skenario")
    aktual = st.number_input(f"Jika permintaan aktual {tgl(hasil['tanggal_berikut'])} sebesar (porsi):",
                             min_value=0, value=bulat(prediksi), step=1)
    produksi_awal = hasil["produksi_terakhir"]
    sisa_awal = max(produksi_awal - aktual, 0)
    sisa_rek = max(rekomendasi - aktual, 0)
    kurang_rek = max(aktual - rekomendasi, 0)
    biaya = biaya_terakhir(pilih)
    k = st.columns(3)
    with k[0]:
        kartu("Tanpa rekomendasi", f"sisa {sisa_awal}", f"produksi awal {produksi_awal} porsi", "kuning")
    with k[1]:
        kartu("Dengan rekomendasi", f"sisa {sisa_rek}",
                 f"produksi {rekomendasi} porsi" + (f", kurang {kurang_rek}" if kurang_rek else ""), "hijau")
    with k[2]:
        kartu("Limbah berkurang", f"{max(sisa_awal - sisa_rek, 0)} porsi",
                 f"hemat ± {rupiah(max(sisa_awal - sisa_rek, 0) * biaya)}" if biaya else "per hari", "kuning")

    if len(MENU) > 1:
        st.markdown("### Rekomendasi semua menu")
        baris = []
        for m in MENU:
            h = moving_average(m, n)
            if h is None:
                continue
            rek = bulat(h["prediksi"] * (1 + buffer / 100))
            baris.append({"Menu": m, "Prediksi": round(h["prediksi"], 1), "Rekomendasi (porsi)": rek,
                          "Produksi terakhir": h["produksi_terakhir"],
                          "Selisih": h["produksi_terakhir"] - rek})
        if baris:
            st.dataframe(pd.DataFrame(baris), hide_index=True)

    st.caption("Sebelum memasak, cocokkan angka rekomendasi dengan stok bahan dan kapasitas dapur.")

# ================= REPORT =================
elif halaman == "Report":
    awal_data, akhir_data = df["tanggal"].min().date(), df["tanggal"].max().date()
    c1, c2, c3 = st.columns(3)
    dari = c1.date_input("Dari tanggal", value=awal_data, format="DD/MM/YYYY")
    sampai = c2.date_input("Sampai tanggal", value=akhir_data, format="DD/MM/YYYY")
    pilih = c3.selectbox("Menu", ["Semua menu"] + MENU)

    data = df[(df["tanggal"] >= pd.Timestamp(dari)) & (df["tanggal"] <= pd.Timestamp(sampai))]
    if pilih != "Semua menu":
        data = data[data["menu"] == pilih]
    if data.empty:
        catatan("Tidak ada data", "Tidak ada data pada rentang tanggal dan menu yang dipilih.")
        st.stop()

    k = st.columns(4)
    with k[0]:
        kartu("Total produksi", angka(data["produksi"].sum()), "porsi", "kuning")
    with k[1]:
        kartu("Total terjual", angka(data["terjual"].sum()), "porsi", "hijau")
    with k[2]:
        kartu("Total dibuang", angka(data["dibuang"].sum()), "porsi", "kuning")
    with k[3]:
        kartu("Waste rate", persen(waste_rate(data)), "akumulasi data", "hijau")

    laporan = pd.DataFrame({
        "Tanggal": data["tanggal"].dt.strftime("%d/%m/%Y"), "Hari": [HARI[t.weekday()] for t in data["tanggal"]],
        "Menu": data["menu"], "Produksi": data["produksi"], "Terjual": data["terjual"], "Dibuang": data["dibuang"],
        "Waste rate (%)": (100 * data["dibuang"] / data["produksi"]).round(1),
        "Estimasi kerugian (Rp)": (data["dibuang"] * data["biaya"]).astype(int),
    })
    st.markdown("### Rekapitulasi data")
    st.dataframe(laporan, hide_index=True)

    ringkasan = (f"Periode {tgl(data['tanggal'].min())} sampai {tgl(data['tanggal'].max())}: kantin memproduksi "
                 f"{angka(data['produksi'].sum())} porsi dari {data['menu'].nunique()} jenis menu, terjual "
                 f"{angka(data['terjual'].sum())} porsi, dan dibuang {angka(data['dibuang'].sum())} porsi "
                 f"(food waste rate {persen(waste_rate(data))}). Estimasi biaya produksi yang terbuang sebesar "
                 f"{rupiah(kerugian(data))}.")
    catatan("Ringkasan dan evaluasi", ringkasan)

    csv = laporan.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
    excel = io.BytesIO()
    with pd.ExcelWriter(excel) as w:
        laporan.to_excel(w, index=False, sheet_name="Laporan")
    d1, d2 = st.columns(2)
    d1.download_button("Unduh CSV", csv, "laporan_foodwaste.csv", "text/csv")
    d2.download_button("Unduh Excel", excel.getvalue(), "laporan_foodwaste.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
