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


def _esc_html_single_line(val) -> str:
    """Membersihkan teks sel Excel daripada aksara baris baharu supaya Markdown tidak memutuskan blok HTML."""
    return re.sub(r"\s+", " ", html.escape(str(val or ""))).strip()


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
        st_latest = (
            str(grp["Wabak Status"].dropna().iloc[-1])
            if ("Wabak Status" in grp.columns and grp["Wabak Status"].notna().any())
            else "Wabak Terkawal"
        )
        td_g = (
            pd.to_datetime(grp["Tarikh Daftar"], errors="coerce").dropna().sort_values()
            if "Tarikh Daftar" in grp.columns
            else pd.Series(dtype="datetime64[ns]")
        )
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


def pkd_dw_render_ws1_slide_triage(
    df: pd.DataFrame, active_rep_ts: pd.Timestamp, data_ref_date: pd.Timestamp, dw_ns: dict
):
    """Panel Pelaras Triaj Wabak Aktif × Kerentanan Sejarah Slaid di Workspace 1."""
    df_slides, _ = load_all_slide_archives()
    if df_slides.empty:
        return

    if "dw_include_hist_risk_bonus" not in st.session_state:
        st.session_state["dw_include_hist_risk_bonus"] = True

    df_act = extract_live_active_outbreaks(df, active_rep_ts, data_ref_date)
    matched_rows = []
    if not df_act.empty:
        for _, ra in df_act.iterrows():
            s_rec, _ = match_edenggi_to_slide_df(df_slides, ra["Lokaliti_eDenggi"], [ra["Wabak_No"]])
            bonus_pts = (
                int(s_rec["Bonus_Triaj_Aktif"])
                if (s_rec is not None and st.session_state["dw_include_hist_risk_bonus"])
                else 0
            )
            adj_score = min(100, int(ra["Skor_Asal"]) + bonus_pts)
            adj_tier = "KRITIKAL" if adj_score >= 70 else ("TINGGI" if adj_score >= 45 else "SEDERHANA")
            if s_rec is not None:
                active_badges = [b_lbl for k_c, _, b_lbl, *_ in ISSUE_CATEGORY_SPECS if bool(s_rec.get(k_c, False))]
                matched_rows.append({
                    "Lokaliti Wabak Aktif": ra["Lokaliti_eDenggi"],
                    "Wabak No": ra["Wabak_No"],
                    "Status": ra["Status_Wabak"],
                    "Kes": ra["Jumlah_Kes"],
                    "Skor Asal": ra["Skor_Asal"],
                    "Kerentanan Sejarah": f"{int(s_rec['Skor_Kerentanan'])}/100 ({int(s_rec['Bil_Kategori_Isu'])} isu)",
                    "Pelaras Sejarah": f"+{int(s_rec['Bonus_Triaj_Aktif'])}m"
                    if st.session_state["dw_include_hist_risk_bonus"]
                    else "0m (Mati)",
                    "Skor Terlaras": adj_score,
                    "Tahap Triaj": adj_tier,
                    "Fokus Semakan Lapangan (Slaid Lalu)": " • ".join(active_badges[:3]),
                })

    st.markdown(
        '<div style="background:linear-gradient(90deg,rgba(238,242,255,0.94),rgba(240,249,255,0.94));'
        'border:1px solid rgba(99,102,241,0.32);border-left:5px solid #4f46e5;border-radius:14px;'
        'padding:10px 14px;margin:10px 0 8px 0;">'
        '<div style="font-weight:800;font-size:0.88rem;color:#1e1b4b;">'
        f"📚 Integrasi Memori Slaid Wabak ({len(df_slides)} Lokaliti Berprofil) — Pelaras Triaj Wabak Aktif "
        f"({len(matched_rows)}/{len(df_act)} Wabak Aktif Mempunyai Rekod Isu Sejarah)</div>"
        '<div style="font-size:0.77rem;color:#475569;">Lokaliti dengan <b>0 kes aktif kekal pada risiko semasa 0</b>. '
        "Pelaras sejarah (+0 hingga +15m) hanya ditambah kepada lokaliti yang sedang mengalami wabak aktif.</div>"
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
        '<div style="margin-top:6px;background:#fef3c7;color:#92400e;border:1px solid #fcd34d;border-radius:8px;padding:5px 10px;font-size:0.78rem;font-weight:700;">'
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
                f"{_esc_html_single_line(b_lbl)} ({w_pts}m • {tag_t})</span>"
            )

    vuln_sc = int(rec["Skor_Kerentanan"])
    bon_sc = int(rec["Bonus_Triaj_Aktif"])

    # Bina HTML satu-baris tanpa baris kosong / indentasi 4-ruang supaya CommonMark tidak menukarnya menjadi blok kod
    banner_html = (
        '<div style="background:linear-gradient(135deg,rgba(255,255,255,0.95),rgba(238,242,255,0.90));'
        'border:1.5px solid rgba(79,70,229,0.35);border-left:6px solid #4f46e5;border-radius:16px;'
        'padding:14px 18px;margin:6px 0 12px 0;box-shadow:0 10px 26px rgba(15,23,42,0.06);">'
        '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px;">'
        '<div><span style="font-family:JetBrains Mono,monospace;font-size:0.69rem;font-weight:800;background:#e0e7ff;color:#3730a3;padding:3px 9px;border-radius:6px;">'
        f"📚 ARKIB SEJARAH SLAID WABAK (2023–2026) • {_esc_html_single_line(match_info.upper())}"
        "</span></div>"
        '<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;">'
        f"{live_pill}"
        '<span style="background:#0f172a;color:#ffffff;padding:3px 10px;border-radius:999px;font-size:0.73rem;font-weight:800;">'
        f"Skor Kerentanan Sejarah: {vuln_sc}/100 (+{bon_sc}m jika wabak aktif)"
        "</span></div></div>"
        '<div style="font-size:0.95rem;font-weight:800;color:#0f172a;margin-bottom:3px;">'
        f"{_esc_html_single_line(rec['Nama_Lokaliti'])} "
        '<span style="font-size:0.78rem;font-weight:600;color:#475569;">'
        f"— Parlimen: {_esc_html_single_line(rec['Parlimen'])} • Jagaan: {_esc_html_single_line(rec['Agensi_Jagaan'])} "
        f"• DORA: {_esc_html_single_line(rec['DORA'])} • Intervensi Khas: {_esc_html_single_line(rec['Intervensi_Khas'])}"
        "</span></div>"
        '<div style="font-size:0.78rem;color:#b45309;background:#fffbeb;border:1px solid #fde68a;border-radius:8px;padding:5px 10px;margin:6px 0;">'
        f"⚠️ <b>Nota Konteks Sejarah:</b> Penemuan di bawah direkodkan semasa episod wabak lalu (<i>{_esc_html_single_line(rec['Tempoh_Status_Wabak'])}</i>). "
        "Keadaan fizikal semasa mungkin telah berubah — gunakan sebagai <b>senarai semak lapangan awal PPKP</b>."
        "</div>"
        f"{ep_hit_html}"
        f'<div style="margin-top:6px;">{"".join(chips_html)}</div>'
        "</div>"
    )
    st.markdown(banner_html, unsafe_allow_html=True)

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
            st.markdown(
                "**☑️ Senarai Semak Pengesahan Lapangan PPKP Semasa (Tandakan isu sejarah yang telah disahkan di lokasi):**"
            )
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
        df_f = df_f.sort_values(
            by=["Is_Active_Today", "Skor_Kerentanan", "Bil_Kategori_Isu"], ascending=[False, False, False]
        )
    elif "Skor Kerentanan" in sort_by_lbl:
        df_f = df_f.sort_values(by=["Skor_Kerentanan", "Bil_Kategori_Isu"], ascending=[False, False])
    elif "Bil. Kategori Isu" in sort_by_lbl:
        df_f = df_f.sort_values(by=["Bil_Kategori_Isu", "Skor_Kerentanan"], ascending=[False, False])
    else:
        df_f = df_f.sort_values(by="No", ascending=True)

    df_f = df_f.reset_index(drop=True)

    if not df_f.empty:
        import streamlit.components.v1 as _st_components

        render_ai_conclusion_box = dw_ns.get("render_ai_conclusion_box")
        denom_f = max(len(df_f), 1)

        # Palet 8 warna semantik berbeza tinggi (1 warna unik bagi setiap punca isu, dipadankan 1-ke-1 antara bar & baris jadual)
        issue_color_palette = {
            "Isu_Sampah_Sekitar": ("#0284c7", "#e0f2fe", "#075985"),
            "Isu_Indoor_Balkoni": ("#e11d48", "#ffe4e6", "#9f1239"),
            "Isu_Liputan_Rumah_Tutup": ("#7c3aed", "#ede9fe", "#5b21b6"),
            "Isu_Kebun_Haram": ("#16a34a", "#dcfce7", "#166534"),
            "Isu_Struktur_JMB": ("#1e3a8a", "#dbeafe", "#1e3a8a"),
            "Isu_Tapak_Bina": ("#c2410c", "#ffedd5", "#9a3412"),
            "Isu_Rumah_Kosong": ("#0d9488", "#ccfbf1", "#115e59"),
            "Isu_Tiada_COMBI_Bahasa": ("#db2777", "#fce7f3", "#9d174d"),
        }

        issue_epid_meta = {
            "Isu_Struktur_JMB": {
                "micro_habitats": "Kotak lif (lift pit), bilik pam air rooftop, salur atap (roof gutter) & awning tersumbat, lantai simen/airwell mendap, aras podium parkir.",
                "epid_significance": "Reservoir pembiakan berkapasiti tinggi yang terlindung daripada semburan kabus (SRT/ULV) biasa dan menghasilkan hurungan nyamuk dewasa berterusan ke blok vertikal.",
                "weight_rationale": "Pemberat tertinggi (18m/100m; kumpulan Kronik/Akses 54m) kerana kecacatan struktur bangunan lazimnya berulang setiap musim hujan sehingga dibaiki oleh JMB/MC melalui Notis Seksyen 8 / Seksyen 6 APSPP 1975.",
                "legal_tools": "Notis Seksyen 8 & Seksyen 6 APSPP 1975 kepada JMB/COB + rawatan bunjut Abate, semburan residu Icon dalam kotak lif & mistblowing Bti.",
            },
            "Isu_Liputan_Rumah_Tutup": {
                "micro_habitats": "Unit kediaman berpenghuni yang tertutup pada waktu pejabat (cth: kadar rumah tutup sehingga ~50% di sesetengah kondominium), keengganan akses SRT, atau respon kawalan >48 jam.",
                "epid_significance": "Liputan PTP/SRT dalam rumah yang rendah (<60%) membiarkan punca pembiakan indoor dan nyamuk betina infektif terus hidup di dalam unit kluster, memanjangkan wabak menjadi Hotspot (>30 hari).",
                "weight_rationale": "Pemberat ke-2 tertinggi (15m/100m; kumpulan Kronik/Akses 54m) kerana profil demografi penghuni bekerja bersifat berterusan, memerlukan operasi PTP/Mass PTP sebelah malam & hujung minggu serta Notis Seksyen 5.",
                "legal_tools": "Notis Seksyen 5 APSPP 1975 (kemasukan pemeriksaan) + jadual operasi PTP/SRT waktu petang, malam & hujung minggu.",
            },
            "Isu_Sampah_Sekitar": {
                "micro_habitats": "Bekas plastik, cawan minuman & polistirena di sekitar rumah sampah, parkir kereta/motosikal, longkang perimeter tersumbat, tayar terpakai & laluan pejalan kaki ke stesen LRT/MRT/sekolah.",
                "epid_significance": "Punca pembiakan paling meluas dalam arkib slaid PK Cheras, meningkatkan ketumpatan Aedes albopictus & Aedes aegypti di ruang komunal serta koridor pergerakan harian penduduk (radius 200m–400m).",
                "weight_rationale": "Pemberat 12m/100m (kumpulan Perimeter/Domestik 46m): sangat kerap ditemui tetapi boleh dibersihkan melalui operasi Search & Destroy (S&D), Tin Collection & penyelarasan kutipan SWCorp/DBKL/JMB.",
                "legal_tools": "Operasi bersepadu S&D radius 200m–400m, larvaciding berkala kawasan umum & pembersihan rumah sampah bersama JMB/SWCorp/DBKL.",
            },
            "Isu_Indoor_Balkoni": {
                "micro_habitats": "Kolah mandi, baldi/tong simpanan air, mangkuk & pam tandas, dulang alas rak pinggan, dulang peti sejuk, serta pasu/alas tanaman hiasan di balkoni unit.",
                "epid_significance": "Memacu jangkitan kluster isi rumah dan penyebaran menegak antara aras kerana Aedes aegypti menggigit serta berehat di dalam premis kediaman yang sama.",
                "weight_rationale": "Pemberat 12m/100m (kumpulan Perimeter/Domestik 46m): berkait langsung dengan amalan penyimpanan air/tanaman penghuni; dikawal melalui penguatkuasaan kompaun tegas & Sticky Ovitrap di blok kluster.",
                "legal_tools": "Kompaun APSPP 1975 bagi pembiakan indoor, edaran senarai semak kendiri 10 minit & pemasangan Sticky Ovitrap.",
            },
            "Isu_Kebun_Haram": {
                "micro_habitats": "Tong dram simpanan air terbuka, baldi baja, kanvas plastik & bekas tadahan hujan di kebun haram atau kebun komuniti tidak terurus di rizab sungai/TNB/cerun bukit bersebelahan kediaman.",
                "epid_significance": "Bertindak sebagai zon limpahan vektor pinggir (ecotone spillover) yang mengepam nyamuk dewasa ke blok pangsapuri/PPR berhampiran walaupun kawasan dalam telah disembur.",
                "weight_rationale": "Pemberat 12m/100m (kumpulan Perimeter 46m): memerlukan semakan lapangan sama ada kebun telah dibersihkan atau aktif semula, diikuti tindakan bersepadu Task Force tanah rizab.",
                "legal_tools": "Operasi perobohan bersepadu Task Force (DBKL, PTG, TNB, SWCorp) + mistblowing Vectobac (Bti) dan SRT berfokus di sempadan tanah lapang.",
            },
            "Isu_Rumah_Kosong": {
                "micro_habitats": "Mangkuk tandas tidak bertutup, perangkap lantai (gullytrap), kolah & bekas simen di dalam unit rumah/kuarters institusi kosong berkunci atau unit sedang diubahsuai (renovation).",
                "epid_significance": "Menjadi fokus pembiakan tersembunyi di tengah-tengah blok berpenghuni yang tidak dapat dimasuki semasa pusingan PTP rutin sehingga mencetuskan kluster berulang di aras bersebelahan.",
                "weight_rationale": "Pemberat 11m/100m (kumpulan Kronik/Akses 54m): halangan akses kunci memerlukan penyelarasan rasmi bersama JMB, pengurusan kuarters ATM/kerajaan, atau DBKL.",
                "legal_tools": "Penyelarasan akses rasmi JMB/ATM/DBKL, penutupan fizikal mangkuk tandas & gullytrap serta aplikasi larvasid jangka panjang.",
            },
            "Isu_Tapak_Bina": {
                "micro_habitats": "Lopak lantai konkrit, acuan binaan, longkang perimeter tapak bina tersumbat, kanvas, bahan binaan terbuka & sampah di rumah kongsi pekerja kontrak bersebelahan lokaliti.",
                "epid_significance": "Tapak pembinaan/perobohan aktif menyediakan banyak takungan air hujan serentak serta populasi pekerja yang berisiko menyebarkan jangkitan ke perumahan bersebelahan.",
                "weight_rationale": "Pemberat 10m/100m (kumpulan Perimeter/Semak Semula 46m): bersifat mengikut fasa projek (mungkin telah siap dibina hari ini — perlu disahkan di tapak), namun berimpak tinggi jika masih aktif.",
                "legal_tools": "Perintah Penutupan 14 Hari & Pendakwaan Seksyen 8 APSPP 1975, kewajipan pemaju melantik PCO untuk larvaciding mingguan & saringan pekerja.",
            },
            "Isu_Tiada_COMBI_Bahasa": {
                "micro_habitats": "Lokaliti tanpa penggerak COMBI / Persatuan Penduduk aktif serta komuniti padat warga asing atau berbilang bahasa yang mengalami kekangan komunikasi kesihatan.",
                "epid_significance": "Menurunkan kadar kerjasama membuka pintu untuk SRT/PTP, melambatkan pemusnahan bekas pembiakan kendiri, dan menyukarkan penyampaian amaran wabak awal.",
                "weight_rationale": "Pemberat 10m/100m (kumpulan Kronik/Akses 54m): jurang organisasi komuniti & bahasa lazimnya berterusan merentas tahun sehingga intervensi komunikasi bersasar digerakkan.",
                "legal_tools": "Penubuhan/pengaktifan COMBI, libat urus JMB & surau, siaran UPK dalam 4 bahasa, anggota fasih bahasa berkaitan & Pondok Panas waktu kemuncak.",
            },
        }

        issue_codes_all = [c[0] for c in ISSUE_CATEGORY_SPECS]
        is_chr_flags = np.array([bool(c[4]) for c in ISSUE_CATEGORY_SPECS], dtype=bool)
        bool_mat_f = df_f[issue_codes_all].astype(bool).values

        tot_tags_f = int(bool_mat_f.sum())
        chr_tags_f = int(bool_mat_f[:, is_chr_flags].sum())
        per_tags_f = int(bool_mat_f[:, ~is_chr_flags].sum())

        row_chr_cnt = bool_mat_f[:, is_chr_flags].sum(axis=1)
        row_per_cnt = bool_mat_f[:, ~is_chr_flags].sum(axis=1)
        n_has_chr = int((row_chr_cnt >= 1).sum())
        n_has_per = int((row_per_cnt >= 1).sum())
        n_both_chr_per = int(((row_chr_cnt >= 1) & (row_per_cnt >= 1)).sum())
        n_ge4_iss = int((df_f["Bil_Kategori_Isu"] >= 4).sum())

        mean_iss_f = float(df_f["Bil_Kategori_Isu"].mean())
        med_iss_f = float(df_f["Bil_Kategori_Isu"].median())
        sd_iss_f = float(df_f["Bil_Kategori_Isu"].std(ddof=1)) if len(df_f) > 1 else 0.0
        min_iss_f = int(df_f["Bil_Kategori_Isu"].min())
        max_iss_f = int(df_f["Bil_Kategori_Isu"].max())

        vuln_mean_f = float(df_f["Skor_Kerentanan"].mean())
        vuln_med_f = float(df_f["Skor_Kerentanan"].median())
        vuln_sd_f = float(df_f["Skor_Kerentanan"].std(ddof=1)) if len(df_f) > 1 else 0.0
        vuln_min_f = int(df_f["Skor_Kerentanan"].min())
        vuln_max_f = int(df_f["Skor_Kerentanan"].max())
        n_act_f = int(df_f["Is_Active_Today"].sum())

        pareto_rows = []
        for k_c, ex_col, b_lbl, w_pts, is_chr, _, tac_sol in ISSUE_CATEGORY_SPECS:
            sub_hit = df_f[df_f[k_c].astype(bool)]
            cnt_i = int(len(sub_hit))
            pct_i = round((cnt_i / denom_f) * 100.0, 1)
            tag_share_i = round((cnt_i / max(tot_tags_f, 1)) * 100.0, 1)
            act_i = int(sub_hit["Is_Active_Today"].sum())
            bonus_eq = int(np.floor(w_pts * 0.15 + 0.5))
            c_hex, c_bg, c_fg = issue_color_palette.get(k_c, ("#0284c7", "#e0f2fe", "#075985"))
            lok_items = [
                {
                    "nm": str(rl["Nama_Lokaliti"]),
                    "act": bool(rl["Is_Active_Today"]),
                    "cases": int(rl["Active_Cases_Today"]),
                    "sc": int(rl["Skor_Kerentanan"]),
                }
                for _, rl in sub_hit.sort_values(
                    by=["Is_Active_Today", "Skor_Kerentanan"], ascending=[False, False]
                ).iterrows()
            ]
            pareto_rows.append({
                "_code": k_c,
                "_excel_col": ex_col,
                "_is_chr": bool(is_chr),
                "_w_int": int(w_pts),
                "_bonus_eq": bonus_eq,
                "_tag_share": tag_share_i,
                "_act_cnt": act_i,
                "_lok_items": lok_items,
                "_color_hex": c_hex,
                "_color_bg": c_bg,
                "_color_fg": c_fg,
                "Kategori Punca Isu": b_lbl,
                "Bil. Lokaliti": cnt_i,
                "Peratus (%)": pct_i,
                "Pemberat": f"{w_pts}m",
                "Sifat Isu": "Kronik / Akses" if is_chr else "Perimeter / Semak Semula",
                "Fokus Penyelesaian Taktikal PKD": tac_sol,
            })

        # Susun menaik untuk Plotly horizontal bar (item tertinggi di atas), dan menurun untuk jadual matriks
        df_pareto = pd.DataFrame(pareto_rows).sort_values(
            by=["Bil. Lokaliti", "_w_int"], ascending=[True, True]
        ).reset_index(drop=True)
        df_table_ord = df_pareto.iloc[::-1].reset_index(drop=True)

        row_hud_map = {}
        for rk_idx, r_item in df_table_ord.iterrows():
            c_code = r_item["_code"]
            m_info = issue_epid_meta.get(c_code, {})
            row_hud_map[c_code] = {
                "rank": int(rk_idx + 1),
                "code": c_code,
                "excel_col": str(r_item["_excel_col"]),
                "label": str(r_item["Kategori Punca Isu"]),
                "tier": str(r_item["Sifat Isu"]),
                "is_chr": bool(r_item["_is_chr"]),
                "color_hex": str(r_item["_color_hex"]),
                "color_bg": str(r_item["_color_bg"]),
                "color_fg": str(r_item["_color_fg"]),
                "cnt": int(r_item["Bil. Lokaliti"]),
                "denom": int(denom_f),
                "pct": float(r_item["Peratus (%)"]),
                "tag_share": float(r_item["_tag_share"]),
                "tot_tags": int(tot_tags_f),
                "w_pts": int(r_item["_w_int"]),
                "bonus_eq": int(r_item["_bonus_eq"]),
                "act_cnt": int(r_item["_act_cnt"]),
                "tactical": str(r_item["Fokus Penyelesaian Taktikal PKD"]),
                "micro_habitats": str(m_info.get("micro_habitats", "-")),
                "epid_significance": str(m_info.get("epid_significance", "-")),
                "weight_rationale": str(m_info.get("weight_rationale", "-")),
                "legal_tools": str(m_info.get("legal_tools", "-")),
                "loks": r_item["_lok_items"],
            }

        cnt_vals = df_table_ord["Bil. Lokaliti"].values.astype(float)
        pct_vals = df_table_ord["Peratus (%)"].values.astype(float)
        sum_pct_all = float(pct_vals.sum())

        col_hud_map = {
            "col_kategori": {
                "col_name": "Kategori Punca Isu",
                "title": "📌 Lajur 1: Kategori Punca Isu Akar Umbi (Taksonomi 8 Punca Berkod Warna)",
                "signifies": "Klasifikasi 8 punca utama pembiakan Aedes & halangan kawalan yang diekstrak daripada pembentangan slaid post-mortem wabak (WT / WTK / Hotspot), Vektor Review & laporan DORA PK Cheras. Setiap kategori diberikan 1 warna unik yang dipadankan terus antara bar graf di sebelah kiri dan jalur warna baris di sebelah kanan.",
                "formula": "Terbahagi kepada 2 kumpulan ketekalan: (1) Kronik / Akses & Struktur [4 kategori = 54m: Struktur JMB 18m, Rumah Tutup 15m, Unit Kosong 11m, Tiada COMBI/Bahasa 10m] dan (2) Perimeter / Domestik — Semak Semula [4 kategori = 46m: Sampah Sekitar 12m, Indoor/Balkoni 12m, Kebun Haram 12m, Tapak Bina 10m].",
                "significance": "Memandu PPKP menentukan agensi/pasukan khusus yang perlu digerakkan sejak awal wabak — sama ada penguatkuasaan JMB/COB, Task Force tanah rizab DBKL/PTG/SWCorp, operasi PTP malam, atau kompaun premis.",
                "stats": f"Tapisan Semasa (n = {denom_f}): {chr_tags_f} tag Kronik/Akses ({(chr_tags_f/max(tot_tags_f,1))*100:.1f}%) + {per_tags_f} tag Perimeter/Domestik ({(per_tags_f/max(tot_tags_f,1))*100:.1f}%) = {tot_tags_f} jumlah tag isu.",
            },
            "col_bil": {
                "col_name": "Bil. Lokaliti",
                "title": "📌 Lajur 2: Bil. Lokaliti Terlibat (Kiraan Kekerapan)",
                "signifies": "Bilangan rekod lokaliti unik dalam tapisan semasa (n) yang disahkan mempunyai kategori punca isu berkenaan semasa episod wabak lalu.",
                "formula": f"Bil. Lokaliti_k = Σ I(Isu_i,k = 'Ya')   |   Formula Excel: =COUNTIF(Matriks_Punca_Isu!<Kolum>, 'Ya')   [Penyebut lokaliti unik n = {denom_f}]",
                "significance": "Menunjukkan keluasan sebaran masalah merentas lokaliti daerah. Hasil tambah lajur ini melebihi n kerana satu lokaliti lazimnya mempunyai beberapa punca isu serentak.",
                "stats": f"Jumlah Tag = {tot_tags_f} merentas {denom_f} lokaliti | Purata = {float(cnt_vals.mean()):.1f} lokaliti/kategori | Median = {float(np.median(cnt_vals)):.1f} | Julat = {int(cnt_vals.min())} – {int(cnt_vals.max())} lokaliti.",
            },
            "col_pct": {
                "col_name": "Peratus (%)",
                "title": "📌 Lajur 3: Peratus Lokaliti Terlibat (% Prevalens)",
                "signifies": "Kadar prevalens (%) lokaliti wabak dalam tapisan semasa (n) yang mempunyai punca isu tersebut — sepadan secara langsung dengan panjang bar mendatar pada carta Pareto di sebelah kiri.",
                "formula": f"Peratus (%)_k = ROUND((Bil. Lokaliti_k ÷ n_tapisan) × 100, 1)   |   Formula Excel: =ROUND((C_k / $B$6) * 100, 1), dengan n_tapisan = {denom_f}",
                "significance": f"Mengapa hasil tambah 8 baris ialah {sum_pct_all:.1f}% (melebihi 100%)? Kerana setiap baris menggunakan n = {denom_f} lokaliti sebagai penyebut (bukannya {tot_tags_f} jumlah tag). Hasil tambah peratus ÷ 100 ({sum_pct_all/100.0:.2f}) bersamaan tepat dengan Purata Kategori Isu Setiap Lokaliti ({mean_iss_f:.2f}).",
                "stats": f"Prevalens Tertinggi = {float(pct_vals.max()):.1f}% | Terendah = {float(pct_vals.min()):.1f}% | Median = {float(np.median(pct_vals)):.1f}%.",
            },
            "col_pemberat": {
                "col_name": "Pemberat",
                "title": "📌 Lajur 4: Pemberat Rubrik Kerentanan & Pelaras Triaj (0–100m)",
                "signifies": "Mata pemberat ketekalan persekitaran & kekangan akses operasi (w_k) bagi setiap kategori dalam rubrik Model Risiko 2-Aras.",
                "formula": "Aras 1 (Indeks Statik): Skor Kerentanan_i = Σ(w_k × Isu_i,k) ∈ [0, 100m] (18+15+12+12+12+11+10+10 = 100m)   |   Aras 2 (Pelaras Wabak Aktif): Bonus_i = min(15, round(Skor_i × 0.15)) HANYA jika Kes Wabak Aktif > 0 (lokaliti 0 kes kekal risiko semasa 0).",
                "significance": "Isu struktur/akses kronik (54m) diberi pemberat lebih tinggi daripada faktor perimeter/sementara (46m) supaya wabak baharu di lokaliti sukar akses mendapat keutamaan tindakan khas (PTP malam / Notis Seksyen 8 JMB) sejak Hari Pertama.",
                "stats": f"Skor Kerentanan Tapisan Semasa (n = {denom_f}): Purata = {vuln_mean_f:.1f}/100 | Median = {vuln_med_f:.1f} | SD = {vuln_sd_f:.1f} | Julat = {vuln_min_f} – {vuln_max_f}/100.",
            },
            "col_fokus": {
                "col_name": "Fokus Penyelesaian Taktikal PKD",
                "title": "📌 Lajur 5: Fokus Penyelesaian Taktikal PKD (Playbook Lapangan)",
                "signifies": "Formulari tindakan pembetulan berfokus yang memadankan setiap punca akar umbi dengan instrumen perundangan APSPP 1975, kawalan vektor khusus & agensi pelaksana.",
                "formula": "Pemetaan Taktikal: Punca Isu → Perundangan (Sek. 5 / Sek. 6 / Sek. 8 / Penutupan 14h APSPP 1975) + Vektor (Abate / Icon / Bti / Sticky Ovitrap / AMH / Wolbachia) + Agensi Bersama (DBKL / JMB / SWCorp / PTG / PCO).",
                "significance": "Berfungsi sebagai senarai semak pengesahan lapangan awal PPKP (hipotesis berasaskan sejarah): sahkan dahulu di lokasi sama ada isu episod lalu masih wujud sebelum menggerakkan intervensi berkenaan.",
                "stats": f"Semakan Langsung Hari Ini: {n_act_f} daripada {denom_f} lokaliti dalam tapisan ini sedang mempunyai wabak aktif dalam e-Denggi.",
            },
        }

        pareto_uid = f"{denom_f}_{tot_tags_f}_{n_act_f}"
        pareto_hud_id = f"dsa_pareto_hud_{pareto_uid}"
        pareto_tbl_id = f"dsa_pareto_tbl_{pareto_uid}"
        default_row_code = str(df_table_ord.iloc[0]["_code"])

        def _strip_html(s_title: str, pill_lbl: str, t_title: str, rel_h: str, form_h: str, cur_h: str) -> str:
            return (
                '<div class="ai-graph-info-strip" style="display:flex;justify-content:space-between;align-items:center;gap:8px;'
                'background:linear-gradient(90deg,rgba(248,250,252,0.96),rgba(241,245,249,0.94));border:1px solid #cbd5e1;'
                'border-radius:11px;padding:7px 12px;margin-bottom:6px;">'
                f'<span style="font-weight:800;font-size:0.83rem;color:#0f172a;">{_esc_html_single_line(s_title)}</span>'
                f'<span class="ai-card-pill" style="background:#e0f2fe;color:#0369a1;border:1px solid #7dd3fc;border-radius:999px;'
                f'padding:2px 10px;font-size:0.71rem;font-weight:800;white-space:nowrap;cursor:pointer;">{_esc_html_single_line(pill_lbl)}</span>'
                '<div class="ai-tooltip-bubble">'
                f'<div class="tooltip-title">{t_title}</div>'
                f'<div class="tooltip-section"><b>Maksud &amp; Signifikan:</b><br>{rel_h}</div>'
                f'<div class="tooltip-section"><b>Formula &amp; Formulari:</b><div class="tooltip-formula">{form_h}</div></div>'
                f'<div class="tooltip-current">{cur_h}</div>'
                "</div></div>"
            )

        st.markdown(
            "<style>"
            ".js-plotly-plot.dw-hide-floating-hover .hoverlayer .hovertext{display:none!important;opacity:0!important;pointer-events:none!important;}"
            ".dsa-matrix-wrap{background:rgba(255,255,255,0.96);border:1px solid #e2e8f0;border-radius:13px;overflow:hidden;box-shadow:0 4px 14px rgba(15,23,42,0.04);}"
            ".dsa-matrix-tbl{width:100%;border-collapse:collapse;font-size:0.76rem;line-height:1.38;color:#1e293b;}"
            ".dsa-matrix-tbl thead th{background:#f1f5f9;color:#0f172a;font-weight:800;padding:8px 9px;border-bottom:2px solid #cbd5e1;text-align:left;cursor:help;transition:background-color 0.14s ease,color 0.14s ease;user-select:none;}"
            ".dsa-matrix-tbl thead th:hover,.dsa-matrix-tbl thead th.dsa-col-active{background:#fef3c7!important;color:#92400e!important;box-shadow:inset 0 -3px 0 #d97706;}"
            ".dsa-matrix-tbl tbody tr{border-bottom:1px solid #e2e8f0;transition:background-color 0.14s ease,opacity 0.14s ease;cursor:pointer;}"
            ".dsa-matrix-tbl tbody tr:nth-child(even){background:rgba(248,250,252,0.65);}"
            ".dsa-matrix-tbl.dsa-has-spotlight tbody tr:not(.dsa-row-active){opacity:0.46;}"
            ".dsa-matrix-tbl tbody tr.dsa-row-active{background:#fef3c7!important;box-shadow:inset 5px 0 0 #d97706,inset 0 0 0 1.5px #f59e0b;opacity:1!important;}"
            ".dsa-matrix-tbl tbody td{padding:7px 9px;vertical-align:top;transition:background-color 0.12s ease,box-shadow 0.12s ease;}"
            ".dsa-matrix-tbl tbody td.dsa-col-active{background:rgba(254,243,199,0.55)!important;}"
            ".dsa-matrix-tbl tbody td.dsa-cell-focus{box-shadow:inset 0 0 0 2px #b45309;background:#fde68a!important;border-radius:4px;}"
            ".dsa-hud-center-outer{display:flex;justify-content:center;width:100%;margin:10px 0 14px 0;}"
            ".dsa-hud-center-card{width:96%;max-width:1240px;background:linear-gradient(135deg,rgba(255,255,255,0.99),rgba(248,250,252,0.97));border:1.5px solid #cbd5e1;border-top:4px solid #0284c7;border-radius:16px;padding:15px 20px;box-shadow:0 12px 30px rgba(15,23,42,0.07);font-size:0.84rem;line-height:1.52;color:#0f172a;transition:border-color 0.18s ease,box-shadow 0.18s ease;}"
            ".dsa-hud-grid-2col{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px;margin-top:8px;}"
            ".dsa-hud-subbox{background:#f8fafc;border:1px solid #e2e8f0;border-radius:11px;padding:10px 13px;}"
            ".dsa-hud-btn{background:#e2e8f0;color:#1e293b;border:1px solid #cbd5e1;border-radius:999px;padding:3px 11px;font-size:0.73rem;font-weight:700;cursor:pointer;}"
            ".dsa-hud-btn:hover{background:#fde68a;border-color:#d97706;color:#92400e;}"
            "</style>",
            unsafe_allow_html=True,
        )

        pc1, pc2 = st.columns([1.12, 1.28])
        with pc1:
            st.markdown(
                _strip_html(
                    s_title="📊 Taburan Kekerapan 8 Punca Isu Akar Umbi (Slaid Sejarah)",
                    pill_lbl="? Formula & Formulari Graf",
                    t_title="📐 Metodologi Carta Pareto 8 Warna & Lampu Sorot (Spotlight)",
                    rel_h=(
                        "Setiap kategori punca isu mempunyai <b>warna semantik unik</b> yang dipadankan 1-ke-1 dengan baris jadual di sebelah kanan. "
                        "Apabila anda menyorot mana-mana bar atau sel jadual, bar tersebut menyala dengan <b>Lampu Sorot Emas Kontras Tinggi (#facc15 + sempadan gelap 3.5px)</b> "
                        "manakala 7 bar lain dimalapkan (18% kelegapan) supaya perbandingan kelihatan serta-merta."
                    ),
                    form_h=(
                        f"Bil. Lokaliti_k = COUNTIF(Kolum_k, 'Ya')  |  Peratus (%)_k = (Bil. Lokaliti_k ÷ {denom_f}) × 100%"
                    ),
                    cur_h=(
                        f"<b>Tapisan Semasa (n = {denom_f}):</b> {tot_tags_f} tag isu keseluruhan "
                        f"(Purata <b>{mean_iss_f:.2f}</b> isu serentak/lokaliti; Kronik: {chr_tags_f} tag, Perimeter: {per_tags_f} tag). "
                        "Penjelasan penuh dipaparkan pada Tetingkap Penjelasan Bersepadu di tengah bawah."
                    ),
                ),
                unsafe_allow_html=True,
            )

            fig_p = go.Figure(
                go.Bar(
                    x=df_pareto["Peratus (%)"],
                    y=df_pareto["Kategori Punca Isu"],
                    orientation="h",
                    customdata=df_pareto["_code"].tolist(),
                    marker=dict(
                        color=df_pareto["_color_hex"].tolist(),
                        line=dict(color="rgba(15,23,42,0.25)", width=1.2),
                    ),
                    text=[
                        f"{int(r['Bil. Lokaliti'])}/{denom_f} ({float(r['Peratus (%)']):.1f}%)"
                        for _, r in df_pareto.iterrows()
                    ],
                    textposition="outside",
                    textfont=dict(size=11.5, color="#0f172a"),
                    hovertemplate="<b>%{y}</b>: %{text}<extra></extra>",
                )
            )
            fig_p.update_xaxes(
                range=[0, 115],
                title=f"Peratus Lokaliti Terlibat (n = {denom_f})",
                gridcolor="rgba(203,213,225,0.45)",
            )
            fig_p.update_yaxes(automargin=True, tickfont=dict(size=11.5, color="#0f172a"))
            fig_p.update_layout(
                meta={"dsa_pareto_hud_id": pareto_hud_id},
                height=455,
                bargap=0.26,
                margin=dict(t=10, b=36, l=8, r=52),
                paper_bgcolor="rgba(255,255,255,0.95)",
                plot_bgcolor="rgba(255,255,255,0.7)",
                hoverlabel=dict(
                    bgcolor="rgba(15,23,42,0.92)",
                    bordercolor="#facc15",
                    font=dict(size=11.5, color="#f8fafc"),
                ),
            )
            st.plotly_chart(fig_p, use_container_width=True, key=f"dw_ws4_pareto_chart_{pareto_uid}")

        with pc2:
            st.markdown(
                _strip_html(
                    s_title="🛠️ Matriks Punca Isu & Fokus Intervensi Penyelesaian (Tapisan Semasa)",
                    pill_lbl="? Formulari & Skema Jadual",
                    t_title="📋 Skema Lajur & Formulari Rubrik Matriks Punca Isu",
                    rel_h=(
                        "Jadual ini menghubungkan kekerapan sejarah setiap punca isu dengan <b>Pemberat Rubrik Kerentanan (0–100m)</b> "
                        "serta <b>Fokus Penyelesaian Taktikal PKD</b>. Sorot mana-mana <b>tajuk lajur (ⓘ)</b> atau <b>sel baris</b> "
                        "untuk menyalakan bar berkaitan di sebelah kiri dan membaca perincian penuh pada Tetingkap Penjelasan di tengah bawah."
                    ),
                    form_h=(
                        "Skor Kerentanan = Σ(Pemberat_k × Isu_k) [Maks 100m = 54m Kronik + 46m Perimeter]  |  "
                        "Pelaras Triaj Aktif = min(15, round(Skor × 0.15)) [Hanya jika Kes Aktif > 0]"
                    ),
                    cur_h=(
                        f"<b>Status Semasa:</b> Purata Skor Kerentanan = <b>{vuln_mean_f:.1f}/100</b> (Median {vuln_med_f:.1f}); "
                        f"<b>{n_act_f}/{denom_f} lokaliti</b> sedang mempunyai wabak aktif hari ini. Klik mana-mana bar/sel untuk kunci (📌)."
                    ),
                ),
                unsafe_allow_html=True,
            )

            th_html = (
                "<thead><tr>"
                '<th class="dsa-th-cell" data-col-key="col_kategori" style="width:24%;">Kategori Punca Isu <span style="color:#0284c7;">ⓘ</span></th>'
                '<th class="dsa-th-cell" data-col-key="col_bil" style="width:10%;text-align:right;">Bil. Lokaliti <span style="color:#0284c7;">ⓘ</span></th>'
                '<th class="dsa-th-cell" data-col-key="col_pct" style="width:11%;text-align:right;">Peratus (%) <span style="color:#0284c7;">ⓘ</span></th>'
                '<th class="dsa-th-cell" data-col-key="col_pemberat" style="width:11%;text-align:center;">Pemberat <span style="color:#0284c7;">ⓘ</span></th>'
                '<th class="dsa-th-cell" data-col-key="col_fokus" style="width:44%;">Fokus Penyelesaian Taktikal PKD <span style="color:#0284c7;">ⓘ</span></th>'
                "</tr></thead>"
            )

            tbody_rows = []
            for _, r_tb in df_table_ord.iterrows():
                rc = str(r_tb["_code"])
                c_hex = str(r_tb["_color_hex"])
                c_bg = str(r_tb["_color_bg"])
                c_fg = str(r_tb["_color_fg"])
                tier_short = "Kronik" if bool(r_tb["_is_chr"]) else "Perimeter"
                act_sub = (
                    f'<span style="background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;border-radius:999px;padding:0 6px;font-size:0.64rem;font-weight:800;margin-left:4px;">🔴 {int(r_tb["_act_cnt"])} aktif</span>'
                    if int(r_tb["_act_cnt"]) > 0
                    else ""
                )
                tbody_rows.append(
                    f'<tr class="dsa-tr-row" data-row-key="{rc}">'
                    f'<td class="dsa-td-cell" data-row-key="{rc}" data-col-key="col_kategori" style="font-weight:700;color:#0f172a;border-left:5px solid {c_hex};">'
                    f'<span style="display:inline-block;width:9px;height:9px;border-radius:2px;background:{c_hex};margin-right:6px;vertical-align:middle;"></span>'
                    f'{_esc_html_single_line(r_tb["Kategori Punca Isu"])}'
                    f'<div style="font-size:0.65rem;color:#64748b;font-weight:600;margin-top:2px;">{tier_short}{act_sub}</div></td>'
                    f'<td class="dsa-td-cell" data-row-key="{rc}" data-col-key="col_bil" style="text-align:right;font-weight:800;font-family:JetBrains Mono,monospace;">{int(r_tb["Bil. Lokaliti"])}</td>'
                    f'<td class="dsa-td-cell" data-row-key="{rc}" data-col-key="col_pct" style="text-align:right;font-weight:800;font-family:JetBrains Mono,monospace;color:{c_fg};">{float(r_tb["Peratus (%)"]):.1f}</td>'
                    f'<td class="dsa-td-cell" data-row-key="{rc}" data-col-key="col_pemberat" style="text-align:center;">'
                    f'<span style="background:{c_bg};color:{c_fg};border:1px solid {c_hex};border-radius:999px;padding:1px 8px;font-size:0.71rem;font-weight:800;font-family:JetBrains Mono,monospace;">{_esc_html_single_line(r_tb["Pemberat"])}</span></td>'
                    f'<td class="dsa-td-cell" data-row-key="{rc}" data-col-key="col_fokus" style="color:#334155;font-size:0.74rem;">{_esc_html_single_line(r_tb["Fokus Penyelesaian Taktikal PKD"])}</td>'
                    "</tr>"
                )

            table_html = (
                f'<div class="dsa-matrix-wrap"><table id="{pareto_tbl_id}" class="dsa-matrix-tbl">'
                f"{th_html}<tbody>{''.join(tbody_rows)}</tbody></table></div>"
            )
            st.markdown(table_html, unsafe_allow_html=True)

        # TETINGKAP PENJELASAN BERSEPADU DI TENGAH (MENJELASKAN KEDUA-DUA GRAF BAR & JADUAL MATRIKS TANPA MENUTUP VISUAL)
        st.markdown(
            '<div class="dsa-hud-center-outer">'
            f'<div id="{pareto_hud_id}" class="dsa-hud-center-card">'
            "🔍 <b>Tetingkap Penjelasan &amp; Formulari Bersepadu (Graf Pareto × Matriks Intervensi):</b> "
            "Gerakkan kursor ke atas mana-mana <b>bar graf di kiri</b> atau <b>lajur / baris jadual di kanan</b> "
            "untuk menyalakan lampu sorot kontras tinggi (Spotlight) serta memaparkan formula, rasional pemberat &amp; senarai lokaliti di sini."
            "</div></div>",
            unsafe_allow_html=True,
        )

        hud_bundle_json = json.dumps({"rows": row_hud_map, "cols": col_hud_map}, ensure_ascii=False)
        _st_components.html(
            """
            <script>
            (function() {
                const win = window.parent;
                const doc = win.document;
                const hudId = """
            + json.dumps(pareto_hud_id)
            + """;
                const tblId = """
            + json.dumps(pareto_tbl_id)
            + """;
                const payload = """
            + hud_bundle_json
            + """;
                const defaultRow = """
            + json.dumps(default_row_code)
            + """;

                if (win.__dsaShowBarCursorBox === undefined) {
                    win.__dsaShowBarCursorBox = false;
                }

                function esc(s) {
                    const d = doc.createElement('div');
                    d.textContent = (s === null || s === undefined) ? '' : String(s);
                    return d.innerHTML;
                }

                function clearVisualSpotlight(tblEl, plotEl) {
                    if (tblEl) {
                        tblEl.classList.remove('dsa-has-spotlight');
                        tblEl.querySelectorAll('.dsa-row-active, .dsa-col-active, .dsa-cell-focus').forEach(el => {
                            el.classList.remove('dsa-row-active', 'dsa-col-active', 'dsa-cell-focus');
                        });
                    }
                    if (plotEl) {
                        plotEl.querySelectorAll('.barlayer .trace .points .point').forEach(pt => {
                            pt.style.opacity = '1';
                            const p = pt.querySelector('path');
                            if (p) {
                                if (p.dataset.origFill) p.style.fill = p.dataset.origFill;
                                p.style.stroke = 'rgba(15,23,42,0.25)';
                                p.style.strokeWidth = '1.2px';
                                p.style.filter = 'none';
                            }
                            const t = pt.querySelector('text');
                            if (t) {
                                t.style.fontWeight = '600';
                                t.style.fill = '#0f172a';
                            }
                        });
                        plotEl.querySelectorAll('.yaxislayer-above .ytick text').forEach(yt => {
                            yt.style.opacity = '1';
                            yt.style.fontWeight = '500';
                            yt.style.fill = '#0f172a';
                        });
                    }
                }

                function applyVisualSpotlight(tblEl, plotEl, rowKey, colKey, activeSpotlight) {
                    clearVisualSpotlight(tblEl, plotEl);
                    if (!activeSpotlight) return;

                    if (tblEl) {
                        if (rowKey) {
                            tblEl.classList.add('dsa-has-spotlight');
                            tblEl.querySelectorAll('tr[data-row-key="' + rowKey + '"]').forEach(tr => tr.classList.add('dsa-row-active'));
                        }
                        if (colKey) {
                            tblEl.querySelectorAll('th[data-col-key="' + colKey + '"], td[data-col-key="' + colKey + '"]').forEach(c => {
                                if (!rowKey || c.tagName === 'TH') c.classList.add('dsa-col-active');
                            });
                        }
                        if (rowKey && colKey) {
                            tblEl.querySelectorAll('td[data-row-key="' + rowKey + '"][data-col-key="' + colKey + '"]').forEach(td => td.classList.add('dsa-cell-focus'));
                        }
                    }

                    if (plotEl && rowKey && plotEl.data && plotEl.data[0] && Array.isArray(plotEl.data[0].customdata)) {
                        const cd = plotEl.data[0].customdata;
                        const yArr = plotEl.data[0].y || [];
                        const bIdx = cd.indexOf(rowKey);
                        const pts = plotEl.querySelectorAll('.barlayer .trace .points .point');
                        if (bIdx >= 0 && pts.length > 0) {
                            pts.forEach((pt, idx) => {
                                const p = pt.querySelector('path');
                                if (p && !p.dataset.origFill) {
                                    p.dataset.origFill = p.style.fill || '';
                                }
                                const t = pt.querySelector('text');
                                if (idx === bIdx) {
                                    pt.style.opacity = '1';
                                    if (p) {
                                        p.style.fill = '#facc15';
                                        p.style.stroke = '#0f172a';
                                        p.style.strokeWidth = '3.6px';
                                        p.style.filter = 'drop-shadow(0 3px 9px rgba(217,119,6,0.70))';
                                    }
                                    if (t) {
                                        t.style.fontWeight = '800';
                                        t.style.fill = '#92400e';
                                    }
                                } else {
                                    pt.style.opacity = '0.16';
                                    if (p) {
                                        if (p.dataset.origFill) p.style.fill = p.dataset.origFill;
                                        p.style.filter = 'grayscale(55%)';
                                    }
                                }
                            });

                            const targetYLabel = String(yArr[bIdx] || '').trim();
                            plotEl.querySelectorAll('.yaxislayer-above .ytick text').forEach(yt => {
                                if ((yt.textContent || '').trim() === targetYLabel) {
                                    yt.style.opacity = '1';
                                    yt.style.fontWeight = '800';
                                    yt.style.fill = '#b45309';
                                } else {
                                    yt.style.opacity = '0.32';
                                }
                            });
                        }
                    }
                }

                function renderInspector(hudEl, tblEl, plotEl, stateObj, isPinned, isHoverActive) {
                    if (!hudEl || !stateObj) return;
                    hudEl._curState = stateObj;
                    const showSpot = Boolean(isPinned || isHoverActive);
                    const boxLbl = win.__dsaShowBarCursorBox ? '💬 Tag Kursor Bar: Ringkas' : '💬 Tag Kursor Bar: Mati (Sifar-Lindung)';
                    const pinCtrl = isPinned
                        ? '<span style="background:#fef3c7;color:#92400e;border:1px solid #f59e0b;border-radius:999px;padding:2px 10px;font-size:0.73rem;font-weight:800;">📌 DIKUNCI</span> <button type="button" class="dsa-hud-btn dsa-unpin-btn">✖ Lepas Kunci</button>'
                        : (isHoverActive
                            ? '<span style="background:#fef9c3;color:#854d0e;border:1px solid #fde047;border-radius:999px;padding:2px 10px;font-size:0.72rem;font-weight:800;">✨ SPOTLIGHT AKTIF (Klik untuk kunci 📌)</span>'
                            : '<span style="font-size:0.73rem;color:#64748b;">Sorot bar/jadual untuk Spotlight • Klik untuk kunci 📌</span>');

                    if (stateObj.mode === 'col') {
                        const c = payload.cols[stateObj.colKey];
                        if (!c) return;
                        applyVisualSpotlight(tblEl, plotEl, null, stateObj.colKey, showSpot);
                        hudEl.style.borderTopColor = isPinned ? '#d97706' : '#0284c7';
                        hudEl.innerHTML =
                            '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding-bottom:8px;border-bottom:1px solid #e2e8f0;">' +
                                '<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">' +
                                    '<span style="background:#0284c7;color:#ffffff;font-weight:800;font-size:0.72rem;padding:2px 9px;border-radius:6px;">SKEMA LAJUR JADUAL</span>' +
                                    '<span style="font-weight:800;font-size:0.95rem;color:#0f172a;">' + esc(c.title) + '</span>' +
                                '</div>' +
                                '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' + pinCtrl +
                                '<button type="button" class="dsa-hud-btn dsa-toggle-cursor">' + boxLbl + '</button></div>' +
                            '</div>' +
                            '<div class="dsa-hud-grid-2col">' +
                                '<div class="dsa-hud-subbox">' +
                                    '<div style="margin-bottom:7px;"><b>🎯 Apa Yang Diwakili Oleh Lajur Ini:</b><br>' + esc(c.signifies) + '</div>' +
                                    '<div style="background:#0f172a;color:#fde68a;font-family:JetBrains Mono,monospace;font-size:0.77rem;padding:8px 11px;border-radius:8px;">' +
                                        '<b>Formula &amp; Formulari:</b><br>' + esc(c.formula) +
                                    '</div>' +
                                '</div>' +
                                '<div class="dsa-hud-subbox">' +
                                    '<div style="margin-bottom:7px;"><b>💡 Signifikan Analitikal &amp; Keputusan Operasi:</b><br>' + esc(c.significance) + '</div>' +
                                    '<div style="background:rgba(2,132,199,0.10);border-left:4px solid #0284c7;padding:6px 10px;border-radius:6px;font-weight:700;color:#0f172a;">📊 ' + esc(c.stats) + '</div>' +
                                '</div>' +
                            '</div>';
                    } else {
                        const r = payload.rows[stateObj.rowKey] || payload.rows[defaultRow];
                        if (!r) return;
                        const colKey = stateObj.colKey || null;
                        applyVisualSpotlight(tblEl, plotEl, r.code, colKey, showSpot);

                        const actBadge = r.act_cnt > 0
                            ? '<span style="background:#fee2e2;color:#991b1b;border:1px solid #fca5a5;border-radius:999px;padding:2px 10px;font-size:0.73rem;font-weight:800;">🔴 ' + r.act_cnt + ' Lokaliti Wabak Aktif Hari Ini</span>'
                            : '<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;border-radius:999px;padding:2px 10px;font-size:0.73rem;font-weight:700;">🟢 0 Aktif Hari Ini</span>';

                        let cellFocusHtml = '';
                        if (colKey === 'col_bil') {
                            cellFocusHtml =
                                '<div style="background:#fef9c3;border:1px solid #facc15;border-radius:8px;padding:7px 10px;margin-top:7px;">' +
                                '<b>🔢 Fokus Sel [Bil. Lokaliti = ' + r.cnt + ']:</b> Kiraan <code>COUNTIF(' + esc(r.excel_col) + ', "Ya")</code> = <b>' + r.cnt + ' daripada ' + r.denom + ' lokaliti</b> ' +
                                '(Kedudukan <b>#' + r.rank + '/8</b>; menyumbang <b>' + r.tag_share.toFixed(1) + '%</b> daripada keseluruhan ' + r.tot_tags + ' tag isu).</div>';
                        } else if (colKey === 'col_pct') {
                            cellFocusHtml =
                                '<div style="background:#fef9c3;border:1px solid #facc15;border-radius:8px;padding:7px 10px;margin-top:7px;">' +
                                '<b>📐 Fokus Sel [Peratus = ' + r.pct.toFixed(1) + '%]:</b> Formula <code>(' + r.cnt + ' ÷ ' + r.denom + ' lokaliti) × 100% = ' + r.pct.toFixed(1) + '%</code>. ' +
                                'Penyebut ialah lokaliti unik (n=' + r.denom + '); bahagian relatif daripada jumlah tag isu ialah <b>' + r.tag_share.toFixed(1) + '%</b> (' + r.cnt + '/' + r.tot_tags + ').</div>';
                        } else if (colKey === 'col_pemberat') {
                            cellFocusHtml =
                                '<div style="background:#fef9c3;border:1px solid #facc15;border-radius:8px;padding:7px 10px;margin-top:7px;">' +
                                '<b>⚖️ Fokus Sel [Formulari Pemberat = ' + r.w_pts + 'm / 100m]:</b> Menyumbang <b>' + r.w_pts + ' mata</b> kepada Skor Kerentanan Sejarah ' +
                                'dan <b>≈ +' + r.bonus_eq + 'm</b> kepada Pelaras Triaj Wabak Aktif (<code>round(' + r.w_pts + ' × 0.15)</code>, aktif hanya jika kes semasa &gt; 0).</div>';
                        } else if (colKey === 'col_fokus') {
                            cellFocusHtml =
                                '<div style="background:#f0fdf4;border:1px solid #86efac;border-radius:8px;padding:7px 10px;margin-top:7px;">' +
                                '<b>🛠️ Fokus Sel [Instrumen Perundangan &amp; Kawalan]:</b> ' + esc(r.legal_tools) + '</div>';
                        }

                        let lokPills = '';
                        if (Array.isArray(r.loks) && r.loks.length > 0) {
                            lokPills = r.loks.map(lk => {
                                const cBg = lk.act ? '#fee2e2' : '#ffffff';
                                const cFg = lk.act ? '#991b1b' : '#334155';
                                const cBd = lk.act ? '#fca5a5' : '#cbd5e1';
                                const tag = lk.act ? (' 🔴' + lk.cases + ' kes') : '';
                                return '<span style="display:inline-block;background:' + cBg + ';color:' + cFg + ';border:1px solid ' + cBd + ';border-radius:6px;padding:2px 7px;margin:2px 4px 2px 0;font-size:0.74rem;font-weight:' + (lk.act ? '800' : '600') + ';">' + esc(lk.nm) + tag + '</span>';
                            }).join('');
                        } else {
                            lokPills = '<span style="color:#64748b;">Tiada lokaliti dalam tapisan ini.</span>';
                        }

                        hudEl.style.borderTopColor = showSpot ? '#d97706' : r.color_hex;
                        hudEl.innerHTML =
                            '<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding-bottom:8px;border-bottom:1px solid #e2e8f0;">' +
                                '<div style="display:flex;align-items:center;flex-wrap:wrap;gap:7px;">' +
                                    '<span style="background:' + esc(r.color_hex) + ';color:#ffffff;font-weight:800;font-size:0.75rem;padding:2px 9px;border-radius:6px;">#' + r.rank + ' / 8</span>' +
                                    '<span style="font-weight:800;font-size:0.96rem;color:#0f172a;">' + esc(r.label) + '</span>' +
                                    '<span style="background:' + esc(r.color_bg) + ';color:' + esc(r.color_fg) + ';border:1px solid ' + esc(r.color_hex) + ';font-weight:800;font-size:0.72rem;padding:2px 9px;border-radius:999px;">' + esc(r.tier) + ' • Pemberat ' + r.w_pts + 'm</span>' +
                                    actBadge +
                                '</div>' +
                                '<div style="display:flex;align-items:center;gap:6px;flex-wrap:wrap;">' + pinCtrl +
                                '<button type="button" class="dsa-hud-btn dsa-toggle-cursor">' + boxLbl + '</button></div>' +
                            '</div>' +
                            '<div class="dsa-hud-grid-2col">' +
                                '<div class="dsa-hud-subbox">' +
                                    '<div style="font-weight:800;font-size:0.8rem;color:#0369a1;margin-bottom:5px;">📐 Formula Kiraan &amp; Rasional Pemberat Rubrik</div>' +
                                    '<div style="background:#0f172a;color:#fde68a;font-family:JetBrains Mono,monospace;font-size:0.77rem;padding:7px 10px;border-radius:8px;margin-bottom:7px;">' +
                                        'Prevalens: <b>' + r.cnt + ' ÷ ' + r.denom + ' lokaliti = ' + r.pct.toFixed(1) + '%</b><br>' +
                                        'Bahagian Tag Isu: ' + r.cnt + ' ÷ ' + r.tot_tags + ' jumlah tag = <b>' + r.tag_share.toFixed(1) + '%</b><br>' +
                                        'Rubrik Risiko: <b>' + r.w_pts + 'm / 100m</b> (Pelaras Triaj Aktif ≈ <b>+' + r.bonus_eq + 'm</b>)' +
                                    '</div>' +
                                    '<div style="font-size:0.81rem;color:#334155;"><b>Rasional Pemberat:</b> ' + esc(r.weight_rationale) + '</div>' +
                                    cellFocusHtml +
                                '</div>' +
                                '<div class="dsa-hud-subbox">' +
                                    '<div style="font-weight:800;font-size:0.8rem;color:#0369a1;margin-bottom:5px;">🦟 Habitat Mikro, Signifikan Epidemiologi &amp; Tindakan</div>' +
                                    '<div style="font-size:0.81rem;color:#1e293b;margin-bottom:6px;"><b>Tempat Pembiakan / Situasi:</b> ' + esc(r.micro_habitats) + '</div>' +
                                    '<div style="font-size:0.81rem;color:#334155;margin-bottom:6px;"><b>Signifikan Wabak:</b> ' + esc(r.epid_significance) + '</div>' +
                                    '<div style="font-size:0.8rem;color:#065f46;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:7px;padding:5px 9px;"><b>Playbook &amp; Undang-Undang:</b> ' + esc(r.legal_tools) + '</div>' +
                                '</div>' +
                            '</div>' +
                            '<div style="margin-top:10px;padding-top:8px;border-top:1px dashed #cbd5e1;">' +
                                '<b>📍 Senarai Lokaliti Terlibat Dalam Tapisan Ini (' + r.cnt + ' Lokaliti):</b> ' +
                                '<div style="margin-top:4px;max-height:110px;overflow-y:auto;">' + lokPills + '</div>' +
                            '</div>';
                    }

                    const btnCur = hudEl.querySelector('.dsa-toggle-cursor');
                    if (btnCur) {
                        btnCur.addEventListener('click', function(ev) {
                            ev.stopPropagation();
                            win.__dsaShowBarCursorBox = !win.__dsaShowBarCursorBox;
                            if (plotEl) {
                                if (win.__dsaShowBarCursorBox) plotEl.classList.remove('dw-hide-floating-hover');
                                else plotEl.classList.add('dw-hide-floating-hover');
                            }
                            renderInspector(hudEl, tblEl, plotEl, hudEl._curState, hudEl.dataset.pinned === '1', false);
                        });
                    }
                    const btnUnpin = hudEl.querySelector('.dsa-unpin-btn');
                    if (btnUnpin) {
                        btnUnpin.addEventListener('click', function(ev) {
                            ev.stopPropagation();
                            hudEl.dataset.pinned = '0';
                            renderInspector(hudEl, tblEl, plotEl, hudEl._curState, false, false);
                        });
                    }
                }

                function tryBindParetoAndMatrix() {
                    const hudEl = doc.getElementById(hudId);
                    const tblEl = doc.getElementById(tblId);
                    if (!hudEl || !tblEl) return false;

                    let targetPlot = null;
                    for (const p of doc.querySelectorAll('.js-plotly-plot')) {
                        if (p.layout && p.layout.meta && p.layout.meta.dsa_pareto_hud_id === hudId) {
                            targetPlot = p;
                            break;
                        }
                    }
                    if (!targetPlot || typeof targetPlot.on !== 'function') return false;
                    if (hudEl.dataset.boundOk === '1') return true;
                    hudEl.dataset.boundOk = '1';

                    if (!win.__dsaShowBarCursorBox) {
                        targetPlot.classList.add('dw-hide-floating-hover');
                    }

                    // Paparan asal: semua 8 bar kekal dalam 8 warna penuh (tiada pemalapan sehingga disorot/diklik)
                    renderInspector(hudEl, tblEl, targetPlot, { mode: 'row', rowKey: defaultRow, colKey: null }, false, false);

                    // 1. Hover, Unhover & Klik pada Bar Graf Plotly
                    targetPlot.on('plotly_hover', function(ev) {
                        if (hudEl.dataset.pinned === '1') return;
                        if (ev && ev.points && ev.points.length > 0) {
                            const rKey = ev.points[0].customdata;
                            if (rKey && payload.rows[rKey]) {
                                renderInspector(hudEl, tblEl, targetPlot, { mode: 'row', rowKey: rKey, colKey: null }, false, true);
                            }
                        }
                    });
                    targetPlot.on('plotly_unhover', function() {
                        if (hudEl.dataset.pinned === '1') return;
                        clearVisualSpotlight(tblEl, targetPlot);
                    });
                    targetPlot.on('plotly_click', function(ev) {
                        if (ev && ev.points && ev.points.length > 0) {
                            const rKey = ev.points[0].customdata;
                            if (!rKey || !payload.rows[rKey]) return;
                            const cur = hudEl._curState || {};
                            const same = (hudEl.dataset.pinned === '1' && cur.mode === 'row' && cur.rowKey === rKey && !cur.colKey);
                            hudEl.dataset.pinned = same ? '0' : '1';
                            renderInspector(hudEl, tblEl, targetPlot, { mode: 'row', rowKey: rKey, colKey: null }, !same, !same);
                        }
                    });

                    // Pulihkan 8 warna asal apabila kursor keluar daripada jadual (jika tidak dikunci)
                    tblEl.addEventListener('mouseleave', function() {
                        if (hudEl.dataset.pinned === '1') return;
                        clearVisualSpotlight(tblEl, targetPlot);
                    });

                    // 2. Hover & Klik pada Tajuk Lajur (<th>) dalam Jadual Matriks
                    tblEl.querySelectorAll('th[data-col-key]').forEach(th => {
                        th.addEventListener('mouseenter', function() {
                            if (hudEl.dataset.pinned === '1') return;
                            const ck = this.getAttribute('data-col-key');
                            renderInspector(hudEl, tblEl, targetPlot, { mode: 'col', colKey: ck }, false, true);
                        });
                        th.addEventListener('click', function(ev) {
                            ev.stopPropagation();
                            const ck = this.getAttribute('data-col-key');
                            const cur = hudEl._curState || {};
                            const same = (hudEl.dataset.pinned === '1' && cur.mode === 'col' && cur.colKey === ck);
                            hudEl.dataset.pinned = same ? '0' : '1';
                            renderInspector(hudEl, tblEl, targetPlot, { mode: 'col', colKey: ck }, !same, !same);
                        });
                    });

                    // 3. Hover & Klik pada Sel Baris × Lajur (<td>) dalam Jadual Matriks
                    tblEl.querySelectorAll('td[data-row-key]').forEach(td => {
                        td.addEventListener('mouseenter', function() {
                            if (hudEl.dataset.pinned === '1') return;
                            const rk = this.getAttribute('data-row-key');
                            const ck = this.getAttribute('data-col-key');
                            renderInspector(hudEl, tblEl, targetPlot, { mode: 'row', rowKey: rk, colKey: ck }, false, true);
                        });
                        td.addEventListener('click', function(ev) {
                            ev.stopPropagation();
                            const rk = this.getAttribute('data-row-key');
                            const ck = this.getAttribute('data-col-key');
                            const cur = hudEl._curState || {};
                            const same = (hudEl.dataset.pinned === '1' && cur.mode === 'row' && cur.rowKey === rk && cur.colKey === ck);
                            hudEl.dataset.pinned = same ? '0' : '1';
                            renderInspector(hudEl, tblEl, targetPlot, { mode: 'row', rowKey: rk, colKey: ck }, !same, !same);
                        });
                    });

                    return true;
                }

                if (!tryBindParetoAndMatrix()) {
                    let tries = 0;
                    const tmr = setInterval(() => {
                        tries += 1;
                        if (tryBindParetoAndMatrix() || tries > 30) clearInterval(tmr);
                    }, 220);
                }
            })();
            </script>
            """,
            height=0,
        )

        # --- RUMUSAN ANALITIKAL & INTERPRETASI EPIDEMIOLOGI DI BAWAH TETINGKAP PENJELASAN ---
        top1 = df_table_ord.iloc[0]
        top2 = df_table_ord.iloc[1] if len(df_table_ord) > 1 else top1
        top3 = df_table_ord.iloc[2] if len(df_table_ord) > 2 else top2
        top3_tags_sum = (
            int(top1["Bil. Lokaliti"])
            + (int(top2["Bil. Lokaliti"]) if len(df_table_ord) > 1 else 0)
            + (int(top3["Bil. Lokaliti"]) if len(df_table_ord) > 2 else 0)
        )
        top3_share_pct = (top3_tags_sum / max(tot_tags_f, 1)) * 100.0

        pct_has_chr = (n_has_chr / denom_f) * 100.0
        pct_has_per = (n_has_per / denom_f) * 100.0
        pct_both = (n_both_chr_per / denom_f) * 100.0
        pct_ge4 = (n_ge4_iss / denom_f) * 100.0

        if n_act_f > 0:
            top_act_row = df_table_ord.sort_values(by=["_act_cnt", "Bil. Lokaliti"], ascending=[False, False]).iloc[0]
            act_interp_html = (
                f"Semakan silang langsung terhadap <i>e-Denggi</i> hari ini mendapati <b>{n_act_f} daripada {denom_f} lokaliti</b> dalam tapisan ini sedang mengalami wabak aktif, "
                f"dengan faktor sejarah paling kerap dalam kalangan wabak aktif semasa ialah <b>{_esc_html_single_line(top_act_row['Kategori Punca Isu'])} ({int(top_act_row['_act_cnt'])}/{n_act_f} lokaliti aktif)</b> — "
                "wajar dijadikan keutamaan pengesahan lapangan Hari Pertama oleh pasukan PPKP."
            )
        else:
            act_interp_html = (
                f"Semakan silang langsung terhadap <i>e-Denggi</i> hari ini menunjukkan <b>0 daripada {denom_f} lokaliti</b> dalam tapisan ini mempunyai wabak aktif semasa "
                "(semua rekod kekal pada risiko wabak semasa 0 dan berfungsi sebagai rujukan kesiapsiagaan pencegahan)."
            )

        summary_title = f"Rumusan Analitikal & Interpretasi Taktikal Matriks Punca Isu (Tapisan Semasa: n = {denom_f} Lokaliti)"
        summary_body_html = (
            f"<b>1. Dominasi Punca Utama (Pareto Top 3):</b> Daripada keseluruhan <b>{tot_tags_f} tag isu</b> yang direkodkan merentas <b>{denom_f} lokaliti</b>, "
            f"tiga pemacu tertinggi ialah <b>{_esc_html_single_line(top1['Kategori Punca Isu'])}</b> (<b>{int(top1['Bil. Lokaliti'])}/{denom_f} lokaliti, {float(top1['Peratus (%)']):.1f}%</b>), "
            f"diikuti <b>{_esc_html_single_line(top2['Kategori Punca Isu'])}</b> (<b>{int(top2['Bil. Lokaliti'])}/{denom_f}, {float(top2['Peratus (%)']):.1f}%</b>) "
            f"dan <b>{_esc_html_single_line(top3['Kategori Punca Isu'])}</b> (<b>{int(top3['Bil. Lokaliti'])}/{denom_f}, {float(top3['Peratus (%)']):.1f}%</b>) — "
            f"ketiga-tiga kategori ini sahaja menyumbang <b>{top3_tags_sum}/{tot_tags_f} ({top3_share_pct:.1f}%)</b> daripada keseluruhan beban punca isu.<br>"
            f"<b>2. Pertindihan Multi-Isu &amp; Gabungan Halangan Kronik × Perimeter:</b> Setiap lokaliti mencatatkan purata <b>{mean_iss_f:.2f} kategori isu serentak</b> "
            f"(Median <b>{med_iss_f:.1f}</b>, SD <b>{sd_iss_f:.2f}</b>, Julat <b>{min_iss_f}–{max_iss_f} isu</b>; <b>{n_ge4_iss}/{denom_f} [{pct_ge4:.1f}%]</b> lokaliti menghadapi ≥4 isu serentak). "
            f"Sebanyak <b>{n_has_per}/{denom_f} ({pct_has_per:.1f}%)</b> lokaliti melibatkan punca pembiakan perimeter/domestik manakala <b>{n_has_chr}/{denom_f} ({pct_has_chr:.1f}%)</b> menghadapi kekangan struktur/akses kronik, "
            f"dengan <b>{n_both_chr_per}/{denom_f} ({pct_both:.1f}%) lokaliti mengalami kedua-duanya serentak</b> — menjelaskan mengapa semburan/S&amp;D waktu siang semata-mata lazimnya perlu digandingkan dengan operasi PTP malam/hujung minggu (Notis Seksyen 5) serta penguatkuasaan struktur JMB/tapak bina (Seksyen 6 &amp; 8 APSPP 1975).<br>"
            f"<b>3. Profil Skor Kerentanan &amp; Tumpuan Triaj Semasa:</b> Purata Skor Kerentanan Sejarah bagi kumpulan ini ialah <b>{vuln_mean_f:.1f}/100</b> "
            f"(Median <b>{vuln_med_f:.1f}</b>, Julat <b>{vuln_min_f}–{vuln_max_f}/100</b>). {act_interp_html}"
        )

        if render_ai_conclusion_box:
            st.markdown(render_ai_conclusion_box(summary_title, summary_body_html), unsafe_allow_html=True)
        else:
            st.markdown(
                '<div style="background:linear-gradient(135deg,rgba(240,249,255,0.96),rgba(238,242,255,0.95));'
                'border:1.5px solid rgba(2,132,199,0.35);border-left:5px solid #0284c7;border-radius:14px;'
                'padding:13px 16px;margin:4px 0 8px 0;font-size:0.81rem;line-height:1.55;color:#0f172a;">'
                f'<div style="font-weight:800;font-size:0.88rem;color:#0369a1;margin-bottom:5px;">📌 {_esc_html_single_line(summary_title)}</div>'
                f"{summary_body_html}</div>",
                unsafe_allow_html=True,
            )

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

    # Papar Kad Skor Lokaliti dalam grid 2-lajur (HTML satu-baris bebas daripada blok kod Markdown)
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
                            f"{_esc_html_single_line(b_lbl)}</span>"
                        )

                tempoh_short = _esc_html_single_line(str(r["Tempoh_Status_Wabak"])[:125]) + (
                    "..." if len(str(r["Tempoh_Status_Wabak"])) > 125 else ""
                )
                lokasi_short = _esc_html_single_line(str(r["Lokasi_Pembiakan"])[:150]) + (
                    "..." if len(str(r["Lokasi_Pembiakan"])) > 150 else ""
                )

                card_html = (
                    f'<div style="background:rgba(255,255,255,0.94);border:1px solid #e2e8f0;border-left:5px solid {border_l};'
                    'border-radius:15px;padding:13px 15px;margin-bottom:6px;box-shadow:0 6px 18px rgba(15,23,42,0.04);">'
                    '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:5px;">'
                    '<span style="font-family:JetBrains Mono,monospace;font-size:0.7rem;font-weight:800;color:#475569;">'
                    f"#{int(r['No']):02d} • {_esc_html_single_line(r['Parlimen'])} • {_esc_html_single_line(r['Agensi_Jagaan'])}"
                    "</span>"
                    f"{live_tag}</div>"
                    '<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;margin-bottom:5px;">'
                    '<div style="font-family:Plus Jakarta Sans,sans-serif;font-size:0.96rem;font-weight:800;color:#0f172a;line-height:1.28;">'
                    f"{_esc_html_single_line(r['Nama_Lokaliti'])}</div>"
                    '<div style="text-align:right;flex-shrink:0;">'
                    f'<span style="background:#0f172a;color:#ffffff;border-radius:8px;padding:3px 8px;font-size:0.76rem;font-weight:800;">{v_sc}/100</span>'
                    f'<div style="font-size:0.66rem;color:#64748b;margin-top:2px;">+{b_sc}m aktif • {int(r["Bil_Kategori_Isu"])}/8 isu</div>'
                    "</div></div>"
                    f'<div style="font-size:0.74rem;color:#475569;margin-bottom:6px;"><b>Episod Slaid Lalu:</b> {tempoh_short}</div>'
                    f'<div style="margin-bottom:6px;">{"".join(badges_html)}</div>'
                    '<div style="font-size:0.74rem;color:#334155;background:#f8fafc;border-radius:8px;padding:6px 9px;">'
                    f"<b>🦟 Pembiakan Utama Lalu:</b> {lokasi_short}</div>"
                    "</div>"
                )
                st.markdown(card_html, unsafe_allow_html=True)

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

    pat_risk = re.compile(
        r'(\+\s*\(\s*15\s+if\s+"HOTSPOT"\s+in\s+\w+\.upper\(\)\s+else\s+\(\s*10\s+if\s+"TAK TERKAWAL"\s+in\s+\w+\.upper\(\)\s+else\s+0\s*\)\s*\))',
        re.DOTALL,
    )
    if pat_risk.search(src) and "_PKD_DW_CALC_HIST_BONUS" not in src:
        src = _safe_step(src, pat_risk.sub(r"\1 + _PKD_DW_CALC_HIST_BONUS(locals())", src))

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
