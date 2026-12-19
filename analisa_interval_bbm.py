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
    page_title="Control Tower BBM — Analisa Interval",
    page_icon="⛽",
    layout="wide",
)

st.markdown(
    """
    <style>
        .hero-card {
            background: linear-gradient(135deg, #111827 0%, #1f2937 100%);
            border: 1px solid #374151;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 14px;
        }
        .hero-title { font-size: 1.55rem; font-weight: 700; color: #f9fafb; margin: 0; }
        .hero-sub { color: #9ca3af; font-size: 0.92rem; margin-top: 4px; }
        .alert-box {
            background: rgba(239, 68, 68, 0.12);
            border-left: 4px solid #ef4444;
            border-radius: 8px;
            padding: 12px 16px;
            margin: 10px 0 16px 0;
            color: #fecaca;
        }
        .ok-box {
            background: rgba(16, 185, 129, 0.12);
            border-left: 4px solid #10b981;
            border-radius: 8px;
            padding: 12px 16px;
            margin: 10px 0 16px 0;
            color: #a7f3d0;
        }
    </style>
    <div class="hero-card">
        <div class="hero-title">⛽ Control Tower BBM — Analisa Interval Unit</div>
        <div class="hero-sub">Cek rasio antar-pengisian, selisih liter terhadap target, dan estimasi rugi boros (bahasa lapangan)</div>
    </div>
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


@st.cache_data(ttl=120)
def fetch_sheet_csv(url: str) -> pd.DataFrame:
    return pd.read_csv(url.strip(), dtype=str)


def hitung_interval_bbm(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    df["Nopol"] = df.get("Nopol", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Nama"] = df.get("Nama", pd.Series("", index=df.index)).astype(str).str.strip().str.upper()
    df["Area"] = df.get("Area", pd.Series("", index=df.index)).astype(str).str.strip()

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
    d["sumber_jarak"] = np.where(
        d["delta_km_interval"] <= 0,
        "Cek Odo / Mundur",
        np.where(d["is_awal"], "Isi Pertama (Odo/Bmover)", "Selisih Isi Sebelumnya"),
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
            np.where(d["ratio_interval"] < d["std_num"], "🟡 Boros", "🟢 Aman / Hemat"),
        ),
    )

    valid = d[valid_mask].copy()
    rekap = (
        valid.groupby("Nopol", as_index=False)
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
    if not rekap.empty:
        rekap["Rasio_Aktual"] = np.where(
            rekap["Liter_Aktual"] > 0,
            (rekap["Jarak_KM"] / rekap["Liter_Aktual"]).round(2),
            np.nan,
        )
        rekap["Selisih_Rasio"] = (rekap["Rasio_Aktual"] - rekap["Target_Rasio"]).round(2)
        rekap["Estimasi_Rugi_Rp"] = rekap["Rugi_Raw"].round(0).astype(int)
        rekap["Status"] = np.where(
            rekap["Estimasi_Rugi_Rp"] <= 0,
            "🟢 Aman / Hemat",
            np.where(rekap["Rasio_Aktual"] < rekap["Target_Rasio"] * 0.90, "🔴 Boros Berat", "🟡 Boros"),
        )
        rekap = rekap.drop(columns=["Rugi_Raw"]).sort_values("Estimasi_Rugi_Rp", ascending=False)

    return d, rekap


with st.sidebar:
    st.header("Filter & Sumber Data")
    csv_url = st.text_input("Link CSV Publish", value=DEFAULT_CSV_URL)
    nopol_filter = st.text_input("Cari Nopol").strip().upper()
    hanya_boros = st.toggle("Fokus unit boros saja", value=False)
    if st.button("🔄 Refresh Data Sekarang"):
        st.cache_data.clear()
    run_btn = st.button("Jalankan Analisa", type="primary", use_container_width=True)

if run_btn or "loaded" not in st.session_state:
    st.session_state["loaded"] = True
    try:
        raw = fetch_sheet_csv(csv_url)
        detail, rekap = hitung_interval_bbm(raw)

        if nopol_filter:
            detail = detail[detail["Nopol"].str.contains(nopol_filter, na=False)]
            rekap = rekap[rekap["Nopol"].str.contains(nopol_filter, na=False)]

        if hanya_boros and not rekap.empty:
            nopol_boros = set(rekap[rekap["Estimasi_Rugi_Rp"] > 0]["Nopol"])
            rekap = rekap[rekap["Nopol"].isin(nopol_boros)]
            detail = detail[detail["Nopol"].isin(nopol_boros)]

        valid_detail = detail[detail["delta_km_interval"] > 0]
        total_km = valid_detail["delta_km_interval"].sum() if not valid_detail.empty else 0.0
        total_liter = valid_detail["liter_aktual"].sum() if not valid_detail.empty else 0.0
        total_target_liter = valid_detail["liter_harus_isi"].sum() if not valid_detail.empty else 0.0
        total_rugi = int(rekap["Estimasi_Rugi_Rp"].sum()) if not rekap.empty else 0
        ratio_all = (total_km / total_liter) if total_liter > 0 else 0.0
        unit_boros = int((rekap["Estimasi_Rugi_Rp"] > 0).sum()) if not rekap.empty else 0

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Jarak Terhitung", f"{total_km:,.0f} km")
        m2.metric("Isi Aktual", f"{total_liter:,.1f} L")
        m3.metric("Harusnya Isi (Target)", f"{total_target_liter:,.1f} L")
        m4.metric("Rasio Gabungan", f"{ratio_all:.2f} km/L")
        m5.metric("Estimasi Rugi Boros", fmt_rp(total_rugi), delta=f"{unit_boros} unit boros", delta_color="inverse")

        if total_rugi > 0:
            top_unit = rekap.iloc[0]
            st.markdown(
                f'<div class="alert-box"><b>Perhatian Lapangan:</b> Ada <b>{unit_boros} unit</b> di bawah target rasio. '
                f'Paling tinggi kebocorannya <b>{top_unit["Nopol"]}</b> ({top_unit["Driver"]}) '
                f'dengan estimasi rugi <b>{fmt_rp(top_unit["Estimasi_Rugi_Rp"])}</b> '
                f'(rasio {top_unit["Rasio_Aktual"]:.2f} vs target {top_unit["Target_Rasio"]:.2f} km/L).</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="ok-box"><b>Aman:</b> Tidak ada unit yang tercatat boros di bawah standar rasio pada data ini.</div>',
                unsafe_allow_html=True,
            )

        tab1, tab2, tab3, tab4 = st.tabs(
            ["📋 Ringkasan Unit", "📊 Grafik Performa", "🧾 Riwayat Isi BBM", "⚠️ Cek Odometer"]
        )

        with tab1:
            if rekap.empty:
                st.info("Belum ada data pengisian valid yang bisa dirangkum.")
            else:
                st.dataframe(
                    rekap[
                        [
                            "Status", "Nopol", "Driver", "Area", "Jml_Isi",
                            "Jarak_KM", "Liter_Aktual", "Liter_Target", "Selisih_Liter",
                            "Rasio_Aktual", "Target_Rasio", "Estimasi_Rugi_Rp",
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True,
                    column_config={
                        "Rasio_Aktual": st.column_config.ProgressColumn(
                            "Rasio Aktual",
                            format="%.2f",
                            min_value=0,
                            max_value=float(max(rekap["Target_Rasio"].max() * 1.2, 10)),
                        ),
                        "Estimasi_Rugi_Rp": st.column_config.NumberColumn("Estimasi Rugi", format="Rp %d"),
                    },
                )

        with tab2:
            if not rekap.empty:
                col_g1, col_g2 = st.columns(2)
                with col_g1:
                    st.caption("Estimasi Rugi per Unit (Rp)")
                    st.bar_chart(rekap.set_index("Nopol")["Estimasi_Rugi_Rp"])
                with col_g2:
                    st.caption("Rasio Aktual vs Target Rasio (km/L)")
                    st.bar_chart(rekap.set_index("Nopol")[["Rasio_Aktual", "Target_Rasio"]])

        with tab3:
            tampil = detail.copy()
            tampil["Tanggal"] = pd.to_datetime(tampil["tgl_efektif"]).dt.strftime("%Y-%m-%d")
            cols_tampil = [
                "status_lapangan", "Tanggal", "Nopol", "Nama", "sumber_jarak",
                "prev_odo_akhir", "odo_akhir", "delta_km_interval",
                "liter_aktual", "liter_harus_isi", "selisih_liter",
                "ratio_interval", "std_num", "harga_bbm_efektif", "kerugian_rp",
            ]
            st.dataframe(
                tampil[[c for c in cols_tampil if c in tampil.columns]],
                use_container_width=True,
                hide_index=True,
            )

        with tab4:
            anom = detail[detail["delta_km_interval"] <= 0]
            if anom.empty:
                st.success("Semua odometer aman — tidak ada KM mundur atau nol.")
            else:
                st.dataframe(
                    anom[["tgl_efektif", "Nopol", "Nama", "odo_awal", "prev_odo_akhir", "odo_akhir", "km_bmover", "sumber_jarak"]],
                    use_container_width=True,
                    hide_index=True,
                )

        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine="openpyxl") as writer:
            rekap.to_excel(writer, sheet_name="ringkasan_unit", index=False)
            detail.to_excel(writer, sheet_name="riwayat_isi_bbm", index=False)
        st.download_button(
            "⬇️ Download Rekap Excel (.xlsx)",
            data=buf.getvalue(),
            file_name="laporan_bbm_lapangan.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
    except Exception as e:
        st.error(f"Gagal memproses data: {e}")
