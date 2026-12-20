import io
import re
import html
import numpy as np
import pandas as pd
import altair as alt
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
# CLEAN PROFESSIONAL LIGHT THEME
# (Disarankan juga pakai .streamlit/config.toml base="light")
# ==========================================
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root { color-scheme: light; }
        html, body, .stApp, [data-testid="stAppViewContainer"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            background-color: #f1f5f9 !important;
            color: #0f172a !important;
        }
        [data-testid="stHeader"] {
            background: #f1f5f9 !important;
            border-bottom: none !important;
        }
        .block-container {
            padding: 1.2rem 1.8rem 2.5rem 1.8rem !important;
            max-width: 1480px;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #ffffff !important;
            border-right: 1px solid #e2e8f0 !important;
        }
        section[data-testid="stSidebar"] * {
            color: #1e293b;
        }
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stMarkdown p,
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3 {
            color: #0f172a !important;
        }
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea {
            background-color: #f8fafc !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 8px !important;
        }
        div[data-baseweb="select"] > div {
            background-color: #f8fafc !important;
            color: #0f172a !important;
            border: 1px solid #cbd5e1 !important;
            border-radius: 8px !important;
        }
        div[data-baseweb="select"] span {
            color: #0f172a !important;
        }

        /* Main Page Typography */
        .stApp h1, .stApp h2, .stApp h3, .stApp p, .stApp label {
            color: #0f172a;
        }

        /* Header Bar */
        .app-header {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 16px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
        }
        .app-brand {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .app-icon {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background: #1d4ed8;
            color: #ffffff;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2rem;
            font-weight: 800;
            flex-shrink: 0;
        }
        .app-title {
            font-size: 1.25rem;
            font-weight: 800;
            color: #0f172a;
            margin: 0;
            line-height: 1.2;
        }
        .app-sub {
            font-size: 0.82rem;
            color: #64748b;
            margin: 2px 0 0 0;
        }
        .legend-group {
            display: flex;
            align-items: center;
            gap: 8px;
            flex-wrap: wrap;
        }
        .badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 5px 11px;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 600;
            border: 1px solid transparent;
        }
        .badge-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            display: inline-block;
        }
        .badge-boros { background: #fef3c7; color: #78350f; border-color: #fde68a; }
        .badge-boros .badge-dot { background: #d97706; }
        .badge-sesuai { background: #dcfce7; color: #14532d; border-color: #bbf7d0; }
        .badge-sesuai .badge-dot { background: #16a34a; }
        .badge-atas { background: #e0f2fe; color: #0c4a6e; border-color: #bae6fd; }
        .badge-atas .badge-dot { background: #0284c7; }

        /* KPI Cards */
        .kpi-row {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            margin-bottom: 16px;
        }
        @media (max-width: 980px) {
            .kpi-row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        .kpi-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 18px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .kpi-title {
            font-size: 0.73rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748b;
        }
        .kpi-value {
            font-size: 1.45rem;
            font-weight: 800;
            color: #0f172a;
            margin-top: 6px;
            font-variant-numeric: tabular-nums;
            letter-spacing: -0.02em;
        }
        .kpi-value.danger { color: #b45309; }
        .kpi-value.primary { color: #1d4ed8; }
        .kpi-value.success { color: #15803d; }
        .kpi-meta {
            font-size: 0.78rem;
            color: #64748b;
            margin-top: 4px;
        }

        /* Tabs */
        button[data-baseweb="tab"] {
            font-weight: 600 !important;
            font-size: 0.88rem !important;
            color: #475569 !important;
            padding: 10px 16px !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #1d4ed8 !important;
            border-bottom-color: #1d4ed8 !important;
            font-weight: 700 !important;
        }

        /* White Card Wrapper */
        .card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 16px 18px;
            margin-bottom: 14px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .card-title {
            font-size: 0.98rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0 0 2px 0;
        }
        .card-sub {
            font-size: 0.8rem;
            color: #64748b;
            margin: 0 0 12px 0;
        }

        /* Sticky Matrix Table */
        .matrix-wrap {
            width: 100%;
            overflow-x: auto;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            background: #ffffff;
        }
        table.matrix {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            font-size: 0.8rem;
            font-variant-numeric: tabular-nums;
            white-space: nowrap;
        }
        table.matrix th {
            background: #1e293b;
            color: #f8fafc;
            font-weight: 600;
            padding: 10px 10px;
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
            padding: 8px 10px;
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
        table.matrix tr:hover td.col-driver,
        table.matrix tr:hover td.col-nopol {
            background: #f8fafc;
        }
        td.cell-boros  { background: #fef3c7 !important; color: #78350f !important; font-weight: 600; }
        td.cell-sesuai { background: #dcfce7 !important; color: #14532d !important; font-weight: 600; }
        td.cell-atas   { background: #e0f2fe !important; color: #0c4a6e !important; font-weight: 600; }
        td.cell-empty  { background: #ffffff; color: #cbd5e1; }

        /* Recommendations */
        .rec-box {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-left: 4px solid #1d4ed8;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 10px;
            color: #1e293b;
            font-size: 0.88rem;
            line-height: 1.45;
        }
        .rec-box.warn { border-left-color: #d97706; }
        .rec-box.good { border-left-color: #16a34a; }

        /* Buttons */
        .stButton > button, .stDownloadButton > button {
            border-radius: 8px !important;
            font-weight: 600 !important;
            border: 1px solid #cbd5e1 !important;
            background: #ffffff !important;
            color: #0f172a !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            border-color: #1d4ed8 !important;
            color: #1d4ed8 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================
# HELPER PARSING & FORMATTING
# ==========================================
def parse_id_num(series: pd.Series) -> pd.Series:
    """Parse angka format Indonesia (Rp 292.000, (108.000), 7,25) maupun titik desimal (7.25)."""
    def _conv(val):
        if pd.isna(val):
            return np.nan
        s = str(val).strip()
        if s == "" or s.lower() in ("nan", "none", "-", "null"):
            return np.nan
        neg = s.startswith("(") and s.endswith(")")
        if neg:
            s = s[1:-1]
        s = re.sub(r'^1\s*:\s*', '', s, flags=re.I)
        s = s.replace("Rp", "").replace("rp", "").replace(" ", "")
        # Jika ada koma dan titik -> titik ribuan, koma desimal
        if "," in s and "." in s:
            if s.rfind(",") > s.rfind("."):
                s = s.replace(".", "").replace(",", ".")
            else:
                s = s.replace(",", "")
        elif "," in s:
            # Asumsi koma adalah desimal (format ID)
            s = s.replace(",", ".")
        elif "." in s:
            # Jika tepat 3 digit di belakang titik terakhir (dan bukan angka desimal pendek), anggap ribuan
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
    if pd.isna(val) or pd.isna(std) or val <= 0 or std <= 0:
        return "cell-empty"
    v_r = round(float(val), 2)
    s_r = round(float(std), 2)
    if abs(v_r - s_r) <= 0.01:
        return "cell-sesuai"
    if v_r < s_r:
        return "cell-boros"
    return "cell-atas"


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

    # Urutan prioritas tanggal persis ControlRatio.gs:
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
    df["km_store"] = parse_id_num(col_or_empty("KM_Store"))
    df["liter_aktual"] = parse_id_num(col_or_empty("Liter_Actual")).fillna(0.0)
    df["std_num"] = parse_id_num(col_or_empty("std_ratio"))

    # Nominal aktual murni dari BBM_Struk saja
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

    # Basis perhitungan KM Store vs KM Aktual (semua baris yang punya Id_Store & KM valid)
    km_store_df = df.copy()
    delta_odo_row = km_store_df["odo_akhir"] - km_store_df["odo_awal"]
    km_store_df["km_aktual_efektif"] = np.where(
        delta_odo_row.notna() & (delta_odo_row > 0),
        delta_odo_row,
        km_store_df["km_bmover"],
    )

    # ==========================================================
    # BASIS FILL-TO-FILL PERSIS ControlRatio.gs:
    # Group by (NIK_Driver + Nopol), agregasi per tanggal (tgl_str),
    # akumulasi Total_KM_Bmover dari hari tanpa isi BBM (Liter = 0)
    # sampai tanggal pengisian BBM berikutnya (carry-over lintas bulan).
    # ==========================================================
    base = df[df["tgl_str"].notna() & (df["tgl_str"] != "") & (df["Nopol"] != "")].copy()
    base["group_key"] = base["NIK_Driver"].fillna("") + "||" + base["Nopol"].fillna("")

    # Ambil std_ratio pertama yang valid (> 0) per group_key seperti ControlRatio.gs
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
            liter_aktual=("liter_aktual", "sum"),
            bbm_struk=("bbm_struk", "sum"),
            harga_act=("harga_efektif", lambda s: s[s > 0].median() if (s > 0).any() else np.nan),
            jml_trip=("km_bmover", "count"),
        )
        .sort_values(["group_key", "tgl_str"])
        .reset_index(drop=True)
    )
    daily = daily.rename(columns={"Sub_Area": "Sub Area"})

    rows_out = []
    for gkey, gdf in daily.groupby("group_key", sort=False):
        std_val = std_map.get(gkey, np.nan)
        cum_km = 0.0
        cum_days = 0

        for r in gdf.itertuples(index=False):
            cum_km += float(r.km_day or 0.0)
            cum_days += 1

            if float(r.liter_aktual or 0.0) > 0:
                cycle_km = cum_km
                lit = float(r.liter_aktual)
                ratio_val = round(cycle_km / lit, 2) if lit > 0 else np.nan

                struk = float(r.bbm_struk or 0.0)
                harga_eff = float(r.harga_act) if (pd.notna(r.harga_act) and r.harga_act > 0) else (struk / lit if struk > 0 and lit > 0 else 0.0)

                valid_std = pd.notna(std_val) and std_val > 0 and cycle_km > 0
                liter_target = (cycle_km / std_val) if valid_std else np.nan
                selisih_liter = (lit - liter_target) if valid_std else np.nan
                selisih_rp_net = (selisih_liter * harga_eff) if (valid_std and harga_eff > 0) else 0.0
                kerugian_boros = selisih_rp_net if selisih_rp_net > 0 else 0.0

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
                    "Sub Area": getattr(r, "_6", "") if hasattr(r, "_6") else "",
                    "Id_Store": r.Id_Store,
                    "tgl_str": r.tgl_str,
                    "tgl_efektif": pd.to_datetime(r.tgl_str, errors="coerce"),
                    "odo_awal": r.odo_awal,
                    "odo_akhir": r.odo_akhir,
                    "km_day": float(r.km_day or 0.0),
                    "delta_km": cycle_km,
                    "liter_aktual": lit,
                    "bbm_struk": struk,
                    "harga_efektif": harga_eff,
                    "std_num": std_val,
                    "ratio_aktual": ratio_val,
                    "liter_target": liter_target,
                    "selisih_liter": selisih_liter,
                    "selisih_rp_net": selisih_rp_net,
                    "kerugian_boros": kerugian_boros,
                    "status_ratio": status,
                    "is_awal": False,
                    "carry_days": cum_days,
                    "Tipe_Hitung": f"FILL-TO-FILL ({cum_days} hari)" if cum_days > 1 else "FILL-TO-FILL (Harian)",
                })
                # Reset akumulasi KM setelah pengisian BBM selesai dihitung
                cum_km = 0.0
                cum_days = 0

    d = pd.DataFrame(rows_out)
    if not d.empty:
        # Perbaiki kolom Sub Area agar akurat (ambil langsung dari dict, hindari positional namedtuple)
        sub_lookup = dict(zip(zip(daily["group_key"], daily["tgl_str"]), daily["Sub Area"]))
        d["Sub Area"] = [sub_lookup.get((gk, ts), "") for gk, ts in zip(d["group_key"], d["tgl_str"])]
    else:
        d = pd.DataFrame(columns=[
            "group_key", "NIK_Driver", "Nama", "Nopol", "Area", "Sub Area", "Id_Store",
            "tgl_str", "tgl_efektif", "odo_awal", "odo_akhir", "km_day", "delta_km",
            "liter_aktual", "bbm_struk", "harga_efektif", "std_num", "ratio_aktual",
            "liter_target", "selisih_liter", "selisih_rp_net", "kerugian_boros",
            "status_ratio", "is_awal", "carry_days", "Tipe_Hitung",
        ])

    return d, km_store_df

def build_matrix_html(df_valid: pd.DataFrame) -> str:
    if df_valid.empty:
        return "<p style='color:#64748b;padding:12px;'>Tidak ada data valid untuk ditampilkan pada filter ini.</p>"

    # Weighted ratio harian per (Nama, Nopol, tgl_str)
    daily = (
        df_valid.groupby(["Nama", "Nopol", "tgl_str"], as_index=False)
        .agg(km=("delta_km", "sum"), lit=("liter_aktual", "sum"))
    )
    daily["ratio_w"] = np.where(daily["lit"] > 0, (daily["km"] / daily["lit"]).round(2), np.nan)

    # Weighted avg per (Nama, Nopol) murni dari siklus Fill-to-Fill (sama persis ControlRatio.gs)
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
    lookup = {
        (r.Nama, r.Nopol, r.tgl_str): r.ratio_w
        for r in daily.itertuples(index=False)
    }

    def short_tgl(t: str) -> str:
        dt = pd.to_datetime(t, errors="coerce")
        if pd.isna(dt):
            return t
        return dt.strftime("%d/%m")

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
# SIDEBAR FILTER
# ==========================================
with st.sidebar:
    st.markdown("### Filter Control Tower")
    csv_url = st.text_input("URL Publish CSV", value=DEFAULT_CSV_URL)
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()
    st.markdown("**Sumber Nominal**")
    st.caption("Rumus rasio disamakan dengan **Control Ratio BBM** (Fill-to-Fill akumulatif `Total_KM_Bmover` per `NIK_Driver + Nopol` per tanggal, termasuk carry-over dari hari tanpa isi BBM).")

    exclude_tgl_15 = st.checkbox(
        "Kecualikan tgl 15 (2026-12-15) untuk KM Store vs Aktual",
        value=True,
    )
    hanya_interval = False

# ==========================================
# LOAD DATA
# ==========================================
try:
    raw_df = fetch_sheet_csv(csv_url)
except Exception as e:
    st.error(f"Gagal membaca CSV Google Sheet: {e}")
    st.stop()

detail_df, km_store_all = siapkan_data(raw_df)

# Filter tambahan di sidebar setelah data ter-load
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

# Terapkan filter ke detail BBM
f = detail_df.copy()
km_f = km_store_all.copy()

if sel_area != "Semua Area":
    f = f[f["Area"] == sel_area]
    km_f = km_f[km_f["Area"] == sel_area]
if sel_sub != "Semua Area" and sel_sub != "Semua Sub Area":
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
if hanya_interval:
    f = f[~f["is_awal"]]

valid_f = f[f["delta_km"] > 0].copy()

# ==========================================
# HEADER & KPI SUMMARY
# ==========================================
st.markdown(
    """
    <div class="app-header">
        <div class="app-brand">
            <div class="app-icon">⛽</div>
            <div>
                <p class="app-title">Control Ratio BBM</p>
                <p class="app-sub">Fill-to-Fill akumulatif Total_KM_Bmover (sinkron Control Ratio BBM) &amp; analisa kerugian berbasis BBM Struk</p>
            </div>
        </div>
        <div class="legend-group">
            <span class="badge badge-boros"><span class="badge-dot"></span>Lebih Boros (&lt; Std)</span>
            <span class="badge badge-sesuai"><span class="badge-dot"></span>Sesuai Std</span>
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
pct_boros = (jml_boros / jml_valid * 100) if jml_valid > 0 else 0.0

net_label = "Hemat bersih" if selisih_rp_net < 0 else "Beban bersih"
net_val_cls = "success" if selisih_rp_net < 0 else "danger"

st.markdown(
    f"""
    <div class="kpi-row">
        <div class="kpi-card">
            <div class="kpi-title">Total BBM Struk Aktual</div>
            <div class="kpi-value primary">{fmt_rp(total_struk)}</div>
            <div class="kpi-meta">{total_lit:,.1f} liter &bull; {jml_valid} transaksi valid</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Weighted Ratio Aktual</div>
            <div class="kpi-value">{fmt_ratio(ratio_weighted_all)}</div>
            <div class="kpi-meta">Standar median {fmt_ratio(std_ref_all)} &bull; {total_km:,.0f} km</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">Total Kerugian (Trip Boros)</div>
            <div class="kpi-value danger">{fmt_rp(total_kerugian_boros)}</div>
            <div class="kpi-meta">{jml_boros} dari {jml_valid} transaksi ({fmt_pct(pct_boros)}) di bawah standar</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-title">{net_label} (Boros &minus; Hemat)</div>
            <div class="kpi-value {net_val_cls}">{fmt_rp(abs(selisih_rp_net))}</div>
            <div class="kpi-meta">Selisih liter vs target standar &times; harga struk</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# TABS UTAMA
# ==========================================
tab_matrix, tab_unit, tab_store, tab_detail = st.tabs(
    [
        "Matriks Ratio Harian",
        "Ringkasan Unit & Kerugian",
        "KM Store vs KM Aktual",
        "Detail & Rekomendasi",
    ]
)

with tab_matrix:
    st.markdown(
        """
        <div class="card">
            <p class="card-title">Matriks Ratio Harian (Driver &amp; Unit)</p>
            <p class="card-sub">Kolom Driver, Nopol, Std, dan Avg terkunci di kiri. Nilai dihitung dengan rumus tertimbang: total KM &divide; total Liter pada hari tersebut.</p>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(build_matrix_html(valid_f), unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with tab_unit:
    if valid_f.empty:
        st.info("Tidak ada data valid untuk filter yang dipilih.")
    else:
        rekap_unit = (
            valid_f.groupby(["Nopol", "Nama"], as_index=False)
            .agg(
                Transaksi=("delta_km", "count"),
                Total_KM=("delta_km", "sum"),
                Total_Liter=("liter_aktual", "sum"),
                BBM_Struk=("bbm_struk", "sum"),
                Std_Ratio=("std_num", "median"),
                Kerugian_Boros=("kerugian_boros", "sum"),
                Selisih_Net=("selisih_rp_net", "sum"),
            )
        )
        rekap_unit["Ratio_Aktual"] = np.where(
            rekap_unit["Total_Liter"] > 0,
            rekap_unit["Total_KM"] / rekap_unit["Total_Liter"],
            np.nan,
        )
        rekap_unit["Selisih_Ratio"] = rekap_unit["Ratio_Aktual"] - rekap_unit["Std_Ratio"]
        rekap_unit = rekap_unit.sort_values("Kerugian_Boros", ascending=False).reset_index(drop=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("<div class='card'><p class='card-title'>Top Unit Penyumbang Kerugian (Rp)</p><p class='card-sub'>Hanya menghitung transaksi dengan rasio di bawah standar.</p>", unsafe_allow_html=True)
            top_loss = rekap_unit[rekap_unit["Kerugian_Boros"] > 0].head(10)
            if not top_loss.empty:
                chart_loss = (
                    alt.Chart(top_loss)
                    .mark_bar(cornerRadiusEnd=6, color="#d97706")
                    .encode(
                        x=alt.X("Kerugian_Boros:Q", title="Kerugian (Rp)"),
                        y=alt.Y("Nopol:N", sort="-x", title=None),
                        tooltip=[
                            "Nopol",
                            "Nama",
                            alt.Tooltip("BBM_Struk:Q", format=",.0f", title="BBM Struk"),
                            alt.Tooltip("Kerugian_Boros:Q", format=",.0f", title="Kerugian Boros"),
                            alt.Tooltip("Ratio_Aktual:Q", format=".2f", title="Ratio Aktual"),
                            alt.Tooltip("Std_Ratio:Q", format=".2f", title="Std Ratio"),
                        ],
                    )
                    .properties(height=300)
                )
                st.altair_chart(chart_loss, use_container_width=True)
            else:
                st.success("Tidak ada kerugian boros pada filter ini.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown("<div class='card'><p class='card-title'>Ratio Aktual vs Standar (Top 10 Paling Rendah)</p><p class='card-sub'>Garis merah menunjukkan median standar rasio.</p>", unsafe_allow_html=True)
            low_ratio = rekap_unit.sort_values("Ratio_Aktual", ascending=True).head(10)
            bar_r = (
                alt.Chart(low_ratio)
                .mark_bar(cornerRadiusEnd=6)
                .encode(
                    x=alt.X("Ratio_Aktual:Q", title="KM / Liter"),
                    y=alt.Y("Nopol:N", sort="x", title=None),
                    color=alt.condition(
                        alt.datum.Ratio_Aktual < alt.datum.Std_Ratio,
                        alt.value("#f59e0b"),
                        alt.value("#16a34a"),
                    ),
                    tooltip=[
                        "Nopol",
                        "Nama",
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
            st.altair_chart((bar_r + rule_std).properties(height=300), use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div class='card'><p class='card-title'>Tabel Rekap Per Unit</p><p class='card-sub'>Seluruh angka kerugian dihitung murni dari nominal BBM Struk.</p>", unsafe_allow_html=True)
        disp_unit = rekap_unit.copy()
        disp_unit["Std_Ratio"] = disp_unit["Std_Ratio"].apply(fmt_ratio)
        disp_unit["Ratio_Aktual"] = disp_unit["Ratio_Aktual"].apply(fmt_ratio)
        disp_unit["BBM_Struk"] = disp_unit["BBM_Struk"].apply(fmt_rp)
        disp_unit["Kerugian_Boros"] = disp_unit["Kerugian_Boros"].apply(fmt_rp)
        disp_unit["Selisih_Net"] = disp_unit["Selisih_Net"].apply(fmt_rp)
        disp_unit["Total_KM"] = disp_unit["Total_KM"].round(0).astype(int)
        disp_unit["Total_Liter"] = disp_unit["Total_Liter"].round(2)
        st.dataframe(
            disp_unit[
                ["Nopol", "Nama", "Transaksi", "Total_KM", "Total_Liter", "Std_Ratio", "Ratio_Aktual", "BBM_Struk", "Kerugian_Boros", "Selisih_Net"]
            ].rename(
                columns={
                    "Total_KM": "Total KM",
                    "Total_Liter": "Total Liter",
                    "Std_Ratio": "Std",
                    "Ratio_Aktual": "Avg Ratio",
                    "BBM_Struk": "Total BBM Struk",
                    "Kerugian_Boros": "Kerugian Boros",
                    "Selisih_Net": "Selisih Bersih",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

with tab_store:
    df_km = km_f.copy()
    if exclude_tgl_15:
        df_km = df_km[df_km["tgl_str"] != "2026-12-15"]
    df_km = df_km[
        (df_km["Id_Store"] != "")
        & df_km["km_store"].notna()
        & (df_km["km_store"] > 0)
        & df_km["km_aktual_efektif"].notna()
        & (df_km["km_aktual_efektif"] > 0)
    ].copy()

    catatan_15 = "Tanggal 15 Des 2026 dikecualikan." if exclude_tgl_15 else "Semua tanggal termasuk 15 Des 2026."
    st.markdown(
        f"<div class='card'><p class='card-title'>Analisa KM Store vs KM Aktual</p><p class='card-sub'>{catatan_15} KM Aktual memakai Odometer Akhir &minus; Odometer Awal (fallback Total_KM_Bmover).</p>",
        unsafe_allow_html=True,
    )

    if df_km.empty:
        st.info("Tidak ada data KM Store vs KM Aktual yang valid pada filter ini.")
    else:
        df_km["selisih_km"] = df_km["km_aktual_efektif"] - df_km["km_store"]
        rekap_store = (
            df_km.groupby("Id_Store", as_index=False)
            .agg(
                Jumlah_Trip=("selisih_km", "count"),
                KM_Store=("km_store", "median"),
                Rata_KM_Aktual=("km_aktual_efektif", "mean"),
                Selisih_Rata=("selisih_km", "mean"),
                Selisih_Maks=("selisih_km", "max"),
                Persen_Lebih=("selisih_km", lambda s: (s > 0).mean() * 100),
            )
            .sort_values(["Persen_Lebih", "Selisih_Rata"], ascending=[False, False])
            .reset_index(drop=True)
        )

        sc1, sc2 = st.columns([1.2, 1])
        with sc1:
            disp_store = rekap_store.copy()
            disp_store["KM_Store"] = disp_store["KM_Store"].round(1)
            disp_store["Rata_KM_Aktual"] = disp_store["Rata_KM_Aktual"].round(1)
            disp_store["Selisih_Rata"] = disp_store["Selisih_Rata"].round(1)
            disp_store["Selisih_Maks"] = disp_store["Selisih_Maks"].round(1)
            disp_store["% Trip > KM Store"] = disp_store["Persen_Lebih"].apply(fmt_pct)
            st.dataframe(
                disp_store[
                    ["Id_Store", "Jumlah_Trip", "KM_Store", "Rata_KM_Aktual", "Selisih_Rata", "Selisih_Maks", "% Trip > KM Store"]
                ].rename(
                    columns={
                        "Jumlah_Trip": "Trip",
                        "KM_Store": "KM Store",
                        "Rata_KM_Aktual": "Rata KM Aktual",
                        "Selisih_Rata": "Selisih Rata (KM)",
                        "Selisih_Maks": "Selisih Maks (KM)",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )
        with sc2:
            top_store = rekap_store.head(12)
            chart_store = (
                alt.Chart(top_store)
                .mark_bar(cornerRadiusEnd=6)
                .encode(
                    x=alt.X("Selisih_Rata:Q", title="Rata-rata Selisih KM (Aktual - Store)"),
                    y=alt.Y("Id_Store:N", sort="-x", title=None),
                    color=alt.condition(
                        alt.datum.Selisih_Rata > 0,
                        alt.value("#d97706"),
                        alt.value("#0284c7"),
                    ),
                    tooltip=[
                        "Id_Store",
                        "Jumlah_Trip",
                        alt.Tooltip("KM_Store:Q", format=".1f", title="KM Store"),
                        alt.Tooltip("Rata_KM_Aktual:Q", format=".1f", title="Rata Aktual"),
                        alt.Tooltip("Persen_Lebih:Q", format=".1f", title="% Trip > KM Store"),
                    ],
                )
                .properties(height=340)
            )
            st.altair_chart(chart_store, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with tab_detail:
    st.markdown("<div class='card'><p class='card-title'>Rekomendasi Tindakan Otomatis</p><p class='card-sub'>Dihasilkan langsung dari data yang sedang terfilter.</p>", unsafe_allow_html=True)
    if valid_f.empty:
        st.info("Belum ada data untuk menghasilkan rekomendasi.")
    else:
        top_bad = (
            valid_f.groupby(["Nopol", "Nama"], as_index=False)["kerugian_boros"]
            .sum()
            .sort_values("kerugian_boros", ascending=False)
            .head(3)
        )
        top_bad = top_bad[top_bad["kerugian_boros"] > 0]
        if not top_bad.empty:
            daftar = ", ".join([f"<b>{r.Nopol}</b> ({r.Nama}: {fmt_rp(r.kerugian_boros)})" for r in top_bad.itertuples(index=False)])
            st.markdown(f"<div class='rec-box warn'><b>Prioritas Audit Unit:</b> Fokus cek foto odometer, struk, dan kondisi rute pada unit {daftar}.</div>", unsafe_allow_html=True)

        awal_count = int(valid_f["is_awal"].sum())
        carry_count = int((valid_f["carry_days"] > 1).sum()) if "carry_days" in valid_f.columns else 0
        if carry_count > 0:
            st.markdown(f"<div class='rec-box'><b>Carry-Over Fill-to-Fill ({carry_count} siklus):</b> Terdapat siklus pengisian BBM yang mengakumulasi KM dari hari sebelumnya tanpa pengisian solar, persis seperti perhitungan <i>Control Ratio BBM</i>.</div>", unsafe_allow_html=True)

        if not km_f.empty:
            df_km_rec = km_f.copy()
            if exclude_tgl_15:
                df_km_rec = df_km_rec[df_km_rec["tgl_str"] != "2026-12-15"]
            df_km_rec = df_km_rec[(df_km_rec["km_store"] > 0) & (df_km_rec["km_aktual_efektif"] > 0)]
            if not df_km_rec.empty:
                df_km_rec["sel"] = df_km_rec["km_aktual_efektif"] - df_km_rec["km_store"]
                anom_store = df_km_rec[df_km_rec["sel"] > 50]
                if not anom_store.empty:
                    stores = ", ".join(sorted(anom_store["Id_Store"].unique()[:5]))
                    st.markdown(f"<div class='rec-box warn'><b>Lonjakan KM Store &gt; 50 km:</b> Periksa input odometer atau rute memutar pada store: <b>{stores}</b>.</div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='rec-box good'><b>KM Store Terkendali:</b> Tidak ada selisih KM Aktual &minus; KM Store di atas 50 km pada periode ini.</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='card'><p class='card-title'>Riwayat Siklus Fill-to-Fill Detail</p>", unsafe_allow_html=True)
    status_opts = ["Semua Status", "Boros (< Std)", "Sesuai Std", "Di Atas Std"]
    sel_status = st.selectbox("Filter Status Ratio", status_opts)
    det = valid_f.copy()
    if sel_status != "Semua Status":
        det = det[det["status_ratio"] == sel_status]

    det_export = det[
        [
            "tgl_str", "Nopol", "Nama", "Id_Store", "Tipe_Hitung",
            "odo_awal", "odo_akhir", "delta_km", "liter_aktual",
            "bbm_struk", "harga_efektif", "std_num", "ratio_aktual",
            "kerugian_boros", "selisih_rp_net", "status_ratio",
        ]
    ].sort_values(["tgl_str", "Nopol"], ascending=[False, True])

    det_disp = det_export.copy()
    det_disp["bbm_struk"] = det_disp["bbm_struk"].apply(fmt_rp)
    det_disp["harga_efektif"] = det_disp["harga_efektif"].apply(fmt_rp)
    det_disp["kerugian_boros"] = det_disp["kerugian_boros"].apply(fmt_rp)
    det_disp["selisih_rp_net"] = det_disp["selisih_rp_net"].apply(fmt_rp)
    det_disp["std_num"] = det_disp["std_num"].apply(fmt_ratio)
    det_disp["ratio_aktual"] = det_disp["ratio_aktual"].apply(fmt_ratio)

    st.dataframe(
        det_disp.rename(
            columns={
                "tgl_str": "Tanggal",
                "Id_Store": "Id Store",
                "Tipe_Hitung": "Sumber KM",
                "odo_awal": "Odo Awal",
                "odo_akhir": "Odo Akhir",
                "delta_km": "Delta KM",
                "liter_aktual": "Liter",
                "bbm_struk": "BBM Struk",
                "harga_efektif": "Harga/L",
                "std_num": "Std",
                "ratio_aktual": "Ratio",
                "kerugian_boros": "Kerugian Boros",
                "selisih_rp_net": "Selisih Net",
                "status_ratio": "Status",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )

    csv_buf = det_export.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "Download Detail (CSV)",
        data=csv_buf,
        file_name="detail_analisa_bbm.csv",
        mime="text/csv",
    )
    st.markdown("</div>", unsafe_allow_html=True)
