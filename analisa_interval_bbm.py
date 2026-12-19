import io
import numpy as np
import pandas as pd
import streamlit as st

DEFAULT_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vQW8Z2Lla6blwdCP_hFUxkDWMV7a4F9yOcynjzkDfnQr4RMxbgrM4lImfjsEe19zjrtKoSqHlCPxEla/"
    "pub?gid=0&single=true&output=csv"
)

st.set_page_config(
    page_title="Setra Praba Perkasa — Control Ratio BBM",
    page_icon="⛽",
    layout="wide",
)

# ==========================================
# THEME & LAYOUT (Ala Control Ratio BBM)
# ==========================================
st.markdown(
    """
    <style>
        .stApp {
            background-color: #f3f6fa;
            color: #1e293b;
        }
        [data-testid="stSidebar"] {
            background-color: #ffffff;
            border-right: 1px solid #e2e8f0;
        }
        .topbar {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 12px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .topbar-title {
            font-size: 1.25rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
        }
        .topbar-sub {
            font-size: 0.85rem;
            color: #64748b;
            margin-left: 8px;
            font-weight: 500;
        }
        .legend-row {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
            margin: 8px 0 14px 0;
        }
        .pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 6px;
            font-size: 0.8rem;
            font-weight: 600;
            border: 1px solid rgba(15,23,42,0.08);
        }
        .pill-boros { background: #fef08a; color: #713f12; }
        .pill-sesuai { background: #bbf7d0; color: #14532d; }
        .pill-atas { background: #bae6fd; color: #0c4a6e; }
        .kpi-card {
            background: #ffffff;
            border: 1px solid #e2e8f0;
            border-top: 3px solid #1d4ed8;
            border-radius: 8px;
            padding: 12px 14px;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
        }
        .kpi-label { font-size: 0.75rem; color: #64748b; text-transform: uppercase; font-weight: 700; }
        .kpi-val { font-size: 1.25rem; color: #0f172a; font-weight: 800; margin-top: 2px; }
        .kpi-note { font-size: 0.78rem; color: #475569; margin-top: 2px; }
        .rec-card {
            background: #ffffff;
            border-left: 4px solid #1d4ed8;
            border-radius: 6px;
            padding: 10px 14px;
            margin-bottom: 8px;
            border-top: 1px solid #e2e8f0;
            border-right: 1px solid #e2e8f0;
            border-bottom: 1px solid #e2e8f0;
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


def fmt_ratio_label(val: float) -> str:
    if pd.isna(val) or val <= 0:
        return ""
    return f"1:{val:.2f}".replace(".", ",")


@st.cache_data(ttl=120)
def fetch_sheet_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url.strip(), dtype=str)


def proses_data(raw: pd.DataFrame):
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    df["Nopol"] = df.get("Nopol", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Nama"] = df.get("Nama", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Area"] = df.get("Area", pd.Series("", index=df.index)).astype(str).str.strip()
    df["Sub Area"] = df.get("Sub Area", pd.Series("", index=df.index)).astype(str).str.strip()
    df["Id_Store"] = df.get("Id_Store", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Status_Settlement"] = df.get("Status_Settlement", pd.Series("", index=df.index)).astype(str).str.strip()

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

    df["pengajuan_bbm"] = parse_id_num(df.get("Pengajuan_BBM", pd.Series(dtype=str))).fillna(0.0)
    df["bbm_struk"] = parse_id_num(df.get("BBM_Struk", pd.Series(dtype=str))).fillna(0.0)
    df["selisih_bbm_sheet"] = parse_id_num(df.get("Selisih_BBM", pd.Series(dtype=str))).fillna(0.0)

    harga_actual = parse_id_num(df.get("Harga_BBM_Actual", pd.Series(dtype=str)))
    harga_fallback = np.where(df["liter_aktual"] > 0, df["bbm_struk"] / df["liter_aktual"], np.nan)
    df["harga_bbm_efektif"] = (
        harga_actual.fillna(pd.Series(harga_fallback, index=df.index))
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0.0)
    )

    # Analisa Dana / Uang BBM (semua baris yang punya Nopol & tanggal)
    dana = df[df["Nopol"] != ""].copy()
    dana["gap_dana_bbm"] = dana["pengajuan_bbm"] - dana["bbm_struk"]  # >0 = kelebihan cair/belum ada struk
    dana["flag_dana"] = np.where(
        (dana["pengajuan_bbm"] > 0) & (dana["bbm_struk"] == 0),
        "🚨 Cair Tanpa Struk",
        np.where(
            dana["Status_Settlement"].str.contains("POTONG", case=False, na=False),
            "✂️ Potong Trip Berikut",
            np.where(dana["gap_dana_bbm"] > 0, "⚠️ Kelebihan Cair", "✅ Sesuai / Klop"),
        ),
    )

    # Analisa Interval BBM (pengisian awal dihitung sebagai data pertama)
    d = df.dropna(subset=["Nopol", "tgl_efektif", "odo_akhir", "liter_aktual", "std_num"]).copy()
    d = d[(d["Nopol"] != "") & (d["liter_aktual"] > 0) & (d["odo_akhir"] > 0) & (d["std_num"] > 0)]
    d = d.sort_values(["Nopol", "tgl_efektif", "odo_akhir"]).reset_index(drop=True)

    d["prev_odo_akhir"] = d.groupby("Nopol")["odo_akhir"].shift(1)
    d["is_awal"] = d["prev_odo_akhir"].isna()

    delta_awal = (d["odo_akhir"] - d["odo_awal"]).where(
        d["odo_awal"].notna() & (d["odo_awal"] > 0) & ((d["odo_akhir"] - d["odo_awal"]) > 0),
        d["km_bmover"],
    )
    delta_lanjut = d["odo_akhir"] - d["prev_odo_akhir"]

    d["delta_km_interval"] = np.where(d["is_awal"], delta_awal, delta_lanjut)
    d["sumber_jarak"] = np.where(
        d["delta_km_interval"] <= 0,
        "Cek Odo / Mundur",
        np.where(d["is_awal"], "Isi Awal (Odo/Bmover)", "Interval Isi"),
    )

    valid_mask = d["delta_km_interval"] > 0
    d["ratio_interval"] = np.where(valid_mask, d["delta_km_interval"] / d["liter_aktual"], np.nan)
    d["liter_harus_isi"] = np.where(valid_mask, d["delta_km_interval"] / d["std_num"], np.nan)
    d["selisih_liter"] = np.where(valid_mask, d["liter_harus_isi"] - d["liter_aktual"], np.nan)

    d["is_boros"] = valid_mask & (d["ratio_interval"] < d["std_num"])
    d["liter_boros"] = np.where(d["is_boros"], d["liter_aktual"] - d["liter_harus_isi"], 0.0)
    d["kerugian_rp_raw"] = np.where(d["is_boros"], d["liter_boros"] * d["harga_bbm_efektif"], 0.0)
    d["kerugian_rp"] = d["kerugian_rp_raw"].round(0).astype(int)

    d["status_lapangan"] = np.where(
        ~valid_mask,
        "⚠️ Cek Odo",
        np.where(
            d["ratio_interval"] < d["std_num"] * 0.90,
            "🔴 Boros Berat",
            np.where(d["ratio_interval"] < d["std_num"], "🟡 Lebih Boros", "🔵 Di Atas Std"),
        ),
    )

    valid = d[valid_mask].copy()
    rekap = (
        valid.groupby("Nopol", as_index=False)
        .agg(
            Area=("Area", "last"),
            Sub_Area=("Sub Area", "last"),
            Driver=("Nama", "last"),
            Jml_Isi=("delta_km_interval", "count"),
            Jarak_KM=("delta_km_interval", "sum"),
            Liter_Aktual=("liter_aktual", "sum"),
            Liter_Target=("liter_harus_isi", "sum"),
            Selisih_Liter=("selisih_liter", "sum"),
            Liter_Boros=("liter_boros", "sum"),
            Rugi_Raw=("kerugian_rp_raw", "sum"),
            Target_Rasio=("std_num", "median"),
        )
    )
    if not rekap.empty:
        rekap["Rasio_Aktual"] = np.where(
            rekap["Liter_Aktual"] > 0,
            (rekap["Jarak_KM"] / rekap["Liter_Aktual"]).round(2),
            np.nan,
        )
        rekap["Estimasi_Rugi_Rp"] = rekap["Rugi_Raw"].round(0).astype(int)
        rekap["Status"] = np.where(
            rekap["Rasio_Aktual"] < rekap["Target_Rasio"] - 0.05,
            "🟡 Lebih Boros",
            np.where(rekap["Rasio_Aktual"] > rekap["Target_Rasio"] + 0.05, "🔵 Di Atas Std", "🟢 Sesuai Std"),
        )
        rekap = rekap.drop(columns=["Rugi_Raw"]).sort_values("Estimasi_Rugi_Rp", ascending=False)

    return d, rekap, dana


# ==========================================
# SIDEBAR (Navigasi & Sumber Data)
# ==========================================
with st.sidebar:
    st.markdown("### 🚚 Setra Praba Perkasa")
    st.caption("Control Tower & Audit BBM")
    menu = st.radio(
        "Menu Navigasi",
        [
            "Control Ratio BBM",
            "Analisa KM Store vs Aktual",
            "Audit Uang BBM & Struk",
            "Rekomendasi & Odometer",
        ],
        index=0,
    )
    st.divider()
    csv_url = st.text_input("URL Publish CSV (`report_settlement`)", value=DEFAULT_CSV_URL)
    exclude_tgl_15 = st.checkbox("Kecualikan Tgl 15 (KM Store vs Aktual)", value=True)
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()

raw = fetch_sheet_csv(csv_url)
detail, rekap, dana = proses_data(raw)

# Filter Bar ala Control Ratio BBM
area_opts = ["Semua Area"] + sorted([a for a in dana["Area"].dropna().unique() if a])
sub_opts = ["Semua Sub Area"] + sorted([s for s in dana["Sub Area"].dropna().unique() if s])

st.markdown(
    """
    <div class="topbar">
        <div>
            <span class="topbar-title">⛽ Control Ratio BBM</span>
            <span class="topbar-sub">— Per Driver & Unit (report_settlement)</span>
        </div>
        <div style="font-size:0.8rem;color:#475569;">Pengisian awal dihitung • Pembulatan di akhir</div>
    </div>
    """,
    unsafe_allow_html=True,
)

f1, f2, f3, f4 = st.columns([2, 2, 2, 3])
area_sel = f1.selectbox("AREA", area_opts)
sub_sel = f2.selectbox("SUB AREA", sub_opts)
cari_txt = f3.text_input("CARI DRIVER / NOPOL", placeholder="Ketik Nama / Nopol...").strip().upper()
tgl_min = detail["tgl_efektif"].min().date() if not detail.empty else None
tgl_max = detail["tgl_efektif"].max().date() if not detail.empty else None
rentang_tgl = f4.date_input("RENTANG TANGGAL", value=(tgl_min, tgl_max) if tgl_min and tgl_max else [])

def apply_filter(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    if area_sel != "Semua Area":
        out = out[out["Area"] == area_sel]
    if sub_sel != "Semua Sub Area":
        out = out[out["Sub Area"] == sub_sel]
    if cari_txt:
        out = out[
            out["Nama"].str.contains(cari_txt, na=False)
            | out["Nopol"].str.contains(cari_txt, na=False)
        ]
    if isinstance(rentang_tgl, (list, tuple)) and len(rentang_tgl) == 2 and all(rentang_tgl):
        d0, d1 = pd.to_datetime(rentang_tgl[0]), pd.to_datetime(rentang_tgl[1])
        out = out[(out["tgl_efektif"] >= d0) & (out["tgl_efektif"] <= d1)]
    return out

detail_f = apply_filter(detail)
dana_f = apply_filter(dana)
valid_f = detail_f[detail_f["delta_km_interval"] > 0]

if not valid_f.empty:
    rekap_f = (
        valid_f.groupby("Nopol", as_index=False)
        .agg(
            Area=("Area", "last"),
            Driver=("Nama", "last"),
            Jml_Isi=("delta_km_interval", "count"),
            Jarak_KM=("delta_km_interval", "sum"),
            Liter_Aktual=("liter_aktual", "sum"),
            Liter_Target=("liter_harus_isi", "sum"),
            Selisih_Liter=("selisih_liter", "sum"),
            Liter_Boros=("liter_boros", "sum"),
            Rugi_Raw=("kerugian_rp_raw", "sum"),
            Target_Rasio=("std_num", "median"),
        )
    )
    rekap_f["Rasio_Aktual"] = np.where(rekap_f["Liter_Aktual"] > 0, (rekap_f["Jarak_KM"] / rekap_f["Liter_Aktual"]).round(2), np.nan)
    rekap_f["Estimasi_Rugi_Rp"] = rekap_f["Rugi_Raw"].round(0).astype(int)
    rekap_f["Status"] = np.where(
        rekap_f["Rasio_Aktual"] < rekap_f["Target_Rasio"] - 0.05,
        "🟡 Lebih Boros",
        np.where(rekap_f["Rasio_Aktual"] > rekap_f["Target_Rasio"] + 0.05, "🔵 Di Atas Std", "🟢 Sesuai Std"),
    )
    rekap_f = rekap_f.drop(columns=["Rugi_Raw"]).sort_values("Estimasi_Rugi_Rp", ascending=False)
else:
    rekap_f = pd.DataFrame()

# Legend Pill
st.markdown(
    """
    <div class="legend-row">
        <span class="pill pill-boros">■ Lebih Boros (&lt; Std)</span>
        <span class="pill pill-sesuai">■ Sesuai Standard (= Std)</span>
        <span class="pill pill-atas">■ Di Atas Standard (&gt; Std)</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# KPI Cards
tot_km = valid_f["delta_km_interval"].sum() if not valid_f.empty else 0.0
tot_lit = valid_f["liter_aktual"].sum() if not valid_f.empty else 0.0
tot_rugi = int(rekap_f["Estimasi_Rugi_Rp"].sum()) if not rekap_f.empty else 0
gap_dana = float(dana_f["gap_dana_bbm"].sum()) if not dana_f.empty else 0.0
ratio_gab = (tot_km / tot_lit) if tot_lit > 0 else 0.0

k1, k2, k3, k4, k5 = st.columns(5)
k1.markdown(f'<div class="kpi-card"><div class="kpi-label">Jarak Interval</div><div class="kpi-val">{tot_km:,.0f} km</div><div class="kpi-note">{len(valid_f)} trip terhitung</div></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="kpi-card"><div class="kpi-label">Rasio Gabungan</div><div class="kpi-val">1:{ratio_gab:.2f}</div><div class="kpi-note">{tot_lit:,.1f} L aktual</div></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="kpi-card"><div class="kpi-label">Estimasi Rugi BBM</div><div class="kpi-val">{fmt_rp(tot_rugi)}</div><div class="kpi-note">Ratio di bawah standar</div></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="kpi-card"><div class="kpi-label">Pengajuan BBM</div><div class="kpi-val">{fmt_rp(dana_f["pengajuan_bbm"].sum())}</div><div class="kpi-note">Struk: {fmt_rp(dana_f["bbm_struk"].sum())}</div></div>', unsafe_allow_html=True)
k5.markdown(f'<div class="kpi-card"><div class="kpi-label">Selisih Cair vs Struk</div><div class="kpi-val">{fmt_rp(gap_dana)}</div><div class="kpi-note">Positif = dana berlebih/no struk</div></div>', unsafe_allow_html=True)

st.write("")

# ==========================================
# MENU 1: CONTROL RATIO BBM (MATRIKS HARIAN)
# ==========================================
if menu == "Control Ratio BBM":
    st.subheader("Matriks Rasio Harian per Driver & Unit")
    if valid_f.empty:
        st.info("Belum ada data interval yang cocok dengan filter.")
    else:
        m_df = valid_f.copy()
        m_df["Ratio_Fmt"] = m_df["ratio_interval"].apply(fmt_ratio_label)
        m_df["Std_Fmt"] = m_df["std_num"].apply(fmt_ratio_label)
        avg_df = (
            m_df.groupby(["Nama", "Nopol", "Std_Fmt"], as_index=False)
            .agg(km=("delta_km_interval", "sum"), lit=("liter_aktual", "sum"), rugi=("kerugian_rp", "sum"))
        )
        avg_df["AVG RATIO"] = (avg_df["km"] / avg_df["lit"]).apply(fmt_ratio_label)

        piv = m_df.pivot_table(
            index=["Nama", "Nopol", "Std_Fmt"],
            columns="tgl_str",
            values="ratio_interval",
            aggfunc="mean",
        )
        mat = avg_df.set_index(["Nama", "Nopol", "Std_Fmt"])[["AVG RATIO", "rugi"]].join(piv)
        mat = mat.rename(columns={"rugi": "EST. RUGI (RP)"}).sort_values("EST. RUGI (RP)", ascending=False)

        date_cols = [c for c in mat.columns if c not in ["AVG RATIO", "EST. RUGI (RP)"]]
        std_map = dict(zip(zip(valid_f["Nama"], valid_f["Nopol"]), valid_f["std_num"]))

        def style_matrix(data: pd.DataFrame):
            styles = pd.DataFrame("", index=data.index, columns=data.columns)
            for idx in data.index:
                nama, nopol, _ = idx
                std_val = std_map.get((nama, nopol), 7.25)
                for col in date_cols:
                    val = data.loc[idx, col]
                    if pd.notna(val):
                        if val < std_val - 0.05:
                            styles.loc[idx, col] = "background-color:#fef08a;color:#713f12;font-weight:700;"
                        elif val > std_val + 0.05:
                            styles.loc[idx, col] = "background-color:#bae6fd;color:#0c4a6e;font-weight:700;"
                        else:
                            styles.loc[idx, col] = "background-color:#bbf7d0;color:#14532d;font-weight:700;"
            return styles

        fmt_dict = {"EST. RUGI (RP)": lambda v: fmt_rp(v) if pd.notna(v) else ""}
        for c in date_cols:
            fmt_dict[c] = fmt_ratio_label

        st.dataframe(mat.style.apply(style_matrix, axis=None).format(fmt_dict), use_container_width=True, height=460)

        st.subheader("Rekap Kerugian & Selisih Liter per Unit")
        st.dataframe(rekap_f, use_container_width=True, hide_index=True)

# ==========================================
# MENU 2: ANALISA KM STORE VS AKTUAL
# ==========================================
elif menu == "Analisa KM Store vs Aktual":
    st.subheader("Perbandingan KM Store vs KM Aktual per Id_Store")
    df_km = detail_f.copy()
    if exclude_tgl_15:
        df_km = df_km[df_km["tgl_str"] != "2026-12-15"]
        st.caption("Tanggal 2026-12-15 dikecualikan dari perhitungan KM Store vs KM Aktual.")

    df_km["km_aktual_efektif"] = np.where(
        (df_km["odo_akhir"] - df_km["odo_awal"]) > 0,
        df_km["odo_akhir"] - df_km["odo_awal"],
        df_km["km_bmover"],
    )
    df_km["selisih_km"] = df_km["km_aktual_efektif"] - df_km["km_store"]

    store_rekap = (
        df_km[df_km["Id_Store"] != ""]
        .dropna(subset=["km_store", "km_aktual_efektif"])
        .groupby("Id_Store", as_index=False)
        .agg(
            Jml_Trip=("km_aktual_efektif", "count"),
            KM_Store=("km_store", "median"),
            Rata_Aktual=("km_aktual_efektif", "mean"),
            Pct_Lebih_Store=("selisih_km", lambda s: round((s > 0).mean() * 100, 1)),
            Rata_Selisih_KM=("selisih_km", "mean"),
            Max_KM_Aktual=("km_aktual_efektif", "max"),
        )
        .sort_values(["Pct_Lebih_Store", "Rata_Selisih_KM"], ascending=False)
    )
    st.dataframe(store_rekap, use_container_width=True, hide_index=True)

    if not store_rekap.empty:
        st.caption("Rata-rata KM Store vs KM Aktual per Id_Store")
        st.bar_chart(store_rekap.set_index("Id_Store")[["KM_Store", "Rata_Aktual"]])

# ==========================================
# MENU 3: AUDIT UANG BBM & STRUK
# ==========================================
elif menu == "Audit Uang BBM & Struk":
    st.subheader("Audit Pengajuan BBM vs Struk Aktual")
    c_a, c_b = st.columns(2)
    with c_a:
        st.caption("Ringkasan Status Dana BBM")
        st.dataframe(
            dana_f.groupby("flag_dana", as_index=False).agg(
                Jml_Trip=("ID_Pengajuan", "count"),
                Pengajuan=("pengajuan_bbm", "sum"),
                Struk=("bbm_struk", "sum"),
                Selisih=("gap_dana_bbm", "sum"),
            ),
            use_container_width=True,
            hide_index=True,
        )
    with c_b:
        st.caption("Top Driver / Unit Selisih Dana Terbesar")
        st.dataframe(
            dana_f.groupby(["Nama", "Nopol"], as_index=False)
            .agg(Pengajuan=("pengajuan_bbm", "sum"), Struk=("bbm_struk", "sum"), Selisih=("gap_dana_bbm", "sum"))
            .sort_values("Selisih", ascending=False)
            .head(15),
            use_container_width=True,
            hide_index=True,
        )

    st.dataframe(
        dana_f[["tgl_str", "flag_dana", "Nama", "Nopol", "Id_Store", "pengajuan_bbm", "bbm_struk", "gap_dana_bbm", "Status_Settlement"]],
        use_container_width=True,
        hide_index=True,
    )

# ==========================================
# MENU 4: REKOMENDASI & ODOMETER
# ==========================================
else:
    st.subheader("Rekomendasi Tindakan Lapangan")
    if not rekap_f.empty and rekap_f.iloc[0]["Estimasi_Rugi_Rp"] > 0:
        top = rekap_f.iloc[0]
        st.markdown(f'<div class="rec-card"><b>1. Prioritas Pembinaan Unit:</b> {top["Nopol"]} ({top["Driver"]}) mencatat estimasi rugi tertinggi {fmt_rp(top["Estimasi_Rugi_Rp"])} (rasio 1:{top["Rasio_Aktual"]:.2f} vs target 1:{top["Target_Rasio"]:.2f}). Cek gaya berkendara & pengisian <i>full-to-full</i>.</div>', unsafe_allow_html=True)
    no_struk = dana_f[(dana_f["pengajuan_bbm"] > 0) & (dana_f["bbm_struk"] == 0)]
    st.markdown(f'<div class="rec-card"><b>2. Blokir Auto-Close Tanpa Struk:</b> Ada <b>{len(no_struk)}</b> transaksi cair BBM tanpa struk (total {fmt_rp(no_struk["pengajuan_bbm"].sum())}). Wajibkan bukti foto & tagging potongan SPJ.</div>', unsafe_allow_html=True)
    st.markdown('<div class="rec-card"><b>3. Kalibrasi Master KM Store:</b> Evaluasi <i>Id_Store</i> dengan % lebih dari KM Store tinggi (di luar tgl 15) memakai median/p75 aktual sebelum dipakai sebagai plafon transfer.</div>', unsafe_allow_html=True)

    st.subheader("Cek Anomali Odometer")
    anom = detail_f[detail_f["delta_km_interval"] <= 0]
    if anom.empty:
        st.success("Tidak ada odometer mundur atau nol pada filter ini.")
    else:
        st.dataframe(anom[["tgl_str", "Nopol", "Nama", "odo_awal", "prev_odo_akhir", "odo_akhir", "km_bmover", "sumber_jarak"]], use_container_width=True, hide_index=True)

# Export Excel
buf = io.BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as writer:
    rekap_f.to_excel(writer, sheet_name="rekap_unit", index=False)
    detail_f.to_excel(writer, sheet_name="detail_interval", index=False)
    dana_f.to_excel(writer, sheet_name="audit_dana_bbm", index=False)
st.download_button(
    "⬇️ Download Laporan Lengkap (.xlsx)",
    data=buf.getvalue(),
    file_name="control_ratio_bbm_report.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
