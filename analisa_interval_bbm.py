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
    page_title="Control Ratio BBM",
    page_icon="⛽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# LIGHT SOFT UI (KONTRAST JELAS, ANTI BENTROK)
# ==========================================
st.markdown(
    """
    <style>
        :root { color-scheme: light; }
        .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
            background: #f4f6f9 !important;
            color: #0f172a !important;
        }
        [data-testid="stSidebar"], [data-testid="stSidebar"] > div {
            background: #ffffff !important;
            color: #0f172a !important;
            border-right: 1px solid #e5e7eb !important;
        }
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] .stMarkdown,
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
        [data-baseweb="select"] > div {
            background-color: #ffffff !important;
            color: #0f172a !important;
            border-color: #cbd5e1 !important;
            border-radius: 10px !important;
        }
        .header-banner {
            background: linear-gradient(120deg, #0f172a 0%, #1d4ed8 100%);
            color: #ffffff !important;
            border-radius: 16px;
            padding: 20px 24px;
            margin-bottom: 16px;
            box-shadow: 0 10px 25px -12px rgba(15, 23, 42, 0.30);
        }
        .header-banner h1 {
            margin: 0;
            font-size: 1.45rem;
            font-weight: 700;
            color: #ffffff !important;
        }
        .header-banner p {
            margin: 4px 0 0 0;
            font-size: 0.9rem;
            color: #dbeafe !important;
        }
        .legend-wrap {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 14px;
        }
        .chip {
            padding: 5px 12px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
        }
        .chip-bad { background: #fef3c7; color: #92400e; }
        .chip-ok { background: #dcfce7; color: #166534; }
        .chip-good { background: #dbeafe; color: #1e40af; }
        .stat-box {
            background: #ffffff;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            border: 1px solid #e2e8f0;
        }
        .stat-title {
            font-size: 0.74rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748b;
            font-weight: 700;
        }
        .stat-value {
            font-size: 1.35rem;
            font-weight: 800;
            color: #0f172a;
            margin-top: 4px;
        }
        .stat-sub {
            font-size: 0.8rem;
            color: #475569;
            margin-top: 3px;
        }
        .insight-soft {
            background: #ffffff;
            border-radius: 14px;
            padding: 14px 18px;
            border-left: 4px solid #2563eb;
            box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
            margin-bottom: 10px;
            color: #1e293b;
        }
        .stButton > button, .stDownloadButton > button {
            border-radius: 10px !important;
            font-weight: 600 !important;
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

    # Kerugian dihitung hanya jika rasio aktual < standar, berbasis BBM_Struk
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

    d["status_unit"] = np.where(
        ~valid_mask,
        "Cek Odo",
        np.where(
            d["ratio_aktual"] < d["std_num"] - 0.05,
            "Lebih Boros",
            np.where(d["ratio_aktual"] > d["std_num"] + 0.05, "Di Atas Std", "Sesuai Std"),
        ),
    )

    return d


with st.sidebar:
    st.markdown("### ⛽ Control BBM")
    menu = st.radio(
        "Halaman",
        ["Ringkasan & Matriks", "KM Store vs Aktual", "Rekomendasi"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    csv_url = st.text_input("URL Publish CSV", value=DEFAULT_CSV_URL)
    exclude_tgl_15 = st.checkbox("Kecualikan Tgl 15 (KM Store)", value=True)
    if st.button("Refresh Data", use_container_width=True):
        st.cache_data.clear()

raw = fetch_sheet_csv(csv_url)
detail = proses_data(raw)

area_opts = ["Semua Area"] + sorted([a for a in detail["Area"].dropna().unique() if a])
sub_opts = ["Semua Sub Area"] + sorted([s for s in detail["Sub Area"].dropna().unique() if s])

st.markdown(
    """
    <div class="header-banner">
        <h1>Control Ratio BBM — Analisa Struk & Interval</h1>
        <p>Nominal aktual murni dari BBM_Struk • Weighted ratio • Pengisian awal dihitung • Pembulatan di akhir</p>
    </div>
    """,
    unsafe_allow_html=True,
)

c_f1, c_f2, c_f3, c_f4 = st.columns([2, 2, 2.5, 2.5])
area_sel = c_f1.selectbox("Area", area_opts)
sub_sel = c_f2.selectbox("Sub Area", sub_opts)
cari = c_f3.text_input("Cari Driver / Nopol", placeholder="Ketik nama atau nopol...").strip().upper()
tgl_min = detail["tgl_efektif"].min().date() if not detail.empty else None
tgl_max = detail["tgl_efektif"].max().date() if not detail.empty else None
rentang = c_f4.date_input("Rentang Tanggal", value=(tgl_min, tgl_max) if tgl_min and tgl_max else [])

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

st.markdown(
    """
    <div class="legend-wrap">
        <span class="chip chip-bad">Lebih Boros (&lt; Std)</span>
        <span class="chip chip-ok">Sesuai Standard (= Std)</span>
        <span class="chip chip-good">Di Atas Standard (&gt; Std)</span>
    </div>
    """,
    unsafe_allow_html=True,
)

tot_km = valid_f["delta_km"].sum() if not valid_f.empty else 0.0
tot_lit = valid_f["liter_aktual"].sum() if not valid_f.empty else 0.0
tot_struk = valid_f["bbm_struk"].sum() if not valid_f.empty else 0.0
tot_rugi = int(round(valid_f["kerugian_raw"].sum())) if not valid_f.empty else 0
ratio_gab = (tot_km / tot_lit) if tot_lit > 0 else 0.0

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f'<div class="stat-box"><div class="stat-title">Jarak Interval</div><div class="stat-value">{tot_km:,.0f} km</div><div class="stat-sub">{len(valid_f)} struk terhitung</div></div>', unsafe_allow_html=True)
k2.markdown(f'<div class="stat-box"><div class="stat-title">Rasio Berjalan</div><div class="stat-value">1:{ratio_gab:.2f}</div><div class="stat-sub">{tot_lit:,.1f} L aktual</div></div>', unsafe_allow_html=True)
k3.markdown(f'<div class="stat-box"><div class="stat-title">Total BBM Struk</div><div class="stat-value">{fmt_rp(tot_struk)}</div><div class="stat-sub">Murni angka struk aktual</div></div>', unsafe_allow_html=True)
k4.markdown(f'<div class="stat-box"><div class="stat-title">Kerugian Ratio</div><div class="stat-value">{fmt_rp(tot_rugi)}</div><div class="stat-sub">Dari rasio di bawah standar</div></div>', unsafe_allow_html=True)

st.write("")

if menu == "Ringkasan & Matriks":
    if valid_f.empty:
        st.info("Belum ada data struk BBM yang sesuai filter.")
    else:
        rekap_f = (
            valid_f.groupby("Nopol", as_index=False)
            .agg(
                Area=("Area", "last"),
                Driver=("Nama", "last"),
                Jml_Struk=("bbm_struk", "count"),
                KM_Interval=("delta_km", "sum"),
                Liter_Aktual=("liter_aktual", "sum"),
                Liter_Target=("liter_target", "sum"),
                BBM_Struk_Rp=("bbm_struk", "sum"),
                Rugi_Raw=("kerugian_raw", "sum"),
                Target_Ratio=("std_num", "median"),
            )
        )
        rekap_f["Ratio_Weighted"] = (rekap_f["KM_Interval"] / rekap_f["Liter_Aktual"]).round(2)
        rekap_f["Kerugian_Rp"] = rekap_f["Rugi_Raw"].round(0).astype(int)
        rekap_f = rekap_f.drop(columns=["Rugi_Raw"]).sort_values("Kerugian_Rp", ascending=False)

        st.subheader("Matriks Ratio Harian (Weighted: Total KM / Total Liter)")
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
                            css.loc[idx, col] = "background-color:#dbeafe;color:#1e40af;font-weight:700;"
                        else:
                            css.loc[idx, col] = "background-color:#dcfce7;color:#166534;font-weight:700;"
            return css

        st.dataframe(
            piv.style.apply(warna_sel, axis=None).format(fmt_ratio),
            use_container_width=True,
            height=380,
        )

        st.subheader("Rekap Unit & Kerugian (Berbasis BBM_Struk)")
        st.dataframe(rekap_f, use_container_width=True, hide_index=True)

        st.subheader("Detail Riwayat Struk & Tipe Hitung")
        cols_det = [
            "tgl_str", "Tipe_Hitung", "Nama", "Nopol", "prev_odo_akhir", "odo_akhir",
            "delta_km", "liter_aktual", "liter_target", "std_num", "ratio_aktual",
            "bbm_struk", "kerugian_rp", "status_unit",
        ]
        st.dataframe(valid_f[[c for c in cols_det if c in valid_f.columns]], use_container_width=True, hide_index=True)

elif menu == "KM Store vs Aktual":
    st.subheader("KM Store vs KM Aktual per Id_Store")
    df_km = df_f.copy()
    if exclude_tgl_15:
        df_km = df_km[df_km["tgl_str"] != "2026-12-15"]
        st.caption("Tanggal 2026-12-15 dikecualikan untuk analisa KM Store vs KM Aktual.")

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
    store_tbl["% Trip > KM Store"] = store_tbl["pct_raw"].apply(fmt_pct)
    store_tbl = store_tbl.drop(columns=["pct_raw"])[
        ["Id_Store", "Trip", "KM_Store", "Rata_Aktual", "% Trip > KM Store", "Max_KM"]
    ]

    st.dataframe(store_tbl, use_container_width=True, hide_index=True)
    if not store_tbl.empty:
        st.bar_chart(store_tbl.set_index("Id_Store")[["KM_Store", "Rata_Aktual"]])

else:
    st.subheader("Rekomendasi Pencegahan Kerugian Ratio BBM")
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
                f'<div class="insight-soft"><b>Prioritas Audit:</b> {top["Nopol"]} ({top["Nama"]}) menyumbang kerugian ratio terbesar dari struk aktual sebesar <b>{fmt_rp(top["Kerugian_Rp"])}</b>.</div>',
                unsafe_allow_html=True,
            )
    st.markdown('<div class="insight-soft"><b>1. Pisahkan Baris AWAL vs INTERVAL:</b> Cek kolom <i>Tipe_Hitung</i> pada unit yang baru 1 kali muncul agar rasio awal tidak disamakan dengan interval murni.</div>', unsafe_allow_html=True)
    st.markdown('<div class="insight-soft"><b>2. Kalibrasi KM Store di Luar Tgl 15:</b> Pakai median aktual per Id_Store sebagai acuan rute, bukan angka migrasi awal.</div>', unsafe_allow_html=True)
    st.markdown('<div class="insight-soft"><b>3. Evaluasi Unit di Bawah Std:</b> Lakukan coaching driver & cek kondisi mesin/tekanan ban pada unit yang berulang di zona kuning.</div>', unsafe_allow_html=True)

buf = io.BytesIO()
with pd.ExcelWriter(buf, engine="openpyxl") as writer:
    valid_f.to_excel(writer, sheet_name="detail_struk_bbm", index=False)
st.download_button(
    "Download Excel (.xlsx)",
    data=buf.getvalue(),
    file_name="control_ratio_bbm.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
)
