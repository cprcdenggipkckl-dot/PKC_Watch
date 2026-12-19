import html
import io
import json
import os
import re
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

VIEW_SLIDE_ARCHIVE = "📚 Arkib Isu & Kad Skor Lokaliti"
VIEW_LOCALITY_TARGET = "📍 Analisis Lokaliti & Struktur"

# Format: (code, master_excel_col, short_badge, weight_pts, is_chronic, keyword_regex, tactical_action)
ISSUE_CATEGORY_SPECS = [
    (
        "Isu_Struktur_JMB",
        "Struktur Bangunan / Kemudahan JMB",
        "🏢 Struktur Bangunan / Lif / Gutter JMB",
        18,
        True,
        r"STRUKTUR BANGUNAN|KOTAK LIF|ROOFTOP|PAM AIR|GUTTER|AWNING|TANGKI|PODIUM|LANTAI MENDAP",
        "Notis Seksyen 8 / Seksyen 6 APSPP 1975 kepada JMB, bunjut Abate & semburan residu Icon di kotak lif, mistblowing Bti pada gutter/awning.",
    ),
    (
        "Isu_Liputan_Rumah_Tutup",
        "Liputan Rendah / Rumah Tutup / Respon >48j",
        "🚪 Liputan Siang Rendah / Rumah Tutup",
        15,
        True,
        r"RUMAH TUTUP|LIPUTAN.*RENDAH|KURANG LIPUTAN|WAKTU MALAM|SEBELAH MALAM|48 JAM|>48|ENGGAN",
        "Jadualkan PTP & Mass PTP waktu petang/malam & hujung minggu, keluarkan Notis Seksyen 5 bagi rumah tutup, pantau respon awal <48 jam.",
    ),
    (
        "Isu_Sampah_Sekitar",
        "Sampah Sekitar / Bekas Luar & Laluan Awam",
        "🗑️ Sampah Sekitar & Laluan Awam",
        12,
        False,
        r"SAMPAH|RUMAH SAMPAH|PLASTIK|POLISTIRENA|LALUAN PEJALAN|PARKIR|PARKING|LONGKANG|TAYAR|BEKAS LUAR|LRT|MRT",
        "Search & Destroy (S&D) serta larvaciding berkala radius 200m-400m (laluan LRT/MRT/sekolah), Tin Collection & pembersihan rumah sampah JMB/SWCorp.",
    ),
    (
        "Isu_Indoor_Balkoni",
        "Pembiakan Dalam Rumah / Balkoni",
        "🏠 Pembiakan Indoor & Balkoni",
        12,
        False,
        r"INDOOR|DALAM RUMAH|DALAM PREMIS|BALKONI|TANDAS|KOLAH|BALDI|ALAS RAK|PASU|TANAMAN HIASAN|SEMI-INDOOR",
        "Kompaun APSPP 1975 bagi pembiakan indoor, edaran senarai semak kendiri 10 minit (alas pinggan, kolah, pasu balkoni) & Sticky Ovitrap di blok kluster.",
    ),
    (
        "Isu_Kebun_Haram",
        "Kebun Haram / Kebun & Tanah Lapang",
        "🌿 Kebun Haram & Tanah Lapang",
        12,
        False,
        r"KEBUN HARAM|KEBUN KOMUNITI|TANAH LAPANG|SEMPADAN HUTAN|SEMAK|BERBUKIT",
        "Operasi bersepadu perobohan/pembersihan kebun haram bersama DBKL/PTG/TNB/SWCorp serta mistblowing Vectobac (Bti) di sempadan tanah lapang.",
    ),
    (
        "Isu_Rumah_Kosong",
        "Rumah Kosong Berkunci / Ubahsuai",
        "🔑 Unit Kosong Berkunci / Ubahsuai",
        11,
        True,
        r"RUMAH KOSONG|UNIT KOSONG|KUARTERS KOSONG|BERKUNCI|UBAHSUAI|RENOVATION|GULLYTRAP",
        "Penyelarasan JMB / Perumahan ATM / DBKL untuk akses unit kosong berkunci, aplikasi larvacide jangka panjang & penutupan mangkuk tandas/gullytrap.",
    ),
    (
        "Isu_Tapak_Bina",
        "Tapak Bina / Perobohan Bersebelahan",
        "🏗️ Limpahan Tapak Bina / Perobohan",
        10,
        False,
        r"TAPAK BINA|TAPAK PEMBINAAN|PEROBOHAN|KONTRAKTOR|PEKERJA KONTRAK|PEMAJU",
        "Pemeriksaan tapak bina bersebelahan, perintah penutupan 14 hari / Seksyen 8 APSPP 1975 & arahan wajib PCO pemaju menjalankan larvaciding mingguan.",
    ),
    (
        "Isu_Tiada_COMBI_Bahasa",
        "Tiada COMBI / Kekangan Bahasa & Warga Asing",
        "🗣️ Tiada COMBI / Kekangan Bahasa",
        10,
        True,
        r"TIADA COMBI|KETIADAAN.*COMBI|KETIADAAN PERSATUAN|KEKANGAN BAHASA|WARGA ASING|4 BAHASA",
        "Aktifkan semula COMBI / libat urus JMB & surau, hebahan UPK berbilang bahasa, serta Pondok Panas pendidikan kesihatan waktu kemuncak.",
    ),
]

SPECIFIC_ALIASES = {
    "FLAT SRI KOTA": ["FLAT SRI KOTA"],
    "JALAN DAMAI RASA": ["JALAN DAMAI RASA", "DAMAI RASA"],
    "SHAMELIN BESTARI": ["SHAMELIN BESTARI"],
    "BUSTAN": ["BUSTAN APT", "BUSTAN SHAMELIN"],
    "IXORA": ["APT IXORA", "IXORA JALAN TUN RAZAK"],
    "PPR DESA TUN RAZAK": ["PPR DESA TUN RAZAK"],
    "JALAN LABUAN BLOK E": ["JALAN LABUAN BLOK E1", "LABUAN BLOK E", "LABUAN BLOK F"],
    "JALAN LABUAN BLOK G": ["JALAN LABUAN BLOK G", "LABUAN BLOK G"],
    "PRISMA CHERAS": ["PRISMA CHERAS"],
    "DESA TASIK POLIS": ["DESA TASIK POLIS"],
    "FLAT SRI MELAKA B": ["FLAT SRI MELAKA B", "SRI MELAKA B"],
    "TAMAN DESA AMAN A": ["TAMAN DESA AMAN A", "DESA AMAN A"],
    "SRI MAS KONDO": ["SRI MAS KONDO"],
    "PUTRA SURIA": ["PUTRA SURIA RESIDENSI", "PUTRA SURIA"],
    "PPR SRI ALAM A": ["PPR SRI ALAM A"],
    "MVERTICA": ["MVERTICA RESIDENSI", "MVERTICA"],
    "LESTARI": ["APT LESTARI"],
    "BAYU TASIK": ["BAYU TASIK KONDO 1", "BAYU TASIK 1"],
    "CENDANA": ["APT CENDANA"],
    "CENGAL": ["CENGAL KONDO"],
    "TAMAN MIHARJA FASA 2": ["TAMAN MIHARJA FASA 2B", "TAMAN MIHARJA FASA 2A", "MIHARJA FASA 2"],
    "LUMAYAN": ["APT LUMAYAN"],
    "JALAN KEDAH": ["KEM SUNGAI BESI JALAN KEDAH", "JALAN KEDAH BLOK C"],
    "CEMARA": ["APT CEMARA"],
    "SRI PENARA": ["APT SRI PENARA", "SRI PENARA"],
    "KOS RENDAH BANDAR TASIK SELATAN": ["APT KOS RENDAH BANDAR TASIK SELATAN", "KOS RENDAH BANDAR TASIK SELATAN"],
    "JALAN MAKMUR": ["JALAN MAKMUR", "LORONG MAKMUR"],
    "TAMAN TENAGA": ["TAMAN TENAGA"],
    "PPR TAMAN MULIA": ["PPR TAMAN MULIA"],
    "SRI MALAYSIA": ["APT SRI MALAYSIA"],
    "TASIK HEIGHT": ["TASIK HEIGHT APT", "TASIK HEIGHT"],
    "FLAT SRI JOHOR": ["FLAT SRI JOHOR A", "FLAT SRI JOHOR B", "FLAT SRI JOHOR C", "FLAT SRI JOHOR"],
    "WARISAN CITYVIEW": ["WARISAN CITYVIEW"],
    "TAMAN BUKIT ANGGERIK B": ["TAMAN BUKIT ANGGERIK B"],
    "MARKAS STAF": ["MARKAS STAF STESYEN SUNGAI BESI", "UPNM"],
    "FLAT SRI PULAU PINANG A": ["FLAT SRI PULAU PINANG A"],
    "SRI SHAMELIN": ["APT SRI SHAMELIN", "THE SKY RESIDENSI", "LORONG 6A", "LORONG 6B", "LORONG 6C", "LORONG 6D", "LORONG 6E"],
    "CHERAS BARU BUKIT A": ["KAMPUNG CHERAS BARU BUKIT A", "KAMPUNG CHERAS BARU C"],
    "JALAN MEWAH FASA 1": ["JALAN MEWAH FASA 1", "LORONG MEWAH", "APT TAMAN BUKIT CHERAS BLOK 10", "CHERIA HEIGHT"],
    "FLAT SRI SARAWAK": ["FLAT SRI SARAWAK"],
    "V RESIDENSI 3": ["V RESIDENSI 3", "APT CHERAS RIA", "CHERAS RIA", "KENANGA POINT", "JALAN GAJAH", "JALAN CERAPU"],
}


def normalize_lok_key(s: str) -> str:
    u = str(s or "").upper()
    synonyms = [
        (r"\bSERI\b", "SRI"),
        (r"\bKONDOMINIUM\b", "KONDO"),
        (r"\bCONDOMINIUM\b", "KONDO"),
        (r"\bCONDO\b", "KONDO"),
        (r"\bAPARTMEN\b", "APT"),
        (r"\bAPARTMENT\b", "APT"),
        (r"\bPANGSAPURI\b", "APT"),
        (r"\bRESIDENCE\b", "RESIDENSI"),
        (r"\bKG\.?\b", "KAMPUNG"),
        (r"\bJLN\.?\b", "JALAN"),
        (r"\bTMN\.?\b", "TAMAN"),
        (r"\bSG\.?\b", "SUNGAI"),
        (r"\bM-VERTICA\b", "MVERTICA"),
        (r"\bM VERTICA\b", "MVERTICA"),
    ]
    for pat, rep in synonyms:
        u = re.sub(pat, rep, u)
    u = re.sub(r"[^A-Z0-9\s]", " ", u)
    return re.sub(r"\s+", " ", u).strip()


def canonical_slide_dedup_key(lok_name: str) -> str:
    s = str(lok_name or "").upper()
    s = re.sub(
        r"\([^)]*(?:PARLIMEN|BANDAR TUN RAZAK|BTR|DBKL|KKM|TINDAKAN PENGUATKUASAAN|JALAN LOKE YEW|KG\.?\s*MALAYSIA)[^)]*\)",
        " ",
        s,
    )
    s = re.sub(r"\((?:LORONG MEWAH[^)]*)\)", " ", s)
    s = re.sub(r"\bPANGSAPURI SRI SHAMELIN\b", "SRI SHAMELIN", s)
    s = re.sub(r"\bKENANGA POINT CONDO\b", "KENANGA POINT", s)
    s = re.sub(r"\bRUMAH KEDAI JLN CERAPU\b", "JLN CERAPU", s)
    s = re.sub(r",\s*BANDAR TASIK SELATAN", " ", s)
    s = re.sub(r"-\s*DBKL\s*CHERAS", " ", s)
    return normalize_lok_key(s)


def extract_slide_signatures(slide_name: str, detail_text: str = ""):
    norm_s = normalize_lok_key(slide_name)
    sigs = set()
    matched_rule = False
    for key_pat, alias_list in SPECIFIC_ALIASES.items():
        if key_pat in norm_s:
            for a in alias_list:
                sigs.add(normalize_lok_key(a))
            matched_rule = True

    if not matched_rule and "TAPAK BINAAN" not in norm_s:
        raw_clean = re.sub(
            r"\((?:BANDAR TUN RAZAK|PARLIMEN[^)]*|LOKALITI WOLBACHIA|ALAM DAMAI|JALAN CHERAS|JALAN TUN RAZAK|KG\.?\s*MALAYSIA[^)]*)\)",
            "",
            str(slide_name),
            flags=re.I,
        )
        for part in re.split(r"&|/", raw_clean):
            p_norm = normalize_lok_key(part)
            if len(p_norm) >= 6:
                sigs.add(p_norm)

    wabak_ids = set(re.findall(r"\b1[1-9]\d{4}\b", f"{slide_name} {detail_text}"))
    return tuple(sorted(sigs)), tuple(sorted(wabak_ids))


@st.cache_data(show_spinner=False)
def parse_slide_archive_workbook_bytes(raw_b: bytes, file_name: str) -> pd.DataFrame:
    """Menghurai kedua-dua format Master 3-Helaian dan format 1-Helaian 9-Lajur (V1/V2/V3/Slaid Baharu)."""
    try:
        xls = pd.ExcelFile(io.BytesIO(raw_b))
    except Exception:
        return pd.DataFrame()

    sh_names = xls.sheet_names
    rows = []

    if "Data Lokaliti Wabak" in sh_names:
        df_d_raw = pd.read_excel(xls, sheet_name="Data Lokaliti Wabak")
        df_d = df_d_raw.copy()
        for i in range(min(8, len(df_d_raw))):
            r_vals = [str(v).strip() for v in df_d_raw.iloc[i].values]
            if "Nama Lokaliti" in r_vals:
                df_d_raw.columns = r_vals
                df_d = df_d_raw.iloc[i + 1 :].copy()
                break
        df_d = df_d[pd.to_numeric(df_d.get("No"), errors="coerce").notna()].copy().reset_index(drop=True)

        df_m = pd.DataFrame()
        if "Matriks Punca Isu" in sh_names:
            df_m_raw = pd.read_excel(xls, sheet_name="Matriks Punca Isu")
            for i in range(min(8, len(df_m_raw))):
                r_vals = [str(v).strip() for v in df_m_raw.iloc[i].values]
                if "Nama Lokaliti" in r_vals:
                    df_m_raw.columns = r_vals
                    df_m = df_m_raw.iloc[i + 1 :].copy()
                    break
            if not df_m.empty:
                df_m = df_m[pd.to_numeric(df_m.get("No"), errors="coerce").notna()].copy().reset_index(drop=True)

        for idx, r in df_d.iterrows():
            m_row = df_m.iloc[idx] if (not df_m.empty and idx < len(df_m)) else pd.Series(dtype=object)
            lok_nm = str(r.get("Nama Lokaliti", "")).strip()
            tempoh_s = str(
                r.get("Tahun / Tempoh & Status Wabak Terperinci", r.get("Tahun / Tempoh & Status Wabak", "-"))
            ).strip()
            isu_s = str(r.get("Isu Lokaliti & Cadangan Penambahbaikan (Akhir Slaid / DORA)", "-")).strip()
            pembiakan_s = str(r.get("Lokasi & Tempat Pembiakan Nyamuk (Indoor / Semi-Indoor / Sekitar)", "-")).strip()
            ento_s = str(r.get("Penemuan Entomologi (AI / BI / CI / Liputan / Ovitrap)", "-")).strip()
            intervensi_s = str(r.get("Intervensi & Aktiviti Kawalan Dijalankan", "-")).strip()
            blob_up = f"{tempoh_s} {ento_s} {pembiakan_s} {intervensi_s} {isu_s}".upper()

            rec = {
                "No": int(float(r.get("No", idx + 1))),
                "Nama_Lokaliti": lok_nm,
                "Parlimen": str(r.get("Parlimen", "-")).strip(),
                "Agensi_Jagaan": str(r.get("Agensi Jagaan", "-")).strip(),
                "Status_Tertinggi": str(r.get("Status Tertinggi", "Hotspot")).strip(),
                "Sumber_Fail_Slaid": str(
                    r.get("Nama Fail Pembentangan / Sumber", r.get("Nama Fail Pembentangan", "-"))
                ).strip(),
                "Tempoh_Status_Wabak": tempoh_s,
                "Kes_Maklumat_Premis": str(r.get("Bil. Kes & Maklumat Premis", "-")).strip(),
                "Penemuan_Entomologi": ento_s,
                "Lokasi_Pembiakan": pembiakan_s,
                "Intervensi_Kawalan": intervensi_s,
                "Isu_Cadangan": isu_s,
                "Status_Susulan_Slaid": str(r.get("Status Tindakan Susulan", "Pemantauan Rutin")).strip(),
                "DORA": str(m_row.get("Penilaian Risiko DORA", "Ya" if "DORA" in blob_up else "Tidak")).strip(),
                "Intervensi_Khas": str(m_row.get("Intervensi Perangkap / Wolbachia", "Tiada")).strip(),
                "Schema_Tier": 2,
                "Workbook_Source": file_name,
            }
            for k_code, excel_col, _, _, _, kw_pat, _ in ISSUE_CATEGORY_SPECS:
                if excel_col in m_row.index and pd.notna(m_row[excel_col]):
                    is_ya = str(m_row[excel_col]).strip().upper() == "YA"
                else:
                    is_ya = bool(re.search(kw_pat, blob_up))
                rec[k_code] = is_ya
            rows.append(rec)
    else:
        df_s = pd.read_excel(xls, sheet_name=sh_names[0])
        if "Nama Lokaliti" not in df_s.columns:
            for i in range(min(8, len(df_s))):
                r_vals = [str(v).strip() for v in df_s.iloc[i].values]
                if "Nama Lokaliti" in r_vals:
                    df_s.columns = r_vals
                    df_s = df_s.iloc[i + 1 :].copy()
                    break
        if "Nama Lokaliti" not in df_s.columns:
            return pd.DataFrame()

        df_s = df_s[df_s["Nama Lokaliti"].notna()].copy().reset_index(drop=True)
        s_col = next((c for c in df_s.columns if "Nama Fail Pembentangan" in str(c)), None)
        t_col = next((c for c in df_s.columns if "Tahun / Tempoh" in str(c)), None)
        k_col = next((c for c in df_s.columns if "Bil. Kes" in str(c)), None)
        e_col = next((c for c in df_s.columns if "Penemuan Entomologi" in str(c)), None)
        p_col = next((c for c in df_s.columns if "Lokasi & Tempat Pembiakan" in str(c)), None)
        i_col = next((c for c in df_s.columns if "Intervensi & Aktiviti" in str(c)), None)
        c_col = next((c for c in df_s.columns if "Isu Lokaliti" in str(c)), None)
        if not any([t_col, e_col, p_col, c_col]):
            return pd.DataFrame()

        for idx, r in df_s.iterrows():
            lok_raw = str(r.get("Nama Lokaliti", "")).strip()
            tempoh_s = str(r.get(t_col, "-")).strip() if t_col else "-"
            kes_s = str(r.get(k_col, "-")).strip() if k_col else "-"
            ento_s = str(r.get(e_col, "-")).strip() if e_col else "-"
            pembiakan_s = str(r.get(p_col, "-")).strip() if p_col else "-"
            intervensi_s = str(r.get(i_col, "-")).strip() if i_col else "-"
            isu_s = str(r.get(c_col, "-")).strip() if c_col else "-"
            blob_up = f"{lok_raw} {tempoh_s} {kes_s} {ento_s} {pembiakan_s} {intervensi_s} {isu_s}".upper()

            parl = (
                "Bandar Tun Razak"
                if any(
                    x in blob_up
                    for x in [
                        "BANDAR TUN RAZAK",
                        "PARLIMEN BTR",
                        "BTR",
                        "PERMAISURI",
                        "SUNGAI BESI",
                        "TASIK SELATAN",
                        "DESA TUN RAZAK",
                    ]
                )
                else "Cheras"
            )
            ag = "DBKL" if "DBKL" in lok_raw.upper() else ("KKM & DBKL" if "DBKL" in kes_s.upper() else "KKM")
            st_hi = (
                "Hotspot"
                if ("HOTSPOT" in tempoh_s.upper() or "HS " in tempoh_s.upper())
                else ("WTK" if ("WTK" in tempoh_s.upper() or "TAK TERKAWAL" in tempoh_s.upper()) else "WT")
            )
            ikhas = (
                "Wolbachia + Ovitrap"
                if "WOLBACHIA" in blob_up
                else (
                    "Sticky Ovitrap"
                    if "OVITRAP" in blob_up
                    else ("AedesTech Mosquito Home" if "MOSQUITO HOME" in blob_up else "Tiada")
                )
            )
            no_v = r.get("No", idx + 1)
            no_int = int(float(no_v)) if pd.notna(no_v) and str(no_v).replace(".0", "").isdigit() else (idx + 1)

            rec = {
                "No": no_int,
                "Nama_Lokaliti": lok_raw,
                "Parlimen": parl,
                "Agensi_Jagaan": ag,
                "Status_Tertinggi": st_hi,
                "Sumber_Fail_Slaid": str(r.get(s_col, "-")).strip() if s_col else "-",
                "Tempoh_Status_Wabak": tempoh_s,
                "Kes_Maklumat_Premis": kes_s,
                "Penemuan_Entomologi": ento_s,
                "Lokasi_Pembiakan": pembiakan_s,
                "Intervensi_Kawalan": intervensi_s,
                "Isu_Cadangan": isu_s,
                "Status_Susulan_Slaid": "Pemantauan Rutin",
                "DORA": "Ya" if "DORA" in blob_up else "Tidak",
                "Intervensi_Khas": ikhas,
                "Schema_Tier": 1,
                "Workbook_Source": file_name,
            }
            for k_code, _, _, _, _, kw_pat, _ in ISSUE_CATEGORY_SPECS:
                rec[k_code] = bool(re.search(kw_pat, blob_up))
            rows.append(rec)

    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def _read_repo_slide_file(fpath: str, mtime: float, fsize: int) -> pd.DataFrame:
    with open(fpath, "rb") as f:
        return parse_slide_archive_workbook_bytes(f.read(), os.path.basename(fpath))


def load_all_slide_archives():
    """Mengumpul & menyahduplikasi fail Arkib Slaid Wabak daripada repositori GitHub dan memori muat naik."""
    dfs = []
    source_files = []
    seen_real = set()
    base_dirs = [os.getcwd()]
    try:
        s_dir = os.path.dirname(os.path.abspath(__file__))
        if s_dir not in base_dirs:
            base_dirs.append(s_dir)
    except Exception:
        pass

    for d_path in base_dirs:
        try:
            entries = sorted(os.listdir(d_path))
        except Exception:
            continue
        for fn in entries:
            if fn.startswith("~$") or not fn.lower().endswith((".xlsx", ".xls")):
                continue
            low = fn.lower()
            if any(k in low for k in ["tabulasi", "slide_wabak", "slaid_wabak", "arkib_slaid"]):
                fp = os.path.join(d_path, fn)
                rp = os.path.realpath(fp)
                if os.path.isfile(fp) and rp not in seen_real:
                    seen_real.add(rp)
                    st_i = os.stat(fp)
                    df_p = _read_repo_slide_file(fp, st_i.st_mtime, st_i.st_size)
                    if not df_p.empty:
                        dfs.append(df_p)
                        source_files.append(fn)

    vault = st.session_state.get("pkd_file_vault", {})
    for fn, meta in vault.items():
        if meta.get("slot") == "dengue_slide_archive":
            df_p = parse_slide_archive_workbook_bytes(meta["bytes"], fn)
            if not df_p.empty:
                dfs.append(df_p)
                if fn not in source_files:
                    source_files.append(fn)

    extra_v = st.session_state.get("dw_extra_slide_vault", {})
    for fn, raw_b in extra_v.items():
        df_p = parse_slide_archive_workbook_bytes(raw_b, fn)
        if not df_p.empty:
            dfs.append(df_p)
            if fn not in source_files:
                source_files.append(fn)

    if not dfs:
        return pd.DataFrame(), []

    all_df = pd.concat(dfs, ignore_index=True)
    all_df["_dedup_k"] = all_df["Nama_Lokaliti"].apply(canonical_slide_dedup_key)
    all_df["_src_k"] = all_df["Sumber_Fail_Slaid"].astype(str).str.upper().str.replace(r"[^A-Z0-9]", "", regex=True)
    all_df["_richness"] = (
        all_df["Isu_Cadangan"].astype(str).str.len() + all_df["Tempoh_Status_Wabak"].astype(str).str.len()
    )

    dedup_1 = all_df.sort_values(by=["Schema_Tier", "_richness"], ascending=[True, True]).drop_duplicates(
        subset=["_dedup_k"], keep="last"
    )
    has_src = dedup_1["_src_k"].str.len() >= 5
    df_out = (
        pd.concat(
            [
                dedup_1[has_src].drop_duplicates(subset=["_src_k"], keep="last"),
                dedup_1[~has_src],
            ],
            ignore_index=True,
        )
        .sort_values("No")
        .reset_index(drop=True)
    )

    issue_codes = [c[0] for c in ISSUE_CATEGORY_SPECS]
    weights_arr = np.array([c[3] for c in ISSUE_CATEGORY_SPECS], dtype=int)
    bool_mat = df_out[issue_codes].astype(bool).values

    df_out["Bil_Kategori_Isu"] = bool_mat.sum(axis=1).astype(int)
    df_out["Skor_Kerentanan"] = (bool_mat @ weights_arr).astype(int)
    df_out["Bonus_Triaj_Aktif"] = np.minimum(15, np.floor(df_out["Skor_Kerentanan"] * 0.15 + 0.5).astype(int))

    sigs_list, wids_list = [], []
    for _, r in df_out.iterrows():
        sgs, wds = extract_slide_signatures(r["Nama_Lokaliti"], r["Tempoh_Status_Wabak"])
        sigs_list.append(sgs)
        wids_list.append(wds)
    df_out["_Signatures"] = sigs_list
    df_out["_Wabak_IDs"] = wids_list

    return df_out, source_files


def match_edenggi_to_slide_df(df_slides: pd.DataFrame, edenggi_lok: str, wabak_no_list=None):
    """Memadankan nama lokaliti e-Denggi atau ID Wabak 6-digit dengan rekod Arkib Slaid Wabak."""
    if df_slides is None or df_slides.empty:
        return None, ""
    norm_e = normalize_lok_key(edenggi_lok)
    w_set = set()
    for w in (wabak_no_list or []):
        if pd.notna(w):
            ws = str(w).strip().replace(".0", "")
            if ws.isdigit():
                w_set.add(ws)

    candidates = []
    for idx, r in df_slides.iterrows():
        r_wids = set(r["_Wabak_IDs"])
        hit_w = r_wids.intersection(w_set)
        if hit_w:
            candidates.append((200, f"Padanan ID Wabak ({', '.join(sorted(hit_w))})", idx))
            continue
        if not norm_e:
            continue
        best_sig = None
        for sg in r["_Signatures"]:
            if re.search(rf"(?:^|\s){re.escape(sg)}(?:\s|$)", norm_e):
                if best_sig is None or len(sg) > len(best_sig):
                    best_sig = sg
        if best_sig:
            candidates.append((len(best_sig), f"Padanan Lokaliti ({best_sig})", idx))

    if not candidates:
        return None, ""
    candidates.sort(key=lambda x: x[0], reverse=True)
    best_idx = candidates[0][2]
    return df_slides.loc[best_idx], candidates[0][1]


def extract_live_active_outbreaks(df: pd.DataFrame, active_rep_ts: pd.Timestamp, data_ref_date: pd.Timestamp):
    """Mengekstrak senarai wabak denggi yang sedang aktif pada tarikh rujukan semasa daripada e-Denggi."""
    if df is None or df.empty or "Lokaliti (Alamat Semasa)" not in df.columns:
        return pd.DataFrame()

    rep_ts = pd.Timestamp(active_rep_ts).normalize()
    ref_max = pd.Timestamp(data_ref_date).normalize()
    df_w = df.copy()
    if "Tarikh Daftar" in df_w.columns:
        td = pd.to_datetime(df_w["Tarikh Daftar"], errors="coerce").dt.normalize()
        df_w = df_w[td.isna() | (td <= rep_ts)].copy()

    if not {"Jenis Kes", "Wabak No"}.issubset(df_w.columns):
        return pd.DataFrame()

    sub_ob = df_w[
        (df_w["Jenis Kes"].astype(str).str.upper().str.strip() == "WABAK")
        & pd.to_numeric(df_w["Wabak No"], errors="coerce").notna()
    ].copy()
    if sub_ob.empty:
        return pd.DataFrame()

    sub_ob["_wno_int"] = pd.to_numeric(sub_ob["Wabak No"], errors="coerce").astype(int)
    rows = []
    for wno, grp in sub_ob.groupby("_wno_int"):
        st_latest = str(grp["Wabak Status"].dropna().iloc[-1]) if ("Wabak Status" in grp.columns and grp["Wabak Status"].notna().any()) else "Wabak Terkawal"
        td_g = pd.to_datetime(grp["Tarikh Daftar"], errors="coerce").dropna().sort_values() if "Tarikh Daftar" in grp.columns else pd.Series(dtype="datetime64[ns]")
        if rep_ts >= ref_max:
            if "TAMAT" in st_latest.upper():
                continue
        else:
            if len(td_g) < 2 or (rep_ts - td_g.max().normalize()).days > 14:
                continue

        lok_nm = str(grp["Lokaliti (Alamat Semasa)"].dropna().iloc[-1]).strip()
        n_kes = len(grp)
        t_mula = (td_g.iloc[1] if len(td_g) >= 2 else td_g.iloc[0]).normalize() if not td_g.empty else rep_ts
        tempoh = max(int((rep_ts - t_mula).days), 1)
        vel = n_kes / tempoh
        c_7d = int((td_g.dt.normalize() >= (rep_ts - pd.Timedelta(days=6))).sum()) if not td_g.empty else n_kes

        base_score = min(
            100,
            int(
                round(
                    min(vel * 35.0, 35.0)
                    + min(c_7d * 8.0, 30.0)
                    + min(tempoh * 0.6, 20.0)
                    + (15 if "HOTSPOT" in st_latest.upper() else (10 if "TAK TERKAWAL" in st_latest.upper() else 0))
                )
            ),
        )
        rows.append({
            "Wabak_No": int(wno),
            "Lokaliti_eDenggi": lok_nm,
            "Status_Wabak": st_latest,
            "Jumlah_Kes": int(n_kes),
            "Kes_7H": int(c_7d),
            "Tempoh_Hari": int(tempoh),
            "Velocity": round(float(vel), 2),
            "Skor_Asal": int(base_score),
        })
    return pd.DataFrame(rows)


def pkd_dw_calc_hist_bonus(loc_dict: dict) -> int:
    """Pelaras risiko sejarah (+0 hingga +15m) untuk suntikan terus ke dalam pengiraan risk_score wabak aktif."""
    try:
        if not st.session_state.get("dw_include_hist_risk_bonus", True):
            return 0
        df_slides, _ = load_all_slide_archives()
        if df_slides.empty:
            return 0

        lok_val = ""
        for k in ["lok", "lok_w", "lok_raw", "lok_name", "lokaliti", "lok_disp"]:
            if k in loc_dict and loc_dict[k]:
                lok_val = str(loc_dict[k])
                break
        wno_list = []
        for wk in ["w_no", "wno", "wabak_no", "id_wabak"]:
            if wk in loc_dict and loc_dict[wk] is not None:
                wno_list.append(loc_dict[wk])

        rec, _ = match_edenggi_to_slide_df(df_slides, lok_val, wno_list)
        if rec is None:
            return 0
        return int(rec["Bonus_Triaj_Aktif"])
    except Exception:
        return 0


def _jump_to_locality_ws2(edenggi_lok: str):
    st.session_state["selected_lokaliti"] = edenggi_lok
    st.session_state["active_workspace_view"] = VIEW_LOCALITY_TARGET
    st.session_state["scroll_to_view_top"] = True


def _open_slide_archive_ws4():
    st.session_state["active_workspace_view"] = VIEW_SLIDE_ARCHIVE
    st.session_state["scroll_to_view_top"] = True


def pkd_dw_render_archive_nav_btn(dw_ns: dict):
    df_slides, _ = load_all_slide_archives()
    cnt_tag = f" ({len(df_slides)})" if not df_slides.empty else ""
    is_act = st.session_state.get("active_workspace_view") == VIEW_SLIDE_ARCHIVE
    st.button(
        f"📚 Arkib Isu & Kad Skor{cnt_tag}",
        key="nav_btn_slide_archive_ws4",
        type="primary" if is_act else "secondary",
        on_click=_open_slide_archive_ws4,
        use_container_width=True,
    )


def pkd_dw_render_ws1_slide_triage(df: pd.DataFrame, active_rep_ts: pd.Timestamp, data_ref_date: pd.Timestamp, dw_ns: dict):
    """Panel Pelaras Triaj Wabak Aktif × Kerentanan Sejarah Slaid di Workspace 1."""
    df_slides, slide_files = load_all_slide_archives()
    if df_slides.empty:
        return

    if "dw_include_hist_risk_bonus" not in st.session_state:
        st.session_state["dw_include_hist_risk_bonus"] = True

    df_act = extract_live_active_outbreaks(df, active_rep_ts, data_ref_date)
    matched_rows = []
    if not df_act.empty:
        for _, ra in df_act.iterrows():
            s_rec, m_reason = match_edenggi_to_slide_df(df_slides, ra["Lokaliti_eDenggi"], [ra["Wabak_No"]])
            bonus_pts = int(s_rec["Bonus_Triaj_Aktif"]) if (s_rec is not None and st.session_state["dw_include_hist_risk_bonus"]) else 0
            adj_score = min(100, int(ra["Skor_Asal"]) + bonus_pts)
            adj_tier = "KRITIKAL" if adj_score >= 70 else ("TINGGI" if adj_score >= 45 else "SEDERHANA")
            if s_rec is not None:
                active_badges = [
                    b_lbl for k_c, _, b_lbl, *_ in ISSUE_CATEGORY_SPECS if bool(s_rec.get(k_c, False))
                ]
                matched_rows.append({
                    "Lokaliti Wabak Aktif": ra["Lokaliti_eDenggi"],
                    "Wabak No": ra["Wabak_No"],
                    "Status": ra["Status_Wabak"],
                    "Kes": ra["Jumlah_Kes"],
                    "Skor Asal": ra["Skor_Asal"],
                    "Kerentanan Sejarah": f"{int(s_rec['Skor_Kerentanan'])}/100 ({int(s_rec['Bil_Kategori_Isu'])} isu)",
                    "Pelaras Sejarah": f"+{int(s_rec['Bonus_Triaj_Aktif'])}m" if st.session_state["dw_include_hist_risk_bonus"] else "0m (Mati)",
                    "Skor Terlaras": adj_score,
                    "Tahap Triaj": adj_tier,
                    "Fokus Semakan Lapangan (Slaid Lalu)": " • ".join(active_badges[:3]),
                })

    st.markdown(
        '<div style="background:linear-gradient(90deg,rgba(238,242,255,0.94),rgba(240,249,255,0.94));'
        'border:1px solid rgba(99,102,241,0.32);border-left:5px solid #4f46e5;border-radius:14px;'
        'padding:10px 14px;margin:10px 0 8px 0;">'
        '<div style="font-weight:800;font-size:0.88rem;color:#1e1b4b;">'
        f'📚 Integrasi Memori Slaid Wabak ({len(df_slides)} Lokaliti Berprofil) — Pelaras Triaj Wabak Aktif '
        f'({len(matched_rows)}/{len(df_act)} Wabak Aktif Mempunyai Rekod Isu Sejarah)</div>'
        '<div style="font-size:0.77rem;color:#475569;">Lokaliti dengan <b>0 kes aktif kekal pada risiko semasa 0</b>. '
        'Pelaras sejarah (+0 hingga +15m) hanya ditambah kepada lokaliti yang sedang mengalami wabak aktif.</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    tc1, tc2 = st.columns([2.2, 1.1])
    with tc1:
        st.toggle(
            "☑️ Sertakan Pelaras Kerentanan Sejarah Slaid (+0 hingga +15m) Dalam Skor Triaj Wabak Aktif",
            key="dw_include_hist_risk_bonus",
            help="Menambah round(Skor_Kerentanan_Sejarah × 0.15) sehingga maksimum +15 mata ke atas wabak yang sedang aktif sahaja (termasuk dalam Matriks Risiko AI Workspace 3).",
        )
    with tc2:
        st.button(
            f"📚 Buka Kad Skor & Carian {len(df_slides)} Lokaliti Slaid →",
            key="ws1_jump_slide_archive_btn",
            on_click=_open_slide_archive_ws4,
            use_container_width=True,
        )

    if matched_rows:
        with st.expander(
            f"🔎 Lihat Perincian Pelaras Sejarah & Senarai Semak Pembiakan Bagi {len(matched_rows)} Wabak Aktif Hari Ini",
            expanded=False,
        ):
            df_m_disp = pd.DataFrame(matched_rows).sort_values("Skor Terlaras", ascending=False).reset_index(drop=True)
            df_to_tbl = dw_ns.get("df_to_styled_html_table")
            if df_to_tbl:
                badges = {
                    "Tahap Triaj": {
                        "KRITIKAL": ("#fee2e2", "#991b1b"),
                        "TINGGI": ("#fef3c7", "#92400e"),
                        "SEDERHANA": ("#e0f2fe", "#075985"),
                    }
                }
                st.markdown(df_to_tbl(df_m_disp, badge_cols=badges), unsafe_allow_html=True)
            else:
                st.dataframe(df_m_disp, use_container_width=True, hide_index=True)


def pkd_dw_render_locality_slide_banner(dw_ns: dict):
    """Kad Profil Penemuan Slaid Episod Lalu di bahagian atas Workspace 2 (Analisis Lokaliti & Struktur)."""
    df_slides, _ = load_all_slide_archives()
    if df_slides.empty:
        return

    sel_lok = st.session_state.get("selected_lokaliti") or dw_ns.get("pilihan_lokaliti")
    if not sel_lok:
        return

    df_all = dw_ns.get("df")
    data_ref_date = dw_ns.get("data_ref_date", pd.Timestamp.today().normalize())
    lok_wnos = []
    is_active_today = False
    active_cases_today = 0

    if df_all is not None and not df_all.empty and "Lokaliti (Alamat Semasa)" in df_all.columns:
        sub_l = df_all[df_all["Lokaliti (Alamat Semasa)"] == sel_lok]
        if "Wabak No" in sub_l.columns:
            lok_wnos = sub_l["Wabak No"].dropna().unique().tolist()
        df_act = extract_live_active_outbreaks(df_all, data_ref_date, data_ref_date)
        if not df_act.empty:
            act_l = df_act[df_act["Lokaliti_eDenggi"] == sel_lok]
            if not act_l.empty:
                is_active_today = True
                active_cases_today = int(act_l["Jumlah_Kes"].sum())

    rec, match_info = match_edenggi_to_slide_df(df_slides, str(sel_lok), lok_wnos)
    if rec is None:
        return

    sel_ep = str(st.session_state.get("selected_wabak", "") or dw_ns.get("selected_wabak", ""))
    ep_digits = re.findall(r"\b1[1-9]\d{4}\b", sel_ep)
    exact_ep_hit = set(ep_digits).intersection(set(rec["_Wabak_IDs"]))

    live_pill = (
        f'<span style="background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;padding:3px 10px;border-radius:999px;font-size:0.73rem;font-weight:800;">🔴 WABAK AKTIF SEMASA ({active_cases_today} Kes)</span>'
        if is_active_today
        else '<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;padding:3px 10px;border-radius:999px;font-size:0.73rem;font-weight:800;">🟢 TIADA WABAK AKTIF HARI INI (Rekod Sejarah Sahaja)</span>'
    )
    ep_hit_html = (
        f'<div style="margin-top:6px;background:#fef3c7;color:#92400e;border:1px solid #fcd34d;border-radius:8px;padding:5px 10px;font-size:0.78rem;font-weight:700;">'
        f'🎯 Episod yang sedang dipilih (Wabak ID: {", ".join(sorted(exact_ep_hit))}) disebut secara langsung di dalam pembentangan slaid sejarah ini!</div>'
        if exact_ep_hit
        else ""
    )

    chips_html = []
    active_issue_specs = []
    for k_code, _, b_lbl, w_pts, is_chron, _, _ in ISSUE_CATEGORY_SPECS:
        if bool(rec.get(k_code, False)):
            active_issue_specs.append((k_code, b_lbl, w_pts, is_chron))
            bg_c = "#eef2ff" if is_chron else "#fff7ed"
            fg_c = "#3730a3" if is_chron else "#9a3412"
            bd_c = "#c7d2fe" if is_chron else "#fed7aa"
            tag_t = "Kronik/Akses" if is_chron else "Perimeter/Semak"
            chips_html.append(
                f'<span style="background:{bg_c};color:{fg_c};border:1px solid {bd_c};border-radius:999px;'
                f'padding:3px 10px;font-size:0.74rem;font-weight:700;display:inline-block;margin:2px 4px 2px 0;">'
                f"{html.escape(b_lbl)} ({w_pts}m • {tag_t})</span>"
            )

    vuln_sc = int(rec["Skor_Kerentanan"])
    bon_sc = int(rec["Bonus_Triaj_Aktif"])

    st.markdown(
        f"""
        <div style="background:linear-gradient(135deg,rgba(255,255,255,0.95),rgba(238,242,255,0.90));
                    border:1.5px solid rgba(79,70,229,0.35);border-left:6px solid #4f46e5;border-radius:16px;
                    padding:14px 18px;margin:6px 0 12px 0;box-shadow:0 10px 26px rgba(15,23,42,0.06);">
            <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">
                <div>
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.69rem;font-weight:800;background:#e0e7ff;color:#3730a3;padding:3px 9px;border-radius:6px;">
                        📚 ARKIB SEJARAH SLAID WABAK (2023–2026) • {html.escape(match_info.upper())}
                    </span>
                </div>
                <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">
                    {live_pill}
                    <span style="background:#0f172a;color:#ffffff;padding:3px 10px;border-radius:999px;font-size:0.73rem;font-weight:800;">
                        Skor Kerentanan Sejarah: {vuln_sc}/100 (+{bon_sc}m jika wabak aktif)
                    </span>
                </div>
            </div>
            <div style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:3px;">
                {html.escape(str(rec['Nama_Lokaliti']))}
                <span style="font-size:0.78rem;font-weight:600;color:#475569;">
                    — Parlimen: {html.escape(str(rec['Parlimen']))} • Jagaan: {html.escape(str(rec['Agensi_Jagaan']))} • DORA: {html.escape(str(rec['DORA']))} • Intervensi Khas: {html.escape(str(rec['Intervensi_Khas']))}
                </span>
            </div>
            <div style="font-size:0.78rem;color:#b45309;background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:5px 10px;margin:6px 0;">
                ⚠️ <b>Nota Konteks Sejarah:</b> Penemuan di bawah direkodkan semasa episod wabak lalu (<i>{html.escape(str(rec['Tempoh_Status_Wabak']))}</i>). Keadaan fizikal semasa mungkin telah berubah — gunakan sebagai <b>senarai semak lapangan awal PPKP</b>.
            </div>
            {ep_hit_html}
            <div style="margin-top:6px;">{"".join(chips_html)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander(
        f"🔍 Buka Butiran Penuh Tempat Pembiakan Lalu, Entomologi, Intervensi & Senarai Semak Lapangan ({rec['Nama_Lokaliti']})",
        expanded=is_active_today,
    ):
        d1, d2 = st.columns(2)
        with d1:
            st.markdown(f"**🦟 Lokasi & Tempat Pembiakan Pernah Ditemui:**\n\n{rec['Lokasi_Pembiakan']}")
            st.markdown(f"**🔬 Penemuan Entomologi & Liputan Lalu:**\n\n{rec['Penemuan_Entomologi']}")
            st.caption(f"🏢 **Profil Premis & Kes Slaid:** {rec['Kes_Maklumat_Premis']}")
        with d2:
            st.markdown(f"**⚠️ Isu Akar Umbi & Cadangan Slaid / DORA:**\n\n{rec['Isu_Cadangan']}")
            st.markdown(f"**🛠️ Intervensi Kawalan Yang Pernah Dijalankan:**\n\n{rec['Intervensi_Kawalan']}")
            st.caption(f"📂 **Sumber Fail Pembentangan:** `{rec['Sumber_Fail_Slaid']}`")

        if active_issue_specs:
            st.markdown("---")
            st.markdown("**☑️ Senarai Semak Pengesahan Lapangan PPKP Semasa (Tandakan isu sejarah yang telah disahkan di lokasi):**")
            chk_cols = st.columns(min(len(active_issue_specs), 3))
            for idx_c, (k_c, b_lbl, _, _) in enumerate(active_issue_specs):
                with chk_cols[idx_c % len(chk_cols)]:
                    st.checkbox(
                        b_lbl,
                        key=f"ppkp_verify_{rec['No']}_{k_c}",
                    )


def pkd_dw_enrich_ai_prompt(system_prompt: str, user_prompt: str, dw_ns: dict):
    """Menyuntik penemuan sejarah slaid sebagai hipotesis semakan lapangan ke dalam prompt Gemini Workspace 3."""
    try:
        df_slides, _ = load_all_slide_archives()
        if df_slides.empty:
            return system_prompt, user_prompt
        sel_lok = st.session_state.get("selected_lokaliti") or dw_ns.get("pilihan_lokaliti")
        if not sel_lok:
            return system_prompt, user_prompt
        rec, _ = match_edenggi_to_slide_df(df_slides, str(sel_lok))
        if rec is None:
            return system_prompt, user_prompt

        hist_packet = {
            "nota_penting": "DATA SEJARAH EPISOD LALU SAHAJA — Nyatakan sebagai hipotesis semakan lapangan untuk disahkan oleh PPKP sama ada isu masih wujud hari ini.",
            "nama_lokaliti_slaid": rec["Nama_Lokaliti"],
            "tempoh_episod_slaid": rec["Tempoh_Status_Wabak"],
            "skor_kerentanan_sejarah_100": int(rec["Skor_Kerentanan"]),
            "lokasi_pembiakan_lalu": rec["Lokasi_Pembiakan"],
            "penemuan_entomologi_liputan_lalu": rec["Penemuan_Entomologi"],
            "isu_dan_cadangan_slaid_dora": rec["Isu_Cadangan"],
            "intervensi_pernah_dijalankan": rec["Intervensi_Kawalan"],
        }
        extra_sys = (
            " Jika JSON mengandungi ARKIB_SEJARAH_SLAID_LOKALITI, gunakan tempat pembiakan dan isu lalu tersebut "
            "sebagai senarai semak pengesahan lapangan yang spesifik, sambil mengingatkan bahawa ia adalah rekod episod lalu yang perlu disahkan semula di tapak."
        )
        extra_usr = (
            "\n\nARKIB_SEJARAH_SLAID_LOKALITI (UNTUK SEMAKAN LAPANGAN):\n"
            + json.dumps(hist_packet, ensure_ascii=False, indent=2)
        )
        return system_prompt + extra_sys, user_prompt + extra_usr
    except Exception:
        return system_prompt, user_prompt


def pkd_dw_render_slide_archive_view(df: pd.DataFrame, data_ref_date: pd.Timestamp, dw_ns: dict):
    """Workspace Ke-4: Pusat Carian Arkib Isu Slaid Wabak & Kad Skor Kerentanan Lokaliti (2023–2026+)."""
    build_glass_kpi_html = dw_ns.get("build_glass_kpi_html")
    df_to_styled_html_table = dw_ns.get("df_to_styled_html_table")

    st.header("📚 Arkib Isu Slaid Wabak & Kad Skor Kerentanan Lokaliti")
    st.caption(
        "Pangkalan memori institusi hasil ekstraksi slaid pembentangan wabak (`WT / WTK / Hotspot`), Vektor Review, dan penilaian risiko `DORA`. "
        "**Penting:** Semua isu di bawah mencerminkan penemuan semasa episod wabak lalu dan dipadankan secara langsung dengan status e-Denggi hari ini supaya jelas sama ada lokaliti sedang aktif atau bebas wabak."
    )

    with st.expander("📂 Muat Naik / Tambah Fail Excel Tabulasi Slaid Wabak Baharu (.xlsx) — Pilihan", expanded=False):
        up_sl = st._pkd_true_file_uploader(
            "Seret masuk fail Tabulasi_Slide_Wabak_PK_Cheras_2023_2026.xlsx atau tabulasi slaid tahun baharu:",
            type=["xlsx", "xls"],
            accept_multiple_files=True,
            key="dw_ws4_inline_slide_uploader",
        )
        if up_sl:
            if "dw_extra_slide_vault" not in st.session_state:
                st.session_state["dw_extra_slide_vault"] = {}
            changed = False
            for uf in up_sl:
                if uf.name not in st.session_state["dw_extra_slide_vault"]:
                    st.session_state["dw_extra_slide_vault"][uf.name] = uf.getvalue()
                    changed = True
            if changed:
                st.rerun()

    df_slides, src_files = load_all_slide_archives()
    if df_slides.empty:
        st.warning(
            "⚠️ Tiada fail Arkib Slaid Wabak ditemui. Sila muat naik **`Tabulasi_Slide_Wabak_PK_Cheras_2023_2026.xlsx`** "
            "ke dalam folder utama GitHub `PKC_Watch` anda (sebelah `data_sejarah.xlsx`) atau seret masuk ke dalam kotak muat naik di atas."
        )
        return

    # Padankan setiap rekod slaid dengan status semasa e-Denggi hari ini
    df_act = extract_live_active_outbreaks(df, data_ref_date, data_ref_date)
    all_edenggi_loks = (
        sorted(df["Lokaliti (Alamat Semasa)"].dropna().unique().tolist())
        if (df is not None and not df.empty and "Lokaliti (Alamat Semasa)" in df.columns)
        else []
    )

    live_active_flags = []
    live_active_cases = []
    matched_edenggi_target = []

    for _, rs in df_slides.iterrows():
        s_sigs = rs["_Signatures"]
        s_wids = set(rs["_Wabak_IDs"])
        act_c = 0
        is_act = False
        if not df_act.empty:
            for _, ra in df_act.iterrows():
                norm_a = normalize_lok_key(ra["Lokaliti_eDenggi"])
                if str(ra["Wabak_No"]) in s_wids or any(
                    re.search(rf"(?:^|\s){re.escape(sg)}(?:\s|$)", norm_a) for sg in s_sigs
                ):
                    is_act = True
                    act_c += int(ra["Jumlah_Kes"])

        best_ed_lok = None
        for ed_l in all_edenggi_loks:
            norm_el = normalize_lok_key(ed_l)
            if any(re.search(rf"(?:^|\s){re.escape(sg)}(?:\s|$)", norm_el) for sg in s_sigs):
                best_ed_lok = ed_l
                break

        live_active_flags.append(is_act)
        live_active_cases.append(act_c)
        matched_edenggi_target.append(best_ed_lok)

    df_view = df_slides.copy()
    df_view["Is_Active_Today"] = live_active_flags
    df_view["Active_Cases_Today"] = live_active_cases
    df_view["Matched_eDenggi_Lok"] = matched_edenggi_target

    n_tot = len(df_view)
    n_hs_wtk = int(df_view["Status_Tertinggi"].astype(str).str.upper().isin(["HOTSPOT", "WTK"]).sum())
    mean_isu = float(df_view["Bil_Kategori_Isu"].mean())
    med_isu = float(df_view["Bil_Kategori_Isu"].median())
    mean_vuln = float(df_view["Skor_Kerentanan"].mean())
    max_vuln = int(df_view["Skor_Kerentanan"].max())
    n_dora = int((df_view["DORA"].astype(str).str.upper() == "YA").sum())
    n_trap = int((df_view["Intervensi_Khas"].astype(str).str.upper() != "TIADA").sum())
    n_act_hit = int(df_view["Is_Active_Today"].sum())

    if build_glass_kpi_html:
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                build_glass_kpi_html(
                    label="Rekod Lokaliti Slaid",
                    value_str=f"{n_tot} Rekod",
                    sub_str=f"Hotspot/WTK Lalu: <b>{n_hs_wtk}</b> • DORA: <b>{n_dora}</b>",
                    tooltip_title="📚 Pangkalan Rekod Pembentangan Slaid Wabak",
                    relevance_html="Jumlah rekod lokaliti unik yang diekstrak daripada pembentangan slaid wabak, Vektor Review & laporan DORA PK Cheras.",
                    formula_html=f"Sumber Aktif: {', '.join(src_files)}",
                    current_calc_html=f"<b>{n_tot} rekod unik</b> ({n_hs_wtk} pernah mencapai tahap Hotspot/WTK; {n_trap} rekod intervensi Ovitrap/AMH/Wolbachia).",
                    accent_color="#4f46e5",
                ),
                unsafe_allow_html=True,
            )
        with k2:
            st.markdown(
                build_glass_kpi_html(
                    label="Purata Punca Isu / Lokaliti",
                    value_str=f"{mean_isu:.2f} / 8",
                    sub_str=f"Median: <b>{med_isu:.1f} isu</b> • Maks: <b>{int(df_view['Bil_Kategori_Isu'].max())} isu</b>",
                    tooltip_title="🧩 Kompleksiti Punca Isu Akar Umbi Serentak",
                    relevance_html="Mengukur berapa banyak kategori punca pembiakan/kekangan operasi yang wujud serentak di sesebuah lokaliti semasa episod wabak.",
                    formula_html="Purata = Σ(Bil. Kategori Isu 'Ya') ÷ Bil. Lokaliti",
                    current_calc_html=f"Jumlah tag isu = <b>{int(df_view['Bil_Kategori_Isu'].sum())} tag</b> merentas {n_tot} rekod (Purata <b>{mean_isu:.2f}</b>).",
                    accent_color="#0369a1",
                ),
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                build_glass_kpi_html(
                    label="Skor Kerentanan Sejarah",
                    value_str=f"Purata {mean_vuln:.1f}",
                    sub_str=f"Tertinggi: <b>{max_vuln}/100</b> • Pelaras Aktif: <b>≤ +15m</b>",
                    tooltip_title="🛡️ Indeks Kerentanan Persekitaran & Akses Sejarah (0–100)",
                    relevance_html="Memberi pemberat lebih tinggi kepada isu struktur/akses kronik (struktur JMB 18m, rumah tutup 15m, unit kosong 11m, tiada COMBI 10m) berbanding faktor perimeter.",
                    formula_html="Skor = Σ(Pemberat_k × Isu_k)  |  Pelaras Aktif = round(Skor × 0.15)",
                    current_calc_html=f"Julat skor: <b>{int(df_view['Skor_Kerentanan'].min())} – {max_vuln}/100</b> (Median: <b>{float(df_view['Skor_Kerentanan'].median()):.1f}</b>).",
                    accent_color="#d97706",
                ),
                unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                build_glass_kpi_html(
                    label="Padanan Wabak Aktif Hari Ini",
                    value_str=f"{n_act_hit} Lokaliti",
                    sub_str=f"Bebas Wabak Semasa: <b>{n_tot - n_act_hit} lokaliti</b>",
                    tooltip_title="🔴 Semakan Silang Langsung Terhadap e-Denggi Hari Ini",
                    relevance_html="Membezakan lokaliti sejarah yang sedang mengalami wabak aktif hari ini daripada lokaliti sejarah yang kini tenang (0 wabak aktif).",
                    formula_html="Padanan Nama Lokaliti Ternormal ∪ Padanan No. Wabak 6-Digit",
                    current_calc_html=f"Setakat <b>{data_ref_date.strftime('%d/%m/%Y')}</b>: <b>{n_act_hit} lokaliti</b> dalam arkib slaid sedang mempunyai wabak aktif.",
                    accent_color="#dc2626" if n_act_hit > 0 else "#059669",
                ),
                unsafe_allow_html=True,
            )

    # --- BAR CARIAN & PENAPIS MULTI-DIMENSI ---
    f_c1, f_c2, f_c3, f_c4 = st.columns([1.7, 1.0, 1.0, 1.1])
    with f_c1:
        q_txt = st.text_input(
            "🔎 Cari Lokaliti, Tempat Pembiakan, Kontraktor, Blok atau ID Wabak:",
            placeholder="Contoh: kotak lif, rooftop, kebun haram, 169306, Wolbachia...",
            key="dw_ws4_search_q",
        )
    with f_c2:
        parl_opts = ["SEMUA PARLIMEN"] + sorted(df_view["Parlimen"].dropna().unique().tolist())
        sel_parl = st.selectbox("🏛️ Parlimen:", options=parl_opts, key="dw_ws4_parl_f")
    with f_c3:
        ag_opts = ["SEMUA AGENSI"] + sorted(df_view["Agensi_Jagaan"].dropna().unique().tolist())
        sel_ag = st.selectbox("🛡️ Agensi Jagaan:", options=ag_opts, key="dw_ws4_ag_f")
    with f_c4:
        spec_f = st.selectbox(
            "🔬 Penapis Khas:",
            options=[
                "Semua Rekod",
                "Penilaian Risiko DORA (Ya)",
                "Ada Intervensi Ovitrap / AMH / Wolbachia",
                "Status Tertinggi: Hotspot Sahaja",
            ],
            key="dw_ws4_spec_f",
        )

    ic_1, ic_2, ic_3 = st.columns([2.2, 1.1, 1.0])
    with ic_1:
        issue_label_map = {b_lbl: k_c for k_c, _, b_lbl, *_ in ISSUE_CATEGORY_SPECS}
        sel_issue_lbls = st.multiselect(
            "🧩 Tapis Mengikut Punca Isu Akar Umbi (Boleh pilih lebih daripada satu):",
            options=list(issue_label_map.keys()),
            default=[],
            key="dw_ws4_issues_multi",
        )
    with ic_2:
        sort_by_lbl = st.selectbox(
            "🔃 Susun Kad Skor Mengikut:",
            options=[
                "Wabak Aktif Hari Ini → Skor Kerentanan",
                "Skor Kerentanan Sejarah (Tertinggi → Rendah)",
                "Bil. Kategori Isu (Terbanyak → Sedikit)",
                "Turutan Asal Fail (No. 1 → Akhir)",
            ],
            key="dw_ws4_sort_mode",
        )
    with ic_3:
        st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
        only_active_now = st.toggle(
            "🔥 Wabak Aktif Hari Ini Sahaja",
            value=False,
            key="dw_ws4_only_active_toggle",
        )

    # Laksanakan penapisan
    df_f = df_view.copy()
    if sel_parl != "SEMUA PARLIMEN":
        df_f = df_f[df_f["Parlimen"] == sel_parl]
    if sel_ag != "SEMUA AGENSI":
        df_f = df_f[df_f["Agensi_Jagaan"] == sel_ag]
    if spec_f == "Penilaian Risiko DORA (Ya)":
        df_f = df_f[df_f["DORA"].astype(str).str.upper() == "YA"]
    elif spec_f == "Ada Intervensi Ovitrap / AMH / Wolbachia":
        df_f = df_f[df_f["Intervensi_Khas"].astype(str).str.upper() != "TIADA"]
    elif spec_f == "Status Tertinggi: Hotspot Sahaja":
        df_f = df_f[df_f["Status_Tertinggi"].astype(str).str.upper() == "HOTSPOT"]

    for lbl_i in sel_issue_lbls:
        col_i = issue_label_map[lbl_i]
        df_f = df_f[df_f[col_i].astype(bool)]

    if only_active_now:
        df_f = df_f[df_f["Is_Active_Today"]]

    if q_txt and q_txt.strip():
        kw = q_txt.strip().upper()
        search_cols = [
            "Nama_Lokaliti",
            "Sumber_Fail_Slaid",
            "Tempoh_Status_Wabak",
            "Kes_Maklumat_Premis",
            "Penemuan_Entomologi",
            "Lokasi_Pembiakan",
            "Intervensi_Kawalan",
            "Isu_Cadangan",
            "Intervensi_Khas",
        ]
        mask_q = pd.Series(False, index=df_f.index)
        for sc in search_cols:
            mask_q = mask_q | df_f[sc].astype(str).str.upper().str.contains(re.escape(kw), na=False)
        df_f = df_f[mask_q]

    if "Wabak Aktif Hari Ini" in sort_by_lbl:
        df_f = df_f.sort_values(by=["Is_Active_Today", "Skor_Kerentanan", "Bil_Kategori_Isu"], ascending=[False, False, False])
    elif "Skor Kerentanan" in sort_by_lbl:
        df_f = df_f.sort_values(by=["Skor_Kerentanan", "Bil_Kategori_Isu"], ascending=[False, False])
    elif "Bil. Kategori Isu" in sort_by_lbl:
        df_f = df_f.sort_values(by=["Bil_Kategori_Isu", "Skor_Kerentanan"], ascending=[False, False])
    else:
        df_f = df_f.sort_values(by="No", ascending=True)

    df_f = df_f.reset_index(drop=True)

    # --- CARTA PARETO 8 PUNCA ISU AKAR UMBI & JADUAL PLAYBOOK INTERVENSI ---
    if not df_f.empty:
        pareto_rows = []
        denom_f = max(len(df_f), 1)
        for k_c, _, b_lbl, w_pts, is_chr, _, tac_sol in ISSUE_CATEGORY_SPECS:
            cnt_i = int(df_f[k_c].astype(bool).sum())
            pct_i = round((cnt_i / denom_f) * 100.0, 1)
            pareto_rows.append({
                "Kategori Punca Isu": b_lbl,
                "Bil. Lokaliti": cnt_i,
                "Peratus (%)": pct_i,
                "Pemberat": f"{w_pts}m",
                "Sifat Isu": "Kronik / Akses" if is_chr else "Perimeter / Semak Semula",
                "Fokus Penyelesaian Taktikal PKD": tac_sol,
            })
        df_pareto = pd.DataFrame(pareto_rows).sort_values("Bil. Lokaliti", ascending=True)

        pc1, pc2 = st.columns([1.15, 1.25])
        with pc1:
            fig_p = go.Figure(
                go.Bar(
                    x=df_pareto["Peratus (%)"],
                    y=df_pareto["Kategori Punca Isu"],
                    orientation="h",
                    marker_color=[
                        "#4f46e5" if "Kronik" in s else "#0284c7" for s in df_pareto["Sifat Isu"]
                    ],
                    text=[
                        f"{r['Bil. Lokaliti']}/{len(df_f)} ({r['Peratus (%)']:.1f}%)"
                        for _, r in df_pareto.iterrows()
                    ],
                    textposition="outside",
                    hovertemplate="<b>%{y}</b><br>%{text}<extra></extra>",
                )
            )
            fig_p.update_xaxes(range=[0, 108], title=f"Peratus Lokaliti Terlibat (n = {len(df_f)})")
            fig_p.update_layout(
                title="📊 Taburan Kekerapan 8 Punca Isu Akar Umbi (Slaid Sejarah)",
                height=340,
                margin=dict(t=38, b=16, l=10, r=40),
                paper_bgcolor="rgba(255,255,255,0.85)",
                plot_bgcolor="rgba(255,255,255,0.6)",
            )
            st.plotly_chart(fig_p, use_container_width=True, key="dw_ws4_pareto_chart")

        with pc2:
            st.markdown("**🛠️ Matriks Punca Isu & Fokus Intervensi Penyelesaian (Mengikut Tapisan Semasa):**")
            disp_p = df_pareto.iloc[::-1][
                ["Kategori Punca Isu", "Bil. Lokaliti", "Peratus (%)", "Pemberat", "Fokus Penyelesaian Taktikal PKD"]
            ].reset_index(drop=True)
            if df_to_styled_html_table:
                st.markdown(df_to_styled_html_table(disp_p), unsafe_allow_html=True)
            else:
                st.dataframe(disp_p, use_container_width=True, hide_index=True)

    st.markdown("---")
    hdr_c1, hdr_c2 = st.columns([2.2, 1.0])
    with hdr_c1:
        st.subheader(f"🗂️ Kad Skor Kerentanan & Arkib Isu Lokaliti ({len(df_f)} daripada {n_tot} Rekod)")
    with hdr_c2:
        exp_cols = [
            "No",
            "Nama_Lokaliti",
            "Parlimen",
            "Agensi_Jagaan",
            "Status_Tertinggi",
            "Bil_Kategori_Isu",
            "Skor_Kerentanan",
            "Bonus_Triaj_Aktif",
            "Is_Active_Today",
            "Active_Cases_Today",
            "DORA",
            "Intervensi_Khas",
            "Tempoh_Status_Wabak",
            "Lokasi_Pembiakan",
            "Penemuan_Entomologi",
            "Intervensi_Kawalan",
            "Isu_Cadangan",
            "Sumber_Fail_Slaid",
        ]
        st.download_button(
            "📥 Muat Turun Kad Skor Terpilih (.CSV)",
            data=df_f[exp_cols].to_csv(index=False).encode("utf-8-sig"),
            file_name="Kad_Skor_Arkib_Slaid_Wabak_PKC.csv",
            mime="text/csv",
            key="dl_ws4_slide_scorecard_csv",
            use_container_width=True,
        )

    if df_f.empty:
        st.info("Tiada rekod lokaliti yang sepadan dengan kriteria carian/penapis anda.")
        return

    # Papar Kad Skor Lokaliti dalam grid 2-lajur
    for row_start in range(0, len(df_f), 2):
        g_cols = st.columns(2)
        for offset in range(2):
            idx_item = row_start + offset
            if idx_item >= len(df_f):
                break
            r = df_f.iloc[idx_item]
            with g_cols[offset]:
                v_sc = int(r["Skor_Kerentanan"])
                b_sc = int(r["Bonus_Triaj_Aktif"])
                is_act_now = bool(r["Is_Active_Today"])
                act_cnt_now = int(r["Active_Cases_Today"])

                border_l = "#dc2626" if is_act_now else ("#d97706" if v_sc >= 55 else "#0284c7")
                live_tag = (
                    f'<span style="background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;border-radius:999px;padding:2px 9px;font-size:0.71rem;font-weight:800;">🔴 WABAK AKTIF HARI INI ({act_cnt_now} Kes)</span>'
                    if is_act_now
                    else '<span style="background:#f0fdf4;color:#166534;border:1px solid #bbf7d0;border-radius:999px;padding:2px 9px;font-size:0.71rem;font-weight:700;">🟢 Tiada Wabak Semasa</span>'
                )

                badges_html = []
                for k_c, _, b_lbl, *_ in ISSUE_CATEGORY_SPECS:
                    if bool(r.get(k_c, False)):
                        badges_html.append(
                            f'<span style="background:#f1f5f9;color:#1e293b;border:1px solid #cbd5e1;border-radius:999px;'
                            f'padding:2px 8px;font-size:0.7rem;font-weight:600;display:inline-block;margin:2px 3px 2px 0;">'
                            f"{html.escape(b_lbl)}</span>"
                        )

                st.markdown(
                    f"""
                    <div style="background:rgba(255,255,255,0.94);border:1px solid #e2e8f0;border-left:5px solid {border_l};
                                border-radius:15px;padding:13px 15px;margin-bottom:6px;box-shadow:0 6px 18px rgba(15,23,42,0.04);">
                        <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:5px;">
                            <span style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;font-weight:800;color:#475569;">
                                #{int(r['No']):02d} • {html.escape(str(r['Parlimen']))} • {html.escape(str(r['Agensi_Jagaan']))}
                            </span>
                            {live_tag}
                        </div>
                        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:5px;">
                            <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:0.96rem;font-weight:800;color:#0f172a;line-height:1.28;">
                                {html.escape(str(r['Nama_Lokaliti']))}
                            </div>
                            <div style="text-align:right;flex-shrink:0;">
                                <span style="background:#0f172a;color:#ffffff;border-radius:8px;padding:3px 8px;font-size:0.76rem;font-weight:800;">
                                    {v_sc}/100
                                </span>
                                <div style="font-size:0.66rem;color:#64748b;margin-top:2px;">+{b_sc}m aktif • {int(r['Bil_Kategori_Isu'])}/8 isu</div>
                            </div>
                        </div>
                        <div style="font-size:0.74rem;color:#475569;margin-bottom:6px;">
                            <b>Episod Slaid Lalu:</b> {html.escape(str(r['Tempoh_Status_Wabak'])[:125])}{'...' if len(str(r['Tempoh_Status_Wabak'])) > 125 else ''}
                        </div>
                        <div style="margin-bottom:6px;">{"".join(badges_html)}</div>
                        <div style="font-size:0.74rem;color:#334155;background:#f8fafc;border-radius:8px;padding:6px 9px;">
                            <b>🦟 Pembiakan Utama Lalu:</b> {html.escape(str(r['Lokasi_Pembiakan'])[:150])}{'...' if len(str(r['Lokasi_Pembiakan'])) > 150 else ''}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                bc1, bc2 = st.columns([1.25, 1.0])
                with bc1:
                    with st.expander("📖 Butiran Penuh Slaid & DORA"):
                        st.markdown(f"**🗓️ Tempoh & Status Episod Lalu:**\n{r['Tempoh_Status_Wabak']}")
                        st.markdown(f"**🏢 Premis & Kes:**\n{r['Kes_Maklumat_Premis']}")
                        st.markdown(f"**🔬 Entomologi & Liputan:**\n{r['Penemuan_Entomologi']}")
                        st.markdown(f"**🦟 Tempat Pembiakan:**\n{r['Lokasi_Pembiakan']}")
                        st.markdown(f"**🛠️ Intervensi Dijalankan:**\n{r['Intervensi_Kawalan']}")
                        st.markdown(f"**⚠️ Isu & Cadangan Penambahbaikan:**\n{r['Isu_Cadangan']}")
                        st.caption(
                            f"DORA: **{r['DORA']}** | Perangkap/Wolbachia: **{r['Intervensi_Khas']}** | Fail: `{r['Sumber_Fail_Slaid']}`"
                        )
                with bc2:
                    ed_target = r["Matched_eDenggi_Lok"]
                    if ed_target:
                        st.button(
                            "📍 Buka Lokaliti Semasa →",
                            key=f"ws4_jump_lok_{int(r['No'])}_{idx_item}",
                            on_click=_jump_to_locality_ws2,
                            args=(ed_target,),
                            use_container_width=True,
                        )
                    else:
                        st.button(
                            "Tiada Kes Dalam Fail Semasa",
                            key=f"ws4_no_lok_{int(r['No'])}_{idx_item}",
                            disabled=True,
                            use_container_width=True,
                        )


def apply_dengue_slide_archive_hooks(src: str) -> str:
    """Menyuntik komponen Arkib Slaid & Pelaras Risiko ke dalam DengueWatch dengan pengesahan sintaks automatik."""

    def _safe_step(cur_src: str, candidate_src: str) -> str:
        if candidate_src == cur_src:
            return cur_src
        try:
            compile(candidate_src, "<pkd_slide_hook_check>", "exec")
            return candidate_src
        except SyntaxError:
            return cur_src

    # 1. Tukar bar navigasi 3-butang (yang mengandungi VIEW_DAILY & VIEW_AI dalam blok tersebut) kepada 4-butang
    if "_PKD_DW_RENDER_ARCHIVE_NAV_BTN" not in src:
        lines = src.splitlines()
        col3_re = re.compile(
            r"^([ \t]*)(\w+)\s*,\s*(\w+)\s*,\s*(\w+)\s*=\s*st\.columns\(\s*(3|\[[^\]]+\])(.*)\)\s*$"
        )
        for i, ln in enumerate(lines):
            m_c = col3_re.match(ln)
            if not m_c:
                continue
            ind = m_c.group(1)
            c1, c2, c3 = m_c.group(2), m_c.group(3), m_c.group(4)
            col_spec, rest_args = m_c.group(5), m_c.group(6)
            with_c_any = re.compile(
                rf"^{re.escape(ind)}with\s+({re.escape(c1)}|{re.escape(c2)}|{re.escape(c3)})\s*:\s*(?:#.*)?$"
            )
            with_c3_re = re.compile(rf"^{re.escape(ind)}with\s+{re.escape(c3)}\s*:\s*(?:#.*)?$")

            c3_line_idx = None
            end_c3_idx = None
            for j in range(i + 1, len(lines)):
                sj = lines[j]
                if not sj.strip():
                    continue
                cur_ind_len = len(sj) - len(sj.lstrip(" \t"))
                if cur_ind_len == len(ind) and with_c_any.match(sj):
                    if with_c3_re.match(sj):
                        c3_line_idx = j
                        end_c3_idx = j
                    continue
                if cur_ind_len > len(ind):
                    if c3_line_idx is not None:
                        end_c3_idx = j
                    continue
                break

            if c3_line_idx is None or end_c3_idx is None or end_c3_idx <= c3_line_idx:
                continue

            block_only_txt = "\n".join(lines[i : end_c3_idx + 1])
            if ("VIEW_DAILY" not in block_only_txt) or ("VIEW_AI" not in block_only_txt):
                continue

            new_col_arg = "4" if col_spec.strip() == "3" else "[1, 1, 1, 1]"
            new_lines = list(lines)
            new_lines[i] = f"{ind}{c1}, {c2}, {c3}, _pkd_nav_c4 = st.columns({new_col_arg}{rest_args})"
            inject_block = [
                f"{ind}with _pkd_nav_c4:",
                f"{ind}    _PKD_DW_RENDER_ARCHIVE_NAV_BTN(globals())",
            ]
            new_lines = new_lines[: end_c3_idx + 1] + inject_block + new_lines[end_c3_idx + 1 :]
            cand = "\n".join(new_lines) + ("\n" if src.endswith("\n") else "")
            updated = _safe_step(src, cand)
            if updated != src:
                src = updated
                break

    # 2. Tambah cabang paparan Workspace 4 sebelum VIEW_DAILY
    pat_vd = re.compile(
        r"^([ \t]*)if\s+st\.session_state\.active_workspace_view\s*==\s*VIEW_DAILY\s*:",
        re.MULTILINE,
    )
    if pat_vd.search(src) and "_PKD_DW_RENDER_SLIDE_ARCHIVE_VIEW" not in src:
        has_nav_btn = "_PKD_DW_RENDER_ARCHIVE_NAV_BTN" in src

        def _repl_vd(m):
            ind = m.group(1)
            fb = "" if has_nav_btn else f"{ind}_PKD_DW_RENDER_ARCHIVE_NAV_BTN(globals())\n"
            return (
                f"{fb}"
                f'{ind}if st.session_state.active_workspace_view == "{VIEW_SLIDE_ARCHIVE}":\n'
                f"{ind}    _PKD_DW_RENDER_SLIDE_ARCHIVE_VIEW(df, data_ref_date, globals())\n"
                f"{ind}elif st.session_state.active_workspace_view == VIEW_DAILY:"
            )

        src = _safe_step(src, pat_vd.sub(_repl_vd, src, count=1))

    # 3. Suntik Panel Pelaras Triaj Sejarah di Workspace 1 mengikut indentasi dinamik sebenar ep_call
    ep_call = "_PKD_DW_RENDER_EPID_CURVE(df, active_rep_ts, data_ref_date, globals())"
    ws1_call = "_PKD_DW_RENDER_WS1_SLIDE_TRIAGE(df, active_rep_ts, data_ref_date, globals())"
    pat_ep = re.compile(r"^([ \t]*)" + re.escape(ep_call), re.MULTILINE)
    if pat_ep.search(src) and ws1_call not in src:
        cand_ep = pat_ep.sub(
            lambda m: f"{m.group(1)}{ws1_call}\n{m.group(1)}{ep_call}",
            src,
            count=1,
        )
        src = _safe_step(src, cand_ep)

    # 4. Suntik Kad Profil Isu Episod Lalu di bahagian atas Workspace 2 (VIEW_LOCALITY)
    if "_PKD_DW_RENDER_LOCALITY_SLIDE_BANNER" not in src:
        lines = src.splitlines()
        vl_re = re.compile(
            r"^([ \t]*)elif\s+st\.session_state\.active_workspace_view\s*==\s*VIEW_LOCALITY\s*:\s*(?:#.*)?$"
        )
        for i, ln in enumerate(lines):
            m_vl = vl_re.match(ln)
            if not m_vl:
                continue
            base_ind = m_vl.group(1)
            body_ind = base_ind + "    "
            for j in range(i + 1, min(i + 20, len(lines))):
                sj = lines[j]
                if sj.strip() and not sj.lstrip().startswith("#"):
                    lead = sj[: len(sj) - len(sj.lstrip(" \t"))]
                    if len(lead) > len(base_ind):
                        body_ind = lead
                    break
            new_lines = (
                lines[: i + 1]
                + [f"{body_ind}_PKD_DW_RENDER_LOCALITY_SLIDE_BANNER(globals())"]
                + lines[i + 1 :]
            )
            cand_vl = "\n".join(new_lines) + ("\n" if src.endswith("\n") else "")
            src = _safe_step(src, cand_vl)
            break

    # 5. Sambungkan Pelaras Kerentanan Sejarah (+0 hingga +15m) ke dalam pengiraan risk_score wabak aktif
    pat_risk = re.compile(
        r'(\+\s*\(\s*15\s+if\s+"HOTSPOT"\s+in\s+\w+\.upper\(\)\s+else\s+\(\s*10\s+if\s+"TAK TERKAWAL"\s+in\s+\w+\.upper\(\)\s+else\s+0\s*\)\s*\))',
        re.DOTALL,
    )
    if pat_risk.search(src) and "_PKD_DW_CALC_HIST_BONUS" not in src:
        src = _safe_step(src, pat_risk.sub(r"\1 + _PKD_DW_CALC_HIST_BONUS(locals())", src))

    # 6. Perkaya Soal Jawab AI Gemini di Workspace 3 dengan hipotesis sejarah slaid lokaliti
    pat_gem = re.compile(
        r"^def call_gemini_thinking_free_tier\(key_clean,\s*system_prompt,\s*user_prompt\):",
        re.MULTILINE,
    )
    if pat_gem.search(src) and "_pkd_orig_call_gemini_thinking" not in src:
        cand_gem = pat_gem.sub(
            "def call_gemini_thinking_free_tier(key_clean, system_prompt, user_prompt):\n"
            "    system_prompt, user_prompt = _PKD_DW_ENRICH_AI_PROMPT(system_prompt, user_prompt, globals())\n"
            "    return _pkd_orig_call_gemini_thinking(key_clean, system_prompt, user_prompt)\n\n"
            "def _pkd_orig_call_gemini_thinking(key_clean, system_prompt, user_prompt):",
            src,
            count=1,
        )
        src = _safe_step(src, cand_gem)

    return src


def get_dengue_slide_archive_globals() -> dict:
    return {
        "_PKD_DW_CALC_HIST_BONUS": pkd_dw_calc_hist_bonus,
        "_PKD_DW_RENDER_ARCHIVE_NAV_BTN": pkd_dw_render_archive_nav_btn,
        "_PKD_DW_RENDER_WS1_SLIDE_TRIAGE": pkd_dw_render_ws1_slide_triage,
        "_PKD_DW_RENDER_LOCALITY_SLIDE_BANNER": pkd_dw_render_locality_slide_banner,
        "_PKD_DW_ENRICH_AI_PROMPT": pkd_dw_enrich_ai_prompt,
        "_PKD_DW_RENDER_SLIDE_ARCHIVE_VIEW": pkd_dw_render_slide_archive_view,
    }
