import html
import io
import json
import os
import re
from datetime import datetime
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

# =========================================================
# KONFIGURASI UTAMA PLATFORM BERSEPADU (PKDWATCH COMMAND HUB)
# =========================================================
HUB_BRAND_TITLE = "PKDWatch // Unified Epidemiology & Vector Intelligence"
HUB_ORG_EYEBROW = "PEJABAT KESIHATAN DAERAH • BILIK GERAKAN BERSEPADU VEKTOR, SURVELAN & CDC"

UNIT_HUB = "hub"
UNIT_DENGUE = "dengue"
UNIT_SURVELAN = "survelan"

DENGUE_FILE_PATH = "dengue_watch.py"
SURVELAN_FILE_PATH = "surveillance_watch.py"

DENGUE_VALID_VIEWS = {
    "📋 Status Harian & Peta GPS",
    "📍 Analisis Lokaliti & Struktur",
    "🧠 Pusat Analisis AI & Ramalan (95% CI)",
    "📚 Arkib Isu & Kad Skor Lokaliti",
}
SURVELAN_VALID_VIEWS = {
    "📋 Status Harian, Pipeline & Peta GPS",
    "📍 Analisis Lokaliti, Institusi & Trend",
    "🧠 Pusat Analisis AI, POA CDC & Audit",
}
SHARED_CONTEXT_KEYS = [
    "active_workspace_view",
    "selected_lokaliti",
    "selected_wabak",
    "selected_disease",
    "episode_filter",
    "ai_custom_question",
    "scroll_to_view_top",
    "rep_date_ds_sig",
    "persistent_rep_date",
    "last_sejarah_click_sig",
]

STATUTORY_24H_CDC_SET = {
    "KERACUNAN MAKANAN",
    "FOOD POISONING",
    "DISENTRI",
    "DYSENTRY",
    "DYSENTERY",
    "TIFOID",
    "TYPHOID",
    "KOLERA",
    "CHOLERA",
    "HFMD",
    "HAND, FOOT AND MOUTH DISEASE",
    "COVID-19",
    "MEASLES",
    "CAMPAK",
    "DIPHTHERIA",
    "DIFTERIA",
    "PERTUSSIS",
    "POLIOMYELITIS",
    "MPOX",
    "MONKEYPOX",
    "MERS-COV",
    "RABIES",
    "PLAGUE",
    "EBOLA",
    "AVIAN INFLUENZA",
    "MALARIA",
}

# Simpan rujukan fungsi asal Streamlit sekali sahaja sebelum sebarang modul melakukan monkey-patch
if not hasattr(st, "_pkd_true_set_page_config"):
    st._pkd_true_set_page_config = st.set_page_config
if not hasattr(st, "_pkd_true_plotly_chart"):
    st._pkd_true_plotly_chart = st.plotly_chart
if not hasattr(st, "_pkd_true_file_uploader"):
    st._pkd_true_file_uploader = st.file_uploader

# Pulihkan st.plotly_chart pada permulaan setiap rerun supaya graf tidak bercampur antara unit
st.plotly_chart = st._pkd_true_plotly_chart
st._sw_orig_plotly_chart = st._pkd_true_plotly_chart

# Inisialisasi State Global & Sokongan Pautan Terus URL (?unit=dengue / ?unit=survelan / ?unit=hub)
if "_pkd_active_unit" not in st.session_state:
    qp_u = str(st.query_params.get("unit", "")).strip().lower()
    if qp_u in {UNIT_DENGUE, "vektor", "denguewatch"}:
        st.session_state["_pkd_active_unit"] = UNIT_DENGUE
    elif qp_u in {UNIT_SURVELAN, "surveillance", "cdc", "surveillancewatch"}:
        st.session_state["_pkd_active_unit"] = UNIT_SURVELAN
    else:
        st.session_state["_pkd_active_unit"] = UNIT_HUB

if "pkd_file_vault" not in st.session_state:
    # Struktur: {filename: {"bytes": bytes, "slot": str, "size_kb": float}}
    st.session_state["pkd_file_vault"] = {}
if "_pkd_unit_contexts" not in st.session_state:
    st.session_state["_pkd_unit_contexts"] = {UNIT_DENGUE: {}, UNIT_SURVELAN: {}}
if "_pkd_last_rendered_unit" not in st.session_state:
    st.session_state["_pkd_last_rendered_unit"] = UNIT_HUB
if "_pkd_prev_widget_names" not in st.session_state:
    st.session_state["_pkd_prev_widget_names"] = {
        UNIT_HUB: set(),
        UNIT_DENGUE: set(),
        UNIT_SURVELAN: set(),
    }
if "_pkd_uploader_gen" not in st.session_state:
    st.session_state["_pkd_uploader_gen"] = 0
if "pkd_auto_enter_toggle" not in st.session_state:
    st.session_state["pkd_auto_enter_toggle"] = False

_active_u_boot = st.session_state["_pkd_active_unit"]
_boot_icon = "🦟" if _active_u_boot == UNIT_DENGUE else ("🛡️" if _active_u_boot == UNIT_SURVELAN else "🏛️")
_boot_title = (
    "DengueWatch // Unit Vektor"
    if _active_u_boot == UNIT_DENGUE
    else ("SurveillanceWatch // Unit Survelan & CDC" if _active_u_boot == UNIT_SURVELAN else HUB_BRAND_TITLE)
)
st._pkd_true_set_page_config(
    page_title=_boot_title,
    page_icon=_boot_icon,
    layout="wide",
    initial_sidebar_state="collapsed",
)
# Sekat panggilan st.set_page_config kedua apabila skrip modul anak dijalankan
st.set_page_config = lambda *args, **kwargs: None

# =========================================================
# CSS PENJAJARAN TENGAH HERO BANNER (HUB + DENGUE + SURVELAN)
# =========================================================
HERO_CENTER_ENFORCER_CSS = """
<style>
body .stApp [data-testid="stMarkdownContainer"] .pkd-hub-hero,
body .stApp [data-testid="stMarkdownContainer"] .lg-banner,
body .stApp [data-testid="stMarkdownContainer"] .lg-landing-stage,
.pkd-hub-hero, .lg-banner, .lg-landing-stage {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
}
body .stApp [data-testid="stMarkdownContainer"] .pkd-hub-eyebrow,
body .stApp [data-testid="stMarkdownContainer"] .lg-eyebrow,
.pkd-hub-eyebrow, .lg-eyebrow {
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    width: fit-content !important;
    margin-left: auto !important;
    margin-right: auto !important;
    text-align: center !important;
}
body .stApp [data-testid="stMarkdownContainer"] .pkd-hub-title,
body .stApp [data-testid="stMarkdownContainer"] .lg-hero-title,
body .stApp [data-testid="stMarkdownContainer"] h1.lg-hero-title,
.pkd-hub-title, .lg-hero-title {
    display: block !important;
    width: 100% !important;
    max-width: 100% !important;
    text-align: center !important;
    justify-content: center !important;
    margin-left: auto !important;
    margin-right: auto !important;
}
body .stApp [data-testid="stMarkdownContainer"] .pkd-hub-sub,
body .stApp [data-testid="stMarkdownContainer"] .lg-hero-sub,
body .stApp [data-testid="stMarkdownContainer"] p.lg-hero-sub,
.pkd-hub-sub, .lg-hero-sub {
    display: block !important;
    width: 100% !important;
    max-width: 900px !important;
    text-align: center !important;
    margin-left: auto !important;
    margin-right: auto !important;
}
body .stApp [data-testid="stMarkdownContainer"] .lg-pill-row,
.lg-pill-row {
    display: flex !important;
    flex-wrap: wrap !important;
    justify-content: center !important;
    align-items: center !important;
    width: 100% !important;
    margin-left: auto !important;
    margin-right: auto !important;
}
</style>
"""


# =========================================================
# KELAS FAIL MAYA & ENJIN KLASIFIKASI SKEMA 5-FAIL AUTOMATIK
# =========================================================
class VirtualUploadedFile(io.BytesIO):
    """Objek fail dalam memori yang serasi sepenuhnya dengan st.file_uploader (.name, .size, .getvalue, .read, .seek)."""

    def __init__(self, raw_bytes: bytes, file_name: str):
        super().__init__(raw_bytes)
        self.name = file_name
        self.size = len(raw_bytes)
        self._raw_bytes = raw_bytes

    def getvalue(self) -> bytes:
        return self._raw_bytes


def get_today_malaysia() -> pd.Timestamp:
    try:
        return pd.Timestamp.now(tz="Asia/Kuala_Lumpur").tz_localize(None).normalize()
    except Exception:
        return pd.Timestamp.today().normalize()


def fmt_date_short(dt) -> str:
    if pd.isna(dt):
        return "-"
    try:
        ts = pd.Timestamp(dt)
        return f"{ts.day:02d}/{ts.month:02d}/{ts.year}"
    except Exception:
        return str(dt)


def df_to_excel_safe_csv(df_in: pd.DataFrame) -> bytes:
    if df_in is None or df_in.empty:
        return "".encode("utf-8-sig")
    df_exp = df_in.copy()
    for col in df_exp.columns:
        if any(k in str(col).upper() for k in ["TKH", "TARIKH"]):
            df_exp[col] = df_exp[col].apply(
                lambda v: f'="{v}"' if isinstance(v, str) and re.match(r"^\d{1,2}/\d{1,2}/\d{4}$", v.strip()) else v
            )
    return df_exp.to_csv(index=False).encode("utf-8-sig")


def find_repo_dengue_history_files() -> list:
    """Mengimbas semua fail arkib sejarah Denggi (cth: data_sejarah.xlsx + data_sejarah_2026.csv) dalam folder repositori."""
    found_names = []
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
        for actual_fn in entries:
            if actual_fn.startswith("~$"):
                continue
            low = actual_fn.lower()
            if low.startswith("survelan_sejarah"):
                continue
            if (low.startswith("data_sejarah") or low.startswith("historical_data")) and low.endswith((".csv", ".xlsx", ".xls")):
                fp = os.path.join(d_path, actual_fn)
                rp = os.path.realpath(fp)
                if os.path.isfile(fp) and rp not in seen_real:
                    seen_real.add(rp)
                    found_names.append(actual_fn)
    return found_names


@st.cache_data(show_spinner=False)
def classify_pkd_file_bytes(raw_b: bytes, file_name: str) -> str:
    """
    Mengklasifikasikan mana-mana fail yang diseret masuk secara automatik kepada 5 slot rasmi PKD:
    1. 'dengue_edenggi' : Fail Harian / Sejarah e-Denggi (Unit Vektor)
    2. 'enotis'         : Fail ENOTIS / e-Notifikasi (Unit Survelan & CDC)
    3. 'local_cdc'      : Buku Kerja Operasi Dalaman CDC & Wabak PKC (.xlsx)
    4. 'lab_sentinel'   : Reten Sentinel Virologi Makmal SIMKA KK Cheras (.xlsx)
    5. 'clin_sentinel'  : Reten Sentinel Klinikal ILI & AGE 5 KK JKWPKL&P (.xlsx)
    """
    nm_up = str(file_name or "").strip().upper()

    def _inspect_df_for_dengue_or_enotis(df_probe):
        if df_probe is None or df_probe.empty:
            return None
        header_tokens = set(str(c).strip().upper() for c in df_probe.columns)
        for i in range(min(10, len(df_probe))):
            for v in df_probe.iloc[i].values:
                if pd.notna(v):
                    header_tokens.add(str(v).strip().upper())

        unique_dengue_markers = {
            "LOKALITI (ALAMAT SEMASA)",
            "WABAK STATUS",
            "WABAK NO",
            "TKH PTP AKTIVITI PERTAMA",
            "TKH SRT AKTIVITI PERTAMA",
            "TKH ULV AKTIVITI PERTAMA",
            "PIHAK PENTADBIR LOKALITI",
            "LATITUD (ISO)",
            "LNGITUD (ISO)",
            "KEMUDAHAN KESIHATAN(MAKLUMAT PEMBERITAHU)",
        }
        enotis_markers = {
            "TKH INPUT NOTIFIKASI",
            "TKH DAFTAR NOTIFIKASI",
            "NOTIFIKASI STATUS",
            "ALAMAT SEMASA/KEJADIAN",
            "KLASIFIKASI KEJADIAN",
            "CARA NOTIFIKASI",
            "LATITUDE (WGS)",
            "LONGITUDE (WGS)",
            "FOMEMA",
        }
        if header_tokens.intersection(unique_dengue_markers):
            return "dengue_edenggi"
        if header_tokens.intersection(enotis_markers):
            return "enotis"
        if "JENIS KES" in header_tokens and "TARIKH DAFTAR" in header_tokens and "DIAGNOSIS" not in header_tokens:
            return "dengue_edenggi"
        if "DIAGNOSIS" in header_tokens and ("NOTIFIKASI NO" in header_tokens or "TKH NOTIFIKASI" in header_tokens):
            return "enotis"
        return None

    if not nm_up.endswith(".CSV"):
        try:
            xls = pd.ExcelFile(io.BytesIO(raw_b))
            sh_up = [str(s).strip().upper() for s in xls.sheet_names]

            if any(s in sh_up for s in ["DATA LOKALITI WABAK", "MATRIKS PUNCA ISU", "TABULASI ISU DAN PENEMUAN LOKAL"]) or (
                "TABULASI" in nm_up and "SLIDE" in nm_up
            ):
                return "dengue_slide_archive"
            if any("KUALA LUMPUR" in s for s in sh_up) or ("ILI" in nm_up and "AGE" in nm_up):
                return "clin_sentinel"
            if any("LINELIST" in s and "AKTA" not in s for s in sh_up):
                if any("SENTINEL" in s for s in sh_up) or "SENTINEL" in nm_up:
                    return "lab_sentinel"
                ll_sh = next(orig for orig, up in zip(xls.sheet_names, sh_up) if "LINELIST" in up and "AKTA" not in up)
                df_ll = pd.read_excel(xls, sheet_name=ll_sh, nrows=5)
                ll_cols = " ".join(str(c).upper() for c in df_ll.columns)
                if any(k in ll_cols for k in ["SIMKA", "PEGAWAI PERSAMPELAN", "TARIKH PENGAMBILAN"]):
                    return "lab_sentinel"
            if any(s in sh_up for s in ["LAPORAN WABAK", "DB-NOTIFIKASI", "POA CDC", "FWBD", "ZOONOSIS", "VPD", "SURVELAN"]):
                return "local_cdc"

            df_head = pd.read_excel(xls, sheet_name=xls.sheet_names[0], nrows=15)
            res = _inspect_df_for_dengue_or_enotis(df_head)
            if res:
                return res
        except Exception:
            pass

    for enc in ["utf-8-sig", "utf-8", "cp1252", "latin1"]:
        try:
            df_csv = pd.read_csv(io.BytesIO(raw_b), encoding=enc, sep=None, engine="python", nrows=15)
            if df_csv is not None and len(df_csv.columns) > 1:
                res = _inspect_df_for_dengue_or_enotis(df_csv)
                if res:
                    return res
        except Exception:
            continue

    try:
        html_tbls = pd.read_html(io.BytesIO(raw_b))
        if html_tbls:
            res = _inspect_df_for_dengue_or_enotis(html_tbls[0].head(15))
            if res:
                return res
    except Exception:
        pass

    if any(k in nm_up for k in ["DENGGI", "DENGUE", "VEKTOR", "EDENG"]):
        return "dengue_edenggi"
    return "enotis"


# =========================================================
# PENGURUSAN VAULT FAIL, TUKAR UNIT & KONTEKS SESSION STATE
# =========================================================
def switch_active_unit(target_unit: str):
    """Menyimpan konteks kerja unit semasa dan memulihkan konteks unit sasaran tanpa perlanggaran kunci."""
    cur_unit = st.session_state.get("_pkd_active_unit", UNIT_HUB)
    ctx_store = st.session_state["_pkd_unit_contexts"]

    if cur_unit in (UNIT_DENGUE, UNIT_SURVELAN):
        saved = {}
        for k in SHARED_CONTEXT_KEYS:
            if k in st.session_state:
                saved[k] = st.session_state[k]
        ctx_store[cur_unit] = saved

    if cur_unit != target_unit:
        for k in SHARED_CONTEXT_KEYS:
            st.session_state.pop(k, None)
        st.session_state.pop("main_quick_search_lokaliti", None)

        if target_unit in (UNIT_DENGUE, UNIT_SURVELAN):
            restored = ctx_store.get(target_unit, {})
            for k, v in restored.items():
                st.session_state[k] = v

    if target_unit == UNIT_DENGUE:
        if st.session_state.get("active_workspace_view") not in DENGUE_VALID_VIEWS:
            st.session_state["active_workspace_view"] = "📋 Status Harian & Peta GPS"
    elif target_unit == UNIT_SURVELAN:
        if st.session_state.get("active_workspace_view") not in SURVELAN_VALID_VIEWS:
            st.session_state["active_workspace_view"] = "📋 Status Harian, Pipeline & Peta GPS"

    st.session_state["_pkd_active_unit"] = target_unit
    try:
        if target_unit == UNIT_HUB:
            st.query_params.clear()
        else:
            st.query_params["unit"] = target_unit
    except Exception:
        pass


def remove_vault_file(fname: str):
    st.session_state["pkd_file_vault"].pop(fname, None)
    for k_u in st.session_state["_pkd_prev_widget_names"]:
        st.session_state["_pkd_prev_widget_names"][k_u].discard(fname)
    st.session_state["_pkd_uploader_gen"] += 1


def clear_vault_for_scope(scope: str = "ALL"):
    vault = st.session_state["pkd_file_vault"]
    if scope == "ALL":
        vault.clear()
    elif scope == UNIT_DENGUE:
        for fn in [k for k, v in vault.items() if v["slot"] == "dengue_edenggi"]:
            vault.pop(fn, None)
    elif scope == UNIT_SURVELAN:
        for fn in [k for k, v in vault.items() if v["slot"] != "dengue_edenggi"]:
            vault.pop(fn, None)
    for k_u in st.session_state["_pkd_prev_widget_names"]:
        st.session_state["_pkd_prev_widget_names"][k_u] = set()
    st.session_state["_pkd_uploader_gen"] += 1


def sync_widget_uploads_into_vault(raw_files, widget_scope: str) -> list:
    """Menyegerakkan fail daripada mana-mana widget st.file_uploader ke dalam pkd_file_vault secara pintar."""
    files_list = (
        raw_files
        if isinstance(raw_files, list)
        else ([raw_files] if raw_files is not None else [])
    )
    vault = st.session_state["pkd_file_vault"]
    prev_map = st.session_state["_pkd_prev_widget_names"]
    last_unit = st.session_state.get("_pkd_last_rendered_unit")

    cur_names = {f.name for f in files_list if getattr(f, "name", None)}
    newly_added_slots = []

    if last_unit == widget_scope:
        removed_names = prev_map.get(widget_scope, set()) - cur_names
        for r_nm in removed_names:
            vault.pop(r_nm, None)

    for uf in files_list:
        raw_b = uf.getvalue()
        slot_k = classify_pkd_file_bytes(raw_b, uf.name)
        is_new = uf.name not in vault
        vault[uf.name] = {
            "bytes": raw_b,
            "slot": slot_k,
            "size_kb": round(len(raw_b) / 1024.0, 1),
        }
        if is_new:
            newly_added_slots.append(slot_k)

    prev_map[widget_scope] = cur_names
    return newly_added_slots


def get_virtual_files_for_unit(target_unit: str) -> list:
    vault = st.session_state["pkd_file_vault"]
    out = []
    for fn, meta in vault.items():
        if target_unit == UNIT_DENGUE and meta["slot"] == "dengue_edenggi":
            out.append(VirtualUploadedFile(meta["bytes"], fn))
        elif target_unit == UNIT_SURVELAN and meta["slot"] in {
            "enotis",
            "local_cdc",
            "lab_sentinel",
            "clin_sentinel",
        }:
            out.append(VirtualUploadedFile(meta["bytes"], fn))
    return out


def _pkd_vault_aware_file_uploader(label, *args, **kwargs):
    """Pemintas pintar st.file_uploader supaya fail daripada Command Hub terus aktif di dalam kedua-dua dashboard."""
    lbl_up = str(label or "").upper()
    active_u = st.session_state.get("_pkd_active_unit", UNIT_HUB)
    gen = st.session_state.get("_pkd_uploader_gen", 0)

    is_dengue_main = (active_u == UNIT_DENGUE) and ("E-DENGGI" in lbl_up)
    is_surv_main = (active_u == UNIT_SURVELAN) and ("ENOTIS" in lbl_up) and bool(kwargs.get("accept_multiple_files", False))
    is_surv_inline_sent = (active_u == UNIT_SURVELAN) and ("RETEN SENTINEL" in lbl_up) and ("ENOTIS" not in lbl_up)

    if is_dengue_main:
        kwargs.setdefault("key", f"pkd_dw_main_up_{gen}")
        raw_res = st._pkd_true_file_uploader(label, *args, **kwargs)
        sync_widget_uploads_into_vault(raw_res, UNIT_DENGUE)
        return get_virtual_files_for_unit(UNIT_DENGUE)

    if is_surv_main:
        kwargs.setdefault("key", f"pkd_sw_main_up_{gen}")
        raw_res = st._pkd_true_file_uploader(label, *args, **kwargs)
        sync_widget_uploads_into_vault(raw_res, UNIT_SURVELAN)
        return get_virtual_files_for_unit(UNIT_SURVELAN)

    if is_surv_inline_sent:
        raw_res = st._pkd_true_file_uploader(label, *args, **kwargs)
        if raw_res:
            for uf in (raw_res if isinstance(raw_res, list) else [raw_res]):
                rb = uf.getvalue()
                sk = classify_pkd_file_bytes(rb, uf.name)
                st.session_state["pkd_file_vault"][uf.name] = {
                    "bytes": rb,
                    "slot": sk,
                    "size_kb": round(len(rb) / 1024.0, 1),
                }
        return raw_res

    return st._pkd_true_file_uploader(label, *args, **kwargs)


# =========================================================
# RINGKASAN EKSEKUTIF MERENTAS UNIT (BILIK GERAKAN PKD & AKTA 342)
# =========================================================
def _read_tabular_flexible(raw_b: bytes, fname: str) -> pd.DataFrame:
    fn_l = fname.lower()
    df = None
    if not fn_l.endswith(".csv"):
        try:
            xls = pd.ExcelFile(io.BytesIO(raw_b))
            sheets = [pd.read_excel(xls, sheet_name=s) for s in xls.sheet_names]
            sheets = [s for s in sheets if s is not None and not s.empty]
            df = pd.concat(sheets, ignore_index=True) if len(sheets) > 1 else (sheets[0] if sheets else None)
        except Exception:
            df = None
    if df is None:
        for enc in ["utf-8-sig", "utf-8", "cp1252", "latin1"]:
            try:
                tmp = pd.read_csv(io.BytesIO(raw_b), encoding=enc, sep=None, engine="python")
                if tmp is not None and len(tmp.columns) > 1:
                    df = tmp
                    break
            except Exception:
                continue
    if df is None:
        try:
            tbls = pd.read_html(io.BytesIO(raw_b))
            if tbls:
                df = tbls[0]
        except Exception:
            pass
    if df is None or df.empty:
        return pd.DataFrame()
    df.columns = [str(c).strip() for c in df.columns]
    if "Tarikh Daftar" not in df.columns and "Diagnosis" not in df.columns:
        for i in range(min(10, len(df))):
            r_vals = [str(v).strip() for v in df.iloc[i].values]
            if "Tarikh Daftar" in r_vals or "Lokaliti (Alamat Semasa)" in r_vals or "Diagnosis" in r_vals:
                df.columns = r_vals
                df = df.iloc[i + 1 :].reset_index(drop=True)
                break
    return df


def _classify_sector_quick(j_val, f_val) -> str:
    j = str(j_val or "").upper()
    f = str(f_val or "").upper()
    if "SWASTA" in j or "PRIVATE" in j or "GP" in j:
        return "SWASTA"
    if any(k in j for k in ["KERAJAAN", "KESIHATAN", "AWAM", "UNIVERSITI", "DBKL"]) or any(
        k in f for k in ["HOSPITAL AMPANG", "HUKM", "HCTM", "HKL", "HOSPITAL KUALA LUMPUR", "KLINIK KESIHATAN", "PKD"]
    ):
        return "AWAM"
    if any(k in f for k in ["KLINIK", "POLIKLINIK", "MEDICAL", "PUSAT PERUBATAN", "GLENEAGLES", "PANTAI", "SUNWAY"]):
        return "SWASTA"
    return "LAIN-LAIN"


@st.cache_data(show_spinner=False)
def compute_hub_bilik_gerakan_summary(vault_items_tuple: tuple):
    """Mengekstrak metrik pratonton pantas & Audit Bersepadu Seksyen 10(2) Akta 342 merentas Vektor + Survelan."""
    dw_info = {"ready": False, "n_files": 0, "n_rows": 0, "ref_date": "-", "n_active_wabak": 0, "n_crit": 0, "n_late": 0}
    sw_info = {
        "ready": False,
        "n_slots": 0,
        "n_enotis_rows": 0,
        "n_wabak_yr": 0,
        "n_active_wabak": 0,
        "n_pending_lap": 0,
        "n_sent_swabs": 0,
        "has_clin_sent": False,
        "ref_date": "-",
        "n_late": 0,
    }

    dw_dfs = []
    enotis_dfs = []
    local_ob_dfs = []
    slots_seen = set()

    for fname, slot_k, raw_b in vault_items_tuple:
        slots_seen.add(slot_k)
        if slot_k == "dengue_edenggi":
            dw_info["n_files"] += 1
            df_d = _read_tabular_flexible(raw_b, fname)
            if not df_d.empty:
                dw_dfs.append(df_d)
        elif slot_k == "enotis":
            df_e = _read_tabular_flexible(raw_b, fname)
            if not df_e.empty:
                enotis_dfs.append(df_e)
        elif slot_k == "local_cdc":
            try:
                xls = pd.ExcelFile(io.BytesIO(raw_b))
                if "LAPORAN WABAK" in xls.sheet_names:
                    df_lw = pd.read_excel(xls, sheet_name="LAPORAN WABAK", skiprows=5)
                    df_lw.columns = [str(c).strip() for c in df_lw.columns]
                    if "NO RUJUKAN WABAK" in df_lw.columns:
                        df_lw = df_lw[df_lw["NO RUJUKAN WABAK"].notna()].copy()
                        df_lw = df_lw[~df_lw["NO RUJUKAN WABAK"].astype(str).str.upper().str.contains("NO RUJUKAN|MINGGU EPID|BIL WABAK")].copy()
                        local_ob_dfs.append(df_lw)
            except Exception:
                pass
        elif slot_k == "lab_sentinel":
            try:
                xls = pd.ExcelFile(io.BytesIO(raw_b))
                ll_sh = next((s for s in xls.sheet_names if "LINELIST" in str(s).upper()), None)
                if ll_sh:
                    df_sl = pd.read_excel(xls, sheet_name=ll_sh)
                    nm_c = next((c for c in df_sl.columns if "NAMA" in str(c).upper()), None)
                    if nm_c:
                        sw_info["n_sent_swabs"] += int(df_sl[nm_c].notna().sum())
            except Exception:
                pass
        elif slot_k == "clin_sentinel":
            sw_info["has_clin_sent"] = True

    sw_info["n_slots"] = len(slots_seen.intersection({"enotis", "local_cdc", "lab_sentinel", "clin_sentinel"}))
    sw_info["ready"] = sw_info["n_slots"] > 0

    invalid_facs = {"TIDAK DINYATAKAN", "DALAM SEMAKAN", "-", "NAN", "NONE", "", "LAIN-LAIN"}
    dw_late_map = {}
    sw_late_map = {}

    if dw_dfs:
        df_dw = pd.concat(dw_dfs, ignore_index=True)
        if "Notifikasi No" in df_dw.columns:
            df_dw = df_dw.drop_duplicates(subset=["Notifikasi No"], keep="last")
        dw_info["ready"] = True
        dw_info["n_rows"] = int(len(df_dw))

        for dc in ["Tarikh Daftar", "Tkh Notifikasi", "Tarikh Diagnosis"]:
            if dc in df_dw.columns:
                df_dw[dc] = pd.to_datetime(df_dw[dc], dayfirst=True, errors="coerce")

        anch_cands = [df_dw[c].max() for c in ["Tarikh Daftar", "Tkh Notifikasi"] if c in df_dw.columns and df_dw[c].notna().any()]
        if anch_cands:
            anch_dw = max(anch_cands).normalize()
            dw_info["ref_date"] = fmt_date_short(anch_dw)
            target_yr_dw = int(anch_dw.year)
        else:
            target_yr_dw = get_today_malaysia().year

        if {"Jenis Kes", "Wabak No", "Wabak Status"}.issubset(df_dw.columns):
            df_wa = df_dw[
                (df_dw["Jenis Kes"].astype(str).str.strip().str.upper() == "WABAK")
                & pd.to_numeric(df_dw["Wabak No"], errors="coerce").notna()
                & (~df_dw["Wabak Status"].astype(str).str.contains("Tamat", case=False, na=False))
            ]
            dw_info["n_active_wabak"] = int(pd.to_numeric(df_wa["Wabak No"], errors="coerce").nunique())
            df_cr = df_wa[df_wa["Wabak Status"].astype(str).str.contains("Hotspot|Tak Terkawal", case=False, na=False)]
            dw_info["n_crit"] = int(pd.to_numeric(df_cr["Wabak No"], errors="coerce").nunique())

        fac_c = "Kemudahan Kesihatan(Maklumat Pemberitahu)"
        jfac_c = "Jenis Kemudahan Kesihatan(Maklumat Pemberitahu)"
        if {"Tkh Notifikasi", "Tarikh Diagnosis", fac_c}.issubset(df_dw.columns):
            sub_d = df_dw[
                df_dw["Tkh Notifikasi"].notna()
                & df_dw["Tarikh Diagnosis"].notna()
                & (df_dw["Tarikh Diagnosis"].dt.year == target_yr_dw)
            ].copy()
            sub_d["_delay"] = (sub_d["Tkh Notifikasi"].dt.normalize() - sub_d["Tarikh Diagnosis"].dt.normalize()).dt.days
            late_d = sub_d[sub_d["_delay"] > 1].copy()
            dw_info["n_late"] = int(len(late_d))
            for _, r in late_d.iterrows():
                fn_clean = re.sub(r"\s+", " ", str(r.get(fac_c, "")).strip())
                fn_up = fn_clean.upper()
                if not fn_up or fn_up in invalid_facs:
                    continue
                rec = dw_late_map.setdefault(
                    fn_up,
                    {
                        "display": fn_clean,
                        "sector": _classify_sector_quick(r.get(jfac_c, ""), fn_clean),
                        "dw_late": 0,
                        "dw_max": 0,
                    },
                )
                rec["dw_late"] += 1
                rec["dw_max"] = max(rec["dw_max"], int(r["_delay"]))

    if enotis_dfs:
        df_en = pd.concat(enotis_dfs, ignore_index=True)
        n_col = "Notifikasi no" if "Notifikasi no" in df_en.columns else ("Notifikasi No" if "Notifikasi No" in df_en.columns else None)
        if n_col:
            df_en = df_en.drop_duplicates(subset=[n_col], keep="last")
        sw_info["n_enotis_rows"] = int(len(df_en))

        for dc in ["Tkh Input Notifikasi", "Tkh Notifikasi", "Tarikh Diagnosis"]:
            if dc in df_en.columns:
                df_en[dc] = pd.to_datetime(df_en[dc], dayfirst=True, errors="coerce")

        anch_e = [df_en[c].max() for c in ["Tkh Input Notifikasi", "Tkh Notifikasi"] if c in df_en.columns and df_en[c].notna().any()]
        if anch_e:
            anch_sw = max(anch_e).normalize()
            sw_info["ref_date"] = fmt_date_short(anch_sw)
            target_yr_sw = int(anch_sw.year)
        else:
            target_yr_sw = get_today_malaysia().year

        if {"Diagnosis", "Tkh Notifikasi", "Tarikh Diagnosis", "Kemudahan Kesihatan"}.issubset(df_en.columns):
            sub_e = df_en[
                df_en["Tkh Notifikasi"].notna()
                & df_en["Tarikh Diagnosis"].notna()
                & (df_en["Tarikh Diagnosis"].dt.year == target_yr_sw)
                & (df_en["Tkh Notifikasi"].dt.year == target_yr_sw)
            ].copy()
            sub_e["_diag_up"] = sub_e["Diagnosis"].astype(str).str.strip().str.upper()
            sub_e = sub_e[
                sub_e["_diag_up"].isin(STATUTORY_24H_CDC_SET)
                | sub_e["_diag_up"].str.contains("KERACUNAN|TYPHOID|MEASLES|PERTUSSIS|DIPHTHERIA|HFMD|COVID|CHOLERA|MPOX", na=False)
            ].copy()
            sub_e["_delay"] = (sub_e["Tkh Notifikasi"].dt.normalize() - sub_e["Tarikh Diagnosis"].dt.normalize()).dt.days
            late_e = sub_e[sub_e["_delay"] > 1].copy()
            sw_info["n_late"] = int(len(late_e))
            for _, r in late_e.iterrows():
                fn_clean = re.sub(r"\s+", " ", str(r.get("Kemudahan Kesihatan", "")).strip())
                fn_up = fn_clean.upper()
                if not fn_up or fn_up in invalid_facs:
                    continue
                rec = sw_late_map.setdefault(
                    fn_up,
                    {
                        "display": fn_clean,
                        "sector": _classify_sector_quick(r.get("Jenis (Kemudahan Kesihatan)", ""), fn_clean),
                        "sw_late": 0,
                        "sw_max": 0,
                        "dis_set": set(),
                    },
                )
                rec["sw_late"] += 1
                rec["sw_max"] = max(rec["sw_max"], int(r["_delay"]))
                rec["dis_set"].add(str(r["_diag_up"]))

    if local_ob_dfs:
        df_ob = pd.concat(local_ob_dfs, ignore_index=True).drop_duplicates(subset=["NO RUJUKAN WABAK"], keep="last")
        sw_info["n_wabak_yr"] = int(len(df_ob))
        if df_ob.shape[1] > 23:
            st_wbk = df_ob.iloc[:, 23].fillna("").astype(str).str.upper()
            sw_info["n_active_wabak"] = int(st_wbk.str.contains("AKTIF").sum())
        if df_ob.shape[1] > 20:
            st_lap = df_ob.iloc[:, 20].fillna("BELUM").astype(str).str.upper()
            sw_info["n_pending_lap"] = int((~st_lap.str.contains("SELESAI")).sum())

    all_fac_keys = set(dw_late_map.keys()).union(set(sw_late_map.keys()))
    cross_rows = []
    for fk in all_fac_keys:
        d_rec = dw_late_map.get(fk, {})
        s_rec = sw_late_map.get(fk, {})
        dw_c = int(d_rec.get("dw_late", 0))
        sw_c = int(s_rec.get("sw_late", 0))
        tot_c = dw_c + sw_c
        max_d = max(int(d_rec.get("dw_max", 0)), int(s_rec.get("sw_max", 0)))
        disp_nm = d_rec.get("display") or s_rec.get("display") or fk
        sec_nm = d_rec.get("sector") or s_rec.get("sector") or "LAIN-LAIN"

        dis_parts = []
        if dw_c > 0:
            dis_parts.append(f"DENGGI ({dw_c})")
        if sw_c > 0:
            top_cdc = ", ".join(sorted(list(s_rec.get("dis_set", set())))[:3])
            dis_parts.append(f"{top_cdc} ({sw_c})")

        if dw_c > 0 and sw_c > 0:
            kat_off = "PESALAH MERENTAS UNIT (VEKTOR + CDC)"
            tindakan = "Kompaun / Siasatan Bersepadu Sek. 10(2) Akta 342"
            rk = 0
        elif tot_c >= 2:
            kat_off = "PESALAH BERULANG (≥2 KES)"
            tindakan = "Surat Teguran Rasmi PKD & Lawatan Audit"
            rk = 1
        else:
            kat_off = "KESALAHAN PERTAMA"
            tindakan = "Notis Peringatan Pematuhan ≤24 Jam"
            rk = 2

        cross_rows.append({
            "Fasiliti Pemberitahu": disp_nm,
            "Sektor": sec_nm,
            "Lewat Denggi (>24j)": dw_c,
            "Lewat CDC/Survelan (>24j)": sw_c,
            "Jumlah Lewat": tot_c,
            "Maks Lengah (Hari)": max_d,
            "Penyakit Terlibat": " + ".join(dis_parts),
            "Status Akta 342": kat_off,
            "Cadangan Tindakan PKD": tindakan,
            "_rk": rk,
        })

    df_cross = (
        pd.DataFrame(cross_rows)
        .sort_values(by=["_rk", "Jumlah Lewat", "Maks Lengah (Hari)"], ascending=[True, False, False])
        .drop(columns=["_rk"])
        .reset_index(drop=True)
        if cross_rows
        else pd.DataFrame()
    )
    return dw_info, sw_info, df_cross




# =========================================================
# ENJIN NATIVE DENGUEWATCH: KALENDAR EPID KKM, ARKIB MULTI-FAIL & KELUK ALERT/EPID DAERAH
# =========================================================
def _pkd_excel_round_int(val: float) -> int:
    """Pembundaran tepat mengikut fungsi Microsoft Excel =ROUND(x, 0) (round half-up untuk angka positif)."""
    if pd.isna(val):
        return 0
    return int(np.floor(float(val) + 0.5))


def _pkd_kkm_epi_year_week(dt_series: pd.Series):
    """Mengira Tahun Epid & Minggu Epid (Ahad–Sabtu) mengikut kalendar rasmi KKM / CDC MMWR."""
    s = pd.to_datetime(dt_series, errors="coerce").dt.normalize()
    offset_from_sun = (s.dt.dayofweek + 1) % 7
    week_sunday = s - pd.to_timedelta(offset_from_sun, unit="D")
    week_wednesday = week_sunday + pd.Timedelta(days=3)
    epi_year = week_wednesday.dt.year

    valid_yr = epi_year.dropna().astype(int)
    jan4_full = pd.Series(pd.NaT, index=s.index, dtype="datetime64[ns]")
    if not valid_yr.empty:
        jan4_full.loc[valid_yr.index] = pd.to_datetime(valid_yr.astype(str) + "-01-04")
    off_jan4 = (jan4_full.dt.dayofweek + 1) % 7
    wk1_sunday = jan4_full - pd.to_timedelta(off_jan4, unit="D")
    epi_week = ((week_sunday - wk1_sunday).dt.days // 7) + 1
    return epi_year, epi_week


def _pkd_get_edenggi_anchor_date(df: pd.DataFrame, fallback_today: pd.Timestamp) -> pd.Timestamp:
    candidates = []
    for col in ["Tarikh Daftar", "Tkh Notifikasi"]:
        if col in df.columns and df[col].notna().any():
            candidates.append(pd.to_datetime(df[col], errors="coerce").max().normalize())
    return max(candidates) if candidates else fallback_today


def _pkd_clean_edenggi_sheet(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.copy()
    df.columns = df.columns.astype(str).str.replace(r"\s+", " ", regex=True).str.strip()

    known_hdrs = {"TARIKH DAFTAR", "LOKALITI (ALAMAT SEMASA)", "TKH NOTIFIKASI", "JENIS KES", "WABAK NO"}
    cur_up = {str(c).upper() for c in df.columns}
    if len(cur_up.intersection(known_hdrs)) < 2:
        for i in range(min(15, len(df))):
            row_vals = [re.sub(r"\s+", " ", str(v)).strip() for v in df.iloc[i].values]
            row_up = {v.upper() for v in row_vals}
            if len(row_up.intersection(known_hdrs)) >= 2:
                df.columns = row_vals
                df = df.iloc[i + 1 :].reset_index(drop=True)
                break

    alias_map = {
        "TKH DAFTAR": "Tarikh Daftar",
        "TARIKH PENDAFTARAN": "Tarikh Daftar",
        "TARIKH NOTIFIKASI": "Tkh Notifikasi",
        "TKH ONSET": "Tarikh Onset",
        "LOKALITI": "Lokaliti (Alamat Semasa)",
        "NAMA LOKALITI": "Lokaliti (Alamat Semasa)",
        "NO WABAK": "Wabak No",
        "NO. WABAK": "Wabak No",
        "STATUS WABAK": "Wabak Status",
        "NO NOTIFIKASI": "Notifikasi No",
        "NO. NOTIFIKASI": "Notifikasi No",
        "NOTIFIKASI NO": "Notifikasi No",
        "NO KES": "Kes No",
        "NO. KES": "Kes No",
        "KES NO": "Kes No",
        "EPID TAHUN": "Epid Tahun (Tkh Daftar)",
        "TAHUN EPID": "Epid Tahun (Tkh Daftar)",
        "EPID MINGGU": "Epid Minggu (Tkh Daftar)",
        "MINGGU EPID": "Epid Minggu (Tkh Daftar)",
    }
    existing_cols = set(df.columns)
    rename_dict = {}
    for col in df.columns:
        c_up = str(col).strip().upper()
        if c_up in alias_map and alias_map[c_up] not in existing_cols:
            rename_dict[col] = alias_map[c_up]
            existing_cols.add(alias_map[c_up])
    if rename_dict:
        df = df.rename(columns=rename_dict)

    return df.dropna(how="all").reset_index(drop=True)


@st.cache_data(show_spinner=False)
def pkd_dw_read_raw_bytes(raw_bytes: bytes, file_name: str, _v: str = "v6_native_kkm_epiweek") -> pd.DataFrame:
    """Membaca fail Excel (.xlsx, .xls — termasuk berbilang helaian tahun) dan CSV e-Denggi secara automatik."""
    fname_low = str(file_name).lower()
    df = None

    def try_read_csv(data_bytes):
        for enc in ["utf-8-sig", "utf-8", "cp1252", "latin1"]:
            try:
                temp_df = pd.read_csv(io.BytesIO(data_bytes), encoding=enc, sep=None, engine="python")
                if temp_df is not None and len(temp_df.columns) > 1:
                    return _pkd_clean_edenggi_sheet(temp_df)
            except Exception:
                continue
        return None

    if fname_low.endswith(".csv"):
        df = try_read_csv(raw_bytes)
        if df is None or df.empty:
            raise ValueError("Fail CSV tidak dapat dibaca. Sila pastikan format lajur adalah sah.")
    else:
        try:
            xls = pd.ExcelFile(io.BytesIO(raw_bytes))
            sheet_dfs = []
            req_markers = {"Tarikh Daftar", "Lokaliti (Alamat Semasa)", "Tkh Notifikasi", "Wabak No", "Jenis Kes"}
            for sh in xls.sheet_names:
                raw_sh = pd.read_excel(xls, sheet_name=sh)
                clean_sh = _pkd_clean_edenggi_sheet(raw_sh)
                if not clean_sh.empty and len(set(clean_sh.columns).intersection(req_markers)) >= 2:
                    sheet_dfs.append(clean_sh)
            if sheet_dfs:
                df = pd.concat(sheet_dfs, ignore_index=True) if len(sheet_dfs) > 1 else sheet_dfs[0]
            elif xls.sheet_names:
                df = _pkd_clean_edenggi_sheet(pd.read_excel(xls, sheet_name=xls.sheet_names[0]))
        except Exception:
            df = try_read_csv(raw_bytes)
            if df is None:
                html_tables = pd.read_html(io.BytesIO(raw_bytes))
                if html_tables:
                    df = _pkd_clean_edenggi_sheet(html_tables[0])

    if df is None or df.empty:
        raise ValueError("Fail kosong atau tidak mengandungi data.")

    if "Wabak No" in df.columns:
        raw_wno = df["Wabak No"]
        num_wno = pd.to_numeric(raw_wno, errors="coerce")
        mask_nonnum = (
            raw_wno.notna()
            & num_wno.isna()
            & (~raw_wno.astype(str).str.strip().str.upper().isin(["", "NAN", "NONE", "-", "TIADA", "0"]))
        )
        if mask_nonnum.any():
            extracted = raw_wno[mask_nonnum].astype(str).str.replace(r"[^0-9]", "", regex=True)
            num_wno.loc[mask_nonnum] = pd.to_numeric(extracted, errors="coerce")
        df["Wabak No"] = num_wno

    for col in [
        "Jenis Kes",
        "Wabak Status",
        "Lokaliti (Alamat Semasa)",
        "Pihak Pentadbir Lokaliti",
        "Kemudahan Kesihatan(Maklumat Pemberitahu)",
        "Jenis Kemudahan Kesihatan(Maklumat Pemberitahu)",
    ]:
        if col in df.columns:
            s_col = df[col].where(df[col].notna(), pd.NA)
            s_col = s_col.astype(str).str.replace(r"\s+", " ", regex=True).str.strip()
            s_col = s_col.replace({"nan": pd.NA, "None": pd.NA, "NaT": pd.NA, "<NA>": pd.NA, "": pd.NA})
            df[col] = s_col

    if "Jenis Kes" in df.columns:
        jk_up = df["Jenis Kes"].astype(str).str.upper().str.strip()
        df.loc[jk_up == "WABAK", "Jenis Kes"] = "Wabak"
        df.loc[jk_up.isin(["SATU KES", "SPORADIK", "SINGLE", "KES TUNGGAL"]), "Jenis Kes"] = "Satu Kes"
        if "Wabak No" in df.columns:
            df.loc[df["Jenis Kes"].isna() & df["Wabak No"].notna(), "Jenis Kes"] = "Wabak"
            df.loc[df["Jenis Kes"].isna() & df["Wabak No"].isna(), "Jenis Kes"] = "Satu Kes"

    if "Lokaliti (Alamat Semasa)" in df.columns:
        df["Lokaliti (Alamat Semasa)"] = df["Lokaliti (Alamat Semasa)"].where(
            df["Lokaliti (Alamat Semasa)"].isna(),
            df["Lokaliti (Alamat Semasa)"].astype(str).str.upper().str.strip(),
        )

    date_cols = [
        "Tarikh Daftar",
        "Tarikh Onset",
        "Tkh Notifikasi",
        "Tkh Input Notifikasi",
        "Tarikh Diagnosis",
        "Tarikh Siasatan Kes",
        "Tkh PTP Aktiviti Pertama",
        "Tkh SRT Aktiviti Pertama",
        "Tkh ULV Aktiviti Pertama",
    ]
    for date_col in date_cols:
        if date_col in df.columns and not pd.api.types.is_datetime64_any_dtype(df[date_col]):
            try:
                df[date_col] = pd.to_datetime(df[date_col], format="mixed", dayfirst=True, errors="coerce")
            except Exception:
                df[date_col] = pd.to_datetime(df[date_col], dayfirst=True, errors="coerce")

    if "Tarikh Daftar" not in df.columns and "Tkh Notifikasi" in df.columns:
        df["Tarikh Daftar"] = df["Tkh Notifikasi"]
    elif "Tarikh Daftar" in df.columns and "Tkh Notifikasi" in df.columns:
        df["Tarikh Daftar"] = df["Tarikh Daftar"].fillna(df["Tkh Notifikasi"])

    if "Tarikh Daftar" in df.columns:
        _kkm_yr_fb, _kkm_me_fb = _pkd_kkm_epi_year_week(df["Tarikh Daftar"])
        if "Epid Tahun (Tkh Daftar)" not in df.columns:
            df["Epid Tahun (Tkh Daftar)"] = _kkm_yr_fb
        else:
            df["Epid Tahun (Tkh Daftar)"] = pd.to_numeric(
                df["Epid Tahun (Tkh Daftar)"], errors="coerce"
            ).fillna(_kkm_yr_fb)

        if "Epid Minggu (Tkh Daftar)" not in df.columns:
            df["Epid Minggu (Tkh Daftar)"] = _kkm_me_fb
        else:
            _raw_em = pd.to_numeric(df["Epid Minggu (Tkh Daftar)"], errors="coerce")
            _raw_em = _raw_em.where(_raw_em.between(1, 53), np.nan)
            df["Epid Minggu (Tkh Daftar)"] = _raw_em.fillna(_kkm_me_fb)

    if "Wabak Status" in df.columns and "Jenis Kes" in df.columns:
        df.loc[(df["Jenis Kes"] == "Wabak") & df["Wabak Status"].isna(), "Wabak Status"] = "Wabak Tamat"
    elif "Wabak Status" not in df.columns and "Jenis Kes" in df.columns:
        df["Wabak Status"] = np.where(df["Jenis Kes"] == "Wabak", "Wabak Tamat", pd.NA)

    return df


def pkd_dw_merge_datasets(df_hist, df_current):
    """Menggabungkan data sejarah multi-tahun dengan data tahun semasa secara selamat tanpa menggugurkan baris NaN."""
    if df_hist is None and df_current is None:
        return None
    if df_hist is None:
        return df_current.copy()
    if df_current is None:
        return df_hist.copy()

    combined = pd.concat([df_hist, df_current], ignore_index=True)

    def _dedup_non_null_id(df_in, id_col):
        s_raw = df_in[id_col]
        valid_mask = s_raw.notna()
        s_clean = s_raw[valid_mask].astype(str).str.strip().str.replace(r"\.0$", "", regex=True)
        valid_mask = valid_mask & (~s_clean.str.upper().isin(["", "NAN", "NONE", "NAT", "<NA>", "-"]))
        if not valid_mask.any():
            return df_in, False
        df_valid = df_in.loc[valid_mask].copy()
        df_valid["_dedup_id"] = s_clean.loc[df_valid.index]
        df_valid = df_valid.drop_duplicates(subset=["_dedup_id"], keep="last").drop(columns=["_dedup_id"])
        df_missing = df_in.loc[~valid_mask].copy()
        dedup_fb = [c for c in ["Lokaliti (Alamat Semasa)", "Tarikh Daftar", "No Rumah", "Wabak No"] if c in df_missing.columns]
        if dedup_fb and not df_missing.empty:
            df_missing = df_missing.drop_duplicates(subset=dedup_fb, keep="last")
        out = pd.concat([df_missing, df_valid], ignore_index=False).sort_index().reset_index(drop=True)
        return out, True

    if "Notifikasi No" in combined.columns and combined["Notifikasi No"].notna().any():
        combined, ok = _dedup_non_null_id(combined, "Notifikasi No")
        if ok:
            return combined
    if "Kes No" in combined.columns and combined["Kes No"].notna().any():
        combined, ok = _dedup_non_null_id(combined, "Kes No")
        if ok:
            return combined

    dedup_cols = [c for c in ["Lokaliti (Alamat Semasa)", "Tarikh Daftar", "No Rumah", "Wabak No"] if c in combined.columns]
    if dedup_cols:
        combined = combined.drop_duplicates(subset=dedup_cols, keep="last")
    return combined.reset_index(drop=True)


@st.cache_data(show_spinner=False)
def _pkd_load_hist_file_by_sig(fpath: str, mtime: float, fsize: int):
    with open(fpath, "rb") as f:
        raw_b = f.read()
    return pkd_dw_read_raw_bytes(raw_b, os.path.basename(fpath))


@st.cache_data(show_spinner="Memuatkan & menyatukan pangkalan data sejarah multi-tahun...")
def _pkd_load_merged_hist_archives(files_sig_tuple: tuple):
    parsed_parts = []
    for full_p, disp_nm, mt, sz in files_sig_tuple:
        df_part = _pkd_load_hist_file_by_sig(full_p, mt, sz)
        if df_part is not None and not df_part.empty:
            anch = _pkd_get_edenggi_anchor_date(df_part, pd.Timestamp("1970-01-01"))
            parsed_parts.append((anch, disp_nm, df_part))
    if not parsed_parts:
        return None, None
    parsed_parts.sort(key=lambda x: x[0])
    df_merged_hist = None
    names = []
    for _, disp_nm, df_part in parsed_parts:
        df_merged_hist = pkd_dw_merge_datasets(df_merged_hist, df_part)
        names.append(disp_nm)
    label_str = " + ".join(names) if len(names) <= 3 else f"{names[0]} + ... ({len(names)} fail arkib)"
    return df_merged_hist, label_str


def pkd_dw_load_historical_data():
    """Mengimbas & menyatukan semua fail arkib data_sejarah* / historical_data* (cth: data_sejarah.xlsx + data_sejarah_2026.csv)."""
    found = []
    seen_real = set()
    base_dirs = [os.getcwd()]
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in base_dirs:
            base_dirs.append(script_dir)
    except Exception:
        pass

    for d_path in base_dirs:
        try:
            entries = sorted(os.listdir(d_path))
        except Exception:
            continue
        for actual_fn in entries:
            if actual_fn.startswith("~$"):
                continue
            low_fn = actual_fn.lower()
            if low_fn.startswith("survelan_sejarah"):
                continue
            if (low_fn.startswith("data_sejarah") or low_fn.startswith("historical_data")) and low_fn.endswith((".csv", ".xlsx", ".xls")):
                full_p = os.path.join(d_path, actual_fn)
                real_p = os.path.realpath(full_p)
                if os.path.isfile(full_p) and real_p not in seen_real:
                    seen_real.add(real_p)
                    st_info = os.stat(full_p)
                    found.append((full_p, actual_fn, st_info.st_mtime, st_info.st_size))

    if not found:
        return None, None
    return _pkd_load_merged_hist_archives(tuple(found))


def compute_district_epid_thresholds(df: pd.DataFrame, active_rep_ts: pd.Timestamp, baseline_me_mode: str = "ALL_ACTUAL"):
    """
    Membina matriks kes mingguan ME 1–53 merentas tahun sejarah & tahun semasa serta mengira
    Garisan Purata (Mean), Median, Garisan Amaran (Alert = Mean + 1 SD), dan Garisan Wabak (Epid = Mean + 2 SD)
    berdasarkan baseline 5 tahun lengkap terdahulu (cth: 2021–2025 bagi 2026; automatik 2022–2026 bagi 2027).
    """
    rep_ts = pd.Timestamp(active_rep_ts).normalize()
    if df is None or df.empty:
        return None

    df_w = df.copy()
    calc_yr, calc_me = (
        _pkd_kkm_epi_year_week(df_w["Tarikh Daftar"])
        if "Tarikh Daftar" in df_w.columns
        else (pd.Series(dtype=float), pd.Series(dtype=float))
    )

    if "Epid Tahun (Tkh Daftar)" in df_w.columns:
        ep_yr = pd.to_numeric(df_w["Epid Tahun (Tkh Daftar)"], errors="coerce").fillna(calc_yr)
    else:
        ep_yr = calc_yr

    if "Epid Minggu (Tkh Daftar)" in df_w.columns:
        raw_me = pd.to_numeric(df_w["Epid Minggu (Tkh Daftar)"], errors="coerce")
        raw_me = raw_me.where(raw_me.between(1, 53), np.nan)
        ep_me = raw_me.fillna(calc_me)
    else:
        ep_me = calc_me

    df_w["_ep_yr"] = ep_yr
    df_w["_ep_me"] = ep_me

    rep_ep_yr_ser, rep_ep_me_ser = _pkd_kkm_epi_year_week(pd.Series([rep_ts]))
    rep_kkm_yr = int(rep_ep_yr_ser.iloc[0]) if pd.notna(rep_ep_yr_ser.iloc[0]) else int(rep_ts.year)
    rep_kkm_me = int(rep_ep_me_ser.iloc[0]) if pd.notna(rep_ep_me_ser.iloc[0]) else 1

    if "Tarikh Daftar" in df_w.columns:
        td_norm = pd.to_datetime(df_w["Tarikh Daftar"], errors="coerce").dt.normalize()
        keep_mask = (td_norm.notna() & (td_norm <= rep_ts)) | (td_norm.isna() & (df_w["_ep_yr"] < rep_ts.year))
        df_upto = df_w[keep_mask].copy()
    else:
        df_upto = df_w.copy()

    df_upto = df_upto.dropna(subset=["_ep_yr", "_ep_me"]).copy()
    if df_upto.empty:
        return None

    df_upto["_ep_yr"] = df_upto["_ep_yr"].astype(int)
    df_upto["_ep_me"] = df_upto["_ep_me"].astype(int).clip(1, 53)

    avail_yrs = sorted(df_upto["_ep_yr"].unique().tolist())
    curr_yr = (
        int(rep_ts.year)
        if int(rep_ts.year) in avail_yrs
        else (rep_kkm_yr if rep_kkm_yr in avail_yrs else avail_yrs[-1])
    )

    prior_yrs = [y for y in avail_yrs if y < curr_yr]
    rolling_5 = [y for y in prior_yrs if (curr_yr - 5) <= y <= (curr_yr - 1)]
    baseline_yrs = rolling_5 if len(rolling_5) >= 1 else prior_yrs[-5:]

    me_index = list(range(1, 54))
    grp_counts = df_upto.groupby(["_ep_yr", "_ep_me"]).size().to_dict()

    matrix_dict = {"ME": me_index}
    for y in avail_yrs:
        col_vals = []
        if y < curr_yr:
            for m in me_index:
                cnt = int(grp_counts.get((y, m), 0))
                if m <= 52:
                    col_vals.append(float(cnt))
                else:
                    col_vals.append(float(cnt) if cnt > 0 else np.nan)
        else:
            curr_mes_present = [m for (yy, m), c in grp_counts.items() if yy == curr_yr and c > 0]
            max_me_curr = max(curr_mes_present) if curr_mes_present else 1
            for m in me_index:
                if m <= max_me_curr:
                    col_vals.append(float(grp_counts.get((y, m), 0)))
                else:
                    col_vals.append(np.nan)
        matrix_dict[y] = col_vals

    df_matrix = pd.DataFrame(matrix_dict)

    curr_col_ser = df_matrix[curr_yr].dropna()
    max_me_data = int(df_matrix.loc[curr_col_ser.index[-1], "ME"]) if not curr_col_ser.empty else 1

    days_in_rep_wk = ((rep_ts.dayofweek + 1) % 7) + 1
    wk_sun_dt = rep_ts - pd.Timedelta(days=days_in_rep_wk - 1)
    is_partial_latest = (
        (days_in_rep_wk < 7)
        and (curr_yr in {int(rep_ts.year), rep_kkm_yr})
        and (max_me_data >= max(rep_kkm_me - 1, 1))
    )
    partial_date_span_str = f"{wk_sun_dt.strftime('%d/%m')}–{rep_ts.strftime('%d/%m/%Y')}"
    partial_days_count = days_in_rep_wk

    sub_latest_me = df_upto[(df_upto["_ep_yr"] == curr_yr) & (df_upto["_ep_me"] == max_me_data)]
    if "Tarikh Daftar" in sub_latest_me.columns and sub_latest_me["Tarikh Daftar"].notna().any():
        min_d_l = pd.to_datetime(sub_latest_me["Tarikh Daftar"], errors="coerce").min().normalize()
        max_d_l = pd.to_datetime(sub_latest_me["Tarikh Daftar"], errors="coerce").max().normalize()
        off_s = (min_d_l.dayofweek + 1) % 7
        me_sun = min_d_l - pd.Timedelta(days=off_s)
        me_sat = me_sun + pd.Timedelta(days=6)
        if rep_ts < me_sat:
            is_partial_latest = True
            partial_days_count = max(int((min(rep_ts, max_d_l) - me_sun).days) + 1, 1)
            partial_date_span_str = f"{me_sun.strftime('%d/%m')}–{min(rep_ts, max_d_l).strftime('%d/%m/%Y')}"
        elif max_d_l >= me_sat:
            is_partial_latest = False
            partial_days_count = 7

    last_completed_me = max(max_me_data - 1, 1) if (is_partial_latest and max_me_data > 1) else max_me_data

    def _calc_base_stats(sub_mat):
        if not baseline_yrs:
            return None
        arr = sub_mat[baseline_yrs].values.flatten()
        arr = arr[~np.isnan(arr)]
        if len(arr) == 0:
            return None
        tot = int(round(float(np.sum(arr))))
        n_w = int(len(arr))
        mean_ex = float(np.mean(arr))
        mean_rd = _pkd_excel_round_int(mean_ex)
        med_ex = float(np.median(arr))
        med_rd = _pkd_excel_round_int(med_ex)
        sd_ex = float(np.std(arr, ddof=1)) if n_w > 1 else 0.0
        sd2_ex = 2.0 * sd_ex
        alert_ex = mean_ex + sd_ex
        alert_rd = _pkd_excel_round_int(alert_ex)
        epid_ex = mean_ex + sd2_ex
        epid_rd = _pkd_excel_round_int(epid_ex)
        min_v = int(round(float(np.min(arr))))
        max_v = int(round(float(np.max(arr))))
        peak_lbl = f"{max_v}"
        for byr in baseline_yrs:
            s_by = sub_mat.set_index("ME")[byr].dropna()
            if not s_by.empty and int(s_by.max()) == max_v:
                peak_lbl = f"{max_v} ({byr} ME {int(s_by.idxmax()):02d})"
                break
        return {
            "total_cases": tot,
            "n_weeks": n_w,
            "mean_exact": mean_ex,
            "mean_round": mean_rd,
            "median_exact": med_ex,
            "median_round": med_rd,
            "sd_exact": sd_ex,
            "sd2_exact": sd2_ex,
            "alert_exact": alert_ex,
            "alert_round": alert_rd,
            "epid_exact": epid_ex,
            "epid_round": epid_rd,
            "min_val": min_v,
            "max_val": max_v,
            "peak_label": peak_lbl,
        }

    stats_all_wks = _calc_base_stats(df_matrix.iloc[:53])
    stats_52_wks = _calc_base_stats(df_matrix.iloc[:52])
    active_base = stats_52_wks if (baseline_me_mode == "ME_1_52" and stats_52_wks is not None) else stats_all_wks

    return {
        "df_matrix": df_matrix,
        "df_upto": df_upto,
        "avail_yrs": avail_yrs,
        "prior_yrs": prior_yrs,
        "baseline_yrs": baseline_yrs,
        "curr_yr": curr_yr,
        "max_me_data": max_me_data,
        "last_completed_me": last_completed_me,
        "is_partial_latest": is_partial_latest,
        "partial_days_count": partial_days_count,
        "partial_date_span_str": partial_date_span_str,
        "partial_me_cases": int(df_matrix.loc[df_matrix["ME"] == max_me_data, curr_yr].iloc[0]) if not curr_col_ser.empty else 0,
        "stats_all_wks": stats_all_wks,
        "stats_52_wks": stats_52_wks,
        "active_base": active_base,
    }


@st.cache_data(show_spinner=False)
def pkd_build_epid_curve_whatsapp_png(
    df_mat_records: tuple,
    mat_cols: tuple,
    curr_yr: int,
    selected_overlay_yrs: tuple,
    ab_tuple: tuple,
    base_span_txt: str,
    plot_end_me: int,
    max_me_data: int,
    is_partial: bool,
    hide_partial_wk: bool,
    partial_days_count: int,
    partial_date_span_str: str,
    partial_me_cases: int,
    show_med_zones: bool,
    eval_scope_lbl: str,
    eval_tot: int,
    ytd_all_tot: int,
    eval_mean: float,
    pk_me: int,
    pk_val: int,
    last_ev_me: int,
    last_ev_val: int,
    n_ge_alert: int,
    n_ge_epid: int,
    rep_date_str: str,
) -> bytes:
    """Menjana imej PNG resolusi tinggi (3K High-DPI 3240x1980 px) Keluk Epidemik Daerah & Garisan Alert/Epid untuk WhatsApp."""
    df_mat = pd.DataFrame(list(df_mat_records), columns=list(mat_cols))
    ab = dict(ab_tuple) if ab_tuple else None

    fig = Figure(figsize=(13.5, 8.25), dpi=240, facecolor="#F8FAFC")
    canvas = FigureCanvasAgg(fig)

    # 1. Jalur Tajuk Eksekutif Atas
    ax_hdr = fig.add_axes([0.025, 0.885, 0.95, 0.092])
    ax_hdr.set_axis_off()
    hdr_box = mpatches.FancyBboxPatch(
        (0, 0),
        1,
        1,
        boxstyle="round,pad=0.008,rounding_size=0.022",
        facecolor="#0F172A",
        edgecolor="#1E3A8A",
        linewidth=1.5,
        transform=ax_hdr.transAxes,
    )
    ax_hdr.add_patch(hdr_box)
    ax_hdr.text(
        0.020,
        0.65,
        f"KELUK EPIDEMIK MINGGUAN DENGGI, GARISAN AMARAN (ALERT) & WABAK (EPID) — {curr_yr}",
        fontsize=12.8,
        fontweight="bold",
        color="#FFFFFF",
        va="center",
        ha="left",
        fontfamily="DejaVu Sans",
    )
    sub_hdr = (
        f"Baseline 5-Tahun: {base_span_txt}"
        + (f" (N = {ab['n_weeks']} Minggu Epid)" if ab else "")
        + f"   |   Skop Graf {curr_yr}: {eval_scope_lbl} (Kumulatif: {eval_tot:,} kes)"
        + f"   |   Setakat: {rep_date_str}"
    )
    ax_hdr.text(
        0.020,
        0.24,
        sub_hdr,
        fontsize=9.1,
        color="#BAE6FD",
        va="center",
        ha="left",
        fontfamily="DejaVu Sans",
    )
    ax_hdr.text(
        0.982,
        0.50,
        "DENGUEWATCH\nBILIK GERAKAN PKD",
        fontsize=8.2,
        fontweight="bold",
        color="#38BDF8",
        va="center",
        ha="right",
        fontfamily="DejaVu Sans",
    )

    # 2. Baris 4 Kad Ringkasan KPI Ambang
    ax_kpi = fig.add_axes([0.025, 0.752, 0.95, 0.114])
    ax_kpi.set_axis_off()

    if ab is not None:
        mean_ln = ab["mean_round"]
        med_ln = ab["median_round"]
        alert_ln = ab["alert_round"]
        epid_ln = ab["epid_round"]
        if last_ev_val >= epid_ln:
            st_col, st_lbl = "#DC2626", f"ME{last_ev_me:02d}: {last_ev_val} kes (ZON EPID)"
        elif last_ev_val >= alert_ln:
            st_col, st_lbl = "#D97706", f"ME{last_ev_me:02d}: {last_ev_val} kes (ZON ALERT)"
        else:
            st_col, st_lbl = "#059669", f"ME{last_ev_me:02d}: {last_ev_val} kes (Bawah Alert)"

        kpi_specs = [
            (
                f"GARISAN PURATA / MEAN ({base_span_txt})",
                f"{mean_ln} kes / minggu",
                f"Tepat: {ab['mean_exact']:.2f}  •  Median: {med_ln}  •  N = {ab['n_weeks']} ME",
                "#475569",
                "#F1F5F9",
            ),
            (
                "GARISAN AMARAN / ALERT (+1 SD)",
                f"{alert_ln} kes / minggu",
                f"Tepat: {ab['alert_exact']:.2f}  ({ab['mean_exact']:.2f} + 1SD {ab['sd_exact']:.2f})",
                "#D97706",
                "#FFFBEB",
            ),
            (
                "GARISAN WABAK / EPID (+2 SD)",
                f"{epid_ln} kes / minggu",
                f"Tepat: {ab['epid_exact']:.2f}  ({ab['mean_exact']:.2f} + 2SD {ab['sd2_exact']:.2f})",
                "#DC2626",
                "#FEF2F2",
            ),
            (
                f"AUDIT AMBANG {curr_yr} ({eval_scope_lbl.upper()})",
                f"{n_ge_alert} Mgu ≥ Alert  |  {n_ge_epid} ≥ Epid",
                f"Puncak ME{pk_me:02d}: {pk_val} kes  •  {st_lbl}",
                st_col,
                "#F0FDF4" if st_col == "#059669" else ("#FFFBEB" if st_col == "#D97706" else "#FEF2F2"),
            ),
        ]
    else:
        mean_ln = med_ln = alert_ln = epid_ln = None
        kpi_specs = [
            ("BASELINE SEJARAH", "Tiada Arkib", "Muat naik data sejarah 5 tahun", "#64748B", "#F8FAFC"),
            (f"KUMULATIF {curr_yr}", f"{eval_tot:,} kes", f"YTD Penuh: {ytd_all_tot:,} kes", "#0284C7", "#F0F9FF"),
            (f"PURATA MINGGUAN {curr_yr}", f"{eval_mean:.1f} kes/mgu", eval_scope_lbl, "#0369A1", "#F0F9FF"),
            (f"PUNCAK MINGGUAN {curr_yr}", f"{pk_val} kes (ME {pk_me:02d})", f"Terkini ME {last_ev_me:02d}: {last_ev_val} kes", "#1E3A8A", "#EEF2FF"),
        ]

    card_w = 0.241
    gap_w = (1.0 - 4 * card_w) / 3.0
    for idx_k, (k_lbl, k_val, k_sub, k_accent, k_bg) in enumerate(kpi_specs):
        x0 = idx_k * (card_w + gap_w)
        c_box = mpatches.FancyBboxPatch(
            (x0, 0.04),
            card_w,
            0.92,
            boxstyle="round,pad=0.006,rounding_size=0.025",
            facecolor=k_bg,
            edgecolor="#CBD5E1",
            linewidth=1.0,
            transform=ax_kpi.transAxes,
        )
        ax_kpi.add_patch(c_box)
        stripe = mpatches.FancyBboxPatch(
            (x0, 0.06),
            0.0055,
            0.88,
            boxstyle="square,pad=0",
            facecolor=k_accent,
            edgecolor="none",
            transform=ax_kpi.transAxes,
        )
        ax_kpi.add_patch(stripe)
        ax_kpi.text(
            x0 + 0.014,
            0.78,
            k_lbl,
            fontsize=7.3,
            fontweight="bold",
            color="#475569",
            va="center",
            ha="left",
            fontfamily="DejaVu Sans",
        )
        ax_kpi.text(
            x0 + 0.014,
            0.46,
            k_val,
            fontsize=11.2,
            fontweight="bold",
            color=k_accent,
            va="center",
            ha="left",
            fontfamily="DejaVu Sans",
        )
        ax_kpi.text(
            x0 + 0.014,
            0.17,
            k_sub,
            fontsize=7.0,
            color="#334155",
            va="center",
            ha="left",
            fontfamily="DejaVu Sans",
        )

    # 3. Kanvas Utama Keluk Epidemik
    ax = fig.add_axes([0.058, 0.118, 0.855, 0.565], facecolor="#FFFFFF")
    x_me = df_mat["ME"].values.astype(int)

    curr_all_ser = pd.to_numeric(df_mat.loc[df_mat["ME"] <= max_me_data, curr_yr], errors="coerce").dropna()
    y_cands = [float(curr_all_ser.max()) if not curr_all_ser.empty else 15.0]
    for oy in selected_overlay_yrs:
        if oy in df_mat.columns:
            s_oy = pd.to_numeric(df_mat[oy], errors="coerce").dropna()
            if not s_oy.empty:
                y_cands.append(float(s_oy.max()))
    if epid_ln is not None:
        y_cands.append(float(epid_ln) * 1.15)
    y_top = max(max(y_cands) * 1.16, 20.0)

    if show_med_zones and ab is not None:
        ax.axhspan(alert_ln, epid_ln, color="#ED7D31", alpha=0.08, zorder=1)
        ax.axhspan(epid_ln, y_top, color="#C00000", alpha=0.07, zorder=1)

    ax.grid(True, which="major", linestyle="-", linewidth=0.6, color="#E2E8F0", zorder=0)

    hist_palette_extra = ["#94A3B8", "#A855F7", "#06B6D4", "#F43F5E", "#64748B", "#14B8A6"]
    for idx_oy, oy in enumerate(sorted(selected_overlay_yrs)):
        if oy not in df_mat.columns:
            continue
        if oy == curr_yr - 2:
            c_oy, w_oy = "#8FAADC", 1.7
        elif oy == curr_yr - 1:
            c_oy, w_oy = "#70AD47", 2.1
        else:
            c_oy, w_oy = hist_palette_extra[idx_oy % len(hist_palette_extra)], 1.5
        y_oy = pd.to_numeric(df_mat[oy], errors="coerce").values
        ax.plot(x_me, y_oy, color=c_oy, linewidth=w_oy, label=str(oy), zorder=3)

    if ab is not None:
        ax.plot(x_me, [mean_ln] * len(x_me), color="#7F7F7F", linestyle=":", linewidth=1.9, label=f"MEAN ({mean_ln})", zorder=4)
        if show_med_zones:
            ax.plot(x_me, [med_ln] * len(x_me), color="#6366F1", linestyle="-.", linewidth=1.7, label=f"MEDIAN ({med_ln})", zorder=4)
        ax.plot(x_me, [alert_ln] * len(x_me), color="#ED7D31", linestyle="--", linewidth=2.2, label=f"ALERT ({alert_ln})", zorder=4)
        ax.plot(x_me, [epid_ln] * len(x_me), color="#C00000", linestyle="-", linewidth=2.3, label=f"EPID ({epid_ln})", zorder=4)

        right_tags = [
            (epid_ln, f"EPID: {epid_ln}", "#C00000", "#FEF2F2"),
            (alert_ln, f"ALERT: {alert_ln}", "#C2410C", "#FFF7ED"),
            (mean_ln, f"MEAN: {mean_ln}", "#475569", "#F1F5F9"),
        ]
        if show_med_zones:
            med_y_pos = med_ln if abs(med_ln - mean_ln) >= (y_top * 0.045) else (med_ln - y_top * 0.045)
            right_tags.append((med_y_pos, f"MED: {med_ln}", "#4338CA", "#EEF2FF"))
        for y_v, t_str, fg_c, bg_c in right_tags:
            ax.annotate(
                t_str,
                xy=(53.5, y_v),
                xytext=(53.85, y_v),
                fontsize=7.6,
                fontweight="bold",
                color=fg_c,
                va="center",
                ha="left",
                annotation_clip=False,
                bbox=dict(boxstyle="round,pad=0.22", facecolor=bg_c, edgecolor=fg_c, linewidth=0.9),
            )

    sub_curr = df_mat.loc[df_mat["ME"] <= plot_end_me, ["ME", curr_yr]].copy()
    sub_curr[curr_yr] = pd.to_numeric(sub_curr[curr_yr], errors="coerce")
    sub_curr = sub_curr.dropna(subset=[curr_yr])
    if not sub_curr.empty:
        xc = sub_curr["ME"].values.astype(int)
        yc = sub_curr[curr_yr].values.astype(float)
        ax.plot(
            xc,
            yc,
            color="#1F4E78",
            linewidth=2.9,
            label=f"{curr_yr} (ME 1–{plot_end_me})",
            zorder=6,
        )
        for xm_i, ym_v in zip(xc, yc):
            v_int = int(round(ym_v))
            if ab is not None and v_int >= epid_ln:
                mc, ms = "#C00000", 42
            elif ab is not None and v_int >= alert_ln:
                mc, ms = "#ED7D31", 34
            else:
                mc, ms = "#1F4E78", 24
            ax.scatter([xm_i], [ym_v], color=mc, edgecolors="#FFFFFF", linewidths=0.9, s=ms, zorder=7)

        ax.annotate(
            f"Puncak ME {pk_me:02d}: {pk_val}",
            xy=(pk_me, pk_val),
            xytext=(0, 9),
            textcoords="offset points",
            fontsize=8.0,
            fontweight="bold",
            color="#991B1B" if (ab and pk_val >= epid_ln) else "#1E3A8A",
            ha="center",
            va="bottom",
            zorder=9,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#FFFFFF", edgecolor="#CBD5E1", linewidth=0.9),
        )
        if last_ev_me != pk_me:
            y_off = -14 if (last_ev_val > y_top * 0.76) else 9
            ha_last = "right" if last_ev_me >= 48 else "center"
            ax.annotate(
                f"ME {last_ev_me:02d}: {last_ev_val}",
                xy=(last_ev_me, last_ev_val),
                xytext=(0, y_off),
                textcoords="offset points",
                fontsize=7.9,
                fontweight="bold",
                color="#1F4E78",
                ha=ha_last,
                va="bottom" if y_off > 0 else "top",
                zorder=9,
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#F0F9FF", edgecolor="#0284C7", linewidth=0.85),
            )

    if hide_partial_wk and is_partial and max_me_data > plot_end_me:
        ax.scatter(
            [max_me_data],
            [partial_me_cases],
            marker="D",
            s=50,
            facecolors="none",
            edgecolors="#1F4E78",
            linewidths=1.8,
            label=f"ME {max_me_data}* (Separa {partial_days_count}/7h: {partial_me_cases})",
            zorder=8,
        )
        ax.annotate(
            f"ME {max_me_data}*: {partial_me_cases} ({partial_days_count}/7h)",
            xy=(max_me_data, partial_me_cases),
            xytext=(-5, 7),
            textcoords="offset points",
            fontsize=7.2,
            fontweight="bold",
            color="#334155",
            ha="right",
            va="bottom",
            zorder=9,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="#F8FAFC", edgecolor="#94A3B8", linewidth=0.8),
        )

    ax.set_xlim(0.5, 53.5)
    ax.set_ylim(0, y_top)
    ax.set_xticks(list(range(1, 54, 2)))
    ax.set_xticklabels([str(m) for m in range(1, 54, 2)], fontsize=8.3, color="#334155")
    ax.tick_params(axis="y", labelsize=8.5, colors="#334155")
    ax.set_xlabel("Minggu Epidemiologi (ME 1 – ME 53)", fontsize=9.4, fontweight="bold", color="#0F172A", labelpad=6)
    ax.set_ylabel("Kes Denggi Berdaftar Mingguan", fontsize=9.4, fontweight="bold", color="#0F172A", labelpad=6)

    for sp_name in ["top", "right"]:
        ax.spines[sp_name].set_visible(False)
    ax.spines["left"].set_color("#94A3B8")
    ax.spines["bottom"].set_color("#94A3B8")

    n_leg_cols = min(max(len(selected_overlay_yrs) + 5, 5), 8)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 1.015),
        ncol=n_leg_cols,
        frameon=True,
        facecolor="#FFFFFF",
        edgecolor="#E2E8F0",
        fontsize=7.8,
        columnspacing=1.1,
        handletextpad=0.5,
    )

    # 4. Nota Kaki Formula & Rujukan
    foot_txt = (
        f"Formula Baseline ({base_span_txt}):  Mean = ROUND(AVERAGE, 0) = {mean_ln}   |   "
        f"Alert (Mean + 1 SD) = ROUND({ab['mean_exact']:.2f} + {ab['sd_exact']:.2f}, 0) = {alert_ln}   |   "
        f"Epid (Mean + 2 SD) = ROUND({ab['mean_exact']:.2f} + 2×{ab['sd_exact']:.2f}, 0) = {epid_ln}"
        if ab is not None
        else f"Kumulatif YTD {curr_yr}: {ytd_all_tot:,} kes  •  Dijana oleh DengueWatch Executive Intelligence"
    )
    if is_partial and max_me_data > 1:
        foot_txt += f"   •   *ME {max_me_data} separa ({partial_date_span_str}, {partial_days_count}/7h = {partial_me_cases} kes; YTD = {ytd_all_tot:,})"
    fig.text(
        0.025,
        0.022,
        foot_txt,
        fontsize=7.4,
        color="#475569",
        ha="left",
        va="center",
        fontfamily="DejaVu Sans",
    )

    buf = io.BytesIO()
    canvas.print_png(buf)
    return buf.getvalue()


def pkd_dw_render_epid_alert_curve(df: pd.DataFrame, active_rep_ts: pd.Timestamp, data_ref_date: pd.Timestamp, dw_ns: dict):
    """Memaparkan Keluk Epidemik Mingguan Daerah, Garisan Amaran (Alert) & Garisan Wabak (Epid) di Workspace 1 (Sifar-Lindung Hover)."""
    build_glass_kpi_html = dw_ns["build_glass_kpi_html"]
    build_graph_info_strip_html = dw_ns["build_graph_info_strip_html"]
    render_ai_conclusion_box = dw_ns["render_ai_conclusion_box"]
    df_to_styled_html_table = dw_ns["df_to_styled_html_table"]
    clean_locality_display = dw_ns["clean_locality_display"]
    format_parlimen = dw_ns["format_parlimen"]

    st.markdown("---")
    pre_info = compute_district_epid_thresholds(df, active_rep_ts, baseline_me_mode="ALL_ACTUAL")
    if pre_info is None:
        return

    curr_yr = pre_info["curr_yr"]
    prior_yrs = pre_info["prior_yrs"]
    baseline_yrs = pre_info["baseline_yrs"]
    is_partial = pre_info["is_partial_latest"]
    max_me_data = pre_info["max_me_data"]
    last_comp_me = pre_info["last_completed_me"]

    base_span_txt = (
        f"{baseline_yrs[0]}–{baseline_yrs[-1]}"
        if len(baseline_yrs) >= 2
        else (str(baseline_yrs[0]) if len(baseline_yrs) == 1 else "Tiada Sejarah")
    )

    st.subheader(
        f"📈 Keluk Epidemik Mingguan Daerah, Garisan Amaran (Alert) & Wabak (Epid) — {curr_yr} vs Baseline ({base_span_txt})"
    )
    st.caption(
        f"Memantau beban pendaftaran kes denggi mingguan daerah berbanding **Garisan Purata (Mean)**, **Garisan Amaran (Alert = Mean + 1 SD)**, "
        f"dan **Garisan Wabak (Epid = Mean + 2 SD)** daripada data terkumpul 5 tahun terdahulu (**{base_span_txt}**). "
        "Gerakkan kursor pada graf untuk bacaan langsung setiap Minggu Epid pada jalur bacaan di atas graf tanpa sebarang kotak menutup garisan."
    )

    ctl_1, ctl_2, ctl_3, ctl_4 = st.columns([1.25, 1.05, 1.45, 1.25])
    with ctl_1:
        hide_partial_wk = st.toggle(
            f"✂️ Fokus Minggu Lengkap (ME 1–{last_comp_me})"
            if (is_partial and max_me_data > 1)
            else "✂️ Fokus Minggu Lengkap Sahaja",
            value=bool(is_partial and max_me_data > 1),
            key=f"dw_ep_hide_partial_{curr_yr}_{max_me_data}_{is_partial}",
            help=(
                f"Aktif (Disyorkan): Menghentikan garisan utama {curr_yr} pada minggu lengkap terakhir (ME {last_comp_me}) "
                f"supaya minggu semasa ME {max_me_data}* ({pre_info['partial_days_count']}/7 hari, {pre_info['partial_me_cases']} kes) "
                "tidak menghasilkan kejatuhan palsu pada graf. Matikan untuk menyambung garisan hingga minggu semasa."
            ),
        )
    with ctl_2:
        show_med_zones = st.toggle(
            "📏 Papar Median & Zon Ambang",
            value=False,
            key="dw_ep_show_median_zones",
            help="Menambah garisan Median 5-Tahun serta lorekan latar belakang Zon Amaran (Jingga) dan Zon Wabak Epid (Merah) pada graf.",
        )
    with ctl_3:
        default_overlay_yrs = prior_yrs[-2:] if len(prior_yrs) >= 2 else prior_yrs
        selected_overlay_yrs = st.multiselect(
            "📅 Tahun Perbandingan Pada Graf:",
            options=prior_yrs,
            default=default_overlay_yrs,
            key=f"dw_ep_overlay_yrs_{curr_yr}_{len(prior_yrs)}",
            help="Pilih mana-mana tahun sejarah (cth: 2024 & 2025) untuk ditindih bersama keluk tahun semasa.",
        )
    with ctl_4:
        base_denom_lbl = st.selectbox(
            "🧮 Penyebut Minggu Baseline 5-Thn:",
            options=[
                "Semua Minggu Sebenar (Termasuk ME 53)",
                "ME 1–52 Sahaja (260 Minggu)",
            ],
            index=0,
            key="dw_ep_base_denom_mode",
            help="Piawai PKD menggunakan semua minggu epid sebenar dalam 5 tahun (termasuk ME 53 pada tahun 53-minggu seperti 2025 -> N=261).",
        )

    base_mode_code = "ME_1_52" if "ME 1–52" in base_denom_lbl else "ALL_ACTUAL"
    info = (
        pre_info
        if base_mode_code == "ALL_ACTUAL"
        else compute_district_epid_thresholds(df, active_rep_ts, baseline_me_mode="ME_1_52")
    )
    df_mat = info["df_matrix"]
    ab = info["active_base"]
    s_all = info["stats_all_wks"]
    s_52 = info["stats_52_wks"]

    plot_end_me = last_comp_me if (hide_partial_wk and is_partial and max_me_data > 1) else max_me_data
    curr_eval_ser = df_mat.loc[df_mat["ME"] <= plot_end_me, ["ME", curr_yr]].dropna(subset=[curr_yr])
    curr_all_ser = df_mat.loc[df_mat["ME"] <= max_me_data, ["ME", curr_yr]].dropna(subset=[curr_yr])

    eval_vals = curr_eval_ser[curr_yr].values.astype(float)
    ytd_all_tot = int(round(float(curr_all_ser[curr_yr].sum()))) if not curr_all_ser.empty else 0
    eval_tot = int(round(float(np.sum(eval_vals)))) if len(eval_vals) > 0 else 0
    eval_mean = float(np.mean(eval_vals)) if len(eval_vals) > 0 else 0.0
    eval_med = float(np.median(eval_vals)) if len(eval_vals) > 0 else 0.0
    eval_sd = float(np.std(eval_vals, ddof=1)) if len(eval_vals) > 1 else 0.0

    if not curr_eval_ser.empty:
        pk_idx = curr_eval_ser[curr_yr].idxmax()
        pk_me = int(curr_eval_ser.loc[pk_idx, "ME"])
        pk_val = int(curr_eval_ser.loc[pk_idx, curr_yr])
        last_ev_me = int(curr_eval_ser["ME"].iloc[-1])
        last_ev_val = int(curr_eval_ser[curr_yr].iloc[-1])
    else:
        pk_me, pk_val, last_ev_me, last_ev_val = 1, 0, 1, 0

    eval_scope_lbl = (
        f"ME 1–{plot_end_me} Lengkap"
        if (hide_partial_wk and is_partial and max_me_data > 1)
        else f"ME 1–{plot_end_me} YTD"
    )

    if is_partial and max_me_data > 1:
        part_mode_txt = (
            f"Garisan utama diplot sehingga **ME {last_comp_me}** (minggu lengkap terakhir); **ME {max_me_data}\\*** dipaparkan sebagai penanda berlian berongga (`◇`)."
            if hide_partial_wk
            else f"Garisan utama disambung termasuk minggu separa **ME {max_me_data}\\***."
        )
        st.caption(
            f"ℹ️ **Nota Minggu Semasa Belum Lengkap (`ME {max_me_data}*`):** Merangkumi **{info['partial_days_count']}/7 hari** "
            f"({info['partial_date_span_str']} = **{info['partial_me_cases']} kes**; Kumulatif penuh YTD = **{ytd_all_tot:,} kes**). {part_mode_txt}"
        )

    if ab is not None:
        mean_ln = ab["mean_round"]
        med_ln = ab["median_round"]
        alert_ln = ab["alert_round"]
        epid_ln = ab["epid_round"]

        mes_ge_alert = [
            int(r_m["ME"])
            for _, r_m in curr_eval_ser.iterrows()
            if int(r_m[curr_yr]) >= alert_ln
        ]
        mes_ge_epid = [
            int(r_m["ME"])
            for _, r_m in curr_eval_ser.iterrows()
            if int(r_m[curr_yr]) >= epid_ln
        ]

        yr_brk_lines = []
        for byr in baseline_yrs:
            s_b = df_mat[byr].dropna() if base_mode_code == "ALL_ACTUAL" else df_mat.iloc[:52][byr].dropna()
            yr_brk_lines.append(
                f"• <b>{byr}:</b> {int(s_b.sum()):,} kes ({len(s_b)} ME, purata {s_b.mean():.2f}/mgu)"
            )
        yr_brk_html = "<br>".join(yr_brk_lines)

        comp_261_260_html = ""
        if s_all is not None and s_52 is not None:
            comp_261_260_html = (
                f"<br><b>Semakan Sensitiviti ({s_all['n_weeks']} Mgu vs {s_52['n_weeks']} Mgu ME 1–52):</b><br>"
                f"Semua Minggu = {s_all['mean_exact']:.2f} / Alert {s_all['alert_exact']:.2f} (→{s_all['alert_round']}) / Epid {s_all['epid_exact']:.2f} (→{s_all['epid_round']})<br>"
                f"ME 1–52 Sahaja = {s_52['mean_exact']:.2f} / Alert {s_52['alert_exact']:.2f} (→{s_52['alert_round']}) / Epid {s_52['epid_exact']:.2f} (→{s_52['epid_round']})"
            )

        ak1, ak2, ak3, ak4 = st.columns(4)
        with ak1:
            st.markdown(
                build_glass_kpi_html(
                    label=f"Garisan Purata / Mean ({base_span_txt})",
                    value_str=f"{mean_ln} kes/mgu",
                    sub_str=f"Tepat: <b>{ab['mean_exact']:.2f}</b> • Median: <b>{med_ln}</b> • N = <b>{ab['n_weeks']} ME</b>",
                    tooltip_title=f"📏 Garisan Purata Mingguan / Mean Line ({base_span_txt})",
                    relevance_html="Aras asas endemik mingguan daerah yang dikira dengan menggabungkan kesemua minggu epid sebenar merentas 5 tahun lengkap terdahulu ke dalam satu sampel rujukan.",
                    formula_html="Mean (x̄) = ΣKes_5-Tahun ÷ N_Minggu  |  Excel: =ROUND(AVERAGE(B2:F54), 0)",
                    current_calc_html=(
                        f"<b>Pengiraan Semasa ({base_span_txt}):</b><br>"
                        f"{ab['total_cases']:,} jumlah kes ÷ {ab['n_weeks']} minggu = <b>{ab['mean_exact']:.4f}</b> → Dibundarkan = <b>{mean_ln} kes/minggu</b> "
                        f"(Median = <b>{ab['median_exact']:.1f}</b>; Julat: {ab['min_val']} – {ab['peak_label']}).<br>"
                        f"<b>Pecahan Tahunan Baseline:</b><br>{yr_brk_html}"
                    ),
                    accent_color="#475569",
                ),
                unsafe_allow_html=True,
            )
        with ak2:
            st.markdown(
                build_glass_kpi_html(
                    label="Garisan Amaran / Alert (+1 SD)",
                    value_str=f"{alert_ln} kes/mgu",
                    sub_str=f"Tepat: <b>{ab['alert_exact']:.2f}</b> ({ab['mean_exact']:.2f} + {ab['sd_exact']:.2f})",
                    tooltip_title="🟠 Garisan Amaran / Alert Level (Mean + 1 SD)",
                    relevance_html="Ambang amaran awal daerah. Apabila kes mingguan mencapai atau melepasi paras ini, aktiviti survelan vektor, pemeriksaan pembiakan (PTP/S&D), dan larvisid perlu dipertingkatkan segera sebelum tercetusnya gelombang wabak.",
                    formula_html="1 SD (s) = √[ Σ(x_i − x̄)² ÷ (N − 1) ] [=STDEV()]  |  Alert = ROUND(Mean + 1 SD, 0)",
                    current_calc_html=(
                        f"<b>Pengiraan Semasa ({base_span_txt}, N={ab['n_weeks']}):</b><br>"
                        f"Purata (x̄) = <b>{ab['mean_exact']:.4f}</b> | Sisihan Piawai Sampel (1 SD) = <b>{ab['sd_exact']:.4f}</b><br>"
                        f"Alert Tepat = {ab['mean_exact']:.4f} + {ab['sd_exact']:.4f} = <b>{ab['alert_exact']:.4f}</b> → Dibundarkan = <b>{alert_ln} kes/minggu</b>."
                        f"{comp_261_260_html}"
                    ),
                    accent_color="#d97706",
                ),
                unsafe_allow_html=True,
            )
        with ak3:
            st.markdown(
                build_glass_kpi_html(
                    label="Garisan Wabak / Epid (+2 SD)",
                    value_str=f"{epid_ln} kes/mgu",
                    sub_str=f"Tepat: <b>{ab['epid_exact']:.2f}</b> ({ab['mean_exact']:.2f} + {ab['sd2_exact']:.2f})",
                    tooltip_title="🔴 Garisan Wabak / Epid Level (Mean + 2 SD)",
                    relevance_html="Ambang epidemik daerah (~persentil ke-97.5 taburan normal). Kes mingguan pada atau melebihi garisan merah ini menandakan lonjakan luar biasa peringkat daerah yang memerlukan mobilisasi Bilik Gerakan dan operasi kawalan bersepadu (PKD + PBT/DBKL).",
                    formula_html="2 SD = 2 × STDEV(5-Tahun)  |  Epid = ROUND(Mean + 2 SD, 0)",
                    current_calc_html=(
                        f"<b>Pengiraan Semasa ({base_span_txt}, N={ab['n_weeks']}):</b><br>"
                        f"Purata (x̄) = <b>{ab['mean_exact']:.4f}</b> | 2 × SD = 2 × {ab['sd_exact']:.4f} = <b>{ab['sd2_exact']:.4f}</b><br>"
                        f"Epid Tepat = {ab['mean_exact']:.4f} + {ab['sd2_exact']:.4f} = <b>{ab['epid_exact']:.4f}</b> → Dibundarkan = <b>{epid_ln} kes/minggu</b>."
                        f"{comp_261_260_html}"
                    ),
                    accent_color="#dc2626",
                ),
                unsafe_allow_html=True,
            )
        with ak4:
            if last_ev_val >= epid_ln:
                cur_zone_col = "#dc2626"
                cur_zone_txt = f"ME {last_ev_me:02d}: {last_ev_val} kes (ZON EPID ≥{epid_ln})"
            elif last_ev_val >= alert_ln:
                cur_zone_col = "#d97706"
                cur_zone_txt = f"ME {last_ev_me:02d}: {last_ev_val} kes (ZON ALERT ≥{alert_ln})"
            else:
                cur_zone_col = "#059669"
                cur_zone_txt = f"ME {last_ev_me:02d}: {last_ev_val} kes (Di Bawah Alert)"

            al_list_str = ", ".join(f"ME{m:02d}" for m in mes_ge_alert) if mes_ge_alert else "Tiada"
            ep_list_str = ", ".join(f"ME{m:02d}" for m in mes_ge_epid) if mes_ge_epid else "Tiada"

            st.markdown(
                build_glass_kpi_html(
                    label=f"Minggu Melepasi Ambang ({curr_yr})",
                    value_str=f"{len(mes_ge_alert)} Mgu ≥ Alert",
                    sub_str=f"≥ Epid ({epid_ln}): <b>{len(mes_ge_epid)} mgu</b> • {cur_zone_txt}",
                    tooltip_title=f"📊 Audit Prestasi Mingguan {curr_yr} ({eval_scope_lbl})",
                    relevance_html="Mengira kekerapan minggu epid tahun semasa yang mencecah atau melepasi Garisan Amaran (Alert) dan Garisan Wabak (Epid), menggunakan kriteria inklusif (≥) selaras dengan formula COUNTIF PKD.",
                    formula_html=f"Minggu ≥ Alert: COUNTIF(Kes, '>={alert_ln}')  |  Minggu ≥ Epid: COUNTIF(Kes, '>={epid_ln}')",
                    current_calc_html=(
                        f"<b>Ringkasan {curr_yr} ({eval_scope_lbl}):</b><br>"
                        f"• Kumulatif = <b>{eval_tot:,} kes</b> (YTD penuh: <b>{ytd_all_tot:,} kes</b>) | Purata = <b>{eval_mean:.2f}/mgu</b> | Median = <b>{eval_med:.1f}</b> | SD = <b>{eval_sd:.2f}</b><br>"
                        f"• Puncak = <b>{pk_val} kes (ME {pk_me:02d})</b> | Minggu Terkini Dinilai = <b>{cur_zone_txt}</b><br>"
                        f"• <b>Senarai Minggu ≥ Alert ({len(mes_ge_alert)}):</b> {al_list_str}<br>"
                        f"• <b>Senarai Minggu ≥ Epid ({len(mes_ge_epid)}):</b> {ep_list_str}"
                    ),
                    accent_color=cur_zone_col,
                ),
                unsafe_allow_html=True,
            )
    else:
        mean_ln = med_ln = alert_ln = epid_ln = None
        mes_ge_alert, mes_ge_epid = [], []
        st.info(
            "ℹ️ Tiada tahun sejarah terdahulu ditemui dalam dataset semasa untuk mengira ambang 5-Tahun (Mean / Alert / Epid). "
            "Pastikan `data_sejarah.xlsx` berada dalam repositori atau muat naik fail sejarah bersama fail harian."
        )

    if ab is not None:
        st.markdown(
            build_graph_info_strip_html(
                strip_title=f"📈 Keluk Epidemik Mingguan PKD ({curr_yr} vs {', '.join(str(y) for y in selected_overlay_yrs) if selected_overlay_yrs else 'Ambang 5-Tahun'}) — Baseline {base_span_txt}",
                tooltip_title="📐 Cara Membaca Graf & Metodologi Garisan Alert / Epid",
                relevance_html=(
                    "1. <b>Garisan Mendatar (Mean, Alert & Epid):</b> Dikira daripada taburan kes mingguan terkumpul selama 5 tahun lengkap terdahulu "
                    f"(<b>{base_span_txt}</b>, N = <b>{ab['n_weeks']} minggu</b>), memberikan penanda aras tetap sepanjang ME 1 hingga ME 53.<br>"
                    "2. <b>Titik Warna Pada Garisan Tahun Semasa:</b> Titik bertukar <span style='color:#fca5a5;font-weight:700;'>Merah (≥ Epid)</span>, "
                    "<span style='color:#fde68a;font-weight:700;'>Jingga (≥ Alert)</span>, atau <span style='color:#93c5fd;font-weight:700;'>Biru Tua (Bawah Alert)</span> secara automatik.<br>"
                    "3. <b>Kawalan Minggu Separa:</b> Minggu epid semasa yang belum genap 7 hari (Ahad–Sabtu) dikecualikan secara lalai daripada garisan utama supaya graf tidak kelihatan menjunam secara palsu."
                ),
                formula_html=(
                    f"Mean = ROUND({ab['mean_exact']:.2f}, 0) = {mean_ln}  |  "
                    f"Alert = ROUND({ab['mean_exact']:.2f} + {ab['sd_exact']:.2f}, 0) = {alert_ln}  |  "
                    f"Epid = ROUND({ab['mean_exact']:.2f} + 2×{ab['sd_exact']:.2f}, 0) = {epid_ln}"
                ),
                current_calc_html=(
                    f"<b>Status {curr_yr} ({eval_scope_lbl}):</b> Purata mingguan <b>{eval_mean:.2f} kes/mgu</b> berbanding garisan Mean <b>{mean_ln}</b> "
                    f"dan Alert <b>{alert_ln}</b>; puncak pada <b>ME {pk_me:02d} ({pk_val} kes)</b>."
                ),
            ),
            unsafe_allow_html=True,
        )

    # --- BAR MUAT TURUN PNG RESOLUSI TINGGI (3K HIGH-DPI) & PAPARAN COPY-PASTE WHATSAPP ---
    _mat_cols_tup = tuple(df_mat.columns)
    _mat_recs_tup = tuple(
        tuple(None if pd.isna(v) else float(v) for v in row_vals)
        for row_vals in df_mat.itertuples(index=False, name=None)
    )
    _ab_tup = tuple(sorted(ab.items())) if ab is not None else ()
    _rep_dt_disp = fmt_date_short(active_rep_ts)
    _rep_dt_fn = pd.Timestamp(active_rep_ts).strftime("%d-%m-%Y")

    ep_wa_png_bytes = pkd_build_epid_curve_whatsapp_png(
        df_mat_records=_mat_recs_tup,
        mat_cols=_mat_cols_tup,
        curr_yr=int(curr_yr),
        selected_overlay_yrs=tuple(sorted(int(y) for y in selected_overlay_yrs)),
        ab_tuple=_ab_tup,
        base_span_txt=str(base_span_txt),
        plot_end_me=int(plot_end_me),
        max_me_data=int(max_me_data),
        is_partial=bool(is_partial),
        hide_partial_wk=bool(hide_partial_wk),
        partial_days_count=int(info["partial_days_count"]),
        partial_date_span_str=str(info["partial_date_span_str"]),
        partial_me_cases=int(info["partial_me_cases"]),
        show_med_zones=bool(show_med_zones),
        eval_scope_lbl=str(eval_scope_lbl),
        eval_tot=int(eval_tot),
        ytd_all_tot=int(ytd_all_tot),
        eval_mean=float(eval_mean),
        pk_me=int(pk_me),
        pk_val=int(pk_val),
        last_ev_me=int(last_ev_me),
        last_ev_val=int(last_ev_val),
        n_ge_alert=int(len(mes_ge_alert)),
        n_ge_epid=int(len(mes_ge_epid)),
        rep_date_str=_rep_dt_disp,
    )

    wa_ep_c1, wa_ep_c2 = st.columns([1.35, 1.35])
    with wa_ep_c1:
        st.download_button(
            label=f"📸 Muat Turun PNG Keluk Epidemik & Alert/Epid (WhatsApp High-DPI)",
            data=ep_wa_png_bytes,
            file_name=f"Keluk_Epidemik_Alert_Epid_PKD_{curr_yr}_{_rep_dt_fn}.png",
            mime="image/png",
            key=f"dl_wa_epid_png_{curr_yr}_{plot_end_me}_{base_mode_code}_{show_med_zones}_{_rep_dt_fn}",
            use_container_width=True,
        )
    with wa_ep_c2:
        with st.popover("🖼️ Paparan Screenshot Penuh Keluk Epidemik (Copy ke WhatsApp)", use_container_width=True):
            st.caption(
                "Klik kanan pada imej resolusi tinggi (3240×1980 px) di bawah dan pilih **Copy Image** atau **Save Image As** untuk terus tampal ke kumpulan WhatsApp PKD / JKN."
            )
            st.image(ep_wa_png_bytes, use_container_width=True)

    hud_dom_id = f"dw_ep_hud_{curr_yr}_{plot_end_me}_{base_mode_code}"
    fig_dist = go.Figure()
    x_me = df_mat["ME"].tolist()

    y_max_candidates = [float(curr_all_ser[curr_yr].max()) if not curr_all_ser.empty else 10.0]
    for oy in selected_overlay_yrs:
        if oy in df_mat.columns and df_mat[oy].notna().any():
            y_max_candidates.append(float(df_mat[oy].max()))
    if epid_ln is not None:
        y_max_candidates.append(float(epid_ln) * 1.15)
    y_upper_bound = max(y_max_candidates) * 1.12

    if show_med_zones and ab is not None:
        fig_dist.add_hrect(
            y0=alert_ln,
            y1=epid_ln,
            fillcolor="rgba(237, 125, 49, 0.08)",
            line_width=0,
            layer="below",
        )
        fig_dist.add_hrect(
            y0=epid_ln,
            y1=max(y_upper_bound, epid_ln + 15),
            fillcolor="rgba(192, 0, 0, 0.07)",
            line_width=0,
            layer="below",
        )

    hist_palette_extra = ["#94A3B8", "#A855F7", "#06B6D4", "#F43F5E", "#64748B", "#14B8A6"]
    overlay_color_map = {}
    for idx_oy, oy in enumerate(sorted(selected_overlay_yrs)):
        if oy not in df_mat.columns:
            continue
        if oy == curr_yr - 2:
            c_oy, w_oy = "#8FAADC", 1.9
        elif oy == curr_yr - 1:
            c_oy, w_oy = "#70AD47", 2.3
        else:
            c_oy, w_oy = hist_palette_extra[idx_oy % len(hist_palette_extra)], 1.6
        overlay_color_map[oy] = c_oy

        fig_dist.add_trace(
            go.Scatter(
                x=x_me,
                y=df_mat[oy],
                mode="lines",
                name=str(oy),
                connectgaps=False,
                line=dict(color=c_oy, width=w_oy),
                hovertemplate=f"<b>{oy}:</b> %{{y:.0f}} kes<extra></extra>",
            )
        )

    if ab is not None:
        fig_dist.add_trace(
            go.Scatter(
                x=x_me,
                y=[mean_ln] * len(x_me),
                mode="lines",
                name=f"MEAN ({mean_ln})",
                line=dict(color="#7F7F7F", width=2.0, dash="dot"),
                hoverinfo="skip",
            )
        )
        if show_med_zones:
            fig_dist.add_trace(
                go.Scatter(
                    x=x_me,
                    y=[med_ln] * len(x_me),
                    mode="lines",
                    name=f"MEDIAN ({med_ln})",
                    line=dict(color="#6366F1", width=1.8, dash="dashdot"),
                    hoverinfo="skip",
                )
            )
        fig_dist.add_trace(
            go.Scatter(
                x=x_me,
                y=[alert_ln] * len(x_me),
                mode="lines",
                name=f"ALERT LEVEL ({alert_ln})",
                line=dict(color="#ED7D31", width=2.4, dash="dash"),
                hoverinfo="skip",
            )
        )
        fig_dist.add_trace(
            go.Scatter(
                x=x_me,
                y=[epid_ln] * len(x_me),
                mode="lines",
                name=f"EPID LEVEL ({epid_ln})",
                line=dict(color="#C00000", width=2.6, dash="solid"),
                hoverinfo="skip",
            )
        )

    y_curr_plot = [
        (df_mat.loc[idx_r, curr_yr] if int(df_mat.loc[idx_r, "ME"]) <= plot_end_me else np.nan)
        for idx_r in df_mat.index
    ]
    pt_colors = []
    pt_sizes = []
    curr_short_tags = []
    for me_v, val_c in zip(x_me, y_curr_plot):
        if pd.isna(val_c):
            pt_colors.append("#1F4E78")
            pt_sizes.append(6)
            curr_short_tags.append("")
        else:
            vc_int = int(round(val_c))
            if ab is not None:
                if vc_int >= epid_ln:
                    pt_colors.append("#C00000")
                    pt_sizes.append(8.5)
                    curr_short_tags.append(f" [EPID +{vc_int - epid_ln}]")
                elif vc_int >= alert_ln:
                    pt_colors.append("#ED7D31")
                    pt_sizes.append(7.5)
                    curr_short_tags.append(f" [ALERT +{vc_int - alert_ln}]")
                else:
                    pt_colors.append("#1F4E78")
                    pt_sizes.append(6.0)
                    curr_short_tags.append("")
            else:
                pt_colors.append("#1F4E78")
                pt_sizes.append(6.5)
                curr_short_tags.append("")

    fig_dist.add_trace(
        go.Scatter(
            x=x_me,
            y=y_curr_plot,
            mode="lines+markers",
            name=f"{curr_yr} (ME 1–{plot_end_me})",
            connectgaps=False,
            line=dict(color="#1F4E78", width=3.3),
            marker=dict(
                color=pt_colors,
                size=pt_sizes,
                line=dict(color="#ffffff", width=1.2),
            ),
            customdata=curr_short_tags,
            hovertemplate=f"<b>{curr_yr}: %{{y:.0f}} kes</b>%{{customdata}}<extra></extra>",
        )
    )

    if hide_partial_wk and is_partial and max_me_data > plot_end_me:
        fig_dist.add_trace(
            go.Scatter(
                x=[max_me_data],
                y=[info["partial_me_cases"]],
                mode="markers",
                name=f"ME {max_me_data}* (Separa {info['partial_days_count']}/7h)",
                marker=dict(
                    symbol="diamond-open",
                    size=10,
                    color="#1F4E78",
                    line=dict(width=2.2, color="#1F4E78"),
                ),
                hovertemplate=f"<b>{curr_yr} (ME {max_me_data}* Separa {info['partial_days_count']}/7h):</b> %{{y:.0f}} kes<extra></extra>",
            )
        )

    week_hud_payload = {}
    for idx_r in df_mat.index:
        me_num = int(df_mat.loc[idx_r, "ME"])
        raw_c_val = df_mat.loc[idx_r, curr_yr]
        is_part_wk = bool(is_partial and me_num == max_me_data and max_me_data > last_comp_me)
        me_disp = f"ME {me_num:02d}*" if is_part_wk else f"ME {me_num:02d}"

        if pd.notna(raw_c_val):
            vc_i = int(round(float(raw_c_val)))
            c_txt = f"{vc_i} kes" + (f" (Separa {info['partial_days_count']}/7h)" if is_part_wk else "")
            if ab is not None:
                d_mean = vc_i - mean_ln
                mean_cmp = f"{d_mean:+d} vs Mean ({mean_ln})"
                if vc_i >= epid_ln:
                    z_txt = f"🚨 ZON EPID (+{vc_i - epid_ln} vs {epid_ln})"
                    z_bg, z_fg = "#fee2e2", "#991b1b"
                elif vc_i >= alert_ln:
                    z_txt = f"⚠️ ZON ALERT (+{vc_i - alert_ln} vs {alert_ln})"
                    z_bg, z_fg = "#ffedd5", "#9a3412"
                else:
                    z_txt = f"🟢 Bawah Alert ({vc_i - alert_ln} vs {alert_ln})"
                    z_bg, z_fg = "#dcfce7", "#166534"
            else:
                mean_cmp = ""
                z_txt, z_bg, z_fg = "Data Semasa", "#e0f2fe", "#075985"
        else:
            c_txt = "Belum tiba"
            mean_cmp = ""
            z_txt, z_bg, z_fg = "Minggu Hadapan", "#f1f5f9", "#64748b"

        ov_items = []
        for oy in sorted(selected_overlay_yrs):
            if oy in df_mat.columns:
                ov_v = df_mat.loc[idx_r, oy]
                ov_items.append({
                    "yr": str(oy),
                    "val": f"{int(round(float(ov_v)))} kes" if pd.notna(ov_v) else "-",
                    "col": overlay_color_map.get(oy, "#475569"),
                })

        week_hud_payload[str(me_num)] = {
            "me_lbl": me_disp,
            "curr_yr": str(curr_yr),
            "curr_val": c_txt,
            "zone_txt": z_txt,
            "zone_bg": z_bg,
            "zone_fg": z_fg,
            "mean_cmp": mean_cmp,
            "overlays": ov_items,
            "thresh": (
                f"Mean: {mean_ln}"
                + (f" • Median: {med_ln}" if show_med_zones else "")
                + f" • Alert: {alert_ln} • Epid: {epid_ln}"
                if ab is not None
                else ""
            ),
        }

    default_hud_me = str(last_ev_me)
    st.markdown(
        f'<div id="{hud_dom_id}" class="dw-epid-live-hud" '
        f'style="background:linear-gradient(90deg,rgba(240,249,255,0.96),rgba(255,255,255,0.96));'
        f'border:1px solid rgba(14,165,233,0.35);border-left:4px solid #0284c7;border-radius:11px;'
        f'padding:7px 12px;margin:2px 0 6px 0;font-size:0.79rem;color:#0f172a;'
        f'box-shadow:0 4px 14px rgba(15,23,42,0.04);">'
        f'🔍 <b>Bacaan Minggu Epid (Sifar-Lindung):</b> Gerakkan kursor merentas graf di bawah untuk membaca angka tepat setiap minggu di sini tanpa sebarang kotak menutup garisan.'
        f'</div>',
        unsafe_allow_html=True,
    )

    fig_dist.update_xaxes(
        title="Minggu Epidemiologi (ME 1 – ME 53)",
        tickmode="array",
        tickvals=list(range(1, 54, 2)),
        ticktext=[str(m) for m in range(1, 54, 2)],
        range=[0.5, 53.5],
        gridcolor="rgba(203, 213, 225, 0.45)",
        showspikes=True,
        spikemode="across",
        spikesnap="cursor",
        spikethickness=1.3,
        spikedash="dot",
        spikecolor="#0284c7",
    )
    fig_dist.update_yaxes(
        title="Kes Denggi Berdaftar Mingguan",
        rangemode="tozero",
        gridcolor="rgba(203, 213, 225, 0.45)",
    )
    fig_dist.update_layout(
        meta={"dw_epid_hud_id": hud_dom_id},
        height=430,
        margin=dict(t=26, b=16, l=12, r=14),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="rgba(15, 23, 42, 0.88)",
            bordercolor="rgba(56, 189, 248, 0.55)",
            font=dict(size=11, color="#f8fafc"),
        ),
        paper_bgcolor="rgba(255,255,255,0.86)",
        plot_bgcolor="rgba(255,255,255,0.65)",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            font=dict(size=11.5),
        ),
    )
    st.plotly_chart(
        fig_dist,
        use_container_width=True,
        key=f"dw_dist_epid_alert_chart_{curr_yr}_{plot_end_me}_{base_mode_code}_{show_med_zones}",
    )

    components.html(
        f"""
        <script>
        (function() {{
            const win = window.parent;
            const doc = win.document;
            const hudId = {json.dumps(hud_dom_id)};
            const weekMap = {json.dumps(week_hud_payload)};
            const defaultMe = {json.dumps(default_hud_me)};

            if (!doc.getElementById('dw-ep-no-overlap-style')) {{
                const st = doc.createElement('style');
                st.id = 'dw-ep-no-overlap-style';
                st.textContent = `
                    .js-plotly-plot.dw-hide-floating-hover .hoverlayer .hovertext {{
                        display: none !important;
                        opacity: 0 !important;
                        pointer-events: none !important;
                    }}
                    .dw-ep-hud-btn {{
                        background: #e2e8f0;
                        color: #1e293b;
                        border: 1px solid #cbd5e1;
                        border-radius: 999px;
                        padding: 2px 9px;
                        font-size: 0.71rem;
                        font-weight: 700;
                        cursor: pointer;
                        margin-left: 4px;
                    }}
                    .dw-ep-hud-btn:hover {{
                        background: #bae6fd;
                        border-color: #0284c7;
                        color: #0369a1;
                    }}
                `;
                doc.head.appendChild(st);
            }}

            if (win.__dwEpShowCursorBox === undefined) {{
                win.__dwEpShowCursorBox = false;
            }}

            function esc(s) {{
                const d = doc.createElement('div');
                d.textContent = (s === null || s === undefined) ? '' : String(s);
                return d.innerHTML;
            }}

            function renderWeekHud(hudEl, plotEl, meKey, isPinned) {{
                const d = weekMap[String(meKey)];
                if (!d || !hudEl) return;
                hudEl._curMe = String(meKey);

                let ovHtml = '';
                if (Array.isArray(d.overlays)) {{
                    d.overlays.forEach(o => {{
                        ovHtml += '<span style="background:#ffffff;border:1px solid #cbd5e1;border-radius:6px;padding:1px 7px;font-size:0.75rem;">' +
                            '<span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:' + esc(o.col) + ';margin-right:4px;"></span>' +
                            '<b>' + esc(o.yr) + ':</b> ' + esc(o.val) + '</span>';
                    }});
                }}

                const meanHtml = d.mean_cmp
                    ? ('<span style="background:#ffffff;border:1px solid #cbd5e1;border-radius:6px;padding:1px 7px;font-size:0.75rem;color:#334155;">⚖️ <b>' + esc(d.mean_cmp) + '</b></span>')
                    : '';
                const threshHtml = d.thresh
                    ? ('<span style="font-size:0.73rem;color:#475569;margin-left:4px;">(' + esc(d.thresh) + ')</span>')
                    : '';

                const pinBadge = isPinned
                    ? '<span style="background:#fef3c7;color:#92400e;border:1px solid #f59e0b;border-radius:999px;padding:1px 8px;font-size:0.7rem;font-weight:800;">📌 DIKUNCI</span><button type="button" class="dw-ep-hud-btn dw-ep-unpin">✖ Lepas</button>'
                    : '<span style="font-size:0.71rem;color:#64748b;">Klik titik pada graf untuk kunci</span>';
                const boxLbl = win.__dwEpShowCursorBox ? '💬 Kotak Kursor: Ringkas' : '💬 Kotak Kursor: Mati (Sifar-Lindung)';

                hudEl.style.borderLeftColor = isPinned ? '#d97706' : '#0284c7';
                hudEl.innerHTML =
                    '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;">' +
                        '<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px;">' +
                            '<span style="background:#0f172a;color:#ffffff;font-weight:800;font-size:0.77rem;padding:2px 9px;border-radius:6px;">' + esc(d.me_lbl) + '</span>' +
                            '<span style="background:#ffffff;border:1.5px solid #1F4E78;border-radius:6px;padding:1px 8px;font-size:0.79rem;"><b>' + esc(d.curr_yr) + ':</b> <b style="color:#1F4E78;font-size:0.84rem;">' + esc(d.curr_val) + '</b></span>' +
                            '<span style="background:' + esc(d.zone_bg) + ';color:' + esc(d.zone_fg) + ';font-weight:800;font-size:0.73rem;padding:2px 8px;border-radius:999px;">' + esc(d.zone_txt) + '</span>' +
                            meanHtml + ovHtml + threshHtml +
                        '</div>' +
                        '<div style="display:flex;align-items:center;gap:4px;">' +
                            pinBadge +
                            '<button type="button" class="dw-ep-hud-btn dw-ep-toggle-box" title="Papar atau sembunyikan kotak kecil pada kursor">' + boxLbl + '</button>' +
                        '</div>' +
                    '</div>';

                const btnBox = hudEl.querySelector('.dw-ep-toggle-box');
                if (btnBox) {{
                    btnBox.addEventListener('click', function(ev) {{
                        ev.stopPropagation();
                        win.__dwEpShowCursorBox = !win.__dwEpShowCursorBox;
                        if (plotEl) {{
                            if (win.__dwEpShowCursorBox) plotEl.classList.remove('dw-hide-floating-hover');
                            else plotEl.classList.add('dw-hide-floating-hover');
                        }}
                        renderWeekHud(hudEl, plotEl, hudEl._curMe || defaultMe, hudEl.dataset.pinned === '1');
                    }});
                }}
                const btnUnpin = hudEl.querySelector('.dw-ep-unpin');
                if (btnUnpin) {{
                    btnUnpin.addEventListener('click', function(ev) {{
                        ev.stopPropagation();
                        hudEl.dataset.pinned = '0';
                        renderWeekHud(hudEl, plotEl, hudEl._curMe || defaultMe, false);
                    }});
                }}
            }}

            function tryBindEpidPlot() {{
                const hudEl = doc.getElementById(hudId);
                if (!hudEl) return false;

                const plots = doc.querySelectorAll('.js-plotly-plot');
                let targetPlot = null;
                for (const p of plots) {{
                    if (p.layout && p.layout.meta && p.layout.meta.dw_epid_hud_id === hudId) {{
                        targetPlot = p;
                        break;
                    }}
                }}
                if (!targetPlot || typeof targetPlot.on !== 'function') return false;
                if (targetPlot.dataset.dwEpidBound === '1') return true;
                targetPlot.dataset.dwEpidBound = '1';

                if (!win.__dwEpShowCursorBox) {{
                    targetPlot.classList.add('dw-hide-floating-hover');
                }}
                renderWeekHud(hudEl, targetPlot, defaultMe, false);

                targetPlot.on('plotly_hover', function(ev) {{
                    if (hudEl.dataset.pinned === '1') return;
                    if (ev && ev.points && ev.points.length > 0) {{
                        const xVal = Math.round(Number(ev.points[0].x));
                        if (weekMap[String(xVal)]) {{
                            renderWeekHud(hudEl, targetPlot, String(xVal), false);
                        }}
                    }}
                }});

                targetPlot.on('plotly_click', function(ev) {{
                    if (ev && ev.points && ev.points.length > 0) {{
                        const xVal = String(Math.round(Number(ev.points[0].x)));
                        if (!weekMap[xVal]) return;
                        const wasSamePin = (hudEl.dataset.pinned === '1' && hudEl._curMe === xVal);
                        hudEl.dataset.pinned = wasSamePin ? '0' : '1';
                        renderWeekHud(hudEl, targetPlot, xVal, !wasSamePin);
                    }}
                }});
                return true;
            }}

            if (!tryBindEpidPlot()) {{
                let tries = 0;
                const tmr = setInterval(() => {{
                    tries += 1;
                    if (tryBindEpidPlot() || tries > 25) clearInterval(tmr);
                }}, 220);
            }}
        }})();
        </script>
        """,
        height=0,
    )

    if ab is not None and len(eval_vals) > 0:
        recent_4 = eval_vals[-4:] if len(eval_vals) >= 4 else eval_vals
        prev_4 = eval_vals[-8:-4] if len(eval_vals) >= 8 else eval_vals[: max(len(eval_vals) - 4, 1)]
        r4_mean = float(np.mean(recent_4))
        p4_mean = float(np.mean(prev_4)) if len(prev_4) > 0 else r4_mean
        arah_4m = (
            "menurun"
            if r4_mean < p4_mean - 1.0
            else ("meningkat" if r4_mean > p4_mean + 1.0 else "stabil/mendatar")
        )
        st.markdown(
            render_ai_conclusion_box(
                f"Rumusan Epidemiologi Keluk Daerah {curr_yr} ({eval_scope_lbl})",
                f"Berdasarkan baseline 5 tahun <b>{base_span_txt}</b> (<b>N = {ab['n_weeks']} minggu</b>; Mean = <b>{mean_ln}</b>, "
                f"Alert = <b>{alert_ln}</b>, Epid = <b>{epid_ln}</b>), beban mingguan <b>{curr_yr}</b> mencatatkan purata "
                f"<b>{eval_mean:.2f} kes/minggu</b> dengan kemuncak pada <b>ME {pk_me:02d} ({pk_val} kes)</b>. "
                f"Sebanyak <b>{len(mes_ge_alert)} minggu</b> mencecah/melepasi Garisan Amaran (≥{alert_ln} kes) termasuk "
                f"<b>{len(mes_ge_epid)} minggu</b> yang melepasi Garisan Wabak Epid (≥{epid_ln} kes). "
                f"Purata 4 minggu lengkap terkini bergerak <b>{arah_4m} ({r4_mean:.1f} vs {p4_mean:.1f} kes/mgu)</b>, "
                f"dengan bacaan minggu lengkap terakhir pada <b>ME {last_ev_me:02d} = {last_ev_val} kes</b>.",
            ),
            unsafe_allow_html=True,
        )

    with st.expander(
        f"📊 Jadual Audit Formula Baseline ({base_span_txt}), Ringkasan Tahunan & Top 10 Lokaliti ({curr_yr})",
        expanded=False,
    ):
        au_c1, au_c2 = st.columns([1.35, 1.0])
        with au_c1:
            if s_all is not None and s_52 is not None:
                st.markdown("**1️⃣ Jadual Audit Parameter & Formula Baseline 5-Tahun (Perbandingan Semua Minggu vs ME 1–52):**")
                df_form_audit = pd.DataFrame(
                    [
                        {
                            "Parameter Baseline": f"Jumlah Kes Berdaftar ({base_span_txt})",
                            "Formula Rujukan Excel": "=SUM(B2:F54)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['total_cases']:,}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['total_cases']:,}",
                        },
                        {
                            "Parameter Baseline": "Bilangan Minggu Epidemiologi (N)",
                            "Formula Rujukan Excel": "=COUNT(B2:F54)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": str(s_all["n_weeks"]),
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": str(s_52["n_weeks"]),
                        },
                        {
                            "Parameter Baseline": "Purata Mingguan / Mean (Tepat → Bundar)",
                            "Formula Rujukan Excel": "=ROUND(AVERAGE(B2:F54), 0)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['mean_exact']:.2f} → {s_all['mean_round']}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['mean_exact']:.2f} → {s_52['mean_round']}",
                        },
                        {
                            "Parameter Baseline": "Median Kes Mingguan",
                            "Formula Rujukan Excel": "=MEDIAN(B2:F54)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['median_exact']:.1f}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['median_exact']:.1f}",
                        },
                        {
                            "Parameter Baseline": "Sisihan Piawai Sampel (1 SD / 2 SD)",
                            "Formula Rujukan Excel": "=STDEV(B2:F54)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['sd_exact']:.2f} / {s_all['sd2_exact']:.2f}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['sd_exact']:.2f} / {s_52['sd2_exact']:.2f}",
                        },
                        {
                            "Parameter Baseline": "GARISAN AMARAN / ALERT (Mean + 1 SD)",
                            "Formula Rujukan Excel": "=ROUND(AVERAGE()+STDEV(), 0)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['alert_exact']:.2f} → {s_all['alert_round']}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['alert_exact']:.2f} → {s_52['alert_round']}",
                        },
                        {
                            "Parameter Baseline": "GARISAN WABAK / EPID (Mean + 2 SD)",
                            "Formula Rujukan Excel": "=ROUND(AVERAGE()+2*STDEV(), 0)",
                            f"Semua Minggu ({s_all['n_weeks']} ME)": f"{s_all['epid_exact']:.2f} → {s_all['epid_round']}",
                            f"ME 1–52 Sahaja ({s_52['n_weeks']} ME)": f"{s_52['epid_exact']:.2f} → {s_52['epid_round']}",
                        },
                    ]
                )
                st.markdown(df_to_styled_html_table(df_form_audit), unsafe_allow_html=True)
                st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

            st.markdown(f"**2️⃣ Ringkasan Statistik Tahunan Multi-Tahun (Kumulatif Setara ME 1–{last_comp_me}):**")
            yr_sum_rows = []
            for y_it in info["avail_yrs"]:
                if y_it < curr_yr:
                    s_y = df_mat[y_it].dropna()
                    s_same = df_mat.loc[df_mat["ME"] <= last_comp_me, y_it].dropna()
                    pk_m_y = int(df_mat.loc[s_y.idxmax(), "ME"]) if not s_y.empty else 1
                    yr_sum_rows.append(
                        {
                            "Tahun": str(y_it),
                            "Minggu Epid": int(len(s_y)),
                            "Jumlah Kes": int(round(float(s_y.sum()))),
                            f"Kumulatif ME 1–{last_comp_me}": int(round(float(s_same.sum()))),
                            "Purata": round(float(s_y.mean()), 2) if len(s_y) > 0 else 0.0,
                            "Median": round(float(s_y.median()), 1) if len(s_y) > 0 else 0.0,
                            "SD": round(float(s_y.std(ddof=1)), 2) if len(s_y) > 1 else 0.0,
                            "Minggu Puncak": f"{int(s_y.max())} (ME {pk_m_y:02d})" if not s_y.empty else "-",
                        }
                    )
                else:
                    s_comp = df_mat.loc[df_mat["ME"] <= last_comp_me, curr_yr].dropna()
                    if not s_comp.empty:
                        pk_mc = int(df_mat.loc[s_comp.idxmax(), "ME"])
                        yr_sum_rows.append(
                            {
                                "Tahun": f"{curr_yr} (ME 1–{last_comp_me} Lengkap)" if is_partial else f"{curr_yr} (ME 1–{last_comp_me})",
                                "Minggu Epid": int(len(s_comp)),
                                "Jumlah Kes": int(round(float(s_comp.sum()))),
                                f"Kumulatif ME 1–{last_comp_me}": int(round(float(s_comp.sum()))),
                                "Purata": round(float(s_comp.mean()), 2),
                                "Median": round(float(s_comp.median()), 1),
                                "SD": round(float(s_comp.std(ddof=1)), 2) if len(s_comp) > 1 else 0.0,
                                "Minggu Puncak": f"{int(s_comp.max())} (ME {pk_mc:02d})",
                            }
                        )
                    if is_partial and max_me_data > last_comp_me:
                        s_ytd = df_mat.loc[df_mat["ME"] <= max_me_data, curr_yr].dropna()
                        pk_my = int(df_mat.loc[s_ytd.idxmax(), "ME"])
                        yr_sum_rows.append(
                            {
                                "Tahun": f"{curr_yr} (ME 1–{max_me_data}* YTD)",
                                "Minggu Epid": int(len(s_ytd)),
                                "Jumlah Kes": int(round(float(s_ytd.sum()))),
                                f"Kumulatif ME 1–{last_comp_me}": int(round(float(s_comp.sum()))) if not s_comp.empty else 0,
                                "Purata": round(float(s_ytd.mean()), 2),
                                "Median": round(float(s_ytd.median()), 1),
                                "SD": round(float(s_ytd.std(ddof=1)), 2) if len(s_ytd) > 1 else 0.0,
                                "Minggu Puncak": f"{int(s_ytd.max())} (ME {pk_my:02d})",
                            }
                        )
            st.markdown(df_to_styled_html_table(pd.DataFrame(yr_sum_rows)), unsafe_allow_html=True)

        with au_c2:
            st.markdown(f"**3️⃣ Top 10 Lokaliti Beban Kes Tertinggi ({curr_yr} YTD, N = {ytd_all_tot:,}):**")
            df_curr_cases = info["df_upto"][info["df_upto"]["_ep_yr"] == curr_yr].copy()
            if not df_curr_cases.empty and "Lokaliti (Alamat Semasa)" in df_curr_cases.columns:
                parl_col = "Mukim/Zon (Alamat Semasa)" if "Mukim/Zon (Alamat Semasa)" in df_curr_cases.columns else None
                top_lok_grp = (
                    df_curr_cases.groupby("Lokaliti (Alamat Semasa)")
                    .agg(
                        Kes=("_ep_me", "size"),
                        Parlimen=(
                            (parl_col, lambda s: format_parlimen(s.dropna().iloc[0]) if not s.dropna().empty else "-")
                            if parl_col
                            else ("_ep_me", lambda _: "-")
                        ),
                    )
                    .sort_values("Kes", ascending=False)
                    .head(10)
                    .reset_index()
                )
                top10_disp = pd.DataFrame(
                    {
                        "#": range(1, len(top_lok_grp) + 1),
                        "Lokaliti": top_lok_grp["Lokaliti (Alamat Semasa)"].apply(clean_locality_display),
                        "Parlimen": top_lok_grp["Parlimen"],
                        f"Kes {curr_yr}": top_lok_grp["Kes"].astype(int),
                        "% Daerah": (top_lok_grp["Kes"] / max(ytd_all_tot, 1) * 100.0).map(lambda v: f"{v:.1f}%"),
                    }
                )
                st.markdown(df_to_styled_html_table(top10_disp), unsafe_allow_html=True)
            else:
                st.info("Tiada maklumat lokaliti tahun semasa.")

            st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
            df_export_mat = df_mat.copy()
            if ab is not None:
                df_export_mat["MEAN"] = mean_ln
                df_export_mat["MEDIAN"] = med_ln
                df_export_mat["ALERT_LEVEL"] = alert_ln
                df_export_mat["EPID_LEVEL"] = epid_ln
            csv_mat_bytes = df_export_mat.to_csv(index=False).encode("utf-8-sig")
            st.download_button(
                label="📥 Muat Turun Jadual Matriks ME 1–53 & Garisan Alert/Epid (.CSV)",
                data=csv_mat_bytes,
                file_name=f"Keluk_Epidemik_Alert_Epid_PKD_{curr_yr}.csv",
                mime="text/csv",
                key=f"dl_dw_epid_alert_csv_{curr_yr}",
                use_container_width=True,
            )


DENGUE_DELEGATE_STUB = (
    "def read_raw_bytes(raw_bytes, file_name):\n"
    "    return _PKD_DW_READ_RAW_BYTES(raw_bytes, file_name)\n\n"
    "def load_data(uploaded_file):\n"
    "    return _PKD_DW_READ_RAW_BYTES(uploaded_file.getvalue(), uploaded_file.name)\n\n"
    "def load_historical_data():\n"
    "    return _PKD_DW_LOAD_HIST()\n\n"
    "def merge_datasets(df_hist, df_current):\n"
    "    return _PKD_DW_MERGE(df_hist, df_current)\n"
)


def _apply_surveillance_2027_rollover_patches(src: str) -> str:
    """Menjadikan SurveillanceWatch bebas tahun statik (2025/2026) untuk peralihan lancar ke 2027 dan seterusnya."""
    src = src.replace(
        '        "data_sejarah.csv",\n        "data_sejarah.xlsx",\n        "data_sejarah.xls",\n        "historical_data.csv",\n        "historical_data.xlsx",',
        '        "survelan_sejarah.csv",\n        "survelan_sejarah.xlsx",\n        "survelan_sejarah.xls",',
        1,
    )

    old_repo_branch = (
        '                if parsed["kind"] == "enotis":\n'
        '                    enotis_list.append(parsed["df"])\n'
        '                else:\n'
        '                    local_bundles.append(parsed["bundle"])\n'
        '                loaded_names.append(fn)'
    )
    new_repo_branch = (
        '                if parsed["kind"] == "enotis":\n'
        '                    if parsed["df"] is not None and not parsed["df"].empty:\n'
        '                        enotis_list.append(parsed["df"])\n'
        '                        loaded_names.append(fn)\n'
        '                else:\n'
        '                    local_bundles.append(parsed["bundle"])\n'
        '                    loaded_names.append(fn)'
    )
    if old_repo_branch in src:
        src = src.replace(old_repo_branch, new_repo_branch, 1)

    src = src.replace(
        "if uploaded_files or base_enotis or base_local:",
        "if uploaded_files:",
        1,
    )

    helper_yr = (
        'def _pkd_infer_wb_year(dt_ser, src_nm=""):\n'
        '    try:\n'
        '        if dt_ser is not None:\n'
        '            v_yrs = pd.to_datetime(dt_ser, errors="coerce").dropna().dt.year\n'
        '            v_yrs = v_yrs[(v_yrs >= 2018) & (v_yrs <= 2100)]\n'
        '            if not v_yrs.empty:\n'
        '                return int(v_yrs.mode().iloc[0])\n'
        '    except Exception:\n'
        '        pass\n'
        '    m_y = re.search(r"(20\\d{2})", str(src_nm or ""))\n'
        '    if m_y:\n'
        '        return int(m_y.group(1))\n'
        '    return int(get_today_malaysia().year)\n\n\n'
    )
    if "def detect_and_parse_sentinel_bytes(" in src and "def _pkd_infer_wb_year(" not in src:
        src = src.replace(
            "@st.cache_data(show_spinner=False)\ndef detect_and_parse_sentinel_bytes(",
            helper_yr + "@st.cache_data(show_spinner=False)\ndef detect_and_parse_sentinel_bytes(",
            1,
        )

    src = src.replace(
        "yr_num = tkh_in.fillna(tkh_ac).fillna(tkh_on).dt.year.fillna(2026)",
        "yr_num = tkh_in.fillna(tkh_ac).fillna(tkh_on).dt.year.fillna(_pkd_infer_wb_year(tkh_in.fillna(tkh_ac).fillna(tkh_on), source_name))",
    )
    src = src.replace(
        '"Epid_Tahun": t_b.dt.year.fillna(2026).values,',
        '"Epid_Tahun": t_b.dt.year.fillna(_pkd_infer_wb_year(t_b, source_name)).values,',
    )
    src = src.replace(
        '"Epid_Tahun": t_kej.fillna(t_tamat).dt.year.fillna(2026).astype(int).values,',
        '"Epid_Tahun": t_kej.fillna(t_tamat).dt.year.fillna(_pkd_infer_wb_year(t_kej.fillna(t_tamat), source_name)).astype(int).values,',
    )

    old_ic_block = (
        '            ages, agrps, gends = [], [], []\n'
        '            for ic_n, raw_k in zip(df_p["IC_Norm"], df_p["No_KP"]):\n'
        '                if len(ic_n) == 12 and not re.search(r"[A-Za-z]", str(raw_k)):\n'
        '                    yy, mm, dd = int(ic_n[:2]), int(ic_n[2:4]), int(ic_n[4:6])\n'
        '                    if 1 <= mm <= 12 and 1 <= dd <= 31:\n'
        '                        byr = (2000 + yy) if yy <= 26 else (1900 + yy)\n'
        '                        ag = 2026 - byr'
    )
    new_ic_block = (
        '            _ref_yr_ic = _pkd_infer_wb_year(df_p.get("Tkh_Sampel"), file_name) if "_pkd_infer_wb_year" in globals() else int(get_today_malaysia().year)\n'
        '            _yy_cut = _ref_yr_ic % 100\n'
        '            ages, agrps, gends = [], [], []\n'
        '            for ic_n, raw_k in zip(df_p["IC_Norm"], df_p["No_KP"]):\n'
        '                if len(ic_n) == 12 and not re.search(r"[A-Za-z]", str(raw_k)):\n'
        '                    yy, mm, dd = int(ic_n[:2]), int(ic_n[2:4]), int(ic_n[4:6])\n'
        '                    if 1 <= mm <= 12 and 1 <= dd <= 31:\n'
        '                        byr = (2000 + yy) if yy <= _yy_cut else (1900 + yy)\n'
        '                        ag = max(_ref_yr_ic - byr, 0)'
    )
    src = src.replace(old_ic_block, new_ic_block, 1)

    old_kl_top = (
        '    sh_2026 = next((orig_s for k_up, orig_s in sh_map.items() if "2026" in k_up and "KUALA LUMPUR" in k_up), None)\n'
        '    sh_2025 = next((orig_s for k_up, orig_s in sh_map.items() if "2026" not in k_up and "KUALA LUMPUR" in k_up), None)\n'
        '    if sh_2026 is not None or sh_2025 is not None:'
    )
    new_kl_top = (
        '    _kl_yeared, _kl_plain = [], []\n'
        '    for _k_up, _orig_s in sh_map.items():\n'
        '        if "KUALA LUMPUR" in _k_up:\n'
        '            _m_sh_yr = re.search(r"(20\\d{2})", _k_up)\n'
        '            if _m_sh_yr:\n'
        '                _kl_yeared.append((int(_m_sh_yr.group(1)), _orig_s))\n'
        '            else:\n'
        '                _kl_plain.append(_orig_s)\n'
        '    _kl_yeared.sort(key=lambda x: x[0], reverse=True)\n'
        '    _m_fn_yr = re.search(r"(20\\d{2})", str(file_name or ""))\n'
        '    _def_fn_yr = int(_m_fn_yr.group(1)) if _m_fn_yr else int(get_today_malaysia().year)\n'
        '    if _kl_yeared:\n'
        '        _cur_kl_yr, sh_2026 = _kl_yeared[0]\n'
        '        if len(_kl_yeared) >= 2:\n'
        '            _prev_kl_yr, sh_2025 = _kl_yeared[1]\n'
        '        elif _kl_plain:\n'
        '            _prev_kl_yr, sh_2025 = _cur_kl_yr - 1, _kl_plain[0]\n'
        '        else:\n'
        '            _prev_kl_yr, sh_2025 = _cur_kl_yr - 1, None\n'
        '    elif _kl_plain:\n'
        '        _cur_kl_yr, sh_2026 = _def_fn_yr, _kl_plain[0]\n'
        '        _prev_kl_yr, sh_2025 = (_def_fn_yr - 1, _kl_plain[1]) if len(_kl_plain) >= 2 else (_def_fn_yr - 1, None)\n'
        '    else:\n'
        '        _cur_kl_yr, _prev_kl_yr, sh_2026, sh_2025 = _def_fn_yr, _def_fn_yr - 1, None, None\n'
        '    if sh_2026 is not None or sh_2025 is not None:'
    )
    src = src.replace(old_kl_top, new_kl_top, 1)
    src = src.replace(
        "        df_c26 = _parse_master_sheet(sh_2026, 2026)\n        df_c25 = _parse_master_sheet(sh_2025, 2025)",
        "        df_c26 = _parse_master_sheet(sh_2026, _cur_kl_yr)\n        df_c25 = _parse_master_sheet(sh_2025, _prev_kl_yr)",
        1,
    )

    src = src.replace('_v="v2_sentinel_2026"', '_v="v4_sentinel_2027_ready"', 1)
    src = src.replace('_cache_v="v9_tamat_due_28nov"', '_cache_v="v11_2027_rollover_ready"', 1)

    ui_swaps = [
        ("Indikator POA CDC 2026", "Indikator POA CDC"),
        ("Indikator POA Survelan 2026", "Indikator POA Survelan"),
        ("POA Cawangan Survelan 2026", "POA Cawangan Survelan"),
        ("POA CDC 2026", "POA CDC"),
        ("POA Survelan 2026", "POA Survelan"),
        ("Pelan Tindakan 2026", "Pelan Tindakan"),
        ("RETEN SENTINEL 2026.xlsx", "RETEN SENTINEL (Tahun Semasa).xlsx"),
        ("RETEN SENTINEL ILI & AGE JKWPKL&P 2026.xlsx", "RETEN SENTINEL ILI & AGE JKWPKL&P.xlsx"),
        ("Paras Alert Sejarah 2025", "Paras Alert Sejarah (Tahun Sebelum)"),
        ("Ambang Alert 2025", "Ambang Alert Sejarah"),
        ("Paras Alert Keseluruhan 2025", "Paras Alert Keseluruhan (Sejarah)"),
        ("Paras Alert/Action Sejarah 2025", "Paras Alert/Action Sejarah"),
        ("Alert 2025 (+1SD)", "Alert Sejarah (+1SD)"),
        ("Action 2025 (+2SD)", "Action Sejarah (+2SD)"),
        ("Paras Alert AGE 2025", "Paras Alert AGE (Sejarah)"),
        ("Paras Action AGE 2025", "Paras Action AGE (Sejarah)"),
        ("(2025–2026)", "(Multi-Tahun)"),
    ]
    for old_s, new_s in ui_swaps:
        src = src.replace(old_s, new_s)

    return src


@st.cache_resource(show_spinner=False)
def get_compiled_child_module(filepath: str, mtime: float, _patch_ver: str = "v11_slide_archive_live"):
    """Mengkompil skrip DengueWatch atau SurveillanceWatch sekali sahaja tanpa blok string bersarang."""
    with open(filepath, "r", encoding="utf-8") as f:
        src = f.read()

    # Halang listener lama di dalam skrip anak daripada membuka gelembung di atas kanvas graf Plotly
    src = src.replace("target.closest('[data-testid=\"stPlotlyChart\"]')", "null")

    if os.path.basename(filepath) == DENGUE_FILE_PATH:
        pat_hist = re.compile(
            r"(?:@st\.cache_data[^\n]*\n)?def read_raw_bytes\(raw_bytes,\s*file_name\):.*?(?=\ndef parse_address\(address\):)",
            re.DOTALL,
        )
        if pat_hist.search(src):
            src = pat_hist.sub(lambda _: DENGUE_DELEGATE_STUB, src, count=1)

        pat_gps_hook = re.compile(
            r"(^([ \t]*)# --- PETA INTERAKTIF KLUSTER & HOTSPOT GPS MALAYSIA[^\n]*\n)",
            re.MULTILINE,
        )
        call_stmt = "_PKD_DW_RENDER_EPID_CURVE(df, active_rep_ts, data_ref_date, globals())"
        if pat_gps_hook.search(src) and call_stmt not in src:
            src = pat_gps_hook.sub(
                lambda m: f"{m.group(2)}{call_stmt}\n\n{m.group(1)}",
                src,
                count=1,
            )

        old_slider = (
            '                                yr_state_key = f"yr_slider_{pilihan_lokaliti}"\n'
            '                                if yr_state_key not in st.session_state:\n'
            '                                    st.session_state[yr_state_key] = (min_yr_plot, max_yr_plot)'
        )
        new_slider = (
            '                                yr_state_key = f"yr_slider_{pilihan_lokaliti}"\n'
            '                                yr_bounds_key = f"_yr_bounds_{pilihan_lokaliti}"\n'
            '                                if (yr_state_key not in st.session_state) or (st.session_state.get(yr_bounds_key) != (min_yr_plot, max_yr_plot)):\n'
            '                                    st.session_state[yr_state_key] = (min_yr_plot, max_yr_plot)\n'
            '                                    st.session_state[yr_bounds_key] = (min_yr_plot, max_yr_plot)'
        )
        if old_slider in src:
            src = src.replace(old_slider, new_slider, 1)

        src = src.replace(
            '"Seret Julat Tahun (2021 hingga 2026):"',
            'f"Seret Julat Tahun ({min_yr_plot} hingga {max_yr_plot}):"',
        )
        src = src.replace(
            'sub_str="Pernah lewat sebelum ini (2021–2026)",',
            'sub_str=f"Pernah lewat sebelum ini (Sejarah–{target_yr_disp})",',
        )
        src = src.replace(
            "kekerapan episod wabak (2021–2026)",
            "kekerapan episod wabak (Sejarah Multi-Tahun)",
        )
        if os.path.exists("dengue_slide_archive.py"):
              import dengue_slide_archive as _dsa
              src = _dsa.apply_dengue_slide_archive_hooks(src)
    
    elif os.path.basename(filepath) == SURVELAN_FILE_PATH:
        src = _apply_surveillance_2027_rollover_patches(src)

    return compile(src, filepath, "exec")


# =========================================================
# PORTAL TOOLTIP TERAPUNG BERSEPADU (CHART-SAFE V3 — SIFAR LINDUNG GRAF)
# =========================================================
components.html(
    """
    <script>
    (function() {
        const doc = window.parent.document;
        const win = window.parent;

        const legacyPortal = doc.getElementById('dw-global-tooltip-portal');
        if (legacyPortal) {
            legacyPortal.remove();
        }

        let styleEl = doc.getElementById('dw-portal-style-v3');
        if (!styleEl) {
            styleEl = doc.createElement('style');
            styleEl.id = 'dw-portal-style-v3';
            styleEl.textContent = `
                .ai-graph-info-strip {
                    cursor: default !important;
                }
                .ai-graph-info-strip .ai-card-pill {
                    cursor: pointer !important;
                    transition: background-color 0.18s ease, color 0.18s ease !important;
                }
                .ai-graph-info-strip .ai-card-pill:hover {
                    background-color: #0284c7 !important;
                    color: #ffffff !important;
                }
                @media print {
                    #dw-global-tooltip-portal-v3 { display: none !important; }
                }
                #dw-global-tooltip-portal-v3 {
                    position: fixed;
                    z-index: 2147483647;
                    pointer-events: auto;
                    width: 440px;
                    max-width: 92vw;
                    max-height: 74vh;
                    overflow-y: auto;
                    overscroll-behavior: contain;
                    scrollbar-width: thin;
                    scrollbar-color: #38bdf8 rgba(255, 255, 255, 0.12);
                    background: rgba(15, 23, 42, 0.97);
                    backdrop-filter: blur(22px) saturate(180%);
                    -webkit-backdrop-filter: blur(22px) saturate(180%);
                    color: #f8fafc;
                    padding: 15px 17px 16px 17px;
                    border-radius: 14px;
                    box-shadow: 0 22px 48px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(125, 211, 252, 0.36);
                    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                    font-size: 0.82rem;
                    line-height: 1.5;
                    text-align: left;
                    opacity: 0;
                    visibility: hidden;
                    transform: translateY(4px);
                    transition: opacity 0.15s ease, transform 0.15s ease, visibility 0.15s ease;
                }
                #dw-global-tooltip-portal-v3::-webkit-scrollbar { width: 7px; }
                #dw-global-tooltip-portal-v3::-webkit-scrollbar-track { background: rgba(255, 255, 255, 0.08); border-radius: 8px; }
                #dw-global-tooltip-portal-v3::-webkit-scrollbar-thumb { background: #38bdf8; border-radius: 8px; }
                #dw-global-tooltip-portal-v3.dw-visible {
                    opacity: 1;
                    visibility: visible;
                    transform: translateY(0);
                }
                #dw-global-tooltip-portal-v3 .dw-portal-close-bar {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    font-size: 0.71rem;
                    color: #94a3b8;
                    margin-bottom: 6px;
                    padding-bottom: 4px;
                    border-bottom: 1px dashed rgba(148, 163, 184, 0.25);
                }
                #dw-global-tooltip-portal-v3 .dw-portal-close-btn {
                    background: rgba(255, 255, 255, 0.12);
                    color: #e2e8f0;
                    border: none;
                    border-radius: 6px;
                    padding: 1px 7px;
                    font-size: 0.75rem;
                    font-weight: 700;
                    cursor: pointer;
                }
                #dw-global-tooltip-portal-v3 .dw-portal-close-btn:hover {
                    background: rgba(239, 68, 68, 0.75);
                    color: #ffffff;
                }
                #dw-global-tooltip-portal-v3 .tooltip-title {
                    font-size: 0.92rem;
                    font-weight: 700;
                    color: #7dd3fc;
                    margin-bottom: 6px;
                    border-bottom: 1px solid rgba(255, 255, 255, 0.16);
                    padding-bottom: 5px;
                }
                #dw-global-tooltip-portal-v3 .tooltip-section { margin-bottom: 7px; }
                #dw-global-tooltip-portal-v3 .tooltip-formula {
                    background-color: rgba(255, 255, 255, 0.10);
                    padding: 6px 9px;
                    border-radius: 7px;
                    font-family: 'JetBrains Mono', monospace;
                    font-size: 0.78rem;
                    color: #fde68a;
                    margin: 4px 0 6px 0;
                }
                #dw-global-tooltip-portal-v3 .tooltip-current {
                    background-color: rgba(56, 189, 248, 0.18);
                    border-left: 3px solid #38bdf8;
                    padding: 7px 9px;
                    border-radius: 5px;
                    margin-top: 6px;
                    color: #e0f2fe;
                }
            `;
            doc.head.appendChild(styleEl);
        }

        let portal = doc.getElementById('dw-global-tooltip-portal-v3');
        if (!portal) {
            portal = doc.createElement('div');
            portal.id = 'dw-global-tooltip-portal-v3';
            doc.body.appendChild(portal);
        }

        win._dwTooltipPortalBound = true;

        if (typeof win._dwPortalV3Cleanup === 'function') {
            win._dwPortalV3Cleanup();
        }

        let activeHost = null;
        let pinnedHost = null;
        let hideTimer = null;

        function clearHideTimer() {
            if (hideTimer) { clearTimeout(hideTimer); hideTimer = null; }
        }
        function hidePortalNow() {
            clearHideTimer();
            if (portal) portal.classList.remove('dw-visible');
            activeHost = null;
            pinnedHost = null;
        }
        function scheduleHidePortal() {
            if (pinnedHost) return;
            clearHideTimer();
            hideTimer = setTimeout(() => {
                if (pinnedHost) return;
                if (portal && portal.matches(':hover')) return;
                if (activeHost && activeHost.matches(':hover')) return;
                hidePortalNow();
            }, 220);
        }

        function positionPortalSmart(anchorRect, placeMode) {
            const pad = 14;
            const gap = 12;
            const pWidth = Math.min(440, win.innerWidth - pad * 2);
            portal.style.width = pWidth + 'px';

            const pRect = portal.getBoundingClientRect();
            const pHeight = Math.min(pRect.height || 260, win.innerHeight * 0.74);

            if (placeMode === 'above-strip') {
                let left = anchorRect.right - pWidth;
                if (left + pWidth > win.innerWidth - pad) left = win.innerWidth - pWidth - pad;
                if (left < pad) left = pad;

                let top = anchorRect.top - pHeight - 10;
                if (top < pad) {
                    top = pad;
                    left = (anchorRect.left > win.innerWidth * 0.5) ? pad : Math.max(pad, win.innerWidth - pWidth - pad);
                }
                portal.style.left = Math.round(left) + 'px';
                portal.style.top = Math.round(top) + 'px';
                return;
            }

            if (placeMode === 'kpi') {
                let left = anchorRect.left;
                if (left + pWidth > win.innerWidth - pad) left = win.innerWidth - pWidth - pad;
                if (left < pad) left = pad;

                let top = anchorRect.bottom + 8;
                if (top + pHeight > win.innerHeight - pad) {
                    top = Math.max(pad, anchorRect.top - pHeight - 8);
                }
                portal.style.left = Math.round(left) + 'px';
                portal.style.top = Math.round(top) + 'px';
                return;
            }

            const anchorCenterX = anchorRect.left + anchorRect.width / 2;
            const isLeftColumn = anchorCenterX < (win.innerWidth * 0.52);
            let left = isLeftColumn ? (anchorRect.right + gap) : (anchorRect.left - pWidth - gap);
            if (left + pWidth > win.innerWidth - pad) left = win.innerWidth - pWidth - pad;
            if (left < pad) left = pad;

            let top = anchorRect.top;
            if (top + pHeight > win.innerHeight - pad) top = win.innerHeight - pHeight - pad;
            if (top < pad) top = pad;

            portal.style.left = Math.round(left) + 'px';
            portal.style.top = Math.round(top) + 'px';
        }

        function renderBubbleIntoPortal(hostEl, bubbleEl, placeMode, pinMode) {
            clearHideTimer();
            if (pinMode) pinnedHost = hostEl;
            if (activeHost !== hostEl || pinMode) {
                activeHost = hostEl;
                const pinTag = pinnedHost ? '📌 Dipin (Skrol senarai penuh)' : '↕️ Arah kursor ke sini & skrol untuk baca penuh';
                portal.innerHTML =
                    '<div class="dw-portal-close-bar">' +
                    '<span>' + pinTag + '</span>' +
                    '<button type="button" class="dw-portal-close-btn" title="Tutup">✕</button>' +
                    '</div>' +
                    bubbleEl.innerHTML;
                portal.scrollTop = 0;
                portal.classList.add('dw-visible');
                const closeBtn = portal.querySelector('.dw-portal-close-btn');
                if (closeBtn) {
                    closeBtn.addEventListener('click', function(ev) {
                        ev.stopPropagation();
                        hidePortalNow();
                    });
                }
            }
            positionPortalSmart(hostEl.getBoundingClientRect(), placeMode);
        }

        function resolveTargetBubble(target) {
            if (!target || !target.closest) return null;

            if (target.closest('[data-testid="stPlotlyChart"]')) {
                return { isChartCanvas: true };
            }

            const kpiCard = target.closest('.metric-hover-card');
            if (kpiCard) {
                const b = kpiCard.querySelector('.metric-tooltip-bubble');
                if (b) return { host: kpiCard, bubble: b, mode: 'kpi' };
            }

            const cntCell = target.closest('.sw-cnt-link');
            if (cntCell) {
                const b = cntCell.querySelector('.ai-tooltip-bubble');
                if (b) return { host: cntCell, bubble: b, mode: 'side' };
            }

            const stripEl = target.closest('.ai-graph-info-strip');
            if (stripEl) {
                const pillEl = target.closest('.ai-card-pill');
                if (pillEl) {
                    const b = stripEl.querySelector('.ai-tooltip-bubble');
                    if (b) return { host: pillEl, bubble: b, mode: 'above-strip' };
                }
                return null;
            }

            const swStripBadge = target.closest('.sw-strip-badge-trigger');
            if (swStripBadge) {
                const b = swStripBadge.querySelector('.ai-tooltip-bubble');
                if (b) return { host: swStripBadge, bubble: b, mode: 'above-strip' };
            }

            const aiCard = target.closest('.ai-hover-card');
            if (aiCard) {
                const b = aiCard.querySelector('.ai-tooltip-bubble');
                if (b) return { host: aiCard, bubble: b, mode: 'side' };
            }

            return null;
        }

        function onDocMouseOver(e) {
            if (e.target === portal || portal.contains(e.target)) {
                clearHideTimer();
                return;
            }
            const found = resolveTargetBubble(e.target);
            if (found && found.isChartCanvas) {
                if (!pinnedHost) hidePortalNow();
                return;
            }
            if (pinnedHost) return;
            if (found && found.bubble) {
                renderBubbleIntoPortal(found.host, found.bubble, found.mode, false);
            } else if (activeHost) {
                scheduleHidePortal();
            }
        }

        function onDocClick(e) {
            if (e.target && (e.target === portal || portal.contains(e.target))) return;
            const pinTarget = e.target && e.target.closest
                ? e.target.closest('.sw-cnt-link, .metric-hover-card, .ai-graph-info-strip .ai-card-pill, .sw-strip-badge-trigger')
                : null;
            if (pinTarget) {
                const found = resolveTargetBubble(pinTarget);
                if (found && found.bubble) {
                    renderBubbleIntoPortal(found.host, found.bubble, found.mode, true);
                    return;
                }
            }
            if (pinnedHost || (e.target && (e.target.closest('[data-baseweb="tab"]') || e.target.closest('button:not(.dw-portal-close-btn)')))) {
                hidePortalNow();
            }
        }

        function onWinScroll(e) {
            if (pinnedHost) return;
            if (e && e.target && (e.target === portal || (portal && portal.contains(e.target)))) return;
            hidePortalNow();
        }

        portal.addEventListener('mouseenter', clearHideTimer);
        portal.addEventListener('mouseleave', scheduleHidePortal);
        doc.addEventListener('mouseover', onDocMouseOver, true);
        doc.addEventListener('mouseleave', scheduleHidePortal, true);
        doc.addEventListener('click', onDocClick, true);
        win.addEventListener('scroll', onWinScroll, true);

        win._dwPortalV3Cleanup = function() {
            portal.removeEventListener('mouseenter', clearHideTimer);
            portal.removeEventListener('mouseleave', scheduleHidePortal);
            doc.removeEventListener('mouseover', onDocMouseOver, true);
            doc.removeEventListener('mouseleave', scheduleHidePortal, true);
            doc.removeEventListener('click', onDocClick, true);
            win.removeEventListener('scroll', onWinScroll, true);
        };
    })();
    </script>
    """,
    height=0,
)

# =========================================================
# GAYA CSS COMMAND HUB & BAR NAVIGASI DOCKED ATAS
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    #MainMenu, footer, .stDeployButton, .stAppDeployButton,
    [data-testid="stToolbar"], [data-testid="stAppToolbar"],
    [data-testid="stHeaderActionElements"], [data-testid="stDecoration"],
    [data-testid="stStatusWidget"], section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapseButton"], header[data-testid="stHeader"] {
        display: none !important;
        visibility: hidden !important;
    }

    [data-testid="stElementContainer"]:has(iframe[height="0"]),
    .element-container:has(iframe[height="0"]) {
        position: absolute !important;
        width: 0 !important;
        height: 0 !important;
        overflow: hidden !important;
        pointer-events: none !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    [class*="st-key-hub_jump_trigger_"] {
        position: absolute !important;
        left: -9999px !important;
        top: 0 !important;
        width: 1px !important;
        height: 1px !important;
        overflow: hidden !important;
        opacity: 0.01 !important;
        margin: 0 !important;
        padding: 0 !important;
    }

    .metric-tooltip-bubble, .ai-tooltip-bubble {
        display: none !important;
    }

    @keyframes hubAurora {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes hubSheen {
        0% { transform: translateX(-140%) skewX(-22deg); }
        45%, 100% { transform: translateX(300%) skewX(-22deg); }
    }
    @keyframes hubPulseGreen {
        0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.45); }
        50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }

    .pkd-hub-hero {
        background:
            radial-gradient(circle at 12% 20%, rgba(14, 165, 233, 0.16), transparent 44%),
            radial-gradient(circle at 88% 20%, rgba(16, 185, 129, 0.18), transparent 44%),
            linear-gradient(135deg, rgba(255, 255, 255, 0.88) 0%, rgba(248, 250, 252, 0.84) 100%);
        backdrop-filter: blur(28px) saturate(190%);
        -webkit-backdrop-filter: blur(28px) saturate(190%);
        border: 1.5px solid rgba(255, 255, 255, 0.96);
        border-radius: 26px;
        padding: 28px 28px 22px 28px;
        box-shadow: 0 22px 54px rgba(15, 23, 42, 0.07), inset 0 1px 0 rgba(255, 255, 255, 1);
        text-align: center;
        margin-bottom: 16px;
    }
    .pkd-hub-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        color: #0f172a;
        background: linear-gradient(90deg, rgba(224, 242, 254, 0.9), rgba(209, 250, 229, 0.9));
        border: 1px solid rgba(14, 165, 233, 0.3);
        padding: 5px 14px;
        border-radius: 999px;
        margin-bottom: 10px;
    }
    .pkd-hub-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #10b981;
        display: inline-block;
        animation: hubPulseGreen 2s infinite;
    }
    .pkd-hub-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 2.0rem;
        font-weight: 800;
        background: linear-gradient(95deg, #0369a1 0%, #1e3a8a 42%, #065f46 72%, #059669 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .pkd-hub-sub {
        font-size: 0.92rem;
        color: #475569;
        max-width: 880px;
        margin: 0 auto;
    }

    .pkd-5slot-panel {
        background: rgba(255, 255, 255, 0.86);
        backdrop-filter: blur(22px);
        border: 1px solid rgba(226, 232, 240, 0.95);
        border-radius: 18px;
        padding: 13px 16px 15px 16px;
        margin: 6px 0 18px 0;
        box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
    }
    .pkd-5slot-grid {
        display: grid;
        grid-template-columns: repeat(5, minmax(0, 1fr));
        gap: 10px;
    }
    @media (max-width: 1200px) {
        .pkd-5slot-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
        .pkd-5slot-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .pkd-slot-card {
        position: relative;
        background: rgba(255, 255, 255, 0.95);
        border: 1px solid #e2e8f0;
        border-radius: 13px;
        padding: 10px 12px;
        cursor: help;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .pkd-slot-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 22px rgba(15, 23, 42, 0.09);
    }

    .pkd-portal-card {
        position: relative;
        overflow: hidden;
        border-radius: 22px;
        padding: 22px 24px 20px 24px;
        cursor: pointer;
        transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
        margin-bottom: 10px;
    }
    .pkd-portal-card:hover {
        transform: translateY(-4px);
    }
    .pkd-portal-vektor {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.94) 0%, rgba(224, 242, 254, 0.86) 100%);
        border: 1.5px solid rgba(2, 132, 199, 0.38);
        border-top: 5px solid #0284c7;
        box-shadow: 0 14px 36px rgba(2, 132, 199, 0.11);
    }
    .pkd-portal-vektor:hover {
        box-shadow: 0 20px 44px rgba(2, 132, 199, 0.20);
        border-color: #0284c7;
    }
    .pkd-portal-survelan {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.94) 0%, rgba(209, 250, 229, 0.86) 100%);
        border: 1.5px solid rgba(5, 150, 105, 0.38);
        border-top: 5px solid #059669;
        box-shadow: 0 14px 36px rgba(5, 150, 105, 0.11);
    }
    .pkd-portal-survelan:hover {
        box-shadow: 0 20px 44px rgba(5, 150, 105, 0.20);
        border-color: #059669;
    }
    .pkd-portal-sheen {
        position: absolute;
        top: 0;
        left: 0;
        width: 36%;
        height: 100%;
        background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.55) 50%, rgba(255,255,255,0) 100%);
        animation: hubSheen 4.8s ease-in-out infinite;
        pointer-events: none;
    }
    .pkd-portal-kpis {
        display: grid;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 8px;
        margin-top: 14px;
        padding-top: 12px;
        border-top: 1px dashed rgba(148, 163, 184, 0.45);
    }
    .pkd-mini-kpi {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(203, 213, 225, 0.7);
        border-radius: 11px;
        padding: 7px 10px;
        text-align: center;
    }
    .pkd-mini-kpi-val {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.15rem;
        font-weight: 800;
        color: #0f172a;
    }
    .pkd-mini-kpi-lbl {
        font-size: 0.71rem;
        font-weight: 600;
        color: #475569;
    }

    .pkd-dock-shell {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(203, 213, 225, 0.85);
        border-radius: 15px;
        padding: 7px 12px;
        margin-bottom: 10px;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05);
    }

    @media print {
        .no-print, .pkd-dock-shell { display: none !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# KOMPONEN UI: SENARAI SEMAK 5-SLOT & BAR NAVIGASI ATAS
# =========================================================
st.markdown(HERO_CENTER_ENFORCER_CSS, unsafe_allow_html=True)


def build_5slot_master_checklist_html(vault: dict) -> str:
    by_slot = {
        "dengue_edenggi": [],
        "enotis": [],
        "local_cdc": [],
        "lab_sentinel": [],
        "clin_sentinel": [],
    }
    for fn, meta in vault.items():
        sk = meta["slot"]
        if sk in by_slot:
            by_slot[sk].append(f"{fn} ({meta['size_kb']:.0f} KB)")

    slots_cfg = [
        (
            "dengue_edenggi",
            "🦟 1. e-Denggi (Vektor)",
            ".xlsx / .xls / .csv",
            "#0284c7",
            "Fail Harian / Sejarah e-Denggi bagi mengaktifkan DengueWatch (Radar Risiko, Jadual Harian WhatsApp, Peta GPS/Leaflet 200m & KPI POA Denggi A1/A2/C1).",
            "Lajur utama: Tarikh Daftar, Tkh Notifikasi, Lokaliti (Alamat Semasa), Jenis Kes, Wabak No, Wabak Status, PTP/SRT.",
        ),
        (
            "enotis",
            "📋 2. ENOTIS (e-Notifikasi)",
            ".xls / .xlsx / .csv",
            "#059669",
            "Pangkalan data notifikasi berkanun penyakit berjangkit KKM bagi SurveillanceWatch (Pipeline Sub-Unit, SLA Daftar Kes ≤72j, Akta 342 >24j & FOMEMA).",
            "Lajur utama: Notifikasi no, Diagnosis, Tkh Input Notifikasi, Tarikh Diagnosis, Notifikasi Status, Kemudahan Kesihatan.",
        ),
        (
            "local_cdc",
            "📗 3. Local CDC & Wabak",
            ".xlsx (Buku Kerja PKC)",
            "#059669",
            "Buku kerja operasi dalaman CDC/Survelan merangkumi helaian LAPORAN WABAK, SURVELAN, FWBD, ZOONOSIS, VPD & Penguatkuasaan Akta 342.",
            "Memacu Jadual Wabak PNG WhatsApp, SLA Laporan Akhir Wabak ≤30 Hari dari Tarikh Tamat (POA 2.2) & Wabak Respiratori ≤2×IP.",
        ),
        (
            "lab_sentinel",
            "🧬 4. Sentinel Virologi",
            ".xlsx (SIMKA KKC)",
            "#0d9488",
            "Reten Sentinel Virologi Makmal KK Cheras (helaian linelisting) bagi pemantauan Kuota Wajib 15 Sampel/Minggu (POA 3.1) & keputusan SIMKA.",
            "Memacu kadar positif 'Out of 15', senarai tugasan IK Trace SIMKA, serta padanan No. KP 12-digit dengan e-Notifikasi.",
        ),
        (
            "clin_sentinel",
            "🏥 5. Sentinel ILI & AGE",
            ".xlsx (5 KK JKWPKL&P)",
            "#0d9488",
            "Reten sindromik klinikal ILI (<18 & >18 tahun) dan AGE merentas 5 Klinik Kesihatan Sentinel KL & Putrajaya (Multi-Tahun).",
            "Memacu tren Purata Bergerak 5-Minggu (5-WMA), paras Alert/Action sejarah tahun sebelum (+1SD/+2SD), dan penanda aras antara daerah.",
        ),
    ]

    n_active_slots = sum(1 for k, *_ in slots_cfg if by_slot[k])
    cards_html = []

    for sk, title_s, ext_s, accent_hex, role_txt, spec_txt in slots_cfg:
        f_list = by_slot[sk]
        is_ok = len(f_list) > 0
        b_left = accent_hex if is_ok else "#f59e0b"
        bg_c = "rgba(240, 253, 250, 0.95)" if (is_ok and accent_hex != "#0284c7") else (
            "rgba(240, 249, 255, 0.95)" if is_ok else "rgba(255, 255, 255, 0.94)"
        )
        pill = (
            f'<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;border-radius:999px;padding:1px 8px;font-size:0.66rem;font-weight:800;">✅ AKTIF ({len(f_list)})</span>'
            if is_ok
            else '<span style="background:#fef3c7;color:#92400e;border:1px solid #fcd34d;border-radius:999px;padding:1px 8px;font-size:0.66rem;font-weight:800;">⏳ MENUNGGU</span>'
        )
        sub_line = html.escape(", ".join(f_list)) if is_ok else f"Seret masuk {html.escape(ext_s)}"
        curr_html = (
            "<b>Fail Dikesan & Aktif:</b><br>• " + "<br>• ".join(html.escape(x) for x in f_list)
            if is_ok
            else "<b>Status Semasa:</b> Menunggu fail dimuat naik ke dalam Zon Muat Naik Pintar 5-Fail di atas."
        )

        cards_html.append(
            f'<div class="metric-hover-card pkd-slot-card" style="border-left:4px solid {b_left};background:{bg_c};margin-bottom:0;">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:5px;margin-bottom:4px;">'
            f'<span style="font-weight:800;font-size:0.76rem;color:#0f172a;">{html.escape(title_s)}</span>'
            f"{pill}</div>"
            f'<div style="font-size:0.72rem;font-weight:600;color:#475569;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{sub_line}</div>'
            f'<div class="metric-tooltip-bubble">'
            f'<div class="tooltip-title">{html.escape(title_s)} ({html.escape(ext_s)})</div>'
            f'<div class="tooltip-section"><b>Fungsi & Modul Berkaitan:</b><br>{html.escape(role_txt)}</div>'
            f'<div class="tooltip-section"><b>Skema Pengesanan Automatik:</b><div class="tooltip-formula">{html.escape(spec_txt)}</div></div>'
            f'<div class="tooltip-current">{curr_html}</div>'
            f"</div></div>"
        )

    master_badge = (
        f'<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;border-radius:999px;padding:3px 12px;font-family:\'JetBrains Mono\',monospace;font-size:0.71rem;font-weight:800;">✅ {n_active_slots}/5 KATEGORI FAIL AKTIF</span>'
        if n_active_slots > 0
        else '<span style="background:#fef3c7;color:#92400e;border:1px solid #fcd34d;border-radius:999px;padding:3px 12px;font-family:\'JetBrains Mono\',monospace;font-size:0.71rem;font-weight:800;">⏳ 0/5 SLOT AKTIF • MENUNGGU MUAT NAIK</span>'
    )

    return (
        '<div class="pkd-5slot-panel no-print">'
        '<div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #e2e8f0;">'
        '<div><span style="font-family:\'JetBrains Mono\',monospace;font-size:0.68rem;font-weight:800;background:#e0f2fe;color:#0369a1;padding:3px 8px;border-radius:6px;margin-right:8px;">UNIVERSAL 5-FILE ROUTER</span>'
        '<span style="font-family:\'Plus Jakarta Sans\',sans-serif;font-weight:800;font-size:0.9rem;color:#0f172a;">Senarai Semak Integrasi Pintar Vektor & Survelan</span> '
        '<span style="font-size:0.75rem;color:#64748b;">(Arah kursor pada slot untuk perincian skema & formula)</span></div>'
        f"{master_badge}</div>"
        f'<div class="pkd-5slot-grid">{"".join(cards_html)}</div>'
        "</div>"
    )


def render_docked_topbar(active_unit: str):
    """Bar navigasi pantas di bahagian atas apabila pengguna berada di dalam DengueWatch atau SurveillanceWatch."""
    vault = st.session_state["pkd_file_vault"]
    n_dw = sum(1 for v in vault.values() if v["slot"] == "dengue_edenggi")
    n_sw_slots = len({v["slot"] for v in vault.values() if v["slot"] != "dengue_edenggi"})
    tot_f = len(vault)

    st.markdown('<div class="no-print">', unsafe_allow_html=True)
    tb1, tb2, tb3, tb4 = st.columns([1.05, 1.45, 1.65, 1.15])
    with tb1:
        st.button(
            "🏠 Bilik Gerakan (Hub)",
            key="dock_btn_hub",
            type="secondary",
            on_click=switch_active_unit,
            args=(UNIT_HUB,),
            use_container_width=True,
        )
    with tb2:
        dw_tag = f"✅ {n_dw} Fail" if n_dw > 0 else "Standby"
        st.button(
            f"🦟 DengueWatch • Vektor ({dw_tag})",
            key="dock_btn_dw",
            type="primary" if active_unit == UNIT_DENGUE else "secondary",
            on_click=switch_active_unit,
            args=(UNIT_DENGUE,),
            use_container_width=True,
        )
    with tb3:
        sw_tag = f"✅ {n_sw_slots}/4 Slot" if n_sw_slots > 0 else "Standby"
        st.button(
            f"🛡️ SurveillanceWatch • CDC ({sw_tag})",
            key="dock_btn_sw",
            type="primary" if active_unit == UNIT_SURVELAN else "secondary",
            on_click=switch_active_unit,
            args=(UNIT_SURVELAN,),
            use_container_width=True,
        )
    with tb4:
        with st.popover(f"🗂️ Urus Fail Aktif ({tot_f})", use_container_width=True):
            st.markdown("**📥 Tambah Fail Mana-Mana Unit:**")
            quick_files = st._pkd_true_file_uploader(
                "Seret masuk fail e-Denggi / ENOTIS / CDC / Sentinel:",
                type=["xlsx", "xls", "csv"],
                accept_multiple_files=True,
                key=f"pkd_popover_up_{st.session_state['_pkd_uploader_gen']}",
            )
            if quick_files:
                added = False
                for qf in quick_files:
                    if qf.name not in vault:
                        rb = qf.getvalue()
                        vault[qf.name] = {
                            "bytes": rb,
                            "slot": classify_pkd_file_bytes(rb, qf.name),
                            "size_kb": round(len(rb) / 1024.0, 1),
                        }
                        added = True
                if added:
                    st.session_state["_pkd_uploader_gen"] += 1
                    st.rerun()

            if vault:
                st.markdown("---")
                st.markdown("**📋 Fail Dalam Memori Sesi:**")
                slot_labels = {
                    "dengue_edenggi": "🦟 e-Denggi",
                    "enotis": "📋 ENOTIS",
                    "local_cdc": "📗 Local CDC",
                    "lab_sentinel": "🧬 Sentinel SIMKA",
                    "clin_sentinel": "🏥 Sentinel ILI/AGE",
                }
                for fn_k, m_v in list(vault.items()):
                    c_fn, c_rm = st.columns([3.2, 1.0])
                    with c_fn:
                        st.caption(f"**{slot_labels.get(m_v['slot'], m_v['slot'])}:** `{fn_k}`")
                    with c_rm:
                        st.button(
                            "✕",
                            key=f"rm_vf_{fn_k}",
                            on_click=remove_vault_file,
                            args=(fn_k,),
                            help=f"Keluarkan {fn_k}",
                        )
                st.button(
                    "🗑️ Kosongkan Fail Unit Ini (Standby)",
                    key="btn_clr_cur_unit",
                    on_click=clear_vault_for_scope,
                    args=(active_unit,),
                    use_container_width=True,
                )
            else:
                st.caption("Tiada fail dalam memori sesi buat masa ini.")
    st.markdown("</div>", unsafe_allow_html=True)


# =========================================================
# PAPARAN UTAMA 1: SMART PKD COMMAND HUB (STARTUP SCREEN)
# =========================================================
def render_command_hub():
    today_my = get_today_malaysia()
    iso_wk = int(today_my.isocalendar().week)

    # Bersihkan pemasa HUD SurveillanceWatch jika pengguna kembali ke Hub
    components.html(
        """
        <script>
        if (window.parent.__swHudTimer) {
            clearInterval(window.parent.__swHudTimer);
            window.parent.__swHudTimer = null;
        }
        window.parent.document.body.classList.remove('sw-cursor-on-chart');
        </script>
        """,
        height=0,
    )

    st.markdown(
        f"""
        <div class="pkd-hub-hero">
            <div class="pkd-hub-eyebrow"><span class="pkd-hub-dot"></span> {html.escape(HUB_ORG_EYEBROW)} • {fmt_date_short(today_my)} (ME {iso_wk:02d})</div>
            <div class="pkd-hub-title">🏛️ {html.escape(HUB_BRAND_TITLE)}</div>
            <div class="pkd-hub-sub">Gerbang Perisikan Epidemiologi Bersepadu — Seret masuk fail harian ke dalam <b>Zon Muat Naik Pintar 5-Fail</b> di bawah untuk pengelasan skema automatik, atau klik terus mana-mana portal unit untuk masuk.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Bar Tetapan Pantas & Kotak Universal 5-File Smart Dropzone
    opt_c1, opt_c2 = st.columns([2.6, 1.0])
    with opt_c1:
        auto_go = st.toggle(
            "⚡ Auto-Buka Papan Pemuka sebaik sahaja fail unit tunggal dimasukkan",
            key="pkd_auto_enter_toggle",
            help="Jika aktif: memuat naik fail e-Denggi sahaja akan terus membuka DengueWatch, atau memuat naik fail Survelan sahaja akan terus membuka SurveillanceWatch.",
        )
    with opt_c2:
        if st.session_state["pkd_file_vault"]:
            st.button(
                "🗑️ Kosongkan Semua Fail Sesi",
                key="hub_clear_all_btn",
                on_click=clear_vault_for_scope,
                args=("ALL",),
                use_container_width=True,
            )

    hub_raw_uploads = st._pkd_true_file_uploader(
        "📥 ZON MUAT NAIK PINTAR 5-FAIL (Seret & Lepas serentak atau berasingan): (1) e-Denggi Vektor • (2) ENOTIS • (3) Buku Kerja Local CDC & Wabak • (4) Reten Sentinel SIMKA KKC • (5) Reten Sentinel ILI & AGE JKWPKL&P",
        type=["xlsx", "xls", "csv"],
        accept_multiple_files=True,
        key=f"pkd_hub_universal_up_{st.session_state['_pkd_uploader_gen']}",
    )
    newly_added_slots = sync_widget_uploads_into_vault(hub_raw_uploads, UNIT_HUB)

    if auto_go and newly_added_slots:
        has_new_dw = "dengue_edenggi" in newly_added_slots
        has_new_sw = any(s != "dengue_edenggi" for s in newly_added_slots)
        if has_new_dw and not has_new_sw:
            switch_active_unit(UNIT_DENGUE)
            st.rerun()
        elif has_new_sw and not has_new_dw:
            switch_active_unit(UNIT_SURVELAN)
            st.rerun()

    vault = st.session_state["pkd_file_vault"]
    st.markdown(build_5slot_master_checklist_html(vault), unsafe_allow_html=True)

    vault_tuple = tuple((fn, m["slot"], m["bytes"]) for fn, m in vault.items())
    dw_info, sw_info, df_cross_342 = compute_hub_bilik_gerakan_summary(vault_tuple)

    hist_files_found = find_repo_dengue_history_files()
    has_repo_hist = len(hist_files_found) > 0
    hist_fn = (
        " + ".join(hist_files_found)
        if len(hist_files_found) <= 2
        else f"{len(hist_files_found)} Fail Arkib"
    )

    # --- DUA KAD PORTAL UTAMA (BOLEH DIKLIK SEPENUHNYA + BUTANG PELANCAR) ---
    p_col1, p_col2 = st.columns(2)

    with p_col1:
        dw_badge = (
            f'<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;padding:3px 11px;border-radius:999px;font-size:0.72rem;font-weight:800;">✅ DATA AKTIF ({dw_info["n_files"]} Fail)</span>'
            if dw_info["ready"]
            else (
                '<span style="background:#e0f2fe;color:#0369a1;border:1px solid #7dd3fc;padding:3px 11px;border-radius:999px;font-size:0.72rem;font-weight:800;">🗄️ ARKIB ({html.escape(str(hist_fn))}) SEDIA • STANDBY</span>'
                if has_repo_hist
                else '<span style="background:#fef3c7;color:#92400e;border:1px solid #fcd34d;padding:3px 11px;border-radius:999px;font-size:0.72rem;font-weight:800;">⏳ MOD SEDIA (STANDBY)</span>'
            )
        )
        st.markdown(
            f"""
            <div class="pkd-portal-card pkd-portal-vektor" data-hub-target="dengue" title="Klik untuk membuka DengueWatch (Unit Vektor)">
                <span class="pkd-portal-sheen"></span>
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;font-weight:800;color:#0369a1;background:rgba(2,132,199,0.12);padding:3px 10px;border-radius:6px;">UNIT VEKTOR • e-DENGGI</span>
                    {dw_badge}
                </div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.42rem;font-weight:800;color:#0f172a;margin-bottom:4px;">🦟 DengueWatch Executive</div>
                <div style="font-size:0.83rem;color:#334155;line-height:1.45;">
                    Pemantauan Wabak Denggi Harian, Snapshot Tarikh Titik-Masa, Eksport PNG WhatsApp, Peta Kluster GPS & Jalan/Lorong Leaflet (Radius 200m), Matriks Blok/Tingkat, serta Audit KPI POA Denggi (A1/A2/C1).
                </div>
                <div class="pkd-portal-kpis">
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val">{f"{dw_info['n_rows']:,}" if dw_info['ready'] else "-"}</div>
                        <div class="pkd-mini-kpi-lbl">Rekod e-Denggi ({dw_info['ref_date']})</div>
                    </div>
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val" style="color:{'#dc2626' if dw_info['n_active_wabak'] > 0 else '#0f172a'};">{dw_info['n_active_wabak'] if dw_info['ready'] else "-"}</div>
                        <div class="pkd-mini-kpi-lbl">Wabak Aktif Semasa</div>
                    </div>
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val" style="color:{'#e11d48' if dw_info['n_crit'] > 0 else '#059669'};">{dw_info['n_crit'] if dw_info['ready'] else "-"}</div>
                        <div class="pkd-mini-kpi-lbl">Hotspot & Tak Terkawal</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "🚀 Buka DengueWatch (Unit Vektor) →",
            key="btn_launch_dengue",
            type="primary",
            on_click=switch_active_unit,
            args=(UNIT_DENGUE,),
            use_container_width=True,
        )

    with p_col2:
        sw_badge = (
            f'<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;padding:3px 11px;border-radius:999px;font-size:0.72rem;font-weight:800;">✅ DATA AKTIF ({sw_info["n_slots"]}/4 Slot)</span>'
            if sw_info["ready"]
            else '<span style="background:#fef3c7;color:#92400e;border:1px solid #fcd34d;padding:3px 11px;border-radius:999px;font-size:0.72rem;font-weight:800;">⏳ MOD SEDIA (STANDBY)</span>'
        )
        st.markdown(
            f"""
            <div class="pkd-portal-card pkd-portal-survelan" data-hub-target="survelan" title="Klik untuk membuka SurveillanceWatch (Unit Survelan & CDC)">
                <span class="pkd-portal-sheen"></span>
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
                    <span style="font-family:'JetBrains Mono',monospace;font-size:0.72rem;font-weight:800;color:#065f46;background:rgba(5,150,105,0.13);padding:3px 10px;border-radius:6px;">UNIT SURVELAN & CDC • AKTA 342</span>
                    {sw_badge}
                </div>
                <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:1.42rem;font-weight:800;color:#0f172a;margin-bottom:4px;">🛡️ SurveillanceWatch Executive</div>
                <div style="font-size:0.83rem;color:#334155;line-height:1.45;">
                    Pipeline Penyakit Berjangkit (VPD, FWBD, Zoonosis & Survelan), SLA Daftar Kes ≤72 Jam, Laporan Akhir Wabak ≤30 Hari, Sentinel SIMKA (15 Sampel/Minggu), Tren 5-WMA ILI/AGE & Kad Skor 18 POA Survelan.
                </div>
                <div class="pkd-portal-kpis">
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val">{f"{sw_info['n_enotis_rows']:,}" if sw_info['n_enotis_rows'] > 0 else "-"}</div>
                        <div class="pkd-mini-kpi-lbl">Notifikasi ENOTIS ({sw_info['ref_date']})</div>
                    </div>
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val" style="color:{'#dc2626' if sw_info['n_active_wabak'] > 0 else '#0f172a'};">{f"{sw_info['n_active_wabak']} / {sw_info['n_wabak_yr']}" if sw_info['n_wabak_yr'] > 0 else "-"}</div>
                        <div class="pkd-mini-kpi-lbl">Wabak Aktif / Tahunan</div>
                    </div>
                    <div class="pkd-mini-kpi">
                        <div class="pkd-mini-kpi-val" style="color:{'#d97706' if sw_info['n_pending_lap'] > 0 else '#059669'};">{sw_info['n_pending_lap'] if sw_info['n_wabak_yr'] > 0 else (f"{sw_info['n_sent_swabs']} Swab" if sw_info['n_sent_swabs'] > 0 else "-")}</div>
                        <div class="pkd-mini-kpi-lbl">{"Laporan Belum Hantar" if sw_info['n_wabak_yr'] > 0 else "Sampel Sentinel SIMKA"}</div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.button(
            "🚀 Buka SurveillanceWatch (Unit Survelan & CDC) →",
            key="btn_launch_survelan",
            type="primary",
            on_click=switch_active_unit,
            args=(UNIT_SURVELAN,),
            use_container_width=True,
        )

    # Butang pencetus tersembunyi supaya keseluruhan kad portal boleh diklik terus
    st.button("HUB_JUMP_dengue", key="hub_jump_trigger_dw", on_click=switch_active_unit, args=(UNIT_DENGUE,))
    st.button("HUB_JUMP_survelan", key="hub_jump_trigger_sw", on_click=switch_active_unit, args=(UNIT_SURVELAN,))
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            function bindHubCards() {
                doc.querySelectorAll('button').forEach(b => {
                    const t = (b.textContent || '').trim();
                    if (t.startsWith('HUB_JUMP_')) {
                        const c = b.closest('[data-testid="stElementContainer"], .element-container') || b.parentElement;
                        if (c) c.style.cssText = 'position:absolute;left:-9999px;top:0;width:1px;height:1px;overflow:hidden;opacity:0.01;margin:0;padding:0;';
                    }
                });
                doc.querySelectorAll('.pkd-portal-card[data-hub-target]').forEach(card => {
                    if (card.dataset.hubBound === '1') return;
                    card.dataset.hubBound = '1';
                    card.addEventListener('click', function() {
                        const tgt = 'HUB_JUMP_' + this.getAttribute('data-hub-target');
                        for (const b of doc.querySelectorAll('button')) {
                            if ((b.textContent || '').trim() === tgt) {
                                b.click();
                                break;
                            }
                        }
                    });
                });
            }
            bindHubCards();
            const tm = setInterval(bindHubCards, 250);
            setTimeout(() => clearInterval(tm), 4000);
        })();
        </script>
        """,
        height=0,
    )

    # --- PANEL EKSEKUTIF MERENTAS UNIT: BILIK GERAKAN DAERAH & AUDIT AKTA 342 ---
    if dw_info["ready"] and sw_info["ready"]:
        st.markdown("---")
        st.subheader("🏛️ Ringkasan Eksekutif Merentas Unit — Bilik Gerakan Daerah (Vektor × Survelan & CDC)")
        st.caption(
            "Panel ini diaktifkan secara automatik apabila data daripada kedua-dua unit dimuat naik — menyatukan beban wabak aktif daerah dan **Audit Bersepadu Klinik/Hospital Lewat Notifikasi (>24 Jam) di bawah Seksyen 10(2) Akta 342**."
        )

        n_cross_both = (
            int((df_cross_342["Status Akta 342"] == "PESALAH MERENTAS UNIT (VEKTOR + CDC)").sum())
            if not df_cross_342.empty
            else 0
        )
        bg1, bg2, bg3, bg4 = st.columns(4)
        bg1.metric("Jumlah Wabak Aktif Daerah", f"{dw_info['n_active_wabak'] + sw_info['n_active_wabak']}", f"Denggi: {dw_info['n_active_wabak']} • CDC: {sw_info['n_active_wabak']}")
        bg2.metric("Notifikasi Lewat >24j (Denggi)", f"{dw_info['n_late']} kes", "POA Denggi A1 (DNTI)")
        bg3.metric("Notifikasi Lewat >24j (CDC)", f"{sw_info['n_late']} kes", "Penyakit Wajib ≤24 Jam")
        bg4.metric("Fasiliti Pesalah Merentas Unit", f"{n_cross_both} fasiliti", "Lewat dalam Vektor + CDC")

        if not df_cross_342.empty:
            st.dataframe(df_cross_342, use_container_width=True, hide_index=True)
            st.download_button(
                "📥 Muat Turun Audit Bersepadu Fasiliti Lewat Notifikasi Merentas Unit — Seksyen 10(2) Akta 342 (.CSV)",
                data=df_to_excel_safe_csv(df_cross_342),
                file_name=f"Audit_Bersepadu_Akta342_Vektor_Survelan_{today_my.strftime('%Y%m%d')}.csv",
                mime="text/csv",
                key="dl_cross_unit_akta342_csv",
                use_container_width=True,
            )
        else:
            st.success("✅ Tiada kelewatan notifikasi >24 jam dikesan merentas kedua-dua unit Vektor dan Survelan!")


# =========================================================
# PELAKSANAAN MODUL ANAK (DENGUEWATCH ATAU SURVEILLANCEWATCH)
# =========================================================
def run_child_dashboard(target_unit: str):
    if target_unit != UNIT_SURVELAN:
        components.html(
            """
            <script>
            if (window.parent.__swHudTimer) {
                clearInterval(window.parent.__swHudTimer);
                window.parent.__swHudTimer = null;
            }
            window.parent.document.body.classList.remove('sw-cursor-on-chart');
            </script>
            """,
            height=0,
        )

    render_docked_topbar(target_unit)

    target_file = DENGUE_FILE_PATH if target_unit == UNIT_DENGUE else SURVELAN_FILE_PATH
    unit_title = "DengueWatch (Unit Vektor)" if target_unit == UNIT_DENGUE else "SurveillanceWatch (Unit Survelan & CDC)"

    if not os.path.exists(target_file):
        st.error(f"⚠️ Fail modul **`{target_file}`** belum ditemui di dalam folder repositori.")
        st.info(
            f"**Panduan Penyediaan Pantas (Tiada Ubah Suai Kod Diperlukan):**\n"
            f"1. Namakan semula fail skrip **DengueWatch** anda kepada **`{DENGUE_FILE_PATH}`**.\n"
            f"2. Namakan semula fail skrip **SurveillanceWatch** anda kepada **`{SURVELAN_FILE_PATH}`**.\n"
            f"3. Pastikan **`app.py`**, **`{DENGUE_FILE_PATH}`**, **`{SURVELAN_FILE_PATH}`**, dan **`requirements.txt`** berada dalam folder yang sama."
        )
        return

    # Pasang pemintas fail pintar sebelum menjalankan modul anak
    st.file_uploader = _pkd_vault_aware_file_uploader
    st._sw_orig_file_uploader = _pkd_vault_aware_file_uploader

    try:
        mtime = os.path.getmtime(target_file)
        code_obj = get_compiled_child_module(target_file, mtime)
        mod_globals = {
            "__name__": f"__pkd_{target_unit}_mod__",
            "__file__": os.path.abspath(target_file),
            "__builtins__": __builtins__,
            "_PKD_DW_READ_RAW_BYTES": pkd_dw_read_raw_bytes,
            "_PKD_DW_LOAD_HIST": pkd_dw_load_historical_data,
            "_PKD_DW_MERGE": pkd_dw_merge_datasets,
            "_PKD_DW_RENDER_EPID_CURVE": pkd_dw_render_epid_alert_curve,
        }
        if target_unit == UNIT_DENGUE and os.path.exists("dengue_slide_archive.py"):
          import dengue_slide_archive as _dsa
          mod_globals.update(_dsa.get_dengue_slide_archive_globals())
            
        exec(code_obj, mod_globals)
        st.markdown(HERO_CENTER_ENFORCER_CSS, unsafe_allow_html=True)
    except Exception as exc:
        st.error(f"Ralat semasa memuatkan modul {unit_title}: {exc}")


# =========================================================
# ROUTER UTAMA APLIKASI
# =========================================================
active_unit_now = st.session_state.get("_pkd_active_unit", UNIT_HUB)

if active_unit_now == UNIT_DENGUE:
    run_child_dashboard(UNIT_DENGUE)
    st.session_state["_pkd_last_rendered_unit"] = UNIT_DENGUE
elif active_unit_now == UNIT_SURVELAN:
    run_child_dashboard(UNIT_SURVELAN)
    st.session_state["_pkd_last_rendered_unit"] = UNIT_SURVELAN
else:
    render_command_hub()
    st.session_state["_pkd_last_rendered_unit"] = UNIT_HUB

