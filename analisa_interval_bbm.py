df["km_bmover"] = parse_id_num(df.get("Total_KM_Bmover", pd.Series(dtype=str)))

    d = df.dropna(subset=["Nopol", "tgl_efektif", "odo_akhir", "liter_aktual", "std_num"]).copy()
    d = d[(d["liter_aktual"] > 0) & (d["odo_akhir"] > 0) & (d["std_num"] > 0)]
    d = d.sort_values(["Nopol", "tgl_efektif", "odo_akhir"]).reset_index(drop=True)

    d["prev_odo_akhir"] = d.groupby("Nopol")["odo_akhir"].shift(1)
    d["is_awal"] = d["prev_odo_akhir"].isna()

    delta_awal = (d["odo_akhir"] - d["odo_awal"]).where(
        (d["odo_awal"].notna()) & (d["odo_awal"] > 0) & ((d["odo_akhir"] - d["odo_awal"]) > 0),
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
