import io
import numpy as np
import pandas as pd
import streamlit as st

DEFAULT_CSV_URL = (
    "https://docs.google.com/spreadsheets/d/e/"
    "2PACX-1vQW8Z2Lla6blwdCP_hFUxkDWMV7a4F9yOcynjzkDfnQr4RMxbgrM4lImfjsEe19zjrtKoSqHlCPxEla/"
    "pub?gid=0&single=true&output=csv"
)

st.set_page_config(page_title="Analisa Interval BBM - Streamlit", layout="wide")
st.title("Analisa Interval BBM per Unit (`report_settlement`)")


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


@st.cache_data(ttl=120)
def fetch_sheet_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url.strip(), dtype=str)


def hitung_interval_bbm(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    df["Nopol"] = df.get("Nopol", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Nama"] = df.get("Nama", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()

    tgl_closing = pd.to_datetime(df.get("Tgl_Closing_Trip"), errors="coerce")
    tgl_pengajuan = pd.to_datetime(df.get("Tgl_Pengajuan"), errors="coerce")
    df["tgl_efektif"] = tgl_closing.fillna(tgl_pengajuan)

    df["odo_awal"] = parse_id_num(df.get("Odometer_Awal", pd.Series(dtype=str)))
    df["odo_akhir"] = parse_id_num(df.get("Odometer_Akhir", pd.Series(dtype=str)))
    df["km_bmover"] = parse_id_num(df.get("Total_KM_Bmover", pd.Series(dtype=str)))
    df["liter_aktual"] = parse_id_num(df.get("Liter_Actual", pd.Series(dtype=str)))
    df["std_num"] = parse_id_num(df.get("std_ratio", pd.Series(dtype=str)))

    harga_actual = parse_id_num(df.get("Harga_BBM_Actual", pd.Series(dtype=str)))
    bbm_struk = parse_id_num(df.get("BBM_Struk", pd.Series(dtype=str)))
    harga_fallback = np.where(df["liter_aktual"] > 0, bbm_struk / df["liter_aktual"], np.nan)
    df["harga_bbm_efektif"] = (
        harga_actual.fillna(pd.Series(harga_fallback, index=df.index))
        .replace([np.inf, -np.inf], np.nan)
        .fillna(0.0)
    )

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
    d["status_interval"] = np.where(
        d["delta_km_interval"] <= 0,
        "ODO_RESET_OR_INVALID",
        np.where(d["is_awal"], "AWAL_DIHITUNG", "VALID"),
    )

    valid_mask = d["delta_km_interval"] > 0
    d["ratio_interval"] = np.where(valid_mask, d["delta_km_interval"] / d["liter_aktual"], np.nan)
    d["liter_harus_isi"] = np.where(valid_mask, d["delta_km_interval"] / d["std_num"], np.nan)
    d["selisih_liter"] = np.where(valid_mask, d["liter_harus_isi"] - d["liter_aktual"], np.nan)

    d["is_boros"] = valid_mask & (d["ratio_interval"] < d["std_num"])
    d["liter_boros"] = np.where(d["is_boros"], d["liter_aktual"] - d["liter_harus_isi"], 0.0)
    d["kerugian_rp_raw"] = np.where(d["is_boros"], d["liter_boros"] * d["harga_bbm_efektif"], 0.0)

    valid = d[valid_mask].copy()
    rekap = (
        valid.groupby("Nopol", as_index=False)
        .agg(
            driver_terakhir=("Nama", "last"),
            jumlah_interval=("delta_km_interval", "count"),
            total_delta_km=("delta_km_interval", "sum"),
            total_liter_aktual=("liter_aktual", "sum"),
            total_liter_harus_isi=("liter_harus_isi", "sum"),
            total_selisih_liter=("selisih_liter", "sum"),
            total_liter_boros=("liter_boros", "sum"),
            kerugian_rp_raw=("kerugian_rp_raw", "sum"),
            std_ratio_median=("std_num", "median"),
        )
    )
    if not rekap.empty:
        rekap["ratio_agregat_interval"] = np.where(
            rekap["total_liter_aktual"] > 0,
            (rekap["total_delta_km"] / rekap["total_liter_aktual"]).round(2),
            np.nan,
        )
        rekap["total_kerugian_rp"] = rekap["kerugian_rp_raw"].round(0).astype(int)
        rekap = rekap.drop(columns=["kerugian_rp_raw"]).sort_values("total_kerugian_rp", ascending=False)

    d["kerugian_rp"] = d["kerugian_rp_raw"].round(0).astype(int)
    return d, rekap


with st.sidebar:
    st.header("Pengaturan Streamlit")
    csv_url = st.text_input("URL Publish CSV", value=DEFAULT_CSV_URL)
    nopol_filter = st.text_input("Filter Nopol (opsional)").strip().upper()
    if st.button("Refresh Cache (Hapus Jeda 2 Menit)"):
        st.cache_data.clear()
    run_btn = st.button("Tarik & Analisa", type="primary")

if run_btn or "auto_loaded" not in st.session_state:
    st.session_state["auto_loaded"] = True
    try:
        raw = fetch_sheet_csv(csv_url)
        detail, rekap = hitung_interval_bbm(raw)

        if nopol_filter:
            detail = detail[detail["Nopol"].str.contains(nopol_filter, na=False)]
            rekap = rekap[rekap["Nopol"].str.contains(nopol_filter, na=False)]

        valid_detail = detail[detail["delta_km_interval"] > 0]
        total_km = valid_detail["delta_km_interval"].sum() if not valid_detail.empty else 0.0
        total_liter = valid_detail["liter_aktual"].sum() if not valid_detail.empty else 0.0
        total_rugi = int(rekap["total_kerugian_rp"].sum()) if not rekap.empty else 0
        ratio_all = (total_km / total_liter) if total_liter > 0 else 0.0

        st.caption(
            f"Total baris CSV: {len(raw)} | Baris valid BBM & Odo: {len(detail)} | "
            f"Nopol unik: {detail['Nopol'].nunique() if not detail.empty else 0} | "
            f"Interval dihitung: {len(valid_detail)}"
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Interval KM", f"{total_km:,.0f} km")
        c2.metric("Total Liter Valid", f"{total_liter:,.2f} L")
        c3.metric("Rasio Interval Agregat", f"{ratio_all:.2f} km/L")
        c4.metric("Total Kerugian (Boros)", f"Rp {total_rugi:,.0f}")

        st.subheader("Rekap per Unit (Urut Kerugian Terbesar)")
        st.dataframe(rekap, use_container_width=True)

        st.subheader("Detail Interval Pengisian")
        cols_show = [
            "tgl_efektif", "Nopol", "Nama", "prev_odo_akhir", "odo_akhir",
            "delta_km_interval", "liter_aktual", "liter_harus_isi", "selisih_liter",
            "std_num", "ratio_interval", "liter_boros", "harga_bbm_efektif",
            "kerugian_rp", "status_interval",
        ]
        st.dataframe(detail[[c for c in cols_show if c in detail.columns]], use_container_width=True)

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            rekap.to_excel(writer, sheet_name="rekap_nopol", index=False)
            detail.to_excel(writer, sheet_name="detail_interval", index=False)
        st.download_button(
            "Download Laporan (.xlsx)",
            data=buf.getvalue(),
            file_name="analisa_interval_bbm.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        st.error(f"Gagal membaca/memproses CSV: {e}")
