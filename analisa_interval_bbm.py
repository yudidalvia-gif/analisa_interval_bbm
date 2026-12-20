import html
import re
from typing import List

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="Analytics Ratio & Audit Biaya BBM",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vQW8Z2Lla6blwdCP_hFUxkDWMV7a4F9yOcynjzkDfnQr4RMxbgrM4lImfjsEe19zjrtKoSqHlCPxEla"
    "/pub?gid=0&single=true&output=csv"
)

# ==========================================
# STYLING DASHBOARD ANALISIS DATA
# ==========================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        .stApp {
            background-color: #f4f6fa;
        }
        .block-container {
            padding-top: 1.15rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1460px;
        }
        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: #0f172a;
            border-right: 1px solid #1e293b;
        }
        section[data-testid="stSidebar"] * {
            color: #e2e8f0 !important;
        }
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] select,
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
            background-color: #1e293b !important;
            color: #f8fafc !important;
            border-color: #334155 !important;
        }
        section[data-testid="stSidebar"] .stButton > button {
            background: #2563eb !important;
            color: #ffffff !important;
            border: none !important;
            font-weight: 600 !important;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: #1d4ed8 !important;
        }
        section[data-testid="stSidebar"] hr {
            border-color: #1e293b !important;
        }
        section[data-testid="stSidebar"] .stCaption {
            color: #94a3b8 !important;
        }

        /* Header */
        .app-header {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 65%, #1e3a8a 100%);
            border-radius: 14px;
            padding: 18px 24px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.14);
        }
        .app-brand {
            display: flex;
            align-items: center;
            gap: 14px;
        }
        .app-icon {
            width: 46px;
            height: 46px;
            border-radius: 12px;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.18);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
        }
        .app-title {
            font-size: 1.28rem;
            font-weight: 800;
            color: #ffffff;
            margin: 0;
            letter-spacing: -0.02em;
        }
        .app-sub {
            font-size: 0.82rem;
            color: #cbd5e1;
            margin: 3px 0 0 0;
        }
        .legend-group {
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }
        .badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 11px;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
        }
        .badge-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
        .badge-boros  { background: rgba(245, 158, 11, 0.18); color: #fde68a; border: 1px solid rgba(251, 191, 36, 0.4); }
        .badge-boros .badge-dot  { background: #fbbf24; }
        .badge-sesuai { background: rgba(34, 197, 94, 0.18); color: #bbf7d0; border: 1px solid rgba(74, 222, 128, 0.4); }
        .badge-sesuai .badge-dot { background: #4ade80; }
        .badge-atas   { background: rgba(56, 189, 248, 0.18); color: #bae6fd; border: 1px solid rgba(56, 189, 248, 0.4); }
        .badge-atas .badge-dot   { background: #38bdf8; }

        /* KPI Cards */
        .kpi-row {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 12px;
            margin-bottom: 16px;
        }
        @media (max-width: 1180px) {
            .kpi-row { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        }
        @media (max-width: 720px) {
            .kpi-row { grid-template-columns: repeat(1, minmax(0, 1fr)); }
        }
        .kpi-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-top: 3px solid #cbd5e1;
            border-radius: 12px;
            padding: 14px 16px;
            box-shadow: 0 1px 4px rgba(15, 23, 42, 0.04);
        }
        .kpi-card.accent-blue   { border-top-color: #2563eb; }
        .kpi-card.accent-slate  { border-top-color: #334155; }
        .kpi-card.accent-amber  { border-top-color: #d97706; }
        .kpi-card.accent-red    { border-top-color: #dc2626; }
        .kpi-card.accent-green  { border-top-color: #16a34a; }
        .kpi-title {
            font-size: 0.72rem;
            font-weight: 700;
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 6px;
        }
        .kpi-value {
            font-size: 1.38rem;
            font-weight: 800;
            color: #0f172a;
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
            margin-bottom: 4px;
        }
        .kpi-value.primary { color: #1d4ed8; }
        .kpi-value.danger  { color: #b91c1c; }
        .kpi-value.warn    { color: #b45309; }
        .kpi-value.success { color: #15803d; }
        .kpi-meta {
            font-size: 0.74rem;
            color: #64748b;
            line-height: 1.3;
        }

        /* Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 6px;
            background: #e2e8f0;
            padding: 5px;
            border-radius: 11px;
            margin-bottom: 14px;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px;
            padding: 8px 16px;
            font-weight: 600;
            font-size: 0.84rem;
            color: #334155;
            background: transparent;
        }
        .stTabs [aria-selected="true"] {
            background: #ffffff !important;
            color: #0f172a !important;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.10);
        }

        /* Cards */
        .card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 20px;
            margin-bottom: 14px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .card-title {
            font-size: 0.98rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0 0 3px 0;
        }
        .card-sub {
            font-size: 0.79rem;
            color: #64748b;
            margin: 0 0 12px 0;
        }

        /* Matrix table */
        .matrix-wrap {
            overflow: auto;
            max-height: 540px;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            background: #ffffff;
        }
        table.matrix {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            font-size: 0.79rem;
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }
        table.matrix th {
            background: #1e293b;
            color: #f8fafc;
            font-weight: 600;
            padding: 9px 10px;
            text-align: center;
            border-bottom: 1px solid #334155;
            border-right: 1px solid #334155;
            position: sticky;
            top: 0;
            z-index: 2;
        }
        table.matrix th.col-driver { text-align: left; left: 0; z-index: 4; min-width: 170px; background: #0f172a; }
        table.matrix th.col-nopol  { text-align: left; left: 170px; z-index: 4; min-width: 112px; background: #0f172a; }
        table.matrix th.col-std    { text-align: center; left: 282px; z-index: 4; min-width: 68px; background: #0f172a; }
        table.matrix th.col-avg    { text-align: center; left: 350px; z-index: 4; min-width: 78px; background: #0f172a; border-right: 2px solid #475569; }
        table.matrix td {
            padding: 7px 10px;
            border-bottom: 1px solid #e2e8f0;
            border-right: 1px solid #f1f5f9;
            text-align: center;
            color: #1e293b;
        }
        table.matrix td.col-driver {
            text-align: left;
            position: sticky;
            left: 0;
            z-index: 1;
            background: #ffffff;
            font-weight: 600;
            color: #0f172a;
        }
        table.matrix td.col-nopol {
            text-align: left;
            position: sticky;
            left: 170px;
            z-index: 1;
            background: #ffffff;
            color: #334155;
            font-weight: 500;
        }
        table.matrix td.col-std {
            text-align: center;
            position: sticky;
            left: 282px;
            z-index: 1;
            background: #f8fafc;
            color: #475569;
            font-weight: 600;
        }
        table.matrix td.col-avg {
            text-align: center;
            position: sticky;
            left: 350px;
            z-index: 1;
            font-weight: 700;
            border-right: 2px solid #cbd5e1;
        }
        td.cell-boros  { background: #fef3c7 !important; color: #78350f !important; font-weight: 600; }
        td.cell-sesuai { background: #dcfce7 !important; color: #14532d !important; font-weight: 600; }
        td.cell-atas   { background: #e0f2fe !important; color: #0c4a6e !important; font-weight: 600; }
        td.cell-empty  { background: #ffffff; color: #cbd5e1; }

        /* Callouts / Findings */
        .rec-box {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #2563eb;
            border-radius: 10px;
            padding: 12px 15px;
            margin-bottom: 10px;
            color: #1e293b;
            font-size: 0.85rem;
            line-height: 1.48;
        }
        .rec-box.danger { background: #fef2f2; border-color: #fecaca; border-left-color: #dc2626; }
        .rec-box.warn   { background: #fffbeb; border-color: #fde68a; border-left-color: #d97706; }
        .rec-box.good   { background: #f0fdf4; border-color: #bbf7d0; border-left-color: #16a34a; }

        .pill {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            margin-right: 4px;
        }
        .pill-high { background: #fee2e2; color: #991b1b; }
        .pill-med  { background: #fef3c7; color: #92400e; }
        .pill-low  { background: #dcfce7; color: #166534; }

        .stDownloadButton > button {
            border-radius: 8px !important;
            font-weight: 600 !important;
            border: 1px solid #cbd5e1 !important;
            background: #0f172a !important;
            color: #ffffff !important;
        }
        .stDownloadButton > button:hover {
            background: #1d4ed8 !important;
            border-color: #1d4ed8 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# HELPER PARSING & FORMATTING
# ==========================================
def parse_id_num(series: pd.Series) -> pd.Series:
    """Parse angka format Indonesia (Rp 292.000, (108.000), 1:7,25, 7,25) maupun titik desimal."""
    def _conv(val):
        if pd.isna(val):
            return np.nan
        s = str(val).strip()
        if s == "" or s.lower() in ("nan", "none", "-", "null"):
            return np.nan
        neg = s.startswith("(") and s.endswith(")")
        if neg:
            s = s[1:-1]
        s = re.sub(r"^1\s*:\s*", "", s, flags=re.I)
        s = s.replace("Rp", "").replace("rp", "").replace(" ", "")
        if "," in s and "." in s:
            if s.rfind(",") > s.rfind("."):
                s = s.replace(".", "").replace(",", ".")
            else:
                s = s.replace(",", "")
        elif "," in s:
            s = s.replace(",", ".")
        elif "." in s:
            parts = s.split(".")
            if len(parts) > 2 or (len(parts) == 2 and len(parts[1]) == 3 and parts[0].isdigit()):
                s = s.replace(".", "")
        try:
            num = float(s)
            return -num if neg else num
        except ValueError:
            return np.nan

    return series.apply(_conv)


def fmt_rp(val: float) -> str:
    if pd.isna(val):
        return "Rp 0"
    sign = "-" if val < 0 else ""
    return f"{sign}Rp {abs(val):,.0f}".replace(",", ".")


def fmt_ratio(val: float) -> str:
    if pd.isna(val) or val <= 0:
        return "-"
    return f"1:{val:.2f}".replace(".", ",")


def fmt_pct(val: float) -> str:
    if pd.isna(val):
        return "-"
    return f"{val:.1f}%".replace(".", ",")


def ratio_class(val: float, std: float) -> str:
    """Selaras dengan ControlRatio.gs: hijau bila |ratio - std| <= 0,01."""
    if pd.isna(val) or pd.isna(std) or val <= 0 or std <= 0:
        return "cell-empty"
    v_r = round(float(val), 2)
    s_r = round(float(std), 2)
    if abs(v_r - s_r) <= 0.01:
        return "cell-sesuai"
    if v_r < s_r:
        return "cell-boros"
    return "cell-atas"


def chart_theme(ch: alt.Chart) -> alt.Chart:
    return (
        ch.configure_view(stroke=None)
        .configure_axis(
            gridColor="#e2e8f0",
            domainColor="#cbd5e1",
            tickColor="#cbd5e1",
            labelColor="#475569",
            titleColor="#334155",
            labelFontSize=11,
            titleFontSize=11,
        )
        .configure_legend(labelColor="#334155", titleColor="#334155", orient="top")
    )


@st.cache_data(ttl=120)
def fetch_sheet_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url.strip(), dtype=str)


def siapkan_data(raw: pd.DataFrame):
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    def col_or_empty(name: str) -> pd.Series:
        return df[name] if name in df.columns else pd.Series("", index=df.index, dtype=str)

    df["NIK_Driver"] = col_or_empty("NIK_Driver").astype(str).str.strip()
    df["Nopol"] = col_or_empty("Nopol").astype(str).str.strip().str.upper()
    df["Nama"] = col_or_empty("Nama").astype(str).str.strip().str.upper()
    df["Area"] = col_or_empty("Area").astype(str).str.strip()
    df["Sub Area"] = col_or_empty("Sub Area").astype(str).str.strip()
    df["Id_Store"] = col_or_empty("Id_Store").astype(str).str.strip().str.upper()

    # Prioritas tanggal persis ControlRatio.gs:
    # Tgl_Pengajuan || Tgl_Order || Tgl_Closing_Trip || Tgl_Closing
    tgl_pengajuan = pd.to_datetime(col_or_empty("Tgl_Pengajuan"), errors="coerce")
    tgl_order = pd.to_datetime(col_or_empty("Tgl_Order"), errors="coerce")
    tgl_closing_trip = pd.to_datetime(col_or_empty("Tgl_Closing_Trip"), errors="coerce")
    tgl_closing = pd.to_datetime(col_or_empty("Tgl_Closing"), errors="coerce")
    df["tgl_efektif"] = (
        tgl_pengajuan
        .fillna(tgl_order)
        .fillna(tgl_closing_trip)
        .fillna(tgl_closing)
    )
    df["tgl_str"] = df["tgl_efektif"].dt.strftime("%Y-%m-%d")

    df["odo_awal"] = parse_id_num(col_or_empty("Odometer_Awal"))
    df["odo_akhir"] = parse_id_num(col_or_empty("Odometer_Akhir"))
    df["km_bmover"] = parse_id_num(col_or_empty("Total_KM_Bmover")).fillna(0.0)
    df["km_store"] = parse_id_num(col_or_empty("KM_Store")).fillna(0.0)
    df["liter_aktual"] = parse_id_num(col_or_empty("Liter_Actual")).fillna(0.0)
    df["std_num"] = parse_id_num(col_or_empty("std_ratio"))

    df["bbm_struk"] = parse_id_num(col_or_empty("BBM_Struk")).fillna(0.0)
    harga_actual = parse_id_num(col_or_empty("Harga_BBM_Actual"))
    harga_from_struk = np.where(
        (df["liter_aktual"] > 0) & (df["bbm_struk"] > 0),
        df["bbm_struk"] / df["liter_aktual"],
        np.nan,
    )
    df["harga_efektif"] = (
        harga_actual.where(harga_actual > 0)
        .fillna(pd.Series(harga_from_struk, index=df.index))
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0.0)
    )

    # Basis baris trip untuk analisa KM Store vs KM Actual (Bmover & Odo)
    km_store_df = df.copy()
    delta_odo_row = km_store_df["odo_akhir"] - km_store_df["odo_awal"]
    km_store_df["km_aktual_odo"] = np.where(
        delta_odo_row.notna() & (delta_odo_row > 0), delta_odo_row, np.nan
    )
    km_store_df["km_aktual_efektif"] = np.where(
        km_store_df["km_bmover"] > 0,
        km_store_df["km_bmover"],
        km_store_df["km_aktual_odo"],
    )

    # ==========================================================
    # FILL-TO-FILL PERSIS ControlRatio.gs:
    # Group by (NIK_Driver + Nopol), agregasi per tanggal (tgl_str),
    # akumulasi Total_KM_Bmover & KM_Store dari hari tanpa isi BBM
    # sampai tanggal pengisian BBM berikutnya (carry-over lintas bulan).
    # ==========================================================
    base = df[df["tgl_str"].notna() & (df["tgl_str"] != "") & (df["Nopol"] != "")].copy()
    base["group_key"] = base["NIK_Driver"].fillna("") + "||" + base["Nopol"].fillna("")

    std_map = {}
    for gkey, gdf in base.groupby("group_key", sort=False):
        pos_std = gdf["std_num"].dropna()
        pos_std = pos_std[pos_std > 0]
        std_map[gkey] = float(pos_std.iloc[0]) if not pos_std.empty else np.nan

    def _join_unique(s):
        vals = [str(x).strip() for x in s if pd.notna(x) and str(x).strip() != ""]
        return ", ".join(dict.fromkeys(vals))

    daily = (
        base.groupby(["group_key", "NIK_Driver", "Nama", "Nopol", "tgl_str"], as_index=False)
        .agg(
            Area=("Area", lambda s: next((str(x).strip() for x in s if str(x).strip()), "")),
            Sub_Area=("Sub Area", lambda s: next((str(x).strip() for x in s if str(x).strip()), "")),
            Id_Store=("Id_Store", _join_unique),
            odo_awal=("odo_awal", lambda s: s[s > 0].min() if (s > 0).any() else np.nan),
            odo_akhir=("odo_akhir", lambda s: s[s > 0].max() if (s > 0).any() else np.nan),
            km_day=("km_bmover", "sum"),
            km_store_day=("km_store", "sum"),
            n_store_valid=("km_store", lambda s: int((s > 0).sum())),
            liter_aktual=("liter_aktual", "sum"),
            bbm_struk=("bbm_struk", "sum"),
            harga_act=("harga_efektif", lambda s: s[s > 0].median() if (s > 0).any() else np.nan),
            jml_trip=("km_bmover", "count"),
        )
        .sort_values(["group_key", "tgl_str"])
        .reset_index(drop=True)
    )
    daily = daily.rename(columns={"Sub_Area": "Sub Area"})
    sub_lookup = dict(zip(zip(daily["group_key"], daily["tgl_str"]), daily["Sub Area"]))

    rows_out = []
    for gkey, gdf in daily.groupby("group_key", sort=False):
        std_val = std_map.get(gkey, np.nan)
        cum_km = 0.0
        cum_store = 0.0
        cum_days = 0
        cum_trips = 0
        cum_stores: List[str] = []
        cum_has_store_all = True

        for r in gdf.itertuples(index=False):
            cum_km += float(r.km_day or 0.0)
            cum_store += float(r.km_store_day or 0.0)
            cum_days += 1
            cum_trips += int(r.jml_trip or 0)
            if r.Id_Store:
                for st_id in str(r.Id_Store).split(","):
                    st_id = st_id.strip()
                    if st_id and st_id not in cum_stores:
                        cum_stores.append(st_id)
            if int(r.n_store_valid or 0) < int(r.jml_trip or 0):
                cum_has_store_all = False

            if float(r.liter_aktual or 0.0) > 0:
                cycle_km = cum_km
                cycle_store = cum_store
                lit = float(r.liter_aktual)
                ratio_val = round(cycle_km / lit, 2) if lit > 0 else np.nan
                ratio_store = round(cycle_store / lit, 2) if (lit > 0 and cycle_store > 0) else np.nan

                struk = float(r.bbm_struk or 0.0)
                harga_eff = (
                    float(r.harga_act)
                    if (pd.notna(r.harga_act) and r.harga_act > 0)
                    else (struk / lit if struk > 0 and lit > 0 else 0.0)
                )

                valid_std = pd.notna(std_val) and std_val > 0 and cycle_km > 0
                liter_target = (cycle_km / std_val) if valid_std else np.nan
                selisih_liter = (lit - liter_target) if valid_std else np.nan
                selisih_rp_net = (selisih_liter * harga_eff) if (valid_std and harga_eff > 0) else 0.0
                kerugian_boros = selisih_rp_net if selisih_rp_net > 0 else 0.0

                # Gap akumulasi KM Actual vs KM Store saat pengisian BBM
                has_store = cycle_store > 0
                gap_km = (cycle_km - cycle_store) if has_store else np.nan
                gap_pct = ((gap_km / cycle_store) * 100.0) if (has_store and cycle_store > 0) else np.nan
                # Estimasi dampak biaya dari selisih KM (jika KM Actual > KM Store)
                biaya_gap_km = (
                    (gap_km / std_val) * harga_eff
                    if (has_store and pd.notna(std_val) and std_val > 0 and harga_eff > 0)
                    else 0.0
                )

                if not valid_std:
                    status = "Data KM Tidak Valid"
                else:
                    v_r = round(ratio_val, 2)
                    s_r = round(float(std_val), 2)
                    if abs(v_r - s_r) <= 0.01:
                        status = "Sesuai Std"
                    elif v_r < s_r:
                        status = "Boros (< Std)"
                    else:
                        status = "Di Atas Std"

                rows_out.append({
                    "group_key": gkey,
                    "NIK_Driver": r.NIK_Driver,
                    "Nama": r.Nama,
                    "Nopol": r.Nopol,
                    "Area": r.Area,
                    "Sub Area": sub_lookup.get((gkey, r.tgl_str), ""),
                    "Id_Store": ", ".join(cum_stores),
                    "tgl_str": r.tgl_str,
                    "tgl_efektif": pd.to_datetime(r.tgl_str, errors="coerce"),
                    "odo_awal": r.odo_awal,
                    "odo_akhir": r.odo_akhir,
                    "km_day": float(r.km_day or 0.0),
                    "delta_km": cycle_km,
                    "km_store_akum": cycle_store,
                    "store_lengkap": has_store and cum_has_store_all,
                    "gap_km_akum": gap_km,
                    "gap_pct_akum": gap_pct,
                    "biaya_gap_km": biaya_gap_km,
                    "liter_aktual": lit,
                    "bbm_struk": struk,
                    "harga_efektif": harga_eff,
                    "std_num": std_val,
                    "ratio_aktual": ratio_val,
                    "ratio_store": ratio_store,
                    "liter_target": liter_target,
                    "selisih_liter": selisih_liter,
                    "selisih_rp_net": selisih_rp_net,
                    "kerugian_boros": kerugian_boros,
                    "status_ratio": status,
                    "carry_days": cum_days,
                    "jml_trip_siklus": cum_trips,
                    "Tipe_Hitung": f"FILL-TO-FILL ({cum_days} hari)" if cum_days > 1 else "FILL-TO-FILL (Harian)",
                })

                # Reset akumulasi setelah pengisian BBM selesai
                cum_km = 0.0
                cum_store = 0.0
                cum_days = 0
                cum_trips = 0
                cum_stores = []
                cum_has_store_all = True

    cols = [
        "group_key", "NIK_Driver", "Nama", "Nopol", "Area", "Sub Area", "Id_Store",
        "tgl_str", "tgl_efektif", "odo_awal", "odo_akhir", "km_day", "delta_km",
        "km_store_akum", "store_lengkap", "gap_km_akum", "gap_pct_akum", "biaya_gap_km",
        "liter_aktual", "bbm_struk", "harga_efektif", "std_num", "ratio_aktual",
        "ratio_store", "liter_target", "selisih_liter", "selisih_rp_net",
        "kerugian_boros", "status_ratio", "carry_days", "jml_trip_siklus", "Tipe_Hitung",
    ]
    d = pd.DataFrame(rows_out) if rows_out else pd.DataFrame(columns=cols)
    return d, km_store_df


def hitung_audit_fraud(
    valid_f: pd.DataFrame,
    gap_pct_thresh: float,
    gap_km_thresh: float,
    price_anom_pct: float,
):
    """Deteksi indikator risiko / anomali objektif untuk prioritas audit operasional."""
    if valid_f.empty:
        return pd.DataFrame(), pd.DataFrame(), np.nan

    df = valid_f.copy()
    med_harga = df.loc[df["harga_efektif"] > 0, "harga_efektif"].median()
    if pd.isna(med_harga) or med_harga <= 0:
        med_harga = np.nan

    df["flag_boros"] = df["status_ratio"] == "Boros (< Std)"
    df["flag_gap_km"] = (
        df["gap_km_akum"].notna()
        & (
            (df["gap_km_akum"] >= gap_km_thresh)
            | (df["gap_pct_akum"] >= gap_pct_thresh)
        )
    )
    df["flag_gap_neg"] = df["gap_km_akum"].notna() & (df["gap_km_akum"] <= -gap_km_thresh)
    df["flag_harga"] = (
        pd.notna(med_harga)
        & (df["harga_efektif"] > med_harga * (1.0 + price_anom_pct / 100.0))
    )
    df["flag_ekstrem_ratio"] = (
        df["std_num"].notna()
        & (df["std_num"] > 0)
        & (
            (df["ratio_aktual"] < df["std_num"] * 0.65)
            | (df["ratio_aktual"] > df["std_num"] * 1.45)
        )
    )

    def _alasan(r):
        tags = []
        if r.flag_boros:
            tags.append(f"Boros ({fmt_ratio(r.ratio_aktual)} vs {fmt_ratio(r.std_num)})")
        if r.flag_gap_km:
            tags.append(f"KM Actual > Store (+{r.gap_km_akum:,.0f} km / +{r.gap_pct_akum:.0f}%)")
        if r.flag_gap_neg:
            tags.append(f"KM Actual << Store ({r.gap_km_akum:,.0f} km)")
        if r.flag_harga:
            tags.append(f"Harga/L tinggi ({fmt_rp(r.harga_efektif)})")
        if r.flag_ekstrem_ratio:
            tags.append(f"Ratio ekstrem ({fmt_ratio(r.ratio_aktual)})")
        return " | ".join(tags) if tags else "-"

    df["Alasan_Flag"] = [_alasan(r) for r in df.itertuples(index=False)]
    df["Jumlah_Flag"] = (
        df["flag_boros"].astype(int)
        + df["flag_gap_km"].astype(int)
        + df["flag_harga"].astype(int)
        + df["flag_ekstrem_ratio"].astype(int)
    )

    # Agregasi skor risiko audit (0 - 100) per Driver + Nopol
    audit = (
        df.groupby(["Nama", "Nopol", "Area"], as_index=False)
        .agg(
            Siklus=("delta_km", "count"),
            Total_KM=("delta_km", "sum"),
            Total_KM_Store=("km_store_akum", "sum"),
            Total_Liter=("liter_aktual", "sum"),
            BBM_Struk=("bbm_struk", "sum"),
            Std_Ratio=("std_num", "first"),
            Kerugian_Boros=("kerugian_boros", "sum"),
            Biaya_Gap_KM=("biaya_gap_km", lambda s: s[s > 0].sum()),
            Cnt_Boros=("flag_boros", "sum"),
            Cnt_Gap_KM=("flag_gap_km", "sum"),
            Cnt_Harga=("flag_harga", "sum"),
            Cnt_Ekstrem=("flag_ekstrem_ratio", "sum"),
        )
    )
    audit["Avg_Ratio"] = np.where(
        audit["Total_Liter"] > 0, (audit["Total_KM"] / audit["Total_Liter"]).round(2), np.nan
    )
    audit["Pct_Boros"] = np.where(audit["Siklus"] > 0, audit["Cnt_Boros"] / audit["Siklus"] * 100.0, 0.0)
    audit["Pct_Gap_KM"] = np.where(audit["Siklus"] > 0, audit["Cnt_Gap_KM"] / audit["Siklus"] * 100.0, 0.0)

    max_loss = audit["Kerugian_Boros"].max()
    loss_norm = (audit["Kerugian_Boros"] / max_loss * 100.0) if (pd.notna(max_loss) and max_loss > 0) else 0.0

    # Bobot transparan (total 100)
    audit["Skor_Risiko"] = (
        0.35 * audit["Pct_Boros"]
        + 0.30 * loss_norm
        + 0.20 * audit["Pct_Gap_KM"]
        + 0.15 * np.minimum((audit["Cnt_Harga"] + audit["Cnt_Ekstrem"]) / audit["Siklus"].clip(lower=1) * 100.0, 100.0)
    ).round(1)

    audit["Level_Risiko"] = np.where(
        audit["Skor_Risiko"] >= 55,
        "Tinggi",
        np.where(audit["Skor_Risiko"] >= 30, "Sedang", "Rendah"),
    )

    def _fokus(r):
        notes = []
        if r.Kerugian_Boros > 0:
            notes.append("Cek konsumsi & rute")
        if r.Cnt_Gap_KM > 0:
            notes.append("Audit selisih KM Actual vs Store")
        if r.Cnt_Harga > 0:
            notes.append("Verifikasi foto struk & jenis BBM")
        if r.Cnt_Ekstrem > 0:
            notes.append("Cek isi parsial vs full tank")
        return "; ".join(notes) if notes else "Normal"

    audit["Saran_Audit"] = [_fokus(r) for r in audit.itertuples(index=False)]
    audit = audit.sort_values(["Skor_Risiko", "Kerugian_Boros"], ascending=[False, False]).reset_index(drop=True)
    return df, audit, med_harga


def build_matrix_html(df_valid: pd.DataFrame) -> str:
    if df_valid.empty:
        return "<p style='color:#64748b;padding:12px;'>Tidak ada data valid untuk ditampilkan pada filter ini.</p>"

    daily = (
        df_valid.groupby(["Nama", "Nopol", "tgl_str"], as_index=False)
        .agg(km=("delta_km", "sum"), lit=("liter_aktual", "sum"))
    )
    daily["ratio_w"] = np.where(daily["lit"] > 0, (daily["km"] / daily["lit"]).round(2), np.nan)

    unit_avg = (
        df_valid.groupby(["Nama", "Nopol"], as_index=False)
        .agg(
            std_num=("std_num", "first"),
            km=("delta_km", "sum"),
            lit=("liter_aktual", "sum"),
            kerugian=("kerugian_boros", "sum"),
        )
    )
    unit_avg["avg_ratio"] = np.where(unit_avg["lit"] > 0, (unit_avg["km"] / unit_avg["lit"]).round(2), np.nan)
    unit_avg = unit_avg.sort_values(["kerugian", "avg_ratio"], ascending=[False, True]).reset_index(drop=True)

    tgl_cols = sorted(daily["tgl_str"].dropna().unique().tolist())
    lookup = {(r.Nama, r.Nopol, r.tgl_str): r.ratio_w for r in daily.itertuples(index=False)}

    def short_tgl(t: str) -> str:
        dt = pd.to_datetime(t, errors="coerce")
        return t if pd.isna(dt) else dt.strftime("%d/%m")

    thead = [
        "<thead><tr>",
        "<th class='col-driver'>DRIVER</th>",
        "<th class='col-nopol'>NOPOL</th>",
        "<th class='col-std'>STD</th>",
        "<th class='col-avg'>AVG</th>",
    ]
    for t in tgl_cols:
        thead.append(f"<th>{html.escape(short_tgl(t))}</th>")
    thead.append("</tr></thead>")

    tbody = ["<tbody>"]
    for row in unit_avg.itertuples(index=False):
        avg_cls = ratio_class(row.avg_ratio, row.std_num)
        tbody.append("<tr>")
        tbody.append(f"<td class='col-driver'>{html.escape(str(row.Nama))}</td>")
        tbody.append(f"<td class='col-nopol'>{html.escape(str(row.Nopol))}</td>")
        tbody.append(f"<td class='col-std'>{fmt_ratio(row.std_num)}</td>")
        tbody.append(f"<td class='col-avg {avg_cls}'>{fmt_ratio(row.avg_ratio)}</td>")
        for t in tgl_cols:
            val = lookup.get((row.Nama, row.Nopol, t), np.nan)
            if pd.isna(val) or val <= 0:
                tbody.append("<td class='cell-empty'>–</td>")
            else:
                cls = ratio_class(val, row.std_num)
                tbody.append(f"<td class='{cls}'>{fmt_ratio(val)}</td>")
        tbody.append("</tr>")
    tbody.append("</tbody>")

    return f"<div class='matrix-wrap'><table class='matrix'>{''.join(thead)}{''.join(tbody)}</table></div>"


# ==========================================
# SIDEBAR FILTER & PARAMETER AUDIT
# ==========================================
with st.sidebar:
    st.markdown("### Control Tower BBM")
    csv_url = st.text_input("URL Publish CSV", value=DEFAULT_CSV_URL)
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("**Metodologi Perhitungan**")
    st.caption(
        "Sinkron dengan **Control Ratio BBM** (`ControlRatio.gs`): "
        "Fill-to-Fill akumulatif `Total_KM_Bmover` & `KM_Store` per `NIK_Driver + Nopol` per tanggal."
    )
    exclude_tgl_15 = st.checkbox(
        "Kecualikan tgl 15 Des 2026 di analisa KM Store",
        value=True,
    )

    st.divider()
    st.markdown("**Ambang Deteksi Anomali**")
    gap_pct_thresh = st.slider("Gap KM Actual > Store (%)", min_value=5, max_value=50, value=15, step=5)
    gap_km_thresh = st.slider("Gap KM Actual > Store (KM)", min_value=10, max_value=100, value=30, step=5)
    price_anom_pct = st.slider("Selisih Harga/L di atas Median (%)", min_value=5, max_value=30, value=10, step=1)

# ==========================================
# LOAD DATA
# ==========================================
try:
    raw_df = fetch_sheet_csv(csv_url)
except Exception as e:
    st.error(f"Gagal membaca CSV Google Sheet: {e}")
    st.stop()

detail_df, km_store_all = siapkan_data(raw_df)

with st.sidebar:
    st.divider()
    area_opts = ["Semua Area"] + sorted([a for a in detail_df["Area"].dropna().unique() if a])
    sel_area = st.selectbox("Area", area_opts)

    sub_pool = detail_df if sel_area == "Semua Area" else detail_df[detail_df["Area"] == sel_area]
    sub_opts = ["Semua Sub Area"] + sorted([s for s in sub_pool["Sub Area"].dropna().unique() if s])
    sel_sub = st.selectbox("Sub Area", sub_opts)

    if not detail_df["tgl_efektif"].dropna().empty:
        min_d = detail_df["tgl_efektif"].min().date()
        max_d = detail_df["tgl_efektif"].max().date()
        date_range = st.date_input("Periode Tanggal", value=(min_d, max_d), min_value=min_d, max_value=max_d)
    else:
        date_range = None

    search_q = st.text_input("Cari Driver / Nopol", placeholder="Contoh: B-9838 atau ANGGA")

# ==========================================
# TERAPKAN FILTER
# ==========================================
f = detail_df.copy()
km_f = km_store_all.copy()

if sel_area != "Semua Area":
    f = f[f["Area"] == sel_area]
    km_f = km_f[km_f["Area"] == sel_area]
if sel_sub != "Semua Sub Area":
    f = f[f["Sub Area"] == sel_sub]
    km_f = km_f[km_f["Sub Area"] == sel_sub]
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    d_start = pd.to_datetime(date_range[0])
    d_end = pd.to_datetime(date_range[1]) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)
    f = f[(f["tgl_efektif"] >= d_start) & (f["tgl_efektif"] <= d_end)]
    km_f = km_f[(km_f["tgl_efektif"] >= d_start) & (km_f["tgl_efektif"] <= d_end)]
if search_q.strip():
    q = search_q.strip().upper()
    f = f[f["Nama"].str.contains(q, na=False) | f["Nopol"].str.contains(q, na=False)]
    km_f = km_f[km_f["Nama"].str.contains(q, na=False) | km_f["Nopol"].str.contains(q, na=False)]

valid_f = f[f["delta_km"] > 0].copy()
valid_audit_df, audit_unit_df, med_harga = hitung_audit_fraud(
    valid_f, gap_pct_thresh, gap_km_thresh, price_anom_pct
)

# ==========================================
# HEADER & EXECUTIVE KPI
# ==========================================
st.markdown(
    """
    <div class="app-header">
        <div class="app-brand">
            <div class="app-icon">⛽</div>
            <div>
                <p class="app-title">Executive Fuel Ratio &amp; Cost Audit Analytics</p>
                <p class="app-sub">Fill-to-Fill akumulatif (sinkron Control Ratio BBM) &bull; Analisa Gap KM Store vs Actual &bull; Deteksi Risiko Biaya</p>
            </div>
        </div>
        <div class="legend-group">
            <span class="badge badge-boros"><span class="badge-dot"></span>Lebih Boros (&lt; Std)</span>
            <span class="badge badge-sesuai"><span class="badge-dot"></span>Sesuai Std (&plusmn;0,01)</span>
            <span class="badge badge-atas"><span class="badge-dot"></span>Di Atas Std (&gt; Std)</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

total_struk = valid_f["bbm_struk"].sum()
total_km = valid_f["delta_km"].sum()
total_lit = valid_f["liter_aktual"].sum()
ratio_weighted_all = (total_km / total_lit) if total_lit > 0 else np.nan
std_ref_all = valid_f["std_num"].median() if not valid_f.empty else np.nan
total_kerugian_boros = valid_f["kerugian_boros"].sum()
selisih_rp_net = valid_f["selisih_rp_net"].sum()
jml_boros = int((valid_f["status_ratio"] == "Boros (< Std)").sum())
jml_valid = int(len(valid_f))
pct_boros = (jml_boros / jml_valid * 100.0) if jml_valid > 0 else 0.0

gap_pos_cost = valid_f.loc[valid_f["biaya_gap_km"] > 0, "biaya_gap_km"].sum() if not valid_f.empty else 0.0
gap_km_tot = valid_f["gap_km_akum"].dropna().sum() if not valid_f.empty else 0.0
high_risk_cnt = int((audit_unit_df["Level_Risiko"] == "Tinggi").sum()) if not audit_unit_df.empty else 0

net_label = "Hemat Bersih" if selisih_rp_net < 0 else "Beban Bersih"
net_cls = "success" if selisih_rp_net < 0 else "danger"
net_accent = "accent-green" if selisih_rp_net < 0 else "accent-red"

st.markdown(
    f"""
    <div class="kpi-row">
        <div class="kpi-card accent-blue">
            <div class="kpi-title">Total BBM Struk</div>
            <div class="kpi-value primary">{fmt_rp(total_struk)}</div>
            <div class="kpi-meta">{total_lit:,.1f} L &bull; {jml_valid} siklus pengisian</div>
        </div>
        <div class="kpi-card accent-slate">
            <div class="kpi-title">Weighted Ratio Aktual</div>
            <div class="kpi-value">{fmt_ratio(ratio_weighted_all)}</div>
            <div class="kpi-meta">Std median {fmt_ratio(std_ref_all)} &bull; {total_km:,.0f} km</div>
        </div>
        <div class="kpi-card accent-amber">
            <div class="kpi-title">Kerugian (Siklus Boros)</div>
            <div class="kpi-value warn">{fmt_rp(total_kerugian_boros)}</div>
            <div class="kpi-meta">{jml_boros} dari {jml_valid} ({fmt_pct(pct_boros)}) di bawah std</div>
        </div>
        <div class="kpi-card {net_accent}">
            <div class="kpi-title">{net_label} vs Standar</div>
            <div class="kpi-value {net_cls}">{fmt_rp(abs(selisih_rp_net))}</div>
            <div class="kpi-meta">Median harga {fmt_rp(med_harga) if pd.notna(med_harga) else '-'}/L</div>
        </div>
        <div class="kpi-card accent-red">
            <div class="kpi-title">Dampak Gap KM &amp; Risiko</div>
            <div class="kpi-value danger">{fmt_rp(gap_pos_cost)}</div>
            <div class="kpi-meta">Gap total {gap_km_tot:+,.0f} km &bull; {high_risk_cnt} unit risiko tinggi</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# TABS ANALISIS
# ==========================================
tab_matrix, tab_unit, tab_store, tab_gap, tab_audit = st.tabs(
    [
        "Matriks Ratio Harian",
        "Ringkasan Unit & Biaya",
        "Ketidaksesuaian KM Store",
        "Gap Akumulasi per Pengisian",
        "Indikasi Fraud & Prioritas Audit",
    ]
)

# ------------------------------------------
# TAB 1: MATRIKS RATIO HARIAN
# ------------------------------------------
with tab_matrix:
    st.markdown(
        """
        <div class="card">
            <p class="card-title">Matriks Ratio Harian (Driver &amp; Unit)</p>
            <p class="card-sub">Perhitungan identik dengan <b>Control Ratio BBM</b>: KM dari hari tanpa isi BBM diakumulasi (<i>carry-over</i>) sampai tanggal pengisian berikutnya, lalu dibagi total liter hari pengisian.</p>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(build_matrix_html(valid_f), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------
# TAB 2: RINGKASAN UNIT & KERUGIAN
# ------------------------------------------
with tab_unit:
    if valid_f.empty:
        st.info("Tidak ada data valid untuk filter yang dipilih.")
    else:
        rekap_unit = (
            valid_f.groupby(["Nopol", "Nama", "Area"], as_index=False)
            .agg(
                Siklus=("delta_km", "count"),
                Total_KM=("delta_km", "sum"),
                Total_KM_Store=("km_store_akum", "sum"),
                Total_Liter=("liter_aktual", "sum"),
                BBM_Struk=("bbm_struk", "sum"),
                Std_Ratio=("std_num", "first"),
                Kerugian_Boros=("kerugian_boros", "sum"),
                Selisih_Net=("selisih_rp_net", "sum"),
            )
        )
        rekap_unit["Ratio_Aktual"] = np.where(
            rekap_unit["Total_Liter"] > 0, (rekap_unit["Total_KM"] / rekap_unit["Total_Liter"]).round(2), np.nan
        )
        rekap_unit["Gap_KM"] = rekap_unit["Total_KM"] - rekap_unit["Total_KM_Store"]
        rekap_unit = rekap_unit.sort_values("Kerugian_Boros", ascending=False).reset_index(drop=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown(
                "<div class='card'><p class='card-title'>Top 10 Unit Penyumbang Kerugian BBM (Rp)</p>"
                "<p class='card-sub'>Akumulasi rupiah hanya dari siklus dengan rasio di bawah standar.</p>",
                unsafe_allow_html=True,
            )
            top_loss = rekap_unit[rekap_unit["Kerugian_Boros"] > 0].head(10)
            if not top_loss.empty:
                ch_loss = chart_theme(
                    alt.Chart(top_loss)
                    .mark_bar(cornerRadiusEnd=5, color="#d97706")
                    .encode(
                        x=alt.X("Kerugian_Boros:Q", title="Kerugian (Rp)"),
                        y=alt.Y("Nopol:N", sort="-x", title=None),
                        tooltip=[
                            "Nopol", "Nama", "Area",
                            alt.Tooltip("BBM_Struk:Q", format=",.0f", title="BBM Struk"),
                            alt.Tooltip("Kerugian_Boros:Q", format=",.0f", title="Kerugian Boros"),
                            alt.Tooltip("Ratio_Aktual:Q", format=".2f", title="Ratio Aktual"),
                            alt.Tooltip("Std_Ratio:Q", format=".2f", title="Std Ratio"),
                        ],
                    )
                    .properties(height=310)
                )
                st.altair_chart(ch_loss, use_container_width=True)
            else:
                st.success("Tidak ada kerugian boros pada filter ini.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown(
                "<div class='card'><p class='card-title'>Top 10 Unit Rasio Terendah vs Standar</p>"
                "<p class='card-sub'>Garis merah putus-putus menunjukkan rata-rata standar rasio.</p>",
                unsafe_allow_html=True,
            )
            low_ratio = rekap_unit.sort_values("Ratio_Aktual", ascending=True).head(10)
            bar_r = (
                alt.Chart(low_ratio)
                .mark_bar(cornerRadiusEnd=5)
                .encode(
                    x=alt.X("Ratio_Aktual:Q", title="KM / Liter"),
                    y=alt.Y("Nopol:N", sort="x", title=None),
                    color=alt.condition(
                        alt.datum.Ratio_Aktual < alt.datum.Std_Ratio,
                        alt.value("#f59e0b"),
                        alt.value("#16a34a"),
                    ),
                    tooltip=[
                        "Nopol", "Nama",
                        alt.Tooltip("Ratio_Aktual:Q", format=".2f", title="Ratio Aktual"),
                        alt.Tooltip("Std_Ratio:Q", format=".2f", title="Std Ratio"),
                    ],
                )
            )
            rule_std = (
                alt.Chart(low_ratio)
                .mark_rule(color="#dc2626", strokeWidth=2, strokeDash=[4, 4])
                .encode(x="mean(Std_Ratio):Q")
            )
            st.altair_chart(chart_theme((bar_r + rule_std).properties(height=310)), use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            "<div class='card'><p class='card-title'>Tabel Rekap Biaya &amp; Efisiensi Per Unit</p>"
            "<p class='card-sub'>Perbandingan KM Aktual (Bmover), KM Store, dan dampak rupiah terhadap standar.</p>",
            unsafe_allow_html=True,
        )
        disp_unit = rekap_unit.copy()
        disp_unit["Std_Ratio"] = disp_unit["Std_Ratio"].apply(fmt_ratio)
        disp_unit["Ratio_Aktual"] = disp_unit["Ratio_Aktual"].apply(fmt_ratio)
        disp_unit["BBM_Struk"] = disp_unit["BBM_Struk"].apply(fmt_rp)
        disp_unit["Kerugian_Boros"] = disp_unit["Kerugian_Boros"].apply(fmt_rp)
        disp_unit["Selisih_Net"] = disp_unit["Selisih_Net"].apply(fmt_rp)
        disp_unit["Total_KM"] = disp_unit["Total_KM"].round(0).astype(int)
        disp_unit["Total_KM_Store"] = disp_unit["Total_KM_Store"].round(0).astype(int)
        disp_unit["Gap_KM"] = disp_unit["Gap_KM"].round(0).astype(int)
        disp_unit["Total_Liter"] = disp_unit["Total_Liter"].round(2)
        st.dataframe(
            disp_unit[
                [
                    "Nopol", "Nama", "Area", "Siklus", "Total_KM", "Total_KM_Store",
                    "Gap_KM", "Total_Liter", "Std_Ratio", "Ratio_Aktual",
                    "BBM_Struk", "Kerugian_Boros", "Selisih_Net",
                ]
            ].rename(columns={
                "Total_KM": "KM Actual",
                "Total_KM_Store": "KM Store",
                "Gap_KM": "Gap KM",
                "Total_Liter": "Liter",
                "Std_Ratio": "Std",
                "Ratio_Aktual": "Avg Ratio",
                "BBM_Struk": "BBM Struk",
                "Kerugian_Boros": "Kerugian Boros",
                "Selisih_Net": "Selisih Net",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Rekap Unit (CSV)",
            data=rekap_unit.to_csv(index=False).encode("utf-8-sig"),
            file_name="rekap_unit_bbm.csv",
            mime="text/csv",
        )
        st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------
# TAB 3: KETIDAKSESUAIAN KM STORE VS ACTUAL
# ------------------------------------------
with tab_store:
    df_km = km_f.copy()
    if exclude_tgl_15:
        df_km = df_km[df_km["tgl_str"] != "2026-12-15"]
    df_km = df_km[
        (df_km["Id_Store"] != "")
        & (df_km["km_store"] > 0)
        & df_km["km_aktual_efektif"].notna()
        & (df_km["km_aktual_efektif"] > 0)
    ].copy()

    catatan_15 = "Tanggal 15 Des 2026 dikecualikan." if exclude_tgl_15 else "Termasuk semua tanggal."
    st.markdown(
        f"<div class='card'><p class='card-title'>Store yang Paling Sering Terjadi Ketidaksesuaian KM</p>"
        f"<p class='card-sub'>{catatan_15} KM Aktual menggunakan <code>Total_KM_Bmover</code> (fallback selisih Odometer). "
        "Selisih positif artinya KM Actual lebih besar dari KM Store (berpotensi menaikkan pemakaian BBM).</p>",
        unsafe_allow_html=True,
    )

    if df_km.empty:
        st.info("Tidak ada data KM Store vs KM Aktual yang valid pada filter ini.")
    else:
        df_km["selisih_km"] = df_km["km_aktual_efektif"] - df_km["km_store"]
        df_km["is_mismatch"] = df_km["selisih_km"].abs() > 5
        df_km["is_over"] = df_km["selisih_km"] > 5
        df_km["is_under"] = df_km["selisih_km"] < -5
        # Estimasi biaya BBM tambahan dari kelebihan KM (pakai std_num fallback 7.5 dan median harga)
        std_fb = df_km["std_num"].where(df_km["std_num"] > 0).fillna(7.5)
        hrg_fb = df_km["harga_efektif"].where(df_km["harga_efektif"] > 0).fillna(med_harga if pd.notna(med_harga) else 0.0)
        df_km["est_biaya_lebih"] = np.where(df_km["selisih_km"] > 0, (df_km["selisih_km"] / std_fb) * hrg_fb, 0.0)

        rekap_store = (
            df_km.groupby("Id_Store", as_index=False)
            .agg(
                Jumlah_Trip=("selisih_km", "count"),
                Trip_Tidak_Sesuai=("is_mismatch", "sum"),
                Trip_Lebih=("is_over", "sum"),
                Trip_Kurang=("is_under", "sum"),
                KM_Store=("km_store", "median"),
                Rata_KM_Aktual=("km_aktual_efektif", "mean"),
                Selisih_Rata=("selisih_km", "mean"),
                Selisih_Maks=("selisih_km", "max"),
                Total_Selisih_Lebih=("selisih_km", lambda s: s[s > 0].sum()),
                Est_Biaya_Lebih=("est_biaya_lebih", "sum"),
            )
        )
        rekap_store["Pct_Mismatch"] = (rekap_store["Trip_Tidak_Sesuai"] / rekap_store["Jumlah_Trip"]) * 100.0
        rekap_store["Pct_Lebih"] = (rekap_store["Trip_Lebih"] / rekap_store["Jumlah_Trip"]) * 100.0
        rekap_store = rekap_store.sort_values(
            ["Trip_Tidak_Sesuai", "Est_Biaya_Lebih", "Selisih_Rata"], ascending=[False, False, False]
        ).reset_index(drop=True)

        m_tot = int(len(df_km))
        m_bad = int(df_km["is_mismatch"].sum())
        m_over = int(df_km["is_over"].sum())
        m_cost = df_km["est_biaya_lebih"].sum()
        st.markdown(
            f"<div class='rec-box warn'><b>Ringkasan Ketidaksesuaian:</b> Dari <b>{m_tot} trip</b>, terdapat "
            f"<b>{m_bad} trip ({fmt_pct(m_bad/m_tot*100)})</b> dengan selisih |KM Actual &minus; KM Store| &gt; 5 km "
            f"(<b>{m_over} trip</b> melebihi KM Store), dengan estimasi dampak tambahan biaya BBM sekitar "
            f"<b>{fmt_rp(m_cost)}</b>.</div>",
            unsafe_allow_html=True,
        )

        sc1, sc2 = st.columns(2)
        with sc1:
            top_freq = rekap_store.head(12)
            ch_freq = chart_theme(
                alt.Chart(top_freq)
                .mark_bar(cornerRadiusEnd=5, color="#dc2626")
                .encode(
                    x=alt.X("Trip_Tidak_Sesuai:Q", title="Jumlah Trip Tidak Sesuai (|Δ| > 5 km)"),
                    y=alt.Y("Id_Store:N", sort="-x", title=None),
                    tooltip=[
                        "Id_Store", "Jumlah_Trip", "Trip_Tidak_Sesuai",
                        alt.Tooltip("Pct_Mismatch:Q", format=".1f", title="% Tidak Sesuai"),
                        alt.Tooltip("Selisih_Rata:Q", format=".1f", title="Selisih Rata (km)"),
                    ],
                )
                .properties(height=320, title="Frekuensi Ketidaksesuaian per Store")
            )
            st.altair_chart(ch_freq, use_container_width=True)
        with sc2:
            top_cost_st = rekap_store.sort_values("Est_Biaya_Lebih", ascending=False).head(12)
            ch_cost = chart_theme(
                alt.Chart(top_cost_st)
                .mark_bar(cornerRadiusEnd=5, color="#d97706")
                .encode(
                    x=alt.X("Est_Biaya_Lebih:Q", title="Estimasi Biaya Kelebihan KM (Rp)"),
                    y=alt.Y("Id_Store:N", sort="-x", title=None),
                    tooltip=[
                        "Id_Store", "Trip_Lebih",
                        alt.Tooltip("Total_Selisih_Lebih:Q", format=",.0f", title="Total Lebih (km)"),
                        alt.Tooltip("Est_Biaya_Lebih:Q", format=",.0f", title="Est. Biaya (Rp)"),
                    ],
                )
                .properties(height=320, title="Estimasi Dampak Biaya per Store")
            )
            st.altair_chart(ch_cost, use_container_width=True)

        disp_store = rekap_store.copy()
        disp_store["KM_Store"] = disp_store["KM_Store"].round(1)
        disp_store["Rata_KM_Aktual"] = disp_store["Rata_KM_Aktual"].round(1)
        disp_store["Selisih_Rata"] = disp_store["Selisih_Rata"].round(1)
        disp_store["Selisih_Maks"] = disp_store["Selisih_Maks"].round(1)
        disp_store["% Tidak Sesuai"] = disp_store["Pct_Mismatch"].apply(fmt_pct)
        disp_store["% > Store"] = disp_store["Pct_Lebih"].apply(fmt_pct)
        disp_store["Est_Biaya_Lebih"] = disp_store["Est_Biaya_Lebih"].apply(fmt_rp)
        st.dataframe(
            disp_store[
                [
                    "Id_Store", "Jumlah_Trip", "Trip_Tidak_Sesuai", "Trip_Lebih", "Trip_Kurang",
                    "KM_Store", "Rata_KM_Aktual", "Selisih_Rata", "Selisih_Maks",
                    "% Tidak Sesuai", "% > Store", "Est_Biaya_Lebih",
                ]
            ].rename(columns={
                "Jumlah_Trip": "Trip",
                "Trip_Tidak_Sesuai": "Mismatch",
                "Trip_Lebih": "> Store",
                "Trip_Kurang": "< Store",
                "KM_Store": "KM Store",
                "Rata_KM_Aktual": "Rata Actual",
                "Selisih_Rata": "Rata Δ KM",
                "Selisih_Maks": "Maks Δ KM",
                "Est_Biaya_Lebih": "Est. Biaya Lebih",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Analisa KM Store (CSV)",
            data=rekap_store.to_csv(index=False).encode("utf-8-sig"),
            file_name="analisa_mismatch_km_store.csv",
            mime="text/csv",
        )
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------
# TAB 4: GAP AKUMULASI KM STORE VS ACTUAL SAAT PENGISIAN BBM
# ------------------------------------------
with tab_gap:
    st.markdown(
        "<div class='card'><p class='card-title'>Gap Akumulasi KM Store vs KM Actual Setiap Pengisian BBM</p>"
        "<p class='card-sub'>Saat <code>KM Store</code> dan <code>KM Actual</code> ikut diakumulasi lintas hari dalam satu siklus Fill-to-Fill, "
        "tabel ini menunjukkan berapa selisih KM dan perbandingannya terhadap <b>Ratio Actual vs Ratio Store</b> setiap kali driver isi BBM.</p>",
        unsafe_allow_html=True,
    )
    gap_df = valid_f[valid_f["km_store_akum"] > 0].copy()
    if gap_df.empty:
        st.info("Tidak ada siklus pengisian BBM yang memiliki data KM Store pada filter ini.")
    else:
        g_tot_act = gap_df["delta_km"].sum()
        g_tot_st = gap_df["km_store_akum"].sum()
        g_diff = g_tot_act - g_tot_st
        g_pct = (g_diff / g_tot_st * 100.0) if g_tot_st > 0 else 0.0
        g_over_cnt = int((gap_df["gap_km_akum"] > 0).sum())
        g_biaya_over = gap_df.loc[gap_df["biaya_gap_km"] > 0, "biaya_gap_km"].sum()

        st.markdown(
            f"<div class='rec-box'><b>Total Akumulasi pada {len(gap_df)} Siklus Isi BBM:</b> "
            f"KM Actual <b>{g_tot_act:,.0f} km</b> vs KM Store <b>{g_tot_st:,.0f} km</b> "
            f"&rarr; Gap bersih <b>{g_diff:+,.0f} km ({g_pct:+.1f}%)</b>. "
            f"Sebanyak <b>{g_over_cnt} pengisian</b> punya KM Actual &gt; KM Store dengan estimasi dampak biaya "
            f"<b>{fmt_rp(g_biaya_over)}</b>.</div>",
            unsafe_allow_html=True,
        )

        gc1, gc2 = st.columns(2)
        with gc1:
            sc_df = gap_df.copy()
            sc_df["Status_Gap"] = np.where(
                sc_df["gap_km_akum"] >= gap_km_thresh,
                f"Over ≥ {gap_km_thresh} km",
                np.where(sc_df["gap_km_akum"] <= -gap_km_thresh, f"Under ≤ -{gap_km_thresh} km", "Wajar"),
            )
            ch_sc = chart_theme(
                alt.Chart(sc_df)
                .mark_circle(size=75, opacity=0.78)
                .encode(
                    x=alt.X("km_store_akum:Q", title="KM Store Akumulasi"),
                    y=alt.Y("delta_km:Q", title="KM Actual Akumulasi"),
                    color=alt.Color(
                        "Status_Gap:N",
                        scale=alt.Scale(
                            domain=[f"Over ≥ {gap_km_thresh} km", "Wajar", f"Under ≤ -{gap_km_thresh} km"],
                            range=["#dc2626", "#2563eb", "#16a34a"],
                        ),
                    ),
                    tooltip=[
                        "tgl_str", "Nopol", "Nama", "carry_days",
                        alt.Tooltip("km_store_akum:Q", format=",.0f", title="KM Store"),
                        alt.Tooltip("delta_km:Q", format=",.0f", title="KM Actual"),
                        alt.Tooltip("gap_km_akum:Q", format=",.0f", title="Gap KM"),
                        alt.Tooltip("ratio_aktual:Q", format=".2f", title="Ratio Actual"),
                        alt.Tooltip("ratio_store:Q", format=".2f", title="Ratio Store"),
                    ],
                )
            )
            diag_max = float(max(sc_df["km_store_akum"].max(), sc_df["delta_km"].max(), 100.0))
            diag_line = alt.Chart(pd.DataFrame({"x": [0, diag_max], "y": [0, diag_max]})).mark_line(
                color="#64748b", strokeDash=[5, 4]
            ).encode(x="x:Q", y="y:Q")
            st.altair_chart(chart_theme((ch_sc + diag_line).properties(height=320, title="Scatter KM Store vs KM Actual per Pengisian")), use_container_width=True)

        with gc2:
            top_gap = gap_df.sort_values("gap_km_akum", ascending=False).head(12).copy()
            top_gap["Label"] = top_gap["tgl_str"].str[5:] + " | " + top_gap["Nopol"]
            ch_gap = chart_theme(
                alt.Chart(top_gap)
                .mark_bar(cornerRadiusEnd=5, color="#b45309")
                .encode(
                    x=alt.X("gap_km_akum:Q", title="Gap KM (Actual - Store)"),
                    y=alt.Y("Label:N", sort="-x", title=None),
                    tooltip=[
                        "tgl_str", "Nopol", "Nama", "Id_Store",
                        alt.Tooltip("km_store_akum:Q", format=",.0f", title="KM Store"),
                        alt.Tooltip("delta_km:Q", format=",.0f", title="KM Actual"),
                        alt.Tooltip("gap_km_akum:Q", format=",.0f", title="Gap KM"),
                        alt.Tooltip("biaya_gap_km:Q", format=",.0f", title="Dampak Biaya (Rp)"),
                    ],
                )
                .properties(height=320, title="Top 12 Pengisian dengan Gap KM Terbesar")
            )
            st.altair_chart(ch_gap, use_container_width=True)

        gap_export = gap_df[
            [
                "tgl_str", "Nopol", "Nama", "carry_days", "Id_Store",
                "km_store_akum", "delta_km", "gap_km_akum", "gap_pct_akum",
                "liter_aktual", "ratio_store", "ratio_aktual", "std_num",
                "biaya_gap_km", "kerugian_boros", "status_ratio",
            ]
        ].sort_values(["gap_km_akum", "tgl_str"], ascending=[False, False])

        gap_disp = gap_export.copy()
        gap_disp["km_store_akum"] = gap_disp["km_store_akum"].round(0).astype(int)
        gap_disp["delta_km"] = gap_disp["delta_km"].round(0).astype(int)
        gap_disp["gap_km_akum"] = gap_disp["gap_km_akum"].round(0).astype(int)
        gap_disp["gap_pct_akum"] = gap_disp["gap_pct_akum"].apply(fmt_pct)
        gap_disp["ratio_store"] = gap_disp["ratio_store"].apply(fmt_ratio)
        gap_disp["ratio_aktual"] = gap_disp["ratio_aktual"].apply(fmt_ratio)
        gap_disp["std_num"] = gap_disp["std_num"].apply(fmt_ratio)
        gap_disp["biaya_gap_km"] = gap_disp["biaya_gap_km"].apply(fmt_rp)
        gap_disp["kerugian_boros"] = gap_disp["kerugian_boros"].apply(fmt_rp)
        st.dataframe(
            gap_disp.rename(columns={
                "tgl_str": "Tgl Isi",
                "carry_days": "Hari Akum",
                "Id_Store": "Store Terakumulasi",
                "km_store_akum": "KM Store",
                "delta_km": "KM Actual",
                "gap_km_akum": "Gap KM",
                "gap_pct_akum": "Gap %",
                "liter_aktual": "Liter",
                "ratio_store": "Ratio Store",
                "ratio_aktual": "Ratio Actual",
                "std_num": "Std",
                "biaya_gap_km": "Est. Biaya Gap",
                "kerugian_boros": "Kerugian Boros",
                "status_ratio": "Status",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Gap Akumulasi Pengisian (CSV)",
            data=gap_export.to_csv(index=False).encode("utf-8-sig"),
            file_name="gap_akumulasi_pengisian_bbm.csv",
            mime="text/csv",
        )
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------------------
# TAB 5: INDIKASI FRAUD & PRIORITAS AUDIT
# ------------------------------------------
with tab_audit:
    st.markdown(
        "<div class='card'><p class='card-title'>Deteksi Anomali, Indikasi Risiko Fraud &amp; Prioritas Audit</p>"
        "<p class='card-sub'>Skor risiko dihitung secara objektif dari 4 indikator: <b>boros berulang (35%)</b>, "
        "<b>besaran kerugian Rp (30%)</b>, <b>frekuensi KM Actual &gt; KM Store (20%)</b>, serta <b>anomali harga/L &amp; rasio ekstrem (15%)</b>. "
        "Hasil ini adalah sinyal <i>prioritas audit</i> untuk pengecekan struk, foto odometer, dan riwayat GPS—bukan bukti pelanggaran langsung.</p>",
        unsafe_allow_html=True,
    )

    if audit_unit_df.empty:
        st.info("Tidak ada data untuk analisa risiko audit.")
    else:
        n_high = int((audit_unit_df["Level_Risiko"] == "Tinggi").sum())
        n_med = int((audit_unit_df["Level_Risiko"] == "Sedang").sum())
        n_price = int(valid_audit_df["flag_harga"].sum())
        n_gap_flag = int(valid_audit_df["flag_gap_km"].sum())

        if n_high > 0:
            top_names = ", ".join(
                f"<b>{r.Nopol}</b> ({r.Nama}, skor {r.Skor_Risiko:.0f})"
                for r in audit_unit_df.head(3).itertuples(index=False)
            )
            st.markdown(
                f"<div class='rec-box danger'><b>Prioritas Audit Utama ({n_high} unit risiko tinggi, {n_med} sedang):</b> "
                f"Fokus verifikasi struk BBM, foto odometer, dan jalur GPS pada {top_names}.</div>",
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                "<div class='rec-box good'><b>Risiko Terkendali:</b> Tidak ada unit masuk kategori risiko tinggi pada ambang saat ini.</div>",
                unsafe_allow_html=True,
            )

        if n_price > 0:
            st.markdown(
                f"<div class='rec-box warn'><b>Anomali Harga BBM/Liter ({n_price} siklus):</b> Ditemukan pembelian dengan harga di atas "
                f"median {fmt_rp(med_harga)}/L + {price_anom_pct}%. Cek kemungkinan pembelian BBM non-subsidi di luar kebijakan atau salah input struk.</div>",
                unsafe_allow_html=True,
            )
        if n_gap_flag > 0:
            st.markdown(
                f"<div class='rec-box warn'><b>Anomali Gap KM Actual &gt; Store ({n_gap_flag} siklus):</b> Ada pengisian dengan selisih "
                f"&ge; +{gap_km_thresh} km atau &ge; +{gap_pct_thresh}% di atas KM Store. Periksa rute memutar, salah pilih store, atau data GPS/Bmover.</div>",
                unsafe_allow_html=True,
            )

        ac1, ac2 = st.columns([1.2, 1])
        with ac1:
            disp_aud = audit_unit_df.copy()
            disp_aud["Std_Ratio"] = disp_aud["Std_Ratio"].apply(fmt_ratio)
            disp_aud["Avg_Ratio"] = disp_aud["Avg_Ratio"].apply(fmt_ratio)
            disp_aud["Kerugian_Boros"] = disp_aud["Kerugian_Boros"].apply(fmt_rp)
            disp_aud["Biaya_Gap_KM"] = disp_aud["Biaya_Gap_KM"].apply(fmt_rp)
            disp_aud["Total_KM"] = disp_aud["Total_KM"].round(0).astype(int)
            st.dataframe(
                disp_aud[
                    [
                        "Level_Risiko", "Skor_Risiko", "Nopol", "Nama", "Area", "Siklus",
                        "Avg_Ratio", "Std_Ratio", "Kerugian_Boros", "Biaya_Gap_KM",
                        "Cnt_Boros", "Cnt_Gap_KM", "Cnt_Harga", "Saran_Audit",
                    ]
                ].rename(columns={
                    "Level_Risiko": "Risiko",
                    "Skor_Risiko": "Skor",
                    "Avg_Ratio": "Ratio",
                    "Std_Ratio": "Std",
                    "Kerugian_Boros": "Kerugian Rp",
                    "Biaya_Gap_KM": "Biaya Gap KM",
                    "Cnt_Boros": "#Boros",
                    "Cnt_Gap_KM": "#GapKM",
                    "Cnt_Harga": "#Harga",
                    "Saran_Audit": "Saran Audit",
                }),
                use_container_width=True,
                hide_index=True,
            )
        with ac2:
            top_risk = audit_unit_df.head(12)
            ch_risk = chart_theme(
                alt.Chart(top_risk)
                .mark_bar(cornerRadiusEnd=5)
                .encode(
                    x=alt.X("Skor_Risiko:Q", title="Skor Risiko Audit (0-100)", scale=alt.Scale(domain=[0, 100])),
                    y=alt.Y("Nopol:N", sort="-x", title=None),
                    color=alt.Color(
                        "Level_Risiko:N",
                        scale=alt.Scale(domain=["Tinggi", "Sedang", "Rendah"], range=["#dc2626", "#f59e0b", "#16a34a"]),
                    ),
                    tooltip=[
                        "Nopol", "Nama", "Skor_Risiko", "Level_Risiko",
                        alt.Tooltip("Kerugian_Boros:Q", format=",.0f", title="Kerugian Rp"),
                        "Cnt_Boros", "Cnt_Gap_KM", "Cnt_Harga",
                    ],
                )
                .properties(height=340, title="Top 12 Unit Berdasarkan Skor Risiko")
            )
            st.altair_chart(ch_risk, use_container_width=True)

        st.download_button(
            "Download Prioritas Audit Unit (CSV)",
            data=audit_unit_df.to_csv(index=False).encode("utf-8-sig"),
            file_name="prioritas_audit_risiko_bbm.csv",
            mime="text/csv",
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # Tabel siklus yang terkena flag saja
    st.markdown(
        "<div class='card'><p class='card-title'>Daftar Siklus Pengisian Ber-Flag (Untuk Pengecekan Lapangan)</p>"
        "<p class='card-sub'>Filter cepat untuk melihat hanya siklus yang memiliki minimal 1 indikator anomali.</p>",
        unsafe_allow_html=True,
    )
    if not valid_audit_df.empty:
        only_flag = st.checkbox("Tampilkan hanya siklus yang ber-flag anomali", value=True)
        det = valid_audit_df[valid_audit_df["Jumlah_Flag"] > 0] if only_flag else valid_audit_df
        det = det.sort_values(["Jumlah_Flag", "kerugian_boros", "tgl_str"], ascending=[False, False, False])

        det_export = det[
            [
                "tgl_str", "Nopol", "Nama", "Id_Store", "Tipe_Hitung",
                "km_store_akum", "delta_km", "gap_km_akum", "liter_aktual",
                "bbm_struk", "harga_efektif", "std_num", "ratio_aktual",
                "kerugian_boros", "Jumlah_Flag", "Alasan_Flag",
            ]
        ]
        det_disp = det_export.copy()
        det_disp["km_store_akum"] = det_disp["km_store_akum"].round(0).astype(int)
        det_disp["delta_km"] = det_disp["delta_km"].round(0).astype(int)
        det_disp["gap_km_akum"] = det_disp["gap_km_akum"].apply(lambda v: f"{v:+,.0f}" if pd.notna(v) else "-")
        det_disp["bbm_struk"] = det_disp["bbm_struk"].apply(fmt_rp)
        det_disp["harga_efektif"] = det_disp["harga_efektif"].apply(fmt_rp)
        det_disp["std_num"] = det_disp["std_num"].apply(fmt_ratio)
        det_disp["ratio_aktual"] = det_disp["ratio_aktual"].apply(fmt_ratio)
        det_disp["kerugian_boros"] = det_disp["kerugian_boros"].apply(fmt_rp)

        st.dataframe(
            det_disp.rename(columns={
                "tgl_str": "Tanggal",
                "Id_Store": "Store",
                "Tipe_Hitung": "Siklus",
                "km_store_akum": "KM Store",
                "delta_km": "KM Actual",
                "gap_km_akum": "Gap KM",
                "liter_aktual": "Liter",
                "bbm_struk": "BBM Struk",
                "harga_efektif": "Harga/L",
                "std_num": "Std",
                "ratio_aktual": "Ratio",
                "kerugian_boros": "Kerugian Rp",
                "Jumlah_Flag": "#Flag",
                "Alasan_Flag": "Indikasi / Keterangan",
            }),
            use_container_width=True,
            hide_index=True,
        )
        st.download_button(
            "Download Detail Siklus & Flag (CSV)",
            data=det_export.to_csv(index=False).encode("utf-8-sig"),
            file_name="detail_siklus_flag_bbm.csv",
            mime="text/csv",
        )
    st.markdown("</div>", unsafe_allow_html=True)
