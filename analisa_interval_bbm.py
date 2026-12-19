import io
import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

DEFAULT_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vQW8Z2Lla6blwdCP_hFUxkDWMV7a4F9yOcynjzkDfnQr4RMxbgrM4lImfjsEe19zjrtKoSqHlCPxEla/"
    "pub?gid=0&single=true&output=csv"
)

st.set_page_config(
    page_title="Control Ratio BBM",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# EDITORIAL CLEAN SAAS UI (EASY TO SCAN)
# ==========================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root { color-scheme: light; }
        html, body, .stApp, [data-testid="stAppViewContainer"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            background-color: #f6f8fb !important;
            color: #0f172a !important;
        }
        [data-testid="stHeader"] { background: transparent !important; }
        .block-container { padding-top: 1.4rem !important; padding-bottom: 2.5rem !important; max-width: 1380px; }

        [data-testid="stSidebar"], [data-testid="stSidebar"] > div {
            background: #ffffff !important;
            border-right: 1px solid #e2e8f0 !important;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        .stApp label,
        .stApp .stMarkdown p {
            color: #1e293b !important;
        }
        [data-testid="stSidebar"] input,
        .stApp input,
        [data-baseweb="select"] > div,
        [data-testid="stDateInput"] input {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border: 1px solid #dbe2ea !important;
            border-radius: 12px !important;
        }

        /* Hero Header */
        .hero {
            background: #ffffff;
            border: 1px solid #e6ecf2;
            border-radius: 20px;
            padding: 22px 26px;
            margin-bottom: 18px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            box-shadow: 0 8px 24px -18px rgba(15, 23, 42, 0.25);
        }
        .hero-kicker {
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #2563eb;
            margin-bottom: 4px;
        }
        .hero-title {
            font-size: 1.55rem;
            font-weight: 800;
            color: #0f172a;
            letter-spacing: -0.02em;
            margin: 0;
        }
        .hero-desc {
            font-size: 0.88rem;
            color: #64748b;
            margin: 4px 0 0 0;
        }
        .hero-badges {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }
        .pill {
            font-size: 0.78rem;
            font-weight: 600;
            padding: 6px 12px;
            border-radius: 999px;
            border: 1px solid transparent;
        }
        .pill-boros { background: #fef3c7; color: #92400e; border-color: #fde68a; }
        .pill-sesuai { background: #dcfce7; color: #166534; border-color: #bbf7d0; }
        .pill-atas { background: #e0f2fe; color: #075985; border-color: #bae6fd; }

        /* KPI Grid */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }
        @media (max-width: 960px) {
            .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        .kpi {
            background: #ffffff;
            border: 1px solid #e6ecf2;
            border-radius: 18px;
            padding: 18px 20px;
            position: relative;
            overflow: hidden;
            box-shadow: 0 6px 18px -14px rgba(15, 23, 42, 0.25);
        }
        .kpi::before {
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 3px;
            background: var(--accent, #2563eb);
        }
        .kpi-label {
            font-size: 0.75rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748b;
        }
        .kpi-num {
            font-size: 1.55rem;
            font-weight: 800;
            color: #0f172a;
            margin-top: 6px;
            font-variant-numeric: tabular-nums;
            letter-spacing: -0.02em;
        }
        .kpi-foot {
            font-size: 0.8rem;
            color: #64748b;
            margin-top: 4px;
        }

        /* Section Cards */
        .panel {
            background: #ffffff;
            border: 1px solid #e6ecf2;
            border-radius: 20px;
            padding: 20px 22px;
            margin-bottom: 16px;
            box-shadow: 0 6px 18px -14px rgba(15, 23, 42, 0.18);
        }
        .panel-head {
            display: flex;
            justify-content: space-between;
            align-items: baseline;
            margin-bottom: 12px;
            gap: 12px;
            flex-wrap: wrap;
        }
        .panel-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .panel-sub {
            font-size: 0.8rem;
            color: #64748b;
        }

        /* Spotlight & Recommendations */
        .spotlight {
            background: linear-gradient(135deg, #fffbeb 0%, #ffffff 70%);
            border: 1px solid #fde68a;
            border-left: 4px solid #d97706;
            border-radius: 16px;
            padding: 16px 20px;
            margin-bottom: 14px;
            color: #334155;
        }
        .rec-item {
            background: #ffffff;
            border: 1px solid #e6ecf2;
            border-left: 4px solid #2563eb;
            border-radius: 14px;
            padding: 14px 18px;
            margin-bottom: 10px;
            color: #1e293b;
        }

        /* Radio as clean nav pills */
        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 6px;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 8px 12px !important;
            transition: all 0.15s ease;
        }
        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: #eff6ff;
            border-color: #93c5fd;
            color: #1d4ed8 !important;
            font-weight: 700;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 12px !important;
            font-weight: 600 !important;
            border: 1px solid #dbe2ea !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def parse_id_num(series: pd.Series) -> pd.Series:
    s = (
        series.astype(str)
        .str.strip()
        .str.replace(r"^\((.*)\)$", r"-\1", regex=True)
        .str.replace("Rp", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )
    return pd.to_numeric(s, errors="coerce")


def fmt_rp(val: float) -> str:
    return f"Rp {val:,.0f}".replace(",", ".")


def fmt_ratio(val: float) -> str:
    if pd.isna(val) or val <= 0:
        return ""
    return f"1:{val:.2f}".replace(".", ",")


def fmt_pct(val: float) -> str:
    if pd.isna(val):
        return ""
    return f"{val:.1f}%".replace(".", ",")


@st.cache_data(ttl=120)
def fetch_sheet_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url.strip(), dtype=str)


def proses_data(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    df["Nopol"] = df.get("Nopol", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Nama"] = df.get("Nama", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Area"] = df.get("Area", pd.Series("", index=df.index)).astype(str).str.strip()
    df["Sub Area"] = df.get("Sub Area", pd.Series("", index=df.index)).astype(str).str.strip()
    df["Id_Store"] = df.get("Id_Store", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()

    tgl_closing = pd.to_datetime(df.get("Tgl_Closing_Trip"), errors="coerce")
    tgl_pengajuan = pd.to_datetime(df.get("Tgl_Pengajuan"), errors="coerce")
    df["tgl_efektif"] = tgl_closing.fillna(tgl_pengajuan)
    df["tgl_str"] = df["tgl_efektif"].dt.strftime("%Y-%m-%d")

    df["odo_awal"] = parse_id_num(df.get("Odometer_Awal", pd.Series(dtype=str)))
    df["odo_akhir"] = parse_id_num(df.get("Odometer_Akhir", pd.Series(dtype=str)))
    df["km_bmover"] = parse_id_num(df.get("Total_KM_Bmover", pd.Series(dtype=str)))
    df["km_store"] = parse_id_num(df.get("KM_Store", pd.Series(dtype=str)))
    df["liter_aktual"] = parse_id_num(df.get("Liter_Actual", pd.Series(dtype=str)))
    df["std_num"] = parse_id_num(df.get("std_ratio", pd.Series(dtype=str)))

    # Nominal aktual murni dari BBM_Struk saja
    df["bbm_struk"] = parse_id_num(df.get("BBM_Struk", pd.Series(dtype=str))).fillna(0.0)
    harga_actual = parse_id_num(df.get("Harga_BBM_Actual", pd.Series(dtype=str)))
    harga_struk = np.where(df["liter_aktual"] > 0, df["bbm_struk"] / df["liter_aktual"], np.nan)
    df["harga_efektif"] = (
        harga_actual.fillna(pd.Series(harga_struk, index=df.index))
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0.0)
    )

    d = df.dropna(subset=["Nopol", "tgl_efektif", "odo_akhir", "liter_aktual", "std_num"]).copy()
    d = d[
        (d["Nopol"] != "")
        & (d["liter_aktual"] > 0)
        & (d["odo_akhir"] > 0)
        & (d["std_num"] > 0)
        & (d["bbm_struk"] > 0)
    ]
    d = d.sort_values(["Nopol", "tgl_efektif", "odo_akhir"]).reset_index(drop=True)

    d["prev_odo_akhir"] = d.groupby("Nopol")["odo_akhir"].shift(1)
    d["is_awal"] = d["prev_odo_akhir"].isna()

    delta_awal = (d["odo_akhir"] - d["odo_awal"]).where(
        d["odo_awal"].notna() & (d["odo_awal"] > 0) & ((d["odo_akhir"] - d["odo_awal"]) > 0),
        d["km_bmover"],
    )
    delta_lanjut = d["odo_akhir"] - d["prev_odo_akhir"]
    d["delta_km"] = np.where(d["is_awal"], delta_awal, delta_lanjut)
    d["Tipe_Hitung"] = np.where(d["is_awal"], "AWAL (Odo/Bmover)", "INTERVAL (Prev Odo)")

    valid_mask = d["delta_km"] > 0
    d["ratio_aktual"] = np.where(valid_mask, d["delta_km"] / d["liter_aktual"], np.nan)
    d["liter_target"] = np.where(valid_mask, d["delta_km"] / d["std_num"], np.nan)
    d["selisih_liter"] = np.where(valid_mask, d["liter_target"] - d["liter_aktual"], np.nan)

    d["is_boros"] = valid_mask & (d["ratio_aktual"] < d["std_num"])
    d["liter_boros"] = np.where(d["is_boros"], d["liter_aktual"] - d["liter_target"], 0.0)
    d["kerugian_raw"] = np.where(
        d["is_boros"],
        np.where(
            d["harga_efektif"] > 0,
            d["liter_boros"] * d["harga_efektif"],
            d["bbm_struk"] * (1.0 - (d["ratio_aktual"] / d["std_num"])),
        ),
        0.0,
    )
    d["kerugian_rp"] = d["kerugian_raw"].round(0).astype(int)
    return d


# ==========================================
# SIDEBAR
# ==========================================
with st.sidebar:
    st.markdown("### ⛽ Control BBM")
    st.caption("Setra Praba Perkasa")
    menu = st.radio(
        "Navigasi",
        ["Ringkasan & Matriks", "KM Store vs Aktual", "Rekomendasi & Detail"],
        label_visibility="collapsed",
    )
    st.divider()
    csv_url = st.text_input("URL Publish CSV", value=DEFAULT_CSV_URL)
    exclude_tgl_15 = st.checkbox("Kecualikan Tgl 15 (KM Store)", value=True)
    hanya_boros = st.checkbox("Sorot unit boros saja", value=False)
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()

raw = fetch_sheet_csv(csv_url)
detail = proses_data(raw)

area_opts = ["Semua Area"] + sorted([a for a in detail["Area"].dropna().unique() if a])
sub_opts = ["Semua Sub Area"] + sorted([s for s in detail["Sub Area"].dropna().unique() if s])

# ==========================================
# HERO & FILTER BAR
# ==========================================
st.markdown(
    """
    <div class="hero">
        <div>
            <div class="hero-kicker">Fleet Fuel Intelligence</div>
            <h1 class="hero-title">Control Ratio BBM</h1>
            <p class="hero-desc">Berbasis BBM_Struk aktual • Weighted ratio (KM / Liter) • Pengisian awal dihitung • Pembulatan di akhir</p>
        </div>
        <div class="hero-badges">
            <span class="pill pill-boros">Lebih Boros (&lt; Std)</span>
            <span class="pill pill-sesuai">Sesuai Standard (= Std)</span>
            <span class="pill pill-atas">Di Atas Standard (&gt; Std)</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.container():
    f1, f2, f3, f4 = st.columns([2, 2, 2.6, 2.4])
    area_sel = f1.selectbox("Area", area_opts)
    sub_sel = f2.selectbox("Sub Area", sub_opts)
    cari = f3.text_input("Driver / Nopol", placeholder="Ketik nama atau nopol...").strip().upper()
    tgl_min = detail["tgl_efektif"].min().date() if not detail.empty else None
    tgl_max = detail["tgl_efektif"].max().date() if not detail.empty else None
    rentang = f4.date_input("Rentang Tanggal", value=(tgl_min, tgl_max) if tgl_min and tgl_max else [])

df_f = detail.copy()
if area_sel != "Semua Area":
    df_f = df_f[df_f["Area"] == area_sel]
if sub_sel != "Semua Sub Area":
    df_f = df_f[df_f["Sub Area"] == sub_sel]
if cari:
    df_f = df_f[df_f["Nama"].str.contains(cari, na=False) | df_f["Nopol"].str.contains(cari, na=False)]
if isinstance(rentang, (list, tuple)) and len(rentang) == 2 and all(rentang):
    df_f = df_f[
        (df_f["tgl_efektif"] >= pd.to_datetime(rentang[0]))
        & (df_f["tgl_efektif"] <= pd.to_datetime(rentang[1]))
    ]

valid_f = df_f[df_f["delta_km"] > 0].copy()

# ==========================================
# KPI CARDS
# ==========================================
tot_km = valid_f["delta_km"].sum() if not valid_f.empty else 0.0
tot_lit = valid_f["liter_aktual"].sum() if not valid_f.empty else 0.0
tot_struk = valid_f["bbm_struk"].sum() if not valid_f.empty else 0.0
tot_rugi = int(round(valid_f["kerugian_raw"].sum())) if not valid_f.empty else 0
ratio_gab = (tot_km / tot_lit) if tot_lit > 0 else 0.0

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi" style="--accent:#2563eb;">
            <div class="kpi-label">Jarak Interval</div>
            <div class="kpi-num">{tot_km:,.0f} km</div>
            <div class="kpi-foot">{len(valid_f)} struk terhitung</div>
        </div>
        <div class="kpi" style="--accent:#0ea5e9;">
            <div class="kpi-label">Rasio Berjalan</div>
            <div class="kpi-num">1:{ratio_gab:.2f}</div>
            <div class="kpi-foot">{tot_lit:,.1f} L aktual</div>
        </div>
        <div class="kpi" style="--accent:#10b981;">
            <div class="kpi-label">Total BBM Struk</div>
            <div class="kpi-num">{fmt_rp(tot_struk)}</div>
            <div class="kpi-foot">Murni angka struk aktual</div>
        </div>
        <div class="kpi" style="--accent:#d97706;">
            <div class="kpi-label">Kerugian Ratio</div>
            <div class="kpi-num">{fmt_rp(tot_rugi)}</div>
            <div class="kpi-foot">Dari rasio di bawah standar</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# PAGES
# ==========================================
if menu == "Ringkasan & Matriks":
    if valid_f.empty:
        st.info("Belum ada data struk BBM yang sesuai filter.")
    else:
        rekap_f = (
            valid_f.groupby("Nopol", as_index=False)
            .agg(
                Driver=("Nama", "last"),
                Area=("Area", "last"),
                Struk=("bbm_struk", "count"),
                KM=("delta_km", "sum"),
                Liter=("liter_aktual", "sum"),
                BBM_Struk_Rp=("bbm_struk", "sum"),
                Rugi_Raw=("kerugian_raw", "sum"),
                Target=("std_num", "median"),
            )
        )
        rekap_f["Ratio_Weighted"] = (rekap_f["KM"] / rekap_f["Liter"]).round(2)
        rekap_f["Kerugian_Rp"] = rekap_f["Rugi_Raw"].round(0).astype(int)
        rekap_f = rekap_f.drop(columns=["Rugi_Raw"]).sort_values("Kerugian_Rp", ascending=False)

        if hanya_boros:
            rekap_f = rekap_f[rekap_f["Kerugian_Rp"] > 0]
            valid_f = valid_f[valid_f["Nopol"].isin(set(rekap_f["Nopol"]))]

        # Chart Section
        st.markdown('<div class="panel"><div class="panel-head"><h3 class="panel-title">Top Kerugian Ratio per Unit</h3><span class="panel-sub">Urut dari kebocoran struk terbesar</span></div>', unsafe_allow_html=True)
        top_chart = rekap_f.head(12)
        chart = (
            alt.Chart(top_chart)
            .mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6)
            .encode(
                x=alt.X("Kerugian_Rp:Q", title="Estimasi Kerugian (Rp)"),
                y=alt.Y("Nopol:N", sort="-x", title=None),
                color=alt.condition(
                    alt.datum.Kerugian_Rp > 0,
                    alt.value("#d97706"),
                    alt.value("#94a3b8"),
                ),
                tooltip=["Nopol", "Driver", "Ratio_Weighted", "Target", "BBM_Struk_Rp", "Kerugian_Rp"],
            )
            .properties(height=280)
        )
        st.altair_chart(chart, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # Matrix Section
        st.markdown('<div class="panel"><div class="panel-head"><h3 class="panel-title">Matriks Ratio Harian</h3><span class="panel-sub">Weighted ratio (Total KM / Total Liter) per hari</span></div>', unsafe_allow_html=True)
        daily_grp = (
            valid_f.groupby(["Nama", "Nopol", "std_num", "tgl_str"], as_index=False)
            .agg(km=("delta_km", "sum"), lit=("liter_aktual", "sum"))
        )
        daily_grp["ratio_weighted"] = np.where(daily_grp["lit"] > 0, daily_grp["km"] / daily_grp["lit"], np.nan)
        piv = daily_grp.pivot_table(index=["Nama", "Nopol"], columns="tgl_str", values="ratio_weighted", aggfunc="first")
        std_map = dict(zip(zip(valid_f["Nama"], valid_f["Nopol"]), valid_f["std_num"]))

        def warna_sel(data: pd.DataFrame):
            css = pd.DataFrame("", index=data.index, columns=data.columns)
            for idx in data.index:
                std_v = std_map.get(idx, 7.25)
                for col in data.columns:
                    v = data.loc[idx, col]
                    if pd.notna(v):
                        if v < std_v - 0.05:
                            css.loc[idx, col] = "background-color:#fef3c7;color:#92400e;font-weight:700;"
                        elif v > std_v + 0.05:
                            css.loc[idx, col] = "background-color:#e0f2fe;color:#075985;font-weight:700;"
                        else:
                            css.loc[idx, col] = "background-color:#dcfce7;color:#166534;font-weight:700;"
            return css

        st.dataframe(piv.style.apply(warna_sel, axis=None).format(fmt_ratio), use_container_width=True, height=340)
        st.markdown("</div>", unsafe_allow_html=True)

        # Rekap Table
        st.markdown('<div class="panel"><div class="panel-head"><h3 class="panel-title">Rekap Unit</h3><span class="panel-sub">Nominal murni dari BBM_Struk</span></div>', unsafe_allow_html=True)
        st.dataframe(rekap_f, use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

elif menu == "KM Store vs Aktual":
    df_km = df_f.copy()
    if exclude_tgl_15:
        df_km = df_km[df_km["tgl_str"] != "2026-12-15"]

    df_km["km_aktual"] = np.where(
        (df_km["odo_akhir"] - df_km["odo_awal"]) > 0,
        df_km["odo_akhir"] - df_km["odo_awal"],
        df_km["km_bmover"],
    )
    df_km["selisih_km"] = df_km["km_aktual"] - df_km["km_store"]

    store_tbl = (
        df_km[df_km["Id_Store"] != ""]
        .dropna(subset=["km_store", "km_aktual"])
        .groupby("Id_Store", as_index=False)
        .agg(
            Trip=("km_aktual", "count"),
            KM_Store=("km_store", "median"),
            Rata_Aktual=("km_aktual", "mean"),
            pct_raw=("selisih_km", lambda s: (s > 0).mean() * 100),
            Max_KM=("km_aktual", "max"),
        )
        .sort_values(["pct_raw", "Rata_Aktual"], ascending=False)
    )

    st.markdown(
        f'<div class="panel"><div class="panel-head"><h3 class="panel-title">KM Store vs KM Aktual per Id_Store</h3>'
        f'<span class="panel-sub">{"Tanggal 2026-12-15 dikecualikan" if exclude_tgl_15 else "Semua tanggal termasuk tgl 15"}</span></div>',
        unsafe_allow_html=True,
    )
    if not store_tbl.empty:
        melted = store_tbl.head(15).melt(
            id_vars="Id_Store", value_vars=["KM_Store", "Rata_Aktual"],
            var_name="Jenis", value_name="KM"
        )
        bar = (
            alt.Chart(melted)
            .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5)
            .encode(
                x=alt.X("Id_Store:N", sort="-y", title=None),
                y=alt.Y("KM:Q", title="KM"),
                color=alt.Color("Jenis:N", scale=alt.Scale(domain=["KM_Store", "Rata_Aktual"], range=["#94a3b8", "#2563eb"])),
                xOffset="Jenis:N",
                tooltip=["Id_Store", "Jenis", alt.Tooltip("KM:Q", format=".1f")],
            )
            .properties(height=280)
        )
        st.altair_chart(bar, use_container_width=True)

        tampil_store = store_tbl.copy()
        tampil_store["% Trip > KM Store"] = tampil_store["pct_raw"].apply(fmt_pct)
        tampil_store["Rata_Aktual"] = tampil_store["Rata_Aktual"].round(1)
        tampil_store = tampil_store.drop(columns=["pct_raw"])[
            ["Id_Store", "Trip", "KM_Store", "Rata_Aktual", "% Trip > KM Store", "Max_KM"]
        ]
        st.dataframe(tampil_store, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data Id_Store pada filter ini.")
    st.markdown("</div>", unsafe_allow_html=True)

else:
    if not valid_f.empty:
        boros_tbl = (
            valid_f[valid_f["is_boros"]]
            .groupby(["Nopol", "Nama"], as_index=False)
            .agg(Struk_Rp=("bbm_struk", "sum"), Rugi_Raw=("kerugian_raw", "sum"))
        )
        boros_tbl["Kerugian_Rp"] = boros_tbl["Rugi_Raw"].round(0).astype(int)
        boros_tbl = boros_tbl.drop(columns=["Rugi_Raw"]).sort_values("Kerugian_Rp", ascending=False)
        if not boros_tbl.empty:
            top = boros_tbl.iloc[0]
            st.markdown(
                f'<div class="spotlight"><b>Fokus Pembinaan Teratas:</b> <b>{top["Nopol"]}</b> ({top["Nama"]}) '
                f'mencatat kerugian ratio dari struk aktual sebesar <b>{fmt_rp(top["Kerugian_Rp"])}</b>.</div>',
                unsafe_allow_html=True,
            )

    st.markdown('<div class="rec-item"><b>1. Pisahkan Baris AWAL vs INTERVAL:</b> Cek <i>Tipe_Hitung</i> pada unit yang baru 1 kali muncul agar rasio awal tidak dijadikan patokan tunggal.</div>', unsafe_allow_html=True)
    st.markdown('<div class="rec-item"><b>2. Kalibrasi KM Store di Luar Tgl 15:</b> Gunakan median aktual per <i>Id_Store</i> sebagai acuan rute, bukan angka migrasi awal.</div>', unsafe_allow_html=True)
    st.markdown('<div class="rec-item"><b>3. Audit Unit Zona Kuning:</b> Cek pengisian <i>full-to-full</i>, tekanan ban, dan rute memutar pada unit yang berulang di bawah standar.</div>', unsafe_allow_html=True)

    st.markdown('<div class="panel"><div class="panel-head"><h3 class="panel-title">Detail Riwayat Struk</h3><span class="panel-sub">Termasuk penanda AWAL / INTERVAL</span></div>', unsafe_allow_html=True)
    cols_det = [
        "tgl_str", "Tipe_Hitung", "Nama", "Nopol", "prev_odo_akhir", "odo_akhir",
        "delta_km", "liter_aktual", "liter_target", "std_num", "ratio_aktual",
        "bbm_struk", "kerugian_rp",
    ]
    st.dataframe(valid_f[[c for c in cols_det if c in valid_f.columns]], use_container_width=True, hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Export Excel
buf = io.BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as writer:
    valid_f.to_excel(writer, sheet_name="detail_struk_bbm", index=False)
st.download_button(
    "⬇️ Download Laporan (.xlsx)",
    data=buf.getvalue(),
    file_name="control_ratio_bbm.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
