import html
import io
import json
import os
import re
import urllib.error
import urllib.request
from datetime import datetime
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
import plotly.colors
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SurveillanceWatch // Executive Surveillance Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

MS_PER_DAY = 24 * 60 * 60 * 1000

# =========================================================
# LIQUID-GLASS UI/UX, AURORA AMBIENT MOTION & TOOLTIP SYSTEM
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap');

    :root {
        --glass-bg: rgba(255, 255, 255, 0.68);
        --glass-bg-strong: rgba(255, 255, 255, 0.86);
        --glass-border: rgba(255, 255, 255, 0.88);
        --glass-shadow: 0 10px 34px rgba(15, 23, 42, 0.06), inset 0 1px 0 rgba(255, 255, 255, 0.95);
        --glass-shadow-hover: 0 16px 42px rgba(14, 165, 233, 0.16), inset 0 1px 0 rgba(255, 255, 255, 1);
        --text-primary: #0f172a;
        --text-muted: #475569;
    }

    #MainMenu,
    footer,
    .stDeployButton,
    .stAppDeployButton,
    [data-testid="stToolbar"],
    [data-testid="stAppToolbar"],
    [data-testid="stHeaderActionElements"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"],
    section[data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapseButton"] {
        display: none !important;
        visibility: hidden !important;
    }
    header[data-testid="stHeader"] {
        display: none !important;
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

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }
    h1, h2, h3, h4 {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        letter-spacing: -0.02em;
    }

    @keyframes auroraDrift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes floatSlow {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-5px); }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.45); }
        50% { box-shadow: 0 0 0 6px rgba(16, 185, 129, 0); }
    }
    @keyframes riskSheenSweep {
        0% { transform: translateX(-140%) skewX(-22deg); }
        42%, 100% { transform: translateX(320%) skewX(-22deg); }
    }
    @keyframes critHaloPulse {
        0%, 100% { box-shadow: 0 6px 18px rgba(220, 38, 38, 0.16), 0 0 0 0 rgba(239, 68, 68, 0.35); }
        50% { box-shadow: 0 8px 24px rgba(220, 38, 38, 0.28), 0 0 0 5px rgba(239, 68, 68, 0); }
    }

    .stApp {
        background:
            radial-gradient(circle at 12% 14%, rgba(56, 189, 248, 0.16), transparent 38%),
            radial-gradient(circle at 86% 18%, rgba(244, 63, 94, 0.12), transparent 40%),
            radial-gradient(circle at 52% 85%, rgba(99, 102, 241, 0.13), transparent 44%),
            linear-gradient(125deg, #f0f6ff 0%, #f8fafc 48%, #f3f4ff 100%);
        background-size: 160% 160%;
        animation: auroraDrift 22s ease infinite;
        transition: background-color 0.5s ease;
    }

    .lg-banner {
        background: var(--glass-bg);
        backdrop-filter: blur(26px) saturate(185%);
        -webkit-backdrop-filter: blur(26px) saturate(185%);
        border: 1px solid var(--glass-border);
        border-radius: 20px;
        padding: 18px 24px;
        box-shadow: var(--glass-shadow);
        margin-bottom: 14px;
        transition: box-shadow 0.3s ease;
    }
    .lg-banner:hover {
        box-shadow: var(--glass-shadow-hover);
    }
    .lg-eyebrow {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #0369a1;
        background: rgba(14, 165, 233, 0.12);
        border: 1px solid rgba(14, 165, 233, 0.28);
        padding: 4px 12px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .lg-live-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background-color: #10b981;
        display: inline-block;
        animation: pulseGlow 2s infinite;
    }
    .lg-hero-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(120deg, #0f172a 0%, #0369a1 52%, #4f46e5 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 4px 0;
        line-height: 1.2;
    }
    .lg-hero-sub {
        font-size: 0.92rem;
        color: var(--text-muted);
        margin: 0;
    }

    .ep-active-banner {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        background: linear-gradient(135deg, rgba(2, 132, 199, 0.14), rgba(79, 70, 229, 0.12));
        backdrop-filter: blur(18px);
        border: 1.5px solid rgba(2, 132, 199, 0.45);
        border-left: 5px solid #0284c7;
        border-radius: 14px;
        padding: 11px 16px;
        margin: 8px 0 14px 0;
        font-size: 0.88rem;
        color: #0f172a;
        box-shadow: 0 6px 20px rgba(2, 132, 199, 0.10);
    }

    .lg-landing-stage {
        background: rgba(255, 255, 255, 0.74);
        backdrop-filter: blur(30px) saturate(195%);
        -webkit-backdrop-filter: blur(30px) saturate(195%);
        border: 1.5px solid rgba(255, 255, 255, 0.92);
        border-radius: 28px;
        padding: 32px 28px 24px 28px;
        box-shadow: 0 24px 64px rgba(15, 23, 42, 0.08), inset 0 1px 0 rgba(255, 255, 255, 1);
        text-align: center;
        margin: 10px auto 16px auto;
        animation: floatSlow 6s ease-in-out infinite;
    }
    .lg-pill-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 10px;
        margin-top: 16px;
    }
    .lg-feature-pill {
        background: rgba(255, 255, 255, 0.82);
        border: 1px solid rgba(203, 213, 225, 0.75);
        border-radius: 999px;
        padding: 6px 14px;
        font-size: 0.8rem;
        font-weight: 600;
        color: #1e293b;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }

    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.72) !important;
        backdrop-filter: blur(22px) saturate(180%) !important;
        -webkit-backdrop-filter: blur(22px) saturate(180%) !important;
        border: 1.5px dashed rgba(14, 165, 233, 0.55) !important;
        border-radius: 18px !important;
        padding: 10px 14px !important;
        box-shadow: 0 10px 30px rgba(14, 165, 233, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.95) !important;
        transition: all 0.3s cubic-bezier(0.22, 1, 0.36, 1) !important;
    }
    [data-testid="stFileUploader"]:hover {
        border-color: #0284c7 !important;
        background: rgba(255, 255, 255, 0.90) !important;
        box-shadow: 0 14px 36px rgba(14, 165, 233, 0.16), inset 0 1px 0 rgba(255, 255, 255, 1) !important;
    }

    [data-testid="stSelectbox"] label,
    [data-testid="stDateInput"] label,
    [data-testid="stToggle"] label {
        font-weight: 600 !important;
        font-size: 0.85rem !important;
        color: #1e293b !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div,
    [data-testid="stDateInput"] [data-baseweb="input"] {
        background: rgba(255, 255, 255, 0.84) !important;
        backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(203, 213, 225, 0.9) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04) !important;
        transition: all 0.2s ease !important;
    }
    [data-testid="stSelectbox"] [data-baseweb="select"] > div:hover,
    [data-testid="stDateInput"] [data-baseweb="input"]:hover {
        border-color: rgba(14, 165, 233, 0.6) !important;
        background: rgba(255, 255, 255, 0.98) !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.62);
        backdrop-filter: blur(20px);
        padding: 6px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.88);
        box-shadow: 0 4px 18px rgba(15, 23, 42, 0.04);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 11px;
        padding: 8px 18px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.9rem;
        transition: all 0.25s ease;
    }
    .stTabs [aria-selected="true"] {
        background: #ffffff !important;
        color: #0369a1 !important;
        box-shadow: 0 4px 14px rgba(14, 165, 233, 0.15) !important;
    }

    .stButton > button, .stDownloadButton > button {
        background: rgba(255, 255, 255, 0.80) !important;
        backdrop-filter: blur(16px) !important;
        border: 1px solid rgba(255, 255, 255, 0.92) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05) !important;
        font-weight: 600 !important;
        color: #0f172a !important;
        transition: all 0.22s ease !important;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background: rgba(255, 255, 255, 0.98) !important;
        border-color: rgba(14, 165, 233, 0.55) !important;
        box-shadow: 0 8px 22px rgba(14, 165, 233, 0.16) !important;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0284c7 0%, #4f46e5 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(255, 255, 255, 0.65) !important;
        box-shadow: 0 8px 22px rgba(2, 132, 199, 0.28) !important;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(135deg, #0369a1 0%, #4338ca 100%) !important;
        color: #ffffff !important;
    }

    @media print {
        header {visibility: hidden;}
        section[data-testid="stSidebar"] {display: none;}
        .stButton > button {display: none;}
        footer {visibility: hidden;}
        .metric-tooltip-bubble, .ai-tooltip-bubble, #dw-global-tooltip-portal {display: none !important;}
        .metric-hover-card, .ai-hover-card {padding: 0 !important; box-shadow: none !important; background: transparent !important;}
        .no-print {display: none !important;}
    }

    table {
        width: 100%;
        border-collapse: collapse;
    }
    th, td {
        padding: 7px 8px;
        text-align: center;
        border: 1px solid #ddd;
    }

    .sw-wrapper {
        width: 100%;
        overflow-x: auto;
        background: rgba(255, 255, 255, 0.94);
        padding: 10px;
        border: 1px solid rgba(255, 255, 255, 0.95);
        border-radius: 14px;
        box-shadow: var(--glass-shadow);
        margin-bottom: 14px;
    }
    .sw-title-banner {
        background: linear-gradient(90deg, #e0f2fe 0%, #ede9fe 100%);
        color: #0f172a;
        font-weight: 800;
        font-size: 1.14rem;
        text-align: center;
        padding: 8px 12px;
        border: 1px solid #334155;
        letter-spacing: 0.4px;
        margin-bottom: 6px;
        border-radius: 6px;
    }
    .sw-table {
        width: 100%;
        border-collapse: collapse;
        font-family: 'Inter', Arial, sans-serif;
        font-size: 0.83rem;
        color: #000000;
        margin-bottom: 14px;
    }
    .sw-table:last-child {
        margin-bottom: 0;
    }
    .sw-table th, .sw-table td {
        border: 1px solid #334155;
        padding: 5px 8px;
        vertical-align: middle;
    }
    .sw-sec-aktif {
        background-color: #991b1b !important;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.9rem;
        text-align: center;
        padding: 6px 8px !important;
    }
    .sw-sec-tamat {
        background-color: #065f46 !important;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.9rem;
        text-align: center;
        padding: 6px 8px !important;
    }
    .sw-sec-lap {
        background-color: #7c2d12 !important;
        color: #ffffff !important;
        font-weight: 700;
        font-size: 0.9rem;
        text-align: center;
        padding: 6px 8px !important;
    }
    .sw-col-hdr {
        background-color: #fde68a !important;
        color: #0f172a !important;
        font-weight: 700;
        text-align: center !important;
        line-height: 1.25;
    }
    .sw-tiada {
        background-color: #ffffff !important;
        color: #475569 !important;
        font-weight: 700;
        text-align: center !important;
        padding: 7px !important;
    }
    .sw-lok-link, .sw-cnt-link {
        cursor: pointer;
        background-color: #ffffff !important;
        color: #0f172a !important;
        font-weight: 600;
        transition: background-color 0.15s ease, color 0.15s ease;
    }
    .sw-lok-link {
        text-align: left !important;
    }
    .sw-lok-link:hover, .sw-cnt-link:hover {
        background-color: #e0f2fe !important;
        color: #0369a1 !important;
        text-decoration: underline;
    }

    [class*="st-key-sw_jump_trigger_"],
    [class*="st-key-ep_jump_trigger_"],
    [class*="st-key-rk_jump_trigger_"],
    [class*="st-key-pl_jump_trigger_"] {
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

    .metric-hover-card {
        position: relative;
        background: var(--glass-bg-strong);
        border: 1px solid var(--glass-border);
        border-radius: 16px;
        padding: 13px 15px;
        box-shadow: var(--glass-shadow);
        transition: background-color 0.24s ease, border-color 0.24s ease, box-shadow 0.24s ease;
        cursor: pointer;
        margin-bottom: 14px;
    }
    .metric-hover-card:hover {
        background: rgba(240, 249, 255, 0.96);
        border-color: rgba(14, 165, 233, 0.65);
        box-shadow: var(--glass-shadow-hover);
    }
    .metric-hover-label {
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--text-muted);
        line-height: 1.35;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 5px;
    }
    .metric-hover-badge {
        font-size: 0.68rem;
        color: #0369a1;
        background: rgba(14, 165, 233, 0.14);
        border: 1px solid rgba(14, 165, 233, 0.38);
        border-radius: 50%;
        width: 18px;
        height: 18px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        flex-shrink: 0;
    }
    .metric-hover-value {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 1.92rem;
        font-weight: 800;
        color: var(--text-primary);
        line-height: 1.15;
    }
    .metric-hover-sub {
        font-size: 0.75rem;
        color: var(--text-muted);
        margin-top: 4px;
    }

    .ai-hover-card {
        position: relative;
        padding: 12px 14px;
        border-radius: 16px;
        border: 1px solid var(--glass-border);
        background: var(--glass-bg-strong);
        box-shadow: var(--glass-shadow);
        transition: background-color 0.24s ease, border-color 0.24s ease, box-shadow 0.24s ease;
        cursor: help;
        margin-bottom: 10px;
    }
    .ai-hover-card:hover {
        background: rgba(240, 249, 255, 0.96);
        border-color: rgba(14, 165, 233, 0.65);
        box-shadow: var(--glass-shadow-hover);
    }
    .ai-graph-info-strip {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        padding: 7px 12px;
        border-radius: 12px;
        border: 1px solid rgba(14, 165, 233, 0.32);
        background: rgba(255, 255, 255, 0.84);
        margin-bottom: 6px;
        font-size: 0.82rem;
        font-weight: 600;
        color: #0f172a;
        cursor: help;
        transition: background-color 0.2s ease, border-color 0.2s ease;
    }
    .ai-graph-info-strip:hover {
        background: rgba(224, 242, 254, 0.95);
        border-color: #0284c7;
    }
    .ai-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-weight: 700;
        font-size: 0.92rem;
    }
    .ai-card-pill {
        font-size: 0.72rem;
        font-weight: 600;
        padding: 2px 9px;
        border-radius: 999px;
        background-color: rgba(14, 165, 233, 0.14);
        color: #0369a1;
        border: 1px solid rgba(14, 165, 233, 0.35);
        white-space: nowrap;
    }

    .metric-tooltip-bubble, .ai-tooltip-bubble {
        display: none !important;
    }

    .ai-data-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.82rem;
        background-color: rgba(255, 255, 255, 0.95);
        color: #0f172a;
        border-radius: 8px;
        overflow: hidden;
    }
    .ai-data-table th {
        background-color: #f1f5f9;
        color: #0f172a;
        font-weight: 700;
        padding: 6px 8px;
        border: 1px solid #cbd5e1;
        text-align: center;
    }
    .ai-data-table td {
        padding: 5px 8px;
        border: 1px solid #e2e8f0;
        color: #0f172a;
    }
    .ai-data-table tr:nth-child(even) td {
        background-color: #f8fafc;
    }
    .ai-conclusion-box {
        background: rgba(255, 255, 255, 0.82);
        border-left: 4px solid #0284c7;
        border-top: 1px solid rgba(255, 255, 255, 0.92);
        border-right: 1px solid rgba(255, 255, 255, 0.92);
        border-bottom: 1px solid rgba(255, 255, 255, 0.92);
        border-radius: 0 12px 12px 0;
        padding: 10px 14px;
        margin: 4px 0 12px 0;
        font-size: 0.83rem;
        line-height: 1.5;
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04);
    }
    .ai-conclusion-title {
        font-weight: 700;
        font-size: 0.84rem;
        color: #0369a1;
        margin-bottom: 3px;
    }
    .ai-table-conclusion {
        margin-top: 8px;
        padding: 8px 10px;
        border-radius: 0 8px 8px 0;
        background-color: rgba(14, 165, 233, 0.08);
        border-left: 3px solid #0284c7;
        font-size: 0.81rem;
        line-height: 1.48;
    }

    .ops-pill-ok {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(16, 185, 129, 0.14);
        color: #065f46;
        border: 1px solid rgba(16, 185, 129, 0.35);
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .ops-pill-miss {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: rgba(244, 63, 94, 0.14);
        color: #9f1239;
        border: 1px solid rgba(244, 63, 94, 0.4);
        padding: 5px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
    }
    .sla-pill-red {
        display: inline-block;
        background: #dc2626;
        color: #ffffff;
        font-weight: 800;
        font-size: 0.74rem;
        padding: 2px 8px;
        border-radius: 999px;
        box-shadow: 0 2px 8px rgba(220, 38, 38, 0.35);
    }
    .sla-pill-ok {
        display: inline-block;
        background: #dcfce7;
        color: #166534;
        font-weight: 700;
        font-size: 0.74rem;
        padding: 2px 8px;
        border-radius: 999px;
    }

    .risk-radar-strip {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.86), rgba(241, 245, 249, 0.80));
        backdrop-filter: blur(24px) saturate(185%);
        -webkit-backdrop-filter: blur(24px) saturate(185%);
        border: 1px solid rgba(255, 255, 255, 0.96);
        border-radius: 18px;
        padding: 14px 16px 16px 16px;
        margin: 4px 0 12px 0;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.06), inset 0 1px 0 rgba(255, 255, 255, 1);
    }
    .risk-radar-header {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        padding-bottom: 10px;
        margin-bottom: 12px;
        border-bottom: 1px solid rgba(203, 213, 225, 0.65);
    }
    .risk-radar-title-group {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
    }
    .risk-radar-eyebrow {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 0.07em;
        color: #0369a1;
        background: rgba(14, 165, 233, 0.13);
        border: 1px solid rgba(14, 165, 233, 0.30);
        padding: 3px 8px;
        border-radius: 6px;
    }
    .risk-radar-title {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.94rem;
        font-weight: 800;
        color: #0f172a;
    }
    .risk-radar-sub {
        font-size: 0.76rem;
        color: #64748b;
    }
    .risk-radar-counts {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 0.76rem;
        font-weight: 700;
    }
    .rc-chip {
        padding: 3px 10px;
        border-radius: 999px;
        background: rgba(255, 255, 255, 0.92);
        border: 1px solid rgba(203, 213, 225, 0.8);
    }
    .rc-krit { color: #b91c1c; }
    .rc-tinggi { color: #b45309; }
    .rc-sed { color: #0369a1; }

    .risk-radar-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 10px;
        justify-content: center;
    }
    @media (max-width: 1100px) {
        .risk-radar-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
        .risk-radar-grid { grid-template-columns: minmax(0, 1fr); }
    }
    .risk-exec-card {
        position: relative !important;
        overflow: hidden !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-between !important;
        background: rgba(255, 255, 255, 0.94) !important;
        border: 1px solid rgba(226, 232, 240, 0.95) !important;
        border-radius: 13px !important;
        padding: 10px 12px !important;
        margin: 0 !important;
        cursor: pointer !important;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04) !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
    }
    .risk-exec-card:hover {
        transform: translateY(-2px) !important;
        background: #ffffff !important;
        border-color: #0284c7 !important;
        box-shadow: 0 10px 24px rgba(2, 132, 199, 0.16) !important;
    }
    .risk-card-kritikal {
        border-left: 4px solid #dc2626 !important;
        animation: critHaloPulse 2.6s ease-in-out infinite;
    }
    .risk-card-tinggi {
        border-left: 4px solid #d97706 !important;
    }
    .risk-card-sederhana {
        border-left: 4px solid #0284c7 !important;
    }
    .risk-card-shine {
        position: absolute;
        top: 0;
        left: 0;
        width: 38%;
        height: 100%;
        background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(186,230,253,0.42) 50%, rgba(255,255,255,0) 100%);
        animation: riskSheenSweep 4.2s ease-in-out infinite;
        pointer-events: none;
    }
    .risk-card-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 6px;
        margin-bottom: 5px;
    }
    .risk-card-rank {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        color: #64748b;
    }
    .risk-card-badge {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.66rem;
        font-weight: 800;
        letter-spacing: 0.04em;
        padding: 2px 7px;
        border-radius: 999px;
    }
    .risk-card-score {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.95rem;
        font-weight: 800;
        color: #0f172a;
        margin-left: auto;
    }
    .risk-card-score small {
        font-size: 0.68rem;
        font-weight: 600;
        color: #64748b;
    }
    .risk-card-lok {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.79rem;
        font-weight: 700;
        color: #0f172a;
        line-height: 1.3;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
        min-height: 2.05em;
        margin-bottom: 6px;
    }
    .risk-card-meta {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.72rem;
        color: #475569;
        padding-top: 5px;
        border-top: 1px dashed #e2e8f0;
    }
    .risk-card-proj {
        color: #0369a1;
        font-weight: 600;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# GLOBAL FLOATING DARK-GLASS PORTAL (HOVER & CLICK-TO-PIN)
# =========================================================
components.html(
    """
    <script>
    (function() {
        const doc = window.parent.document;
        const win = window.parent;

        if (!doc.getElementById('dw-portal-style')) {
            const st = doc.createElement('style');
            st.id = 'dw-portal-style';
            st.textContent = `
                #dw-global-tooltip-portal {
                    position: fixed;
                    z-index: 2147483647;
                    pointer-events: auto;
                    width: 440px;
                    max-width: 92vw;
                    max-height: 76vh;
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
                    transition: opacity 0.16s ease, transform 0.16s ease, visibility 0.16s ease;
                }
                #dw-global-tooltip-portal::-webkit-scrollbar { width: 7px; }
                #dw-global-tooltip-portal::-webkit-scrollbar-track { background: rgba(255, 255, 255, 0.08); border-radius: 8px; }
                #dw-global-tooltip-portal::-webkit-scrollbar-thumb { background: #38bdf8; border-radius: 8px; }
                #dw-global-tooltip-portal.dw-visible {
                    opacity: 1;
                    visibility: visible;
                    transform: translateY(0);
                }
                #dw-global-tooltip-portal .dw-portal-close-bar {
                    display: flex;
                    justify-content: space-between;
                    align-items: center;
                    font-size: 0.71rem;
                    color: #94a3b8;
                    margin-bottom: 6px;
                    padding-bottom: 4px;
                    border-bottom: 1px dashed rgba(148, 163, 184, 0.25);
                }
                #dw-global-tooltip-portal .dw-portal-close-btn {
                    background: rgba(255, 255, 255, 0.12);
                    color: #e2e8f0;
                    border: none;
                    border-radius: 6px;
                    padding: 1px 7px;
                    font-size: 0.75rem;
                    font-weight: 700;
                    cursor: pointer;
                }
                #dw-global-tooltip-portal .dw-portal-close-btn:hover {
                    background: rgba(239, 68, 68, 0.75);
                    color: #ffffff;
                }
                #dw-global-tooltip-portal .tooltip-title {
                    font-size: 0.92rem;
                    font-weight: 700;
                    color: #7dd3fc;
                    margin-bottom: 6px;
                    border-bottom: 1px solid rgba(255, 255, 255, 0.16);
                    padding-bottom: 5px;
                }
                #dw-global-tooltip-portal .tooltip-section { margin-bottom: 7px; }
                #dw-global-tooltip-portal .tooltip-formula {
                    background-color: rgba(255, 255, 255, 0.10);
                    padding: 6px 9px;
                    border-radius: 7px;
                    font-family: 'JetBrains Mono', monospace;
                    font-size: 0.78rem;
                    color: #fde68a;
                    margin: 4px 0 6px 0;
                }
                #dw-global-tooltip-portal .tooltip-current {
                    background-color: rgba(56, 189, 248, 0.18);
                    border-left: 3px solid #38bdf8;
                    padding: 7px 9px;
                    border-radius: 5px;
                    margin-top: 6px;
                    color: #e0f2fe;
                }
            `;
            doc.head.appendChild(st);
        }

        let portal = doc.getElementById('dw-global-tooltip-portal');
        if (!portal) {
            portal = doc.createElement('div');
            portal.id = 'dw-global-tooltip-portal';
            doc.body.appendChild(portal);
        }

        let activeHost = null;
        let pinnedHost = null;
        let hideTimer = null;

        function clearHideTimer() {
            if (hideTimer) {
                clearTimeout(hideTimer);
                hideTimer = null;
            }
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
            }, 280);
        }

        function positionPortalSideBySide(anchorRect, isKpiCard) {
            const pad = 14;
            const gap = 14;
            const pWidth = Math.min(440, win.innerWidth - pad * 2);
            portal.style.width = pWidth + 'px';

            const pRect = portal.getBoundingClientRect();
            const pHeight = Math.min(pRect.height || 260, win.innerHeight * 0.76);

            if (isKpiCard) {
                let left = anchorRect.left;
                if (left + pWidth > win.innerWidth - pad) left = win.innerWidth - pWidth - pad;
                if (left < pad) left = pad;
                let top = anchorRect.bottom + 8;
                if (top + pHeight > win.innerHeight - pad) top = Math.max(pad, anchorRect.top - pHeight - 8);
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

        function findPrecedingChartBubble(chartContainer) {
            if (!chartContainer) return null;
            let el = chartContainer.closest('[data-testid="stElementContainer"], .element-container') || chartContainer;
            let prev = el.previousElementSibling;
            let hops = 0;
            while (prev && hops < 3) {
                const strip = prev.querySelector('.ai-graph-info-strip');
                if (strip) {
                    const bubble = strip.querySelector('.ai-tooltip-bubble');
                    if (bubble) return bubble;
                }
                prev = prev.previousElementSibling;
                hops += 1;
            }
            return null;
        }

        function renderBubbleIntoPortal(hostEl, bubbleEl, isKpiCard, pinMode) {
            clearHideTimer();
            if (pinMode) pinnedHost = hostEl;
            if (activeHost !== hostEl || pinMode) {
                activeHost = hostEl;
                const pinTag = pinnedHost ? '📌 Dipin (Skrol senarai penuh) ' : '↕️ Arah kursor ke sini & skrol untuk baca penuh';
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
            positionPortalSideBySide(hostEl.getBoundingClientRect(), isKpiCard);
        }

        function resolveTargetBubble(target) {
            if (!target || !target.closest) return null;
            const kpiCard = target.closest('.metric-hover-card');
            if (kpiCard) {
                const b = kpiCard.querySelector('.metric-tooltip-bubble');
                if (b) return { host: kpiCard, bubble: b, isKpi: true };
            }
            const cntCell = target.closest('.sw-cnt-link');
            if (cntCell) {
                const b = cntCell.querySelector('.ai-tooltip-bubble');
                if (b) return { host: cntCell, bubble: b, isKpi: false };
            }
            const aiCard = target.closest('.ai-hover-card, .ai-graph-info-strip');
            if (aiCard) {
                const b = aiCard.querySelector('.ai-tooltip-bubble');
                if (b) return { host: aiCard, bubble: b, isKpi: false };
            }
            const chartEl = target.closest('[data-testid="stPlotlyChart"]');
            if (chartEl) {
                const b = findPrecedingChartBubble(chartEl);
                if (b) return { host: chartEl, bubble: b, isKpi: false };
            }
            return null;
        }

        if (!win._dwTooltipPortalBound) {
            win._dwTooltipPortalBound = true;
            portal.addEventListener('mouseenter', clearHideTimer);
            portal.addEventListener('mouseleave', scheduleHidePortal);

            doc.addEventListener('mouseover', function(e) {
                if (pinnedHost) return;
                if (e.target === portal || portal.contains(e.target)) {
                    clearHideTimer();
                    return;
                }
                const found = resolveTargetBubble(e.target);
                if (found) {
                    renderBubbleIntoPortal(found.host, found.bubble, found.isKpi, false);
                } else if (activeHost) {
                    scheduleHidePortal();
                }
            }, true);

            doc.addEventListener('mouseleave', scheduleHidePortal, true);

            doc.addEventListener('click', function(e) {
                if (e.target && (e.target === portal || portal.contains(e.target))) return;
                const pinTarget = e.target && e.target.closest ? e.target.closest('.sw-cnt-link, .metric-hover-card') : null;
                if (pinTarget) {
                    const found = resolveTargetBubble(pinTarget);
                    if (found) {
                        renderBubbleIntoPortal(found.host, found.bubble, found.isKpi, true);
                        return;
                    }
                }
                if (pinnedHost || (e.target && (e.target.closest('[data-baseweb="tab"]') || e.target.closest('button:not(.dw-portal-close-btn)')))) {
                    hidePortalNow();
                }
            }, true);

            win.addEventListener('scroll', function(e) {
                if (pinnedHost) return;
                if (e && e.target && (e.target === portal || (portal && portal.contains(e.target)))) return;
                hidePortalNow();
            }, true);
        }
    })();
    </script>
    """,
    height=0,
)


# =========================================================
# TAXONOMY PENYAKIT, SLA POA CDC 2026 & PRIVACY ENGINE
# =========================================================
CDC_CORE_SUBUNITS = ["VPD", "FWBD", "HFMD & ZOONOSIS", "SURVELAN"]

# Format: Canonical Disease -> (SubUnit, Action_SLA_Hours, Outbreak_IP_Days, High_Priority, Alert_Line, Action_Line)
DISEASE_META = {
    # SUB-UNIT VPD
    "CHICKEN POX": ("VPD", 48, 42, False, None, None),
    "HEPATITIS B": ("VPD", 72, 42, False, None, None),
    "MEASLES": ("VPD", 48, 42, True, 1.0, 2.0),
    "PERTUSSIS": ("VPD", 48, 42, True, None, None),
    "DIPHTHERIA": ("VPD", 24, 10, True, 1.0, 1.0),
    "MUMPS": ("VPD", 72, 50, False, None, None),
    "RUBELLA": ("VPD", 48, 42, False, None, None),
    "AFP": ("VPD", 48, 14, True, 1.0, 1.0),
    "POLIOMYELITIS": ("VPD", 24, 14, True, 1.0, 1.0),
    "TETANUS": ("VPD", 72, 14, False, None, None),
    # SUB-UNIT FWBD
    "KERACUNAN MAKANAN": ("FWBD", 24, 10, False, None, None),
    "DISENTRI": ("FWBD", 24, 10, False, None, None),
    "TIFOID": ("FWBD", 24, 42, True, None, None),
    "HEPATITIS A": ("FWBD", 24, 56, False, None, None),
    "KOLERA": ("FWBD", 24, 10, True, 1.0, 1.0),
    # SUB-UNIT HFMD & ZOONOSIS
    "HFMD": ("HFMD & ZOONOSIS", 72, 10, False, 40.0, 69.0),
    "COVID-19": ("HFMD & ZOONOSIS", 72, 28, False, None, None),
    "LEPTOSPIROSIS": ("HFMD & ZOONOSIS", 168, 28, False, None, None),
    "MPOX": ("HFMD & ZOONOSIS", 24, 42, True, 1.0, 1.0),
    "MERS-COV": ("HFMD & ZOONOSIS", 24, 28, True, 1.0, 1.0),
    "SCABIES": ("HFMD & ZOONOSIS", 72, 14, False, None, None),
    "ANIMAL BITE": ("HFMD & ZOONOSIS", 72, 14, False, None, None),
    "RABIES": ("HFMD & ZOONOSIS", 24, 14, True, 1.0, 1.0),
    "MELIOIDOSIS": ("HFMD & ZOONOSIS", 72, 14, False, None, None),
    "BRUCELLOSIS": ("HFMD & ZOONOSIS", 72, 14, False, None, None),
    "PLAGUE": ("HFMD & ZOONOSIS", 24, 10, True, 1.0, 1.0),
    "EBOLA": ("HFMD & ZOONOSIS", 24, 21, True, 1.0, 1.0),
    "NIPAH VIRUS": ("HFMD & ZOONOSIS", 24, 28, True, 1.0, 1.0),
    # SUB-UNIT SURVELAN
    "INFLUENZA A": ("SURVELAN", 72, 10, False, None, None),
    "INFLUENZA B": ("SURVELAN", 72, 10, False, None, None),
    "INFLUENZA A/B": ("SURVELAN", 72, 10, False, None, None),
    "ILI": ("SURVELAN", 72, 10, False, None, None),
    "SARI": ("SURVELAN", 48, 10, False, None, None),
    "AGE": ("SURVELAN", 72, 10, False, None, None),
    "NOROVIRUS": ("SURVELAN", 72, 10, False, None, None),
    "ROTAVIRUS": ("SURVELAN", 72, 10, False, None, None),
    "RSV": ("SURVELAN", 72, 10, False, None, None),
    "ENTEROVIRUS": ("SURVELAN", 72, 10, False, None, None),
    "AVIAN INFLUENZA": ("SURVELAN", 24, 10, True, 1.0, 1.0),
    "VIRAL ENCEPHALITIS": ("SURVELAN", 48, 14, False, None, None),
    "KONJUNKTIVITIS": ("SURVELAN", 72, 10, False, None, None),
    # UNIT LAIN DI PKC (UNTUK MOD BULETIN PENUH)
    "DENGGI": ("VEKTOR", 24, 14, False, 46.0, 72.0),
    "CHIKUNGUNYA": ("VEKTOR", 24, 14, False, None, None),
    "MALARIA": ("VEKTOR", 24, 14, True, None, None),
    "TYPHUS": ("VEKTOR", 72, 14, False, None, None),
    "TUBERKULOSIS": ("TIBI & KUSTA", 72, 30, False, None, None),
    "KUSTA": ("TIBI & KUSTA", 72, 30, False, None, None),
    "HIV/AIDS": ("HIV / STI", 72, 30, False, None, None),
    "SYPHILIS": ("HIV / STI", 72, 30, False, None, None),
    "GONORRHOEA": ("HIV / STI", 72, 30, False, None, None),
    "HEPATITIS C": ("HIV / STI", 72, 30, False, None, None),
}

STATUTORY_24H_DISEASES = {
    "KERACUNAN MAKANAN",
    "DISENTRI",
    "TIFOID",
    "KOLERA",
    "HFMD",
    "COVID-19",
    "MEASLES",
    "DIPHTHERIA",
    "PERTUSSIS",
    "POLIOMYELITIS",
    "MPOX",
    "MERS-COV",
    "RABIES",
    "PLAGUE",
    "EBOLA",
    "AVIAN INFLUENZA",
    "DENGGI",
    "MALARIA",
}


def get_embedded_gemini_key():
    try:
        if "GEMINI_API_KEY" in st.secrets:
            val = str(st.secrets["GEMINI_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass
    return os.environ.get("GEMINI_API_KEY", "").strip()


def get_today_malaysia():
    try:
        return pd.Timestamp.now(tz="Asia/Kuala_Lumpur").tz_localize(None).normalize()
    except Exception:
        return pd.Timestamp.today().normalize()


def fmt_date_short(dt):
    if pd.isna(dt):
        return "-"
    try:
        ts = pd.Timestamp(dt)
        return f"{ts.day:02d}/{ts.month:02d}/{ts.year}"
    except Exception:
        return str(dt)


def mask_patient_name(val, privacy_on=True):
    if pd.isna(val) or not str(val).strip() or str(val).strip().upper() == "NAN":
        return "TIADA NAMA"
    s = re.sub(r"\s+", " ", str(val).strip())
    if not privacy_on:
        return s
    parts = s.split(" ")
    masked = []
    for p in parts:
        if p.upper() in {"BIN", "BINTI", "BT", "A/L", "A/P", "B", "B."}:
            masked.append(p.upper())
        elif len(p) <= 2:
            masked.append(p[0] + "*")
        else:
            masked.append(p[0] + ("*" * min(len(p) - 1, 5)))
    return " ".join(masked)


def mask_ic_no(val, privacy_on=True):
    if pd.isna(val) or not str(val).strip() or str(val).strip().upper() == "NAN":
        return "-"
    s = str(val).strip().replace(".0", "")
    if not privacy_on:
        return s
    clean = re.sub(r"[^A-Za-z0-9]", "", s)
    if len(clean) >= 10:
        return f"{clean[:6]}-**-{clean[-2:]}"
    if len(clean) >= 5:
        return f"{clean[:2]}***{clean[-2:]}"
    return "***"


def clean_locality_display(lok):
    if pd.isna(lok):
        return "TIADA LOKALITI"
    s = re.sub(r"\s+", " ", str(lok).strip())
    if not s or s.upper() == "NAN":
        return "TIADA LOKALITI"
    if s.count("(") > s.count(")"):
        s += ")" * (s.count("(") - s.count(")"))
    return s


def parse_address(address):
    address = str(address).upper()
    blok, tingkat = "TIDAK PASTI", "TIDAK PASTI"

    match_unit = re.search(r"\b([A-Z0-9]{1,5})\s*-\s*(\d{1,2}[A-Z]?)\s*-\s*[A-Z0-9]+\b", address)
    if match_unit:
        blok, tingkat = match_unit.group(1), match_unit.group(2)
    else:
        match_blok = re.search(r"(?:BLOK|BLOCK|TOWER|MENARA)\s*([A-Z0-9]{1,5})", address)
        if match_blok:
            blok = match_blok.group(1)
        match_tingkat = re.search(r"(?:TINGKAT|LEVEL|ARAS|TGKT)\s*(\d{1,2}[A-Z]?)", address)
        if match_tingkat:
            tingkat = match_tingkat.group(1)

    if blok != "TIDAK PASTI":
        b_clean = re.sub(r"^0+", "", blok)
        blok = b_clean if b_clean else "0"
    if tingkat != "TIDAK PASTI":
        t_clean = re.sub(r"^0+", "", tingkat)
        tingkat = t_clean if t_clean else "0"

    return pd.Series([blok, tingkat])


def normalize_disease_and_subunit(raw_diag, raw_subdiag="", fallback_subunit="LAIN-LAIN"):
    d = re.sub(r"\s+", " ", str(raw_diag or "").strip().upper())
    sd = re.sub(r"\s+", " ", str(raw_subdiag or "").strip().upper())

    if "VIRAL HEPATITIS" in d or d == "HEPATITIS":
        if "HEPATITIS A" in sd or "HEP A" in sd:
            canon = "HEPATITIS A"
        elif "HEPATITIS C" in sd or "HEP C" in sd:
            canon = "HEPATITIS C"
        else:
            canon = "HEPATITIS B"
    elif d in {"FOOD POISONING", "KRM", "KERACUNAN MAKANAN"} or "KERACUNAN" in d:
        canon = "KERACUNAN MAKANAN"
    elif d in {"DYSENTRY", "DYSENTERY", "DISENTRI"}:
        canon = "DISENTRI"
    elif "TYPHOID" in d or "PARATYPHOID" in d or "TIFOID" in d:
        canon = "TIFOID"
    elif d in {"CHOLERA", "KOLERA"}:
        canon = "KOLERA"
    elif "HEPATITIS A" in d or d == "HEP. A" or d == "HEP A":
        canon = "HEPATITIS A"
    elif "HEPATITIS B" in d or d == "HEP B":
        canon = "HEPATITIS B"
    elif "HEPATITIS C" in d or d == "HEP C":
        canon = "HEPATITIS C"
    elif "CHICKEN" in d or "VARICELLA" in d:
        canon = "CHICKEN POX"
    elif "PERTUS" in d:
        canon = "PERTUSSIS"
    elif "DIPHT" in d or "DIFTERIA" in d:
        canon = "DIPHTHERIA"
    elif "MEASLES" in d or "CAMPAK" in d:
        canon = "MEASLES"
    elif "COVID" in d:
        canon = "COVID-19"
    elif "MONKEY" in d or "MPOX" in d:
        canon = "MPOX"
    elif "LEPTO" in d:
        canon = "LEPTOSPIROSIS"
    elif "MELIOID" in d or "MEILOID" in d or "MELIOD" in d:
        canon = "MELIOIDOSIS"
    elif "HFMD" in d or "HAND, FOOT" in d:
        canon = "HFMD"
    elif "DENGUE" in d or "DENGGI" in d:
        canon = "DENGGI"
    elif "TUBERCULOSIS" in d or d == "TB" or "TIBI" in d:
        canon = "TUBERKULOSIS"
    elif "LEPROSY" in d or "KUSTA" in d:
        canon = "KUSTA"
    elif "INFLUENZA A/B" in d or "INFLUENZA A & B" in d:
        canon = "INFLUENZA A/B"
    elif "INFLUENZA A" in d:
        canon = "INFLUENZA A"
    elif "INFLUENZA B" in d:
        canon = "INFLUENZA B"
    elif "AVIAN" in d:
        canon = "AVIAN INFLUENZA"
    elif "INFLUENZA" in d or d == "ILI":
        canon = "ILI"
    elif "NOROVIRUS" in sd or "NOROVIRUS" in d:
        canon = "NOROVIRUS"
    elif "ROTAVIRUS" in d:
        canon = "ROTAVIRUS"
    elif "CONJUNCTIVITIS" in d or "KONJUNKTIVITIS" in d:
        canon = "KONJUNKTIVITIS"
    elif "ACUTE FLACCID" in d or d == "AFP":
        canon = "AFP"
    elif "POLIO" in d:
        canon = "POLIOMYELITIS"
    else:
        canon = d if d and d != "NAN" else "TIDAK DINYATAKAN"

    meta = DISEASE_META.get(canon)
    if meta:
        return canon, meta[0], meta[1], meta[2], meta[3]
    return canon, fallback_subunit, 72, 14, False


def normalize_case_status(raw_status):
    s = re.sub(r"\s+", " ", str(raw_status or "").strip().upper())
    if not s or s == "NAN" or "BELUM AMBIL" in s or s == "BAT":
        return "BELUM AMBIL TINDAKAN"
    if "PINDAH" in s:
        return "PINDAH"
    if "ABAI" in s or "BATAL" in s or "DISCARD" in s:
        return "ABAI"
    if "DAFTAR NOTIFIKASI" in s or "PENDING" in s or "SIASATAN" in s or "KEMASKINI" in s:
        return "DAFTAR NOTIFIKASI"
    if "DAFTAR KES" in s or s == "DAFTAR" or s == "REG":
        return "DAFTAR KES"
    return "DAFTAR NOTIFIKASI"


def classify_facility_sector(jenis_val, fac_name):
    j = str(jenis_val or "").upper()
    f = str(fac_name or "").upper()
    if "SWASTA" in j or "PRIVATE" in j or "GP" in j:
        return "SWASTA"
    if any(
        k in j
        for k in ["KERAJAAN", "KESIHATAN", "AWAM", "UNIVERSITI", "PEJABAT KESIHATAN", "DBKL"]
    ) or any(
        k in f
        for k in ["HOSPITAL AMPANG", "HOSPITAL KUALA LUMPUR", "HKL", "HUKM", "HCTM", "HPKK", "KLINIK KESIHATAN", "PKD"]
    ):
        return "AWAM"
    if any(k in f for k in ["KLINIK", "POLIKLINIK", "MEDICAL", "PUSAT PERUBATAN", "GLENEAGLES", "SUNWAY", "PANTAI"]):
        return "SWASTA"
    return "LAIN-LAIN"


def parse_mixed_date_series(ser):
    if ser is None or len(ser) == 0:
        return pd.Series(dtype="datetime64[ns]")

    # Kekalkan terus lajur datetime64 asli daripada Excel tanpa menukar kepada string (.astype(str))
    if pd.api.types.is_datetime64_any_dtype(ser):
        dt_direct = pd.to_datetime(ser, errors="coerce")
        return dt_direct.mask(dt_direct.dt.year < 2015, pd.NaT)

    # Kesan jika fail CSV eksport pelayar menggunakan format AS (MM/DD/YYYY)
    slash_first_gt12 = 0
    slash_second_gt12 = 0
    for val in ser.dropna():
        if isinstance(val, str):
            m_sl = re.match(r"^\s*(\d{1,2})/(\d{1,2})/(\d{2,4})", val)
            if m_sl:
                n1, n2 = int(m_sl.group(1)), int(m_sl.group(2))
                if n1 > 12 >= n2:
                    slash_first_gt12 += 1
                elif n2 > 12 >= n1:
                    slash_second_gt12 += 1
    use_us_slash = (slash_second_gt12 > 0) and (slash_first_gt12 == 0)

    parsed_vals = []
    for val in ser:
        if pd.isna(val):
            parsed_vals.append(pd.NaT)
            continue
        if hasattr(val, "year") and hasattr(val, "month") and hasattr(val, "day"):
            try:
                ts = pd.Timestamp(val)
                parsed_vals.append(ts if ts.year >= 2015 else pd.NaT)
            except Exception:
                parsed_vals.append(pd.NaT)
            continue

        s = str(val).strip()
        s = re.sub(r"^(?:GF\s*:?\s*|LAPORAN AWAL\s*:?\s*)", "", s, flags=re.IGNORECASE).strip(" \"'")
        s = re.sub(r"\.{2,}", ".", s)
        if not s or s.upper() in {"NAN", "NAT", "NONE", "-", "NIL", "TIADA", "PENDING", "BELUM"}:
            parsed_vals.append(pd.NaT)
            continue

        # Format ISO (YYYY-MM-DD): paksa Tahun-Bulan-Hari supaya tidak terbalik pada Pandas 2.2+
        m_iso = re.match(r"^(\d{4})[-/\.](\d{1,2})[-/\.](\d{1,2})(?:\s+(\d{1,2}):(\d{1,2})(?::(\d{1,2}))?)?", s)
        if m_iso:
            yr, mo, dy = int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3))
            try:
                ts = pd.Timestamp(year=yr, month=mo, day=dy)
                parsed_vals.append(ts if ts.year >= 2015 else pd.NaT)
            except Exception:
                parsed_vals.append(pd.NaT)
            continue

        # Format Malaysia DD/MM/YYYY, DD.MM.YYYY, DD-MM-YYYY (atau CSV US jika dikesan)
        m_dmy = re.match(r"^(\d{1,2})([-/.])(\d{1,2})\2(\d{2,4})", s)
        if m_dmy:
            p1, sep_c, p2, yr_raw = int(m_dmy.group(1)), m_dmy.group(2), int(m_dmy.group(3)), int(m_dmy.group(4))
            yr = (2000 + yr_raw) if yr_raw < 100 else yr_raw
            if sep_c == "/" and use_us_slash:
                mo, dy = p1, p2
            else:
                dy, mo = p1, p2
            if mo > 12 and dy <= 12:
                dy, mo = mo, dy
            try:
                ts = pd.Timestamp(year=yr, month=mo, day=dy)
                parsed_vals.append(ts if ts.year >= 2015 else pd.NaT)
            except Exception:
                parsed_vals.append(pd.NaT)
            continue

        try:
            ts = pd.to_datetime(s, dayfirst=True, errors="coerce")
            parsed_vals.append(ts if (pd.notna(ts) and ts.year >= 2015) else pd.NaT)
        except Exception:
            parsed_vals.append(pd.NaT)

    return pd.Series(parsed_vals, index=ser.index, dtype="datetime64[ns]")
def extract_valid_me_series(ser):
    """Mengekstrak nombor Minggu Epid sah (1–53) sahaja dan mengabaikan sel yang tersalah taip tarikh (cth: 2026)."""
    if ser is None or len(ser) == 0:
        return pd.Series(dtype=float)
    out = []
    for val in ser:
        if pd.isna(val) or hasattr(val, "year"):
            out.append(np.nan)
            continue
        s = str(val).strip().upper()
        m_me = re.search(r"ME\s*0*(\d{1,2})\b", s)
        if m_me:
            v = int(m_me.group(1))
            out.append(float(v) if 1 <= v <= 53 else np.nan)
        elif re.match(r"^\d{1,2}$", s):
            v = int(s)
            out.append(float(v) if 1 <= v <= 53 else np.nan)
        else:
            out.append(np.nan)
    return pd.Series(out, index=ser.index, dtype=float)


def harmonize_date_with_me(dt_ser, me_ser):
    """Membetulkan sel tarikh Excel tempatan yang tersimpan terbalik (MM/DD) berdasarkan rujukan Minggu Epid (ME)."""
    if dt_ser is None or len(dt_ser) == 0:
        return dt_ser
    out = []
    for dt_val, me_val in zip(dt_ser, me_ser):
        if pd.isna(dt_val) or pd.isna(me_val):
            out.append(dt_val)
            continue
        ts = pd.Timestamp(dt_val)
        if ts.day <= 12 and ts.month <= 12 and ts.day != ts.month:
            try:
                me_int = int(float(me_val))
                if 1 <= me_int <= 53:
                    approx_me_dt = pd.Timestamp(year=ts.year, month=1, day=4) + pd.Timedelta(days=(me_int - 1) * 7)
                    swapped_ts = pd.Timestamp(year=ts.year, month=ts.day, day=ts.month)
                    err_orig = abs((ts - approx_me_dt).days)
                    err_swap = abs((swapped_ts - approx_me_dt).days)
                    if (err_swap + 7 <= err_orig) and (err_swap <= 45):
                        out.append(swapped_ts)
                        continue
            except Exception:
                pass
        out.append(ts)
    return pd.Series(out, index=dt_ser.index, dtype="datetime64[ns]")


def reconcile_input_and_action_dates(tkh_in_ser, tkh_ac_ser):
    """Menyelaras pasangan Tarikh Input & Tarikh Tindakan jika salah satu masih terbalik MM/DD."""
    in_out, ac_out = [], []
    for ti, ta in zip(tkh_in_ser, tkh_ac_ser):
        if pd.isna(ti) or pd.isna(ta):
            in_out.append(ti)
            ac_out.append(ta)
            continue
        ti_ts, ta_ts = pd.Timestamp(ti), pd.Timestamp(ta)
        diff = (ta_ts.normalize() - ti_ts.normalize()).days
        if diff < 0 or diff > 25:
            best_pair = None
            if ti_ts.day <= 12 and ti_ts.month <= 12 and ti_ts.day != ti_ts.month:
                ti_sw = pd.Timestamp(year=ti_ts.year, month=ti_ts.day, day=ti_ts.month)
                d_sw = (ta_ts.normalize() - ti_sw.normalize()).days
                if 0 <= d_sw <= 18:
                    best_pair = (ti_sw, ta_ts, d_sw)
            if ta_ts.day <= 12 and ta_ts.month <= 12 and ta_ts.day != ta_ts.month:
                ta_sw = pd.Timestamp(year=ta_ts.year, month=ta_ts.day, day=ta_ts.month)
                d_sw2 = (ta_sw.normalize() - ti_ts.normalize()).days
                if 0 <= d_sw2 <= 18 and (best_pair is None or d_sw2 < best_pair[2]):
                    best_pair = (ti_ts, ta_sw, d_sw2)
            if best_pair is not None:
                in_out.append(best_pair[0])
                ac_out.append(best_pair[1])
                continue
        in_out.append(ti_ts)
        ac_out.append(ta_ts)
    return (
        pd.Series(in_out, index=tkh_in_ser.index, dtype="datetime64[ns]"),
        pd.Series(ac_out, index=tkh_ac_ser.index, dtype="datetime64[ns]"),
    )


def df_to_excel_safe_csv_bytes(df_in):
    """Mengunci format tarikh DD/MM/YYYY dalam eksport CSV supaya Microsoft Excel tidak menukar kepada MM/DD/YYYY."""
    if df_in is None or df_in.empty:
        return "".encode("utf-8-sig")
    df_exp = df_in.copy()
    for col in df_exp.columns:
        if any(k in str(col).upper() for k in ["TKH", "TARIKH", "INPUT", "TINDAKAN", "DIAGNOSIS", "NOTIFIKASI", "ONSET"]):
            df_exp[col] = df_exp[col].apply(
                lambda v: f'="{v}"' if isinstance(v, str) and re.match(r"^\d{2}/\d{2}/\d{4}$", v.strip()) else v
            )
    return df_exp.to_csv(index=False).encode("utf-8-sig")   
    
def fix_upload_date_vs_onset(t_ons_ser, t_upl_ser):
    """Membetulkan sel Tarikh Upload Laporan yang tersimpan terbalik (MM/DD) jika ia kelihatan lebih awal daripada Onset Terakhir."""
    if t_upl_ser is None or len(t_upl_ser) == 0:
        return t_upl_ser
    out = []
    for ons, upl in zip(t_ons_ser, t_upl_ser):
        if pd.isna(upl):
            out.append(pd.NaT)
            continue
        u_ts = pd.Timestamp(upl)
        if pd.notna(ons):
            o_ts = pd.Timestamp(ons)
            if u_ts.normalize() < o_ts.normalize() and u_ts.day <= 12 and u_ts.month <= 12 and u_ts.day != u_ts.month:
                sw_ts = pd.Timestamp(year=u_ts.year, month=u_ts.day, day=u_ts.month)
                if sw_ts.normalize() >= o_ts.normalize():
                    out.append(sw_ts)
                    continue
        out.append(u_ts)
    return pd.Series(out, index=t_upl_ser.index, dtype="datetime64[ns]")


def add_one_month_exact(dt_ser):
    """Mengira Tarikh Akhir Penghantaran Laporan Akhir = tepat +1 bulan kalendar dari Tarikh Last Onset."""
    if dt_ser is None or len(dt_ser) == 0:
        return pd.Series(dtype="datetime64[ns]")
    out = []
    for v in dt_ser:
        if pd.isna(v):
            out.append(pd.NaT)
        else:
            out.append((pd.Timestamp(v).normalize() + pd.DateOffset(months=1)).normalize())
    return pd.Series(out, index=dt_ser.index, dtype="datetime64[ns]")


def compute_final_report_delay_audit(df_outbreaks, ref_date):
    """
    Menilai prestasi & kelewatan penghantaran Laporan Akhir Wabak mengikut buku kerja Wabak & POA Survelan 2026:
    Tarikh Last Hantar Laporan = Lajur Due KKM (+30 hari inklusif dari Tarikh Tamat Wabak, iaitu Tarikh Tamat + 29 hari;
    cth: Last Onset 21/10/2026 -> Tamat 30/10/2026 -> Last Hantar 28/11/2026).
    """
    empty_meta = {
        "total_wabak": 0,
        "tamat_den": 0,
        "aktif_excl": 0,
        "patuh_30d_num": 0,
        "pct_30d": 100.0,
        "req_pkd_95": 0,
        "gap_pkd_95": 0,
        "status_pkd_95": "TIADA WABAK TAMAT",
        "req_kkm_85": 0,
        "gap_kkm_85": 0,
        "status_kkm_85": "TIADA WABAK TAMAT",
        "belum_tamat_total": 0,
        "belum_lewat_30d": 0,
        "belum_zon_jkn_25d": 0,
        "belum_dalam_tempoh": 0,
        "max_hari_lewat": 0,
        "selesai_lewat_30d": 0,
    }
    if df_outbreaks is None or df_outbreaks.empty:
        return pd.DataFrame(), pd.DataFrame(), empty_meta

    ref_ts = pd.Timestamp(ref_date).normalize()
    df_w = df_outbreaks.copy()

    last_onset = pd.to_datetime(df_w["Tkh_Onset_Akhir"], errors="coerce").fillna(
        pd.to_datetime(df_w["Tkh_Kejadian"], errors="coerce")
    )
    tkh_tamat = pd.to_datetime(df_w["Tkh_Tamat"], errors="coerce").dt.normalize()
    due_jkn_25 = (
        pd.to_datetime(df_w["Due_JKN"], errors="coerce").dt.normalize()
        if "Due_JKN" in df_w.columns
        else pd.Series([pd.NaT] * len(df_w), index=df_w.index)
    ).fillna((tkh_tamat + pd.Timedelta(days=25)).dt.normalize())
    due_kkm_30 = (
        pd.to_datetime(df_w["Due_KKM"], errors="coerce").dt.normalize()
        if "Due_KKM" in df_w.columns
        else pd.Series([pd.NaT] * len(df_w), index=df_w.index)
    ).fillna((tkh_tamat + pd.Timedelta(days=29)).dt.normalize())
    tkh_hantar = fix_upload_date_vs_onset(last_onset, pd.to_datetime(df_w["Tkh_Upload_Laporan"], errors="coerce"))

    rows = []
    for idx, r in df_w.iterrows():
        st_wbk = str(r.get("Status_Wabak", "TAMAT")).strip().upper()
        is_tamat = st_wbk == "TAMAT"
        st_lap = str(r.get("Status_Laporan", "BELUM")).strip().upper()
        is_done = st_lap == "SELESAI"

        lo_dt = last_onset.loc[idx]
        tm_dt = tkh_tamat.loc[idx]
        dj_dt = due_jkn_25.loc[idx]
        dk_dt = due_kkm_30.loc[idx]
        up_dt = tkh_hantar.loc[idx]

        if not is_tamat:
            kat_lewat = "WABAK MASIH AKTIF (DIKECUALIKAN)"
            lewat_hari = 0
            tempoh_dari_tamat = 0
            status_teks = f"Aktif (Last Hantar: {fmt_date_short(dk_dt)})" if pd.notna(dk_dt) else "Aktif (Belum Tamat)"
            rank_sort = 5
        else:
            cmp_dt = up_dt.normalize() if (is_done and pd.notna(up_dt)) else ref_ts
            tempoh_dari_tamat = int((cmp_dt - tm_dt).days) if pd.notna(tm_dt) else 0
            diff_kkm = int((cmp_dt - dk_dt).days) if pd.notna(dk_dt) else 0
            diff_jkn = int((cmp_dt - dj_dt).days) if pd.notna(dj_dt) else 0

            if not is_done:
                if diff_kkm > 0:
                    kat_lewat = "BELUM HANTAR (LEWAT >30H KKM)"
                    lewat_hari = diff_kkm
                    status_teks = f"Lewat {diff_kkm} hari (Last Hantar: {fmt_date_short(dk_dt)})"
                    rank_sort = 0
                elif diff_jkn > 0:
                    baki_kkm = abs(diff_kkm)
                    kat_lewat = "AMARAN JKN (>25H • BAKI ≤5H KE KKM)"
                    lewat_hari = 0
                    status_teks = f"Zon JKN (Baki {baki_kkm}h ke {fmt_date_short(dk_dt)})"
                    rank_sort = 1
                else:
                    baki_kkm = abs(diff_kkm)
                    kat_lewat = "DALAM TEMPOH (≤25H)"
                    lewat_hari = 0
                    status_teks = f"Baki {baki_kkm} hari"
                    rank_sort = 2
            else:
                if pd.notna(up_dt) and diff_kkm > 0:
                    lewat_hari = diff_kkm
                    kat_lewat = "SELESAI (LEWAT >30H DARI TAMAT)"
                    status_teks = f"Hantar lewat {lewat_hari} hari (> {fmt_date_short(dk_dt)})"
                    rank_sort = 3
                else:
                    lewat_hari = 0
                    kat_lewat = "PATUH POA (≤30H DARI TAMAT)"
                    status_teks = f"Patuh ({abs(diff_kkm)}h sebelum due)" if pd.notna(up_dt) else "Patuh (≤30h)"
                    rank_sort = 4

        rows.append({
            "No. Rujukan": str(r.get("No_Rujukan", "-")),
            "ME": f"ME{int(r.get('ME_Wabak', 1)):02d}",
            "Sub-Unit": str(r.get("Sub_Unit", "-")),
            "Penyakit": str(r.get("Penyakit", "-")),
            "Lokaliti / Premis": clean_locality_display(r.get("Lokaliti", "-")),
            "_lok_raw": str(r.get("Lokaliti", "-")).strip(),
            "Pegawai Penyiasat (IO)": str(r.get("Pegawai_Penyiasat", "-")),
            "Status Wabak": st_wbk,
            "Onset Terakhir": fmt_date_short(lo_dt),
            "Tarikh Tamat": fmt_date_short(tm_dt),
            "Due JKN (+25h)": fmt_date_short(dj_dt),
            "Due KKM (+30h)": fmt_date_short(dk_dt),
            "Tkh Hantar": fmt_date_short(up_dt) if is_done else "-",
            "Status Laporan": "SELESAI" if is_done else "BELUM DIHANTAR",
            "Kategori POA": kat_lewat,
            "Hari Dari Tamat": int(tempoh_dari_tamat),
            "Lewat >30h (Hari)": int(lewat_hari),
            "Ringkasan Masa": status_teks,
            "_rank": rank_sort,
        })

    df_audit = pd.DataFrame(rows).sort_values(
        by=["_rank", "Lewat >30h (Hari)", "Hari Dari Tamat"],
        ascending=[True, False, False],
    ).reset_index(drop=True)

    df_tamat_only = df_audit[df_audit["Status Wabak"] == "TAMAT"].copy()
    den_tamat = len(df_tamat_only)
    aktif_excl = int((df_audit["Status Wabak"] != "TAMAT").sum())
    num_patuh_30 = int((df_tamat_only["Kategori POA"] == "PATUH POA (≤30H DARI TAMAT)").sum())
    pct_30d = round((num_patuh_30 / max(den_tamat, 1)) * 100.0, 2) if den_tamat > 0 else 100.0

    req_pkd = int(np.ceil(0.95 * den_tamat)) if den_tamat > 0 else 0
    gap_pkd = num_patuh_30 - req_pkd
    st_pkd = "TERCAPAI" if (den_tamat == 0 or pct_30d >= 95.0) else "TIDAK TERCAPAI"

    req_kkm = int(np.ceil(0.85 * den_tamat)) if den_tamat > 0 else 0
    gap_kkm = num_patuh_30 - req_kkm
    st_kkm = "TERCAPAI" if (den_tamat == 0 or pct_30d >= 85.0) else "TIDAK TERCAPAI"

    belum_tamat = df_tamat_only[df_tamat_only["Status Laporan"] == "BELUM DIHANTAR"]
    n_blm_lwt = int((df_tamat_only["Kategori POA"] == "BELUM HANTAR (LEWAT >30H KKM)").sum())
    n_blm_jkn = int((df_tamat_only["Kategori POA"] == "AMARAN JKN (>25H • BAKI ≤5H KE KKM)").sum())
    n_blm_ok = int((df_tamat_only["Kategori POA"] == "DALAM TEMPOH (≤25H)").sum())
    n_sel_lwt = int((df_tamat_only["Kategori POA"] == "SELESAI (LEWAT >30H DARI TAMAT)").sum())
    max_lwt = int(df_tamat_only["Lewat >30h (Hari)"].max()) if not df_tamat_only.empty else 0

    io_rows = []
    if not df_tamat_only.empty:
        for io_nm, grp in df_tamat_only.groupby("Pegawai Penyiasat (IO)"):
            io_rows.append({
                "Pegawai Penyiasat (IO)": io_nm,
                "Wabak Tamat": len(grp),
                "Patuh (≤30h)": int((grp["Kategori POA"] == "PATUH POA (≤30H DARI TAMAT)").sum()),
                "Selesai (>30h)": int((grp["Kategori POA"] == "SELESAI (LEWAT >30H DARI TAMAT)").sum()),
                "Belum Hantar (Lewat >30h)": int((grp["Kategori POA"] == "BELUM HANTAR (LEWAT >30H KKM)").sum()),
                "Belum Hantar (≤30h)": int(grp["Kategori POA"].isin(["AMARAN JKN (>25H • BAKI ≤5H KE KKM)", "DALAM TEMPOH (≤25H)"]).sum()),
                "Maks Lewat (Hari)": int(grp["Lewat >30h (Hari)"].max()),
            })
    df_io_sum = (
        pd.DataFrame(io_rows)
        .sort_values(
            by=["Belum Hantar (Lewat >30h)", "Selesai (>30h)", "Belum Hantar (≤30h)"],
            ascending=[False, False, False],
        )
        .reset_index(drop=True)
        if io_rows
        else pd.DataFrame()
    )

    meta = {
        "total_wabak": len(df_audit),
        "tamat_den": den_tamat,
        "aktif_excl": aktif_excl,
        "patuh_30d_num": num_patuh_30,
        "pct_30d": pct_30d,
        "req_pkd_95": req_pkd,
        "gap_pkd_95": gap_pkd,
        "status_pkd_95": st_pkd,
        "req_kkm_85": req_kkm,
        "gap_kkm_85": gap_kkm,
        "status_kkm_85": st_kkm,
        "belum_tamat_total": len(belum_tamat),
        "belum_lewat_30d": n_blm_lwt,
        "belum_zon_jkn_25d": n_blm_jkn,
        "belum_dalam_tempoh": n_blm_ok,
        "max_hari_lewat": max_lwt,
        "selesai_lewat_30d": n_sel_lwt,
    }
    return df_audit, df_io_sum, meta


def compute_fomema_clinic_audit(df_all_cases, target_yr, privacy_on=True):
    """Mengekstrak Linelisting Dwimingguan Klinik Saringan FOMEMA (POA Cawangan Survelan 2026 — Bidang 4, Isu 4)."""
    if df_all_cases is None or df_all_cases.empty or "FOMEMA_Kes" not in df_all_cases.columns:
        return pd.DataFrame(), pd.DataFrame(), {"total_fomema": 0, "late_24h": 0, "late_7d": 0, "n_clinics": 0}

    sub = df_all_cases[
        (df_all_cases["FOMEMA_Kes"].fillna("TIADA").astype(str).str.upper() == "ADA")
        & (df_all_cases["Epid_Tahun"] == int(target_yr))
    ].copy()
    if sub.empty:
        return pd.DataFrame(), pd.DataFrame(), {"total_fomema": 0, "late_24h": 0, "late_7d": 0, "n_clinics": 0}

    sub["_delay"] = (
        (sub["Tkh_Notifikasi"].dt.normalize() - sub["Tkh_Diagnosis"].dt.normalize()).dt.days.fillna(0).astype(int)
    )
    fac_grp = (
        sub.groupby(["Fasiliti_Pemberitahu", "Sektor_Fasiliti"], as_index=False)
        .agg(
            Jumlah_Kes_FOMEMA=("Record_ID", "count"),
            Lewat_Melebihi_24Jam=("_delay", lambda s: int((s > 1).sum())),
            Lewat_Melebihi_7Hari=("_delay", lambda s: int((s > 7).sum())),
            Maks_Lengah_Hari=("_delay", "max"),
        )
        .sort_values(by=["Lewat_Melebihi_7Hari", "Lewat_Melebihi_24Jam", "Jumlah_Kes_FOMEMA"], ascending=False)
        .reset_index(drop=True)
    )
    det_s = sub.sort_values(by=["_delay", "Tkh_Notifikasi"], ascending=[False, False])
    df_det = pd.DataFrame({
        "Bil": range(1, len(det_s) + 1),
        "ID Rekod": det_s["Record_ID"].astype(str).values,
        "ME": [f"ME{int(m):02d}" if pd.notna(m) else "-" for m in det_s["Epid_Minggu"]],
        "Nama Kes": [mask_patient_name(n, privacy_on) for n in det_s["Nama_Pesakit"]],
        "Penyakit": det_s["Penyakit"].astype(str).values,
        "Klinik / Fasiliti FOMEMA": det_s["Fasiliti_Pemberitahu"].astype(str).values,
        "Sektor": det_s["Sektor_Fasiliti"].astype(str).values,
        "Tkh Diagnosis": [fmt_date_short(d) for d in det_s["Tkh_Diagnosis"]],
        "Tkh Notifikasi": [fmt_date_short(d) for d in det_s["Tkh_Notifikasi"]],
        "Lengah Notifikasi (Hari)": det_s["_delay"].values,
        "Status Kes": det_s["Status_Kes"].astype(str).values,
    })
    meta_f = {
        "total_fomema": int(len(sub)),
        "late_24h": int((sub["_delay"] > 1).sum()),
        "late_7d": int((sub["_delay"] > 7).sum()),
        "n_clinics": int(len(fac_grp)),
    }
    return fac_grp, df_det, meta_f



SENTINEL_PKC_LANDMARKS = [
    "BANDAR SRI PERMAISURI", "SRI PERMAISURI", "SRI PENARA", "CEMARA", "CENDANA", "BAYU TASIK",
    "SUASANA LUMAYAN", "M VERTICA", "M-VERTICA", "SUNWAY VELOCITY", "V RESIDENCE", "WARISAN CITYVIEW",
    "TAMAN MALURI", "MALURI", "TAMAN MIHARJA", "MIHARJA", "TAMAN SHAMELIN", "SHAMELIN",
    "PUDU ULU", "PUDU IMPIAN", "D'ALAMANDA", "TAMAN PERTAMA", "TAMAN KOBENA", "TAMAN TENAGA",
    "TAMAN IKAN EMAS", "SRI SABAH", "SRI PULAU PINANG", "SRI MELAKA", "SRI JOHOR", "SRI KOTA",
    "TAMAN MULIA", "BANDAR TUN RAZAK", "DESA TUN RAZAK", "TASIKMAS", "RAZAKMAS", "HUKM", "HCTM",
    "TAMAN JAYA", "TAMAN MIDAH", "EKO CHERAS", "TAMAN MUTIARA", "TAMAN SEGAR", "BUKIT SEGAR",
    "TAYNTON VIEW", "CONNAUGHT", "MAJESTIC MAXIM", "LEN SENG", "MANDARINA", "ORKID DESA",
    "ALAM DAMAI", "BUKIT ANGGERIK", "BUKIT CHERAS", "DESA CHERAS", "TAMAN DELIMA", "CHERAS BARU",
    "KETUMBAR", "TAMAN CHERAS", "SRI BAHTERA", "TASIK SELATAN", "RESIDENSI SATERIA", "SASAR",
    "DESA TASIK", "LAKE FIELD", "SUNGAI BESI", "SG BESI", "KEM PERDANA", "UPNM",
    "KAMPUNG MALAYSIA", "KG MALAYSIA", "SRI MALAYSIA", "SERI MALAYSIA", "SERI ALAM", "SRI ALAM",
    "CHAN SOW LIN", "TRION", "JUBILEE", "LOKE YEW", "SAN PENG", "SRI SELANGOR", "SRI SARAWAK",
    "JALAN PUDU", "DESA AMAN", "RAYA PERMAI", "SALAK SELATAN", "COCHRANE", "CHERAS",
]
_SENTINEL_KW_SORTED = sorted(SENTINEL_PKC_LANDMARKS, key=len, reverse=True)


def map_sentinel_address_locality(addr):
    """Memetakan alamat kediaman pesakit sentinel kepada zon lokaliti PK Cheras & mengesan kediaman bertingkat."""
    if pd.isna(addr) or not str(addr).strip() or str(addr).strip() == "-":
        return "TIADA ALAMAT", False
    u = re.sub(r"\s+", " ", str(addr).upper().strip())
    is_highrise = bool(
        re.search(
            r"\bBLOK\b|\bPPR\b|\bFLAT\b|\bPANGSAPURI\b|\bAPARTMENT\b|\bCONDO\b|\bRESIDENSI\b|[A-Z0-9]+-\d{1,2}-\d{1,2}",
            u,
        )
    )
    for kw in _SENTINEL_KW_SORTED:
        if kw in u:
            if kw == "SRI PERMAISURI":
                return "BANDAR SRI PERMAISURI", is_highrise
            if kw in ("M-VERTICA", "M VERTICA"):
                return "M VERTICA", is_highrise
            if kw in ("MIHARJA", "TAMAN MIHARJA"):
                return "TAMAN MIHARJA", is_highrise
            if kw in ("SHAMELIN", "TAMAN SHAMELIN"):
                return "TAMAN SHAMELIN", is_highrise
            if kw in ("MALURI", "TAMAN MALURI"):
                return "TAMAN MALURI", is_highrise
            if kw in ("SG BESI", "SUNGAI BESI"):
                return "SUNGAI BESI", is_highrise
            if kw in ("KG MALAYSIA", "KAMPUNG MALAYSIA"):
                return "KAMPUNG MALAYSIA", is_highrise
            if kw in ("SERI ALAM", "SRI ALAM"):
                return "PPR SERI ALAM", is_highrise
            if kw in ("SERI MALAYSIA", "SRI MALAYSIA"):
                return "PANGSAPURI SRI MALAYSIA", is_highrise
            if kw == "CHERAS":
                return "CHERAS (UMUM)", is_highrise
            return kw, is_highrise
    if any(
        k in u
        for k in [
            "AMPANG", "KAJANG", "HULU LANGAT", "BALAKONG", "MAHKOTA CHERAS", "SUNGAI LONG",
            "SEMENYIH", "BANGI", "SERDANG", "PUCHONG", "PETALING", "GOMBAK", "N.SEMBILAN",
            "JEMPUL", "PAHANG", "PERAK", "JOHOR", "MELAKA", "PUTRAJAYA",
        ]
    ):
        return "LUAR DAERAH (SELANGOR/LAIN)", is_highrise
    return "LAIN-LAIN LOKALITI KL", is_highrise


@st.cache_data(show_spinner=False)
def detect_and_parse_sentinel_bytes(raw_bytes, file_name, _v="v2_sentinel_2026"):
    """
    Mengesan & menghurai secara automatik dua jenis fail Reten Sentinel:
    1) Reten Virologi Makmal KK Cheras (`RETEN SENTINEL 2026.xlsx` -> helaian `linelisting`)
    2) Reten Sindromik Klinikal ILI & AGE JKWPKL&P (`RETEN SENTINEL ILI & AGE JKWPKL&P 2026.xlsx`)
    """
    try:
        xls = pd.ExcelFile(io.BytesIO(raw_bytes))
    except Exception:
        return {"type": None}

    sh_map = {str(s).strip().upper(): s for s in xls.sheet_names}

    # --- KES A: RETEN VIROLOGI MAKMAL SENTINEL (`linelisting`) ---
    ll_sheet = next((orig_s for k_up, orig_s in sh_map.items() if "LINELIST" in k_up), None)
    if ll_sheet is not None:
        df_raw = pd.read_excel(xls, sheet_name=ll_sheet)
        cols_up = {str(c).strip().upper(): c for c in df_raw.columns}
        has_simka = any(
            "SIMKA" in k or "PEGAWAI PERSAMPELAN" in k or "TARIKH PENGAMBILAN SAMPEL" in k
            for k in cols_up
        )
        if has_simka:
            c_bil = cols_up.get("BIL")
            c_epid = next((v for k, v in cols_up.items() if k.startswith("EPID") or k == "ME"), None)
            c_nama = next((v for k, v in cols_up.items() if "NAMA" in k), None)
            c_kp = next((v for k, v in cols_up.items() if "K/P" in k or "PASSPORT" in k or "KP" in k), None)
            c_alm = next((v for k, v in cols_up.items() if "ALAMAT" in k), None)
            c_tel = next((v for k, v in cols_up.items() if "NO TEL" in k and "PERUBATAN" not in k), None)
            c_tkh = next((v for k, v in cols_up.items() if "TARIKH PENGAMBILAN" in k or "TARIKH SAMPEL" in k), None)
            c_ppp = next((v for k, v in cols_up.items() if "PEGAWAI PERSAMPELAN" in k), None)
            c_res = next((v for k, v in cols_up.items() if "KEPUTUSAN" in k), None)
            c_mo = next((v for k, v in cols_up.items() if "PEGAWAI PERUBATAN" in k), None)
            c_ik = next((v for k, v in cols_up.items() if "IK IN CHARGE" in k or k.startswith("IK")), None)
            c_note1 = df_raw.columns[13] if df_raw.shape[1] > 13 else None
            c_note2 = df_raw.columns[14] if df_raw.shape[1] > 14 else None

            mask_active = pd.Series(False, index=df_raw.index)
            if c_nama is not None:
                mask_active = mask_active | df_raw[c_nama].notna()
            if c_epid is not None and c_tkh is not None:
                mask_active = mask_active | (df_raw[c_epid].notna() & df_raw[c_tkh].notna())
            df_act = df_raw[mask_active].copy()

            unnamed_mask = df_act[c_nama].isna() if c_nama is not None else pd.Series(False, index=df_act.index)
            n_unnamed_rows = int(unnamed_mask.sum())
            df_p = df_act[~unnamed_mask].copy()
            if c_epid is not None:
                df_p = df_p[pd.to_numeric(df_p[c_epid], errors="coerce").notna()].copy()

            df_p["ME"] = pd.to_numeric(df_p[c_epid], errors="coerce").astype(int) if c_epid else 1
            df_p["Bil"] = pd.to_numeric(df_p[c_bil], errors="coerce").fillna(0).astype(int) if c_bil else range(1, len(df_p) + 1)
            df_p["Nama_Pesakit"] = df_p[c_nama].fillna("-").astype(str).str.strip() if c_nama else "-"
            df_p["No_KP"] = df_p[c_kp].fillna("-").astype(str).str.strip() if c_kp else "-"
            df_p["IC_Digits"] = df_p["No_KP"].astype(str).str.replace(r"\D", "", regex=True)
            df_p["IC_Norm"] = [
                ("0" + d if (len(d) == 11 and not re.search(r"[A-Za-z]", str(raw_ic))) else d)
                for d, raw_ic in zip(df_p["IC_Digits"], df_p["No_KP"])
            ]
            df_p["Alamat"] = df_p[c_alm].fillna("-").astype(str).str.strip() if c_alm else "-"
            df_p["No_Tel"] = df_p[c_tel].fillna("-").astype(str).str.strip() if c_tel else "-"

            tkh_ser = parse_mixed_date_series(df_p[c_tkh]) if c_tkh else pd.Series([pd.NaT] * len(df_p), index=df_p.index)
            df_p["Tkh_Sampel"] = harmonize_date_with_me(tkh_ser, df_p["ME"].astype(float))
            hari_map = {
                "Monday": "Isnin", "Tuesday": "Selasa", "Wednesday": "Rabu",
                "Thursday": "Khamis", "Friday": "Jumaat", "Saturday": "Sabtu", "Sunday": "Ahad",
            }
            df_p["Hari_Sampel"] = df_p["Tkh_Sampel"].dt.day_name().map(hari_map).fillna("-")

            df_p["Pegawai_Persampelan"] = df_p[c_ppp].fillna("-").astype(str).str.strip().str.upper() if c_ppp else "-"
            df_p["Pegawai_Perubatan"] = df_p[c_mo].fillna("TIDAK DIREKOD").astype(str).str.strip().str.upper() if c_mo else "-"
            df_p["IK_In_Charge"] = df_p[c_ik].fillna("TIADA IK").astype(str).str.strip().str.upper() if c_ik else "TIADA IK"
            df_p["Keputusan_Raw"] = df_p[c_res].fillna("Pending").astype(str).str.strip() if c_res else "Pending"

            notes_comb = []
            for idx_r in df_p.index:
                pts = []
                if c_note1 is not None and pd.notna(df_p.loc[idx_r, c_note1]):
                    s1 = str(df_p.loc[idx_r, c_note1]).strip()
                    if s1 and s1 not in {".", "-"}:
                        pts.append(s1)
                if c_note2 is not None and pd.notna(df_p.loc[idx_r, c_note2]):
                    s2 = str(df_p.loc[idx_r, c_note2]).strip()
                    if s2 and s2 not in {".", "-"}:
                        pts.append(s2)
                notes_comb.append(" | ".join(pts) if pts else "-")
            df_p["Nota_SIMKA"] = notes_comb

            def _cat_res(v):
                u = str(v).strip().upper()
                if "INFLUENZA A" in u:
                    return "Influenza A"
                if "INFLUENZA B" in u:
                    return "Influenza B"
                if "COVID" in u:
                    return "COVID-19"
                if "RSV" in u:
                    return "RSV"
                if "NOT DETECTED" in u or "NEGATIF" in u or "NEGATIVE" in u:
                    return "Not Detected"
                return "Pending SIMKA"

            df_p["Patogen"] = df_p["Keputusan_Raw"].apply(_cat_res)
            df_p["Is_Positif"] = df_p["Patogen"].isin(["Influenza A", "Influenza B", "COVID-19", "RSV"])
            df_p["Is_Pending"] = df_p["Patogen"] == "Pending SIMKA"

            ages, agrps, gends = [], [], []
            for ic_n, raw_k in zip(df_p["IC_Norm"], df_p["No_KP"]):
                if len(ic_n) == 12 and not re.search(r"[A-Za-z]", str(raw_k)):
                    yy, mm, dd = int(ic_n[:2]), int(ic_n[2:4]), int(ic_n[4:6])
                    if 1 <= mm <= 12 and 1 <= dd <= 31:
                        byr = (2000 + yy) if yy <= 26 else (1900 + yy)
                        ag = 2026 - byr
                        ages.append(ag)
                        agrps.append("<18 Tahun" if ag < 18 else "≥18 Tahun")
                        gends.append("Lelaki" if (int(ic_n[-1]) % 2 == 1) else "Perempuan")
                        continue
                ages.append(np.nan)
                agrps.append("Tidak Pasti")
                gends.append("Tidak Pasti")
            df_p["Umur"] = ages
            df_p["Kump_Umur"] = agrps
            df_p["Jantina"] = gends

            lok_res = [map_sentinel_address_locality(a) for a in df_p["Alamat"]]
            df_p["Zon_Lokaliti"] = [x[0] for x in lok_res]
            df_p["Is_HighRise"] = [x[1] for x in lok_res]

            keep_cols = [
                "Bil", "ME", "Nama_Pesakit", "No_KP", "IC_Norm", "Alamat", "No_Tel",
                "Tkh_Sampel", "Hari_Sampel", "Pegawai_Persampelan", "Pegawai_Perubatan",
                "IK_In_Charge", "Keputusan_Raw", "Nota_SIMKA", "Patogen",
                "Is_Positif", "Is_Pending", "Umur", "Kump_Umur", "Jantina",
                "Zon_Lokaliti", "Is_HighRise",
            ]
            return {
                "type": "lab_sentinel",
                "file_name": file_name,
                "df_samples": df_p[keep_cols].reset_index(drop=True),
                "n_unnamed_rows": n_unnamed_rows,
            }

    # --- KES B: RETEN KLINIKAL ILI & AGE JKWPKL&P (2025 & 2026) ---
    sh_2026 = next((orig_s for k_up, orig_s in sh_map.items() if "2026" in k_up and "KUALA LUMPUR" in k_up), None)
    sh_2025 = next((orig_s for k_up, orig_s in sh_map.items() if "2026" not in k_up and "KUALA LUMPUR" in k_up), None)
    if sh_2026 is not None or sh_2025 is not None:
        def _parse_master_sheet(sh_nm, yr_int):
            if sh_nm is None:
                return pd.DataFrame()
            df_m = pd.read_excel(xls, sheet_name=sh_nm)
            if df_m.empty or df_m.shape[0] < 60:
                return pd.DataFrame()
            row0 = df_m.iloc[0]
            ew_cols = {}
            for col_i, val in enumerate(row0):
                m_ew = re.match(r"^EW\s*0*(\d+)$", str(val).strip().upper())
                if m_ew:
                    ew_cols[int(m_ew.group(1))] = col_i
            if not ew_cols:
                return pd.DataFrame()

            clinic_blocks = []
            for r_i in range(1, min(len(df_m) - 10, 65)):
                c_lbl = str(df_m.iloc[r_i, 2]).strip().upper()
                d_lbl = str(df_m.iloc[r_i, 0]).strip().upper()
                if c_lbl.startswith("KK "):
                    clinic_blocks.append((d_lbl, re.sub(r"\s+", " ", c_lbl), r_i))
            if not clinic_blocks:
                clinic_blocks = [
                    ("TITIWANGSA", "KK KUALA LUMPUR", 1),
                    ("KEPONG", "KK BATU MUDA", 13),
                    ("CHERAS", "KK CHERAS", 25),
                    ("LEMBAH PANTAI", "KK TANGLIN", 37),
                    ("PUTRAJAYA", "KK PRESINT 9", 49),
                ]

            recs = []
            for dist_nm, kk_nm, r0 in clinic_blocks:
                for ew_num, c_i in sorted(ew_cols.items()):
                    recs.append({
                        "Tahun": yr_int,
                        "Daerah": dist_nm,
                        "Klinik": kk_nm,
                        "ME": ew_num,
                        "ILI_lt18": pd.to_numeric(df_m.iloc[r0 + 1, c_i], errors="coerce"),
                        "OPD_lt18": pd.to_numeric(df_m.iloc[r0 + 2, c_i], errors="coerce"),
                        "Rate_lt18": pd.to_numeric(df_m.iloc[r0 + 3, c_i], errors="coerce"),
                        "ILI_gt18": pd.to_numeric(df_m.iloc[r0 + 4, c_i], errors="coerce"),
                        "OPD_gt18": pd.to_numeric(df_m.iloc[r0 + 5, c_i], errors="coerce"),
                        "Rate_gt18": pd.to_numeric(df_m.iloc[r0 + 6, c_i], errors="coerce"),
                        "Total_ILI": pd.to_numeric(df_m.iloc[r0 + 7, c_i], errors="coerce"),
                        "Total_OPD": pd.to_numeric(df_m.iloc[r0 + 8, c_i], errors="coerce"),
                        "ILI_Rate_Pct": pd.to_numeric(df_m.iloc[r0 + 9, c_i], errors="coerce"),
                        "AGE_Kes": pd.to_numeric(df_m.iloc[r0 + 10, c_i], errors="coerce"),
                    })
            df_cl = pd.DataFrame(recs)
            if not df_cl.empty:
                st_agg = (
                    df_cl.groupby(["Tahun", "ME"], as_index=False)
                    .agg(
                        ILI_lt18=("ILI_lt18", "sum"),
                        OPD_lt18=("OPD_lt18", "sum"),
                        ILI_gt18=("ILI_gt18", "sum"),
                        OPD_gt18=("OPD_gt18", "sum"),
                        Total_ILI=("Total_ILI", "sum"),
                        Total_OPD=("Total_OPD", "sum"),
                        AGE_Kes=("AGE_Kes", "sum"),
                        Active_Clinics=("Total_OPD", lambda s: int((s.fillna(0) > 0).sum())),
                    )
                )
                st_agg = st_agg[st_agg["Active_Clinics"] > 0].copy()
                st_agg["Daerah"] = "JKWPKL&P"
                st_agg["Klinik"] = "JUMLAH 5 KK SENTINEL"
                st_agg["Rate_lt18"] = np.where(st_agg["OPD_lt18"] > 0, st_agg["ILI_lt18"] / st_agg["OPD_lt18"] * 100.0, np.nan)
                st_agg["Rate_gt18"] = np.where(st_agg["OPD_gt18"] > 0, st_agg["ILI_gt18"] / st_agg["OPD_gt18"] * 100.0, np.nan)
                st_agg["ILI_Rate_Pct"] = np.where(st_agg["Total_OPD"] > 0, st_agg["Total_ILI"] / st_agg["Total_OPD"] * 100.0, np.nan)
                df_cl = pd.concat([df_cl, st_agg[df_cl.columns]], ignore_index=True)
            return df_cl

        df_c26 = _parse_master_sheet(sh_2026, 2026)
        df_c25 = _parse_master_sheet(sh_2025, 2025)
        if not df_c26.empty or not df_c25.empty:
            return {
                "type": "clinical_sentinel",
                "file_name": file_name,
                "df_clin_2026": df_c26,
                "df_clin_2025": df_c25,
            }

    return {"type": None}


def load_sentinel_surveillance_bundle(top_uploaded_files=None, extra_sentinel_files=None):
    """Mengumpul fail Reten Sentinel daripada muat naik utama, muat naik khas Sentinel, atau folder repositori."""
    bundle = {
        "has_lab": False,
        "lab_file": None,
        "df_samples": pd.DataFrame(),
        "n_unnamed_rows": 0,
        "has_clin": False,
        "clin_file": None,
        "df_clin_2026": pd.DataFrame(),
        "df_clin_2025": pd.DataFrame(),
    }
    candidates = []
    if extra_sentinel_files:
        for uf in extra_sentinel_files:
            try:
                candidates.append((uf.name, uf.getvalue()))
            except Exception:
                pass
    if top_uploaded_files:
        for uf in top_uploaded_files:
            try:
                candidates.append((uf.name, uf.getvalue()))
            except Exception:
                pass
    for fn in sorted(os.listdir(".")):
        if fn.lower().endswith((".xlsx", ".xls")) and "SENTINEL" in fn.upper():
            try:
                with open(fn, "rb") as fp:
                    candidates.append((fn, fp.read()))
            except Exception:
                pass

    for f_nm, raw_b in candidates:
        if bundle["has_lab"] and bundle["has_clin"]:
            break
        parsed = detect_and_parse_sentinel_bytes(raw_b, f_nm)
        p_type = parsed.get("type")
        if p_type == "lab_sentinel" and not bundle["has_lab"]:
            bundle["has_lab"] = True
            bundle["lab_file"] = f_nm
            bundle["df_samples"] = parsed["df_samples"]
            bundle["n_unnamed_rows"] = parsed.get("n_unnamed_rows", 0)
        elif p_type == "clinical_sentinel" and not bundle["has_clin"]:
            bundle["has_clin"] = True
            bundle["clin_file"] = f_nm
            bundle["df_clin_2026"] = parsed["df_clin_2026"]
            bundle["df_clin_2025"] = parsed["df_clin_2025"]
    return bundle


def compute_sentinel_integrated_analytics(bundle, df_all_cases=None, df_ob_eval=None, privacy_on=True):
    """Menjalankan pengiraan matematik & korelasi 4-hala Reten Sentinel."""
    out = {
        "max_me": 0,
        "wk_merged": pd.DataFrame(),
        "df_pending_ik": pd.DataFrame(),
        "df_ik_summary": pd.DataFrame(),
        "df_sync_audit": pd.DataFrame(),
        "df_lok_hotspots": pd.DataFrame(),
        "df_dow": pd.DataFrame(),
        "df_clin_2026_all": pd.DataFrame(),
        "meta": {},
    }
    has_lab = bundle.get("has_lab", False)
    has_clin = bundle.get("has_clin", False)
    if not has_lab and not has_clin:
        return out

    df_s = bundle["df_samples"].copy() if has_lab else pd.DataFrame()
    df_c26 = bundle["df_clin_2026"].copy() if has_clin else pd.DataFrame()
    df_c25 = bundle["df_clin_2025"].copy() if has_clin else pd.DataFrame()
    out["df_clin_2026_all"] = df_c26

    kkc26 = pd.DataFrame()
    kkc25 = pd.DataFrame()
    if has_clin and not df_c26.empty:
        kkc26 = df_c26[df_c26["Klinik"].str.contains("CHERAS", na=False)].copy()
        kkc26 = kkc26[kkc26["Total_OPD"].fillna(0) > 0].sort_values("ME").reset_index(drop=True)
    if has_clin and not df_c25.empty:
        kkc25 = df_c25[df_c25["Klinik"].str.contains("CHERAS", na=False)].copy()
        kkc25 = kkc25[kkc25["Total_OPD"].fillna(0) > 0].sort_values("ME").reset_index(drop=True)

    max_me_lab = int(df_s["ME"].max()) if (has_lab and not df_s.empty) else 0
    max_me_clin = int(kkc26["ME"].max()) if not kkc26.empty else 0
    max_me = max(max_me_lab, max_me_clin, 1)
    out["max_me"] = max_me

    me_grid = pd.DataFrame({"ME": list(range(1, max_me + 1))})

    if has_lab and not df_s.empty:
        wk_l = (
            df_s.groupby("ME")
            .agg(
                Sampel_Dihantar=("Patogen", "count"),
                Inf_A=("Patogen", lambda s: int((s == "Influenza A").sum())),
                Inf_B=("Patogen", lambda s: int((s == "Influenza B").sum())),
                COVID19=("Patogen", lambda s: int((s == "COVID-19").sum())),
                RSV=("Patogen", lambda s: int((s == "RSV").sum())),
                Not_Detected=("Patogen", lambda s: int((s == "Not Detected").sum())),
                Pending_SIMKA=("Patogen", lambda s: int((s == "Pending SIMKA").sum())),
                IK_Utama=("IK_In_Charge", lambda s: s.mode().iloc[0] if not s.mode().empty else "-"),
            )
            .reset_index()
        )
        me_grid = me_grid.merge(wk_l, on="ME", how="left")
        for c_int in ["Sampel_Dihantar", "Inf_A", "Inf_B", "COVID19", "RSV", "Not_Detected", "Pending_SIMKA"]:
            me_grid[c_int] = me_grid[c_int].fillna(0).astype(int)
        me_grid["IK_Utama"] = me_grid["IK_Utama"].fillna("-")
    else:
        for c_int in ["Sampel_Dihantar", "Inf_A", "Inf_B", "COVID19", "RSV", "Not_Detected", "Pending_SIMKA"]:
            me_grid[c_int] = 0
        me_grid["IK_Utama"] = "-"

    me_grid["Kuota_Wajib"] = 15
    me_grid["Selesai_SIMKA"] = me_grid["Sampel_Dihantar"] - me_grid["Pending_SIMKA"]
    me_grid["Positif_Inf_AB"] = me_grid["Inf_A"] + me_grid["Inf_B"]
    me_grid["Jumlah_Positif"] = me_grid["Positif_Inf_AB"] + me_grid["COVID19"] + me_grid["RSV"]
    me_grid["Pos_Rate_Pct"] = np.where(
        me_grid["Selesai_SIMKA"] > 0,
        (me_grid["Jumlah_Positif"] / me_grid["Selesai_SIMKA"]) * 100.0,
        np.nan,
    )
    me_grid["Inf_Rate_Pct"] = np.where(
        me_grid["Selesai_SIMKA"] > 0,
        (me_grid["Positif_Inf_AB"] / me_grid["Selesai_SIMKA"]) * 100.0,
        np.nan,
    )
    me_grid["Pos_Rate_MA5"] = np.where(
        me_grid["Selesai_SIMKA"] > 0,
        me_grid["Pos_Rate_Pct"].rolling(5, min_periods=1).mean(),
        np.nan,
    )
    me_grid["Inf_Rate_MA5"] = np.where(
        me_grid["Selesai_SIMKA"] > 0,
        me_grid["Inf_Rate_Pct"].rolling(5, min_periods=1).mean(),
        np.nan,
    )

    if not kkc26.empty:
        me_grid = me_grid.merge(
            kkc26[["ME", "ILI_lt18", "OPD_lt18", "Rate_lt18", "ILI_gt18", "OPD_gt18", "Rate_gt18", "Total_ILI", "Total_OPD", "ILI_Rate_Pct", "AGE_Kes"]],
            on="ME",
            how="left",
        )
    else:
        for c_fl in ["ILI_lt18", "OPD_lt18", "Rate_lt18", "ILI_gt18", "OPD_gt18", "Rate_gt18", "Total_ILI", "Total_OPD", "ILI_Rate_Pct", "AGE_Kes"]:
            me_grid[c_fl] = np.nan

    me_grid["ILI_MA5"] = me_grid["Total_ILI"].rolling(5, min_periods=1).mean()
    me_grid["Rate_MA5"] = me_grid["ILI_Rate_Pct"].rolling(5, min_periods=1).mean()
    me_grid["Rate_lt18_MA5"] = me_grid["Rate_lt18"].rolling(5, min_periods=1).mean()
    me_grid["Rate_gt18_MA5"] = me_grid["Rate_gt18"].rolling(5, min_periods=1).mean()
    me_grid["AGE_MA5"] = me_grid["AGE_Kes"].rolling(5, min_periods=1).mean()
    me_grid["Delta_ILI_MA5"] = me_grid["ILI_MA5"].diff()
    me_grid["Delta_Rate_MA5"] = me_grid["Rate_MA5"].diff()

    def _trend_lbl(d_ili, d_rt):
        if pd.isna(d_ili) and pd.isna(d_rt):
            return "➖ ASAS"
        if (pd.notna(d_ili) and d_ili > 0.4) or (pd.notna(d_rt) and d_rt > 0.04):
            return "🔼 MENINGKAT"
        if (pd.notna(d_ili) and d_ili < -0.4) or (pd.notna(d_rt) and d_rt < -0.04):
            return "🔽 MENURUN"
        return "➖ STABIL"

    me_grid["Arah_Tren_5WMA"] = [_trend_lbl(di, dr) for di, dr in zip(me_grid["Delta_ILI_MA5"], me_grid["Delta_Rate_MA5"])]

    if df_ob_eval is not None and not df_ob_eval.empty:
        ob_r = df_ob_eval[
            df_ob_eval["Penyakit"].astype(str).str.upper().str.contains("INFLUENZA|ILI|SARI|RSV", na=False)
        ].copy()
        ob_cnt = ob_r.groupby("ME_Wabak").size().to_dict() if not ob_r.empty else {}
    else:
        ob_cnt = {}
    me_grid["Wabak_Respiratori"] = [int(ob_cnt.get(m, 0)) for m in me_grid["ME"]]
    me_grid["Wabak_Resp_MA5"] = me_grid["Wabak_Respiratori"].rolling(5, min_periods=1).mean()
    out["wk_merged"] = me_grid

    if not kkc25.empty:
        ili25_m, ili25_sd = float(kkc25["Total_ILI"].mean()), float(kkc25["Total_ILI"].std())
        rt25_m, rt25_sd = float(kkc25["ILI_Rate_Pct"].mean()), float(kkc25["ILI_Rate_Pct"].std())
        age25_m, age25_sd = float(kkc25["AGE_Kes"].mean()), float(kkc25["AGE_Kes"].std())
    else:
        ili25_m = float(me_grid["Total_ILI"].mean()) if me_grid["Total_ILI"].notna().any() else 62.0
        ili25_sd = float(me_grid["Total_ILI"].std()) if me_grid["Total_ILI"].notna().any() else 12.5
        rt25_m = float(me_grid["ILI_Rate_Pct"].mean()) if me_grid["ILI_Rate_Pct"].notna().any() else 2.55
        rt25_sd = float(me_grid["ILI_Rate_Pct"].std()) if me_grid["ILI_Rate_Pct"].notna().any() else 0.36
        age25_m = float(me_grid["AGE_Kes"].mean()) if me_grid["AGE_Kes"].notna().any() else 44.7
        age25_sd = float(me_grid["AGE_Kes"].std()) if me_grid["AGE_Kes"].notna().any() else 11.7

    if has_lab and not df_s.empty:
        pend_raw = df_s[df_s["Is_Pending"]].sort_values(by=["ME", "IK_In_Charge", "Tkh_Sampel"]).copy()
        if not pend_raw.empty:
            out["df_pending_ik"] = pd.DataFrame({
                "ME": [f"ME{int(m):02d}" for m in pend_raw["ME"]],
                "Tkh Sampel": [fmt_date_short(d) for d in pend_raw["Tkh_Sampel"]],
                "Nama Pesakit": [mask_patient_name(n, privacy_on) for n in pend_raw["Nama_Pesakit"]],
                "No. KP": [mask_ic_no(ic, privacy_on) for ic in pend_raw["No_KP"]],
                "Pegawai Persampelan": pend_raw["Pegawai_Persampelan"].values,
                "Pegawai Perubatan (KKC)": pend_raw["Pegawai_Perubatan"].values,
                "IK Bertugas (Trace SIMKA)": pend_raw["IK_In_Charge"].values,
                "Status SIMKA": ["PENDING TRACE"] * len(pend_raw),
            })

        ik_grp = (
            df_s.groupby("IK_In_Charge", as_index=False)
            .agg(
                Jumlah_Sampel=("Patogen", "count"),
                Selesai_Trace=("Is_Pending", lambda s: int((~s).sum())),
                Pending_Trace=("Is_Pending", lambda s: int(s.sum())),
                Positif_Dikesan=("Is_Positif", lambda s: int(s.sum())),
                Minggu_Bertugas=("ME", "nunique"),
            )
            .sort_values(by=["Pending_Trace", "Jumlah_Sampel"], ascending=[False, False])
            .reset_index(drop=True)
        )
        ik_grp["Kadar_Selesai_Pct"] = (ik_grp["Selesai_Trace"] / ik_grp["Jumlah_Sampel"].clip(lower=1) * 100.0).round(1)
        out["df_ik_summary"] = ik_grp

        known_ics = set()
        if df_all_cases is not None and not df_all_cases.empty and "No_KP" in df_all_cases.columns:
            for raw_k in df_all_cases["No_KP"].dropna():
                d_only = re.sub(r"\D", "", str(raw_k))
                if len(d_only) == 11:
                    d_only = "0" + d_only
                if len(d_only) >= 7:
                    known_ics.add(d_only)

        pos_df = df_s[df_s["Is_Positif"]].sort_values(by=["ME", "Tkh_Sampel"], ascending=[False, False]).copy()
        if not pos_df.empty:
            sync_statuses = []
            oblig_labels = []
            for ic_n, pat in zip(pos_df["IC_Norm"], pos_df["Patogen"]):
                in_sys = (len(ic_n) >= 7) and (ic_n in known_ics)
                if pat == "COVID-19":
                    oblig_labels.append("WAJIB e-NOTIS ≤24J (AKTA 342)")
                    sync_statuses.append("TELAH SYNC" if in_sys else "SEMAK NOTIFIKASI e-NOTIS")
                else:
                    oblig_labels.append("DAFTAR IN-HOUSE SURVELAN")
                    sync_statuses.append("TELAH SYNC" if in_sys else "BELUM DALAM IN-HOUSE")

            out["df_sync_audit"] = pd.DataFrame({
                "ME": [f"ME{int(m):02d}" for m in pos_df["ME"]],
                "Tkh Sampel": [fmt_date_short(d) for d in pos_df["Tkh_Sampel"]],
                "Nama Kes": [mask_patient_name(n, privacy_on) for n in pos_df["Nama_Pesakit"]],
                "No. KP": [mask_ic_no(ic, privacy_on) for ic in pos_df["No_KP"]],
                "Keputusan SIMKA": pos_df["Patogen"].values,
                "Nota / Sub-Jenis": pos_df["Nota_SIMKA"].values,
                "Zon Lokaliti": pos_df["Zon_Lokaliti"].values,
                "Keperluan Daftar": oblig_labels,
                "Status Sync": sync_statuses,
                "IK Bertugas": pos_df["IK_In_Charge"].values,
            })

        lok_g = (
            df_s.groupby("Zon_Lokaliti", as_index=False)
            .agg(
                Jumlah_Sampel=("Patogen", "count"),
                Jumlah_Positif=("Is_Positif", lambda s: int(s.sum())),
                Inf_A=("Patogen", lambda s: int((s == "Influenza A").sum())),
                Inf_B=("Patogen", lambda s: int((s == "Influenza B").sum())),
                COVID19=("Patogen", lambda s: int((s == "COVID-19").sum())),
                Kediaman_Bertingkat=("Is_HighRise", lambda s: int(s.sum())),
            )
        )
        lok_g["Kadar_Positif_Pct"] = (lok_g["Jumlah_Positif"] / lok_g["Jumlah_Sampel"].clip(lower=1) * 100.0).round(1)
        lok_g = lok_g.sort_values(by=["Jumlah_Positif", "Jumlah_Sampel"], ascending=[False, False]).reset_index(drop=True)
        out["df_lok_hotspots"] = lok_g

        dow_order = ["Isnin", "Selasa", "Rabu", "Khamis", "Jumaat", "Sabtu", "Ahad"]
        dow_cnt = df_s["Hari_Sampel"].value_counts()
        out["df_dow"] = pd.DataFrame({
            "Hari": dow_order,
            "Bil_Sampel": [int(dow_cnt.get(dy, 0)) for dy in dow_order],
        })

    tot_swabs = int(df_s.shape[0]) if has_lab else 0
    active_lab_wks = int(df_s["ME"].nunique()) if (has_lab and not df_s.empty) else 0
    quota_den = active_lab_wks * 15
    quota_pct = round((tot_swabs / max(quota_den, 1)) * 100.0, 2) if quota_den > 0 else 0.0
    wks_ge15 = int((me_grid.loc[me_grid["ME"] <= max_me_lab, "Sampel_Dihantar"] >= 15).sum()) if max_me_lab > 0 else 0

    tot_done = int((~df_s["Is_Pending"]).sum()) if has_lab else 0
    tot_pend = int(df_s["Is_Pending"].sum()) if has_lab else 0
    tot_pos = int(df_s["Is_Positif"].sum()) if has_lab else 0
    pos_pct_done = round((tot_pos / max(tot_done, 1)) * 100.0, 2) if tot_done > 0 else 0.0

    done_wks_df = me_grid[me_grid["Selesai_SIMKA"] > 0]
    latest_pos_ma5 = float(done_wks_df["Pos_Rate_MA5"].iloc[-1]) if not done_wks_df.empty else 0.0
    latest_pos_me = int(done_wks_df["ME"].iloc[-1]) if not done_wks_df.empty else max_me_lab

    if not kkc26.empty:
        last_c = me_grid[me_grid["Total_ILI"].notna()].iloc[-1]
        prev_c = me_grid[me_grid["Total_ILI"].notna()].iloc[-2] if (me_grid["Total_ILI"].notna().sum() >= 2) else last_c
        cur_clin_me = int(last_c["ME"])
        cur_ili = int(last_c["Total_ILI"])
        cur_opd = int(last_c["Total_OPD"])
        cur_rate = float(last_c["ILI_Rate_Pct"])
        cur_ili_ma5 = float(last_c["ILI_MA5"])
        prev_ili_ma5 = float(prev_c["ILI_MA5"])
        cur_rate_ma5 = float(last_c["Rate_MA5"])
        prev_rate_ma5 = float(prev_c["Rate_MA5"])
        cur_trend = str(last_c["Arah_Tren_5WMA"])
        sum_ili_26 = int(kkc26["Total_ILI"].sum())
        sum_opd_26 = int(kkc26["Total_OPD"].sum())
        sum_age_26 = int(kkc26["AGE_Kes"].sum())
        overall_rate_26 = round((sum_ili_26 / max(sum_opd_26, 1)) * 100.0, 2)
        lt18_ili_sum = float(kkc26["ILI_lt18"].sum())
        lt18_opd_sum = float(kkc26["OPD_lt18"].sum())
        gt18_ili_sum = float(kkc26["ILI_gt18"].sum())
        gt18_opd_sum = float(kkc26["OPD_gt18"].sum())
        lt18_rate_overall = round((lt18_ili_sum / max(lt18_opd_sum, 1)) * 100.0, 2)
        gt18_rate_overall = round((gt18_ili_sum / max(gt18_opd_sum, 1)) * 100.0, 2)
        clin_lt18_share = round((lt18_ili_sum / max(sum_ili_26, 1)) * 100.0, 1)
    else:
        cur_clin_me, cur_ili, cur_opd, cur_rate = max_me, 0, 0, 0.0
        cur_ili_ma5, prev_ili_ma5, cur_rate_ma5, prev_rate_ma5 = 0.0, 0.0, 0.0, 0.0
        cur_trend = "TIADA DATA KLINIKAL"
        sum_ili_26, sum_opd_26, sum_age_26, overall_rate_26 = 0, 0, 0, 0.0
        lt18_rate_overall, gt18_rate_overall, clin_lt18_share = 0.0, 0.0, 0.0

    corr_sub = me_grid[(me_grid["Selesai_SIMKA"] > 0) & me_grid["ILI_MA5"].notna()].copy()
    r_ili_simka = float(corr_sub["ILI_MA5"].corr(corr_sub["Pos_Rate_MA5"])) if len(corr_sub) >= 5 else np.nan
    r_ob_simka = (
        float(corr_sub["Wabak_Resp_MA5"].corr(corr_sub["Inf_Rate_MA5"]))
        if (len(corr_sub) >= 5 and corr_sub["Wabak_Respiratori"].sum() > 0)
        else np.nan
    )

    if has_lab and not df_s.empty:
        valid_ag = df_s[df_s["Kump_Umur"].isin(["<18 Tahun", "≥18 Tahun"])]
        n_swab_lt18 = int((valid_ag["Kump_Umur"] == "<18 Tahun").sum())
        swab_lt18_share = round((n_swab_lt18 / max(len(valid_ag), 1)) * 100.0, 1)
        done_lt18 = valid_ag[(valid_ag["Kump_Umur"] == "<18 Tahun") & (~valid_ag["Is_Pending"])]
        done_gt18 = valid_ag[(valid_ag["Kump_Umur"] == "≥18 Tahun") & (~valid_ag["Is_Pending"])]
        pos_yield_lt18 = round((done_lt18["Is_Positif"].mean() * 100.0), 1) if not done_lt18.empty else 0.0
        pos_yield_gt18 = round((done_gt18["Is_Positif"].mean() * 100.0), 1) if not done_gt18.empty else 0.0
        highrise_pct = round((df_s["Is_HighRise"].mean() * 100.0), 1)
        mon_tue_pct = round((df_s["Hari_Sampel"].isin(["Isnin", "Selasa"]).mean() * 100.0), 1)
    else:
        swab_lt18_share, pos_yield_lt18, pos_yield_gt18, highrise_pct, mon_tue_pct = 0.0, 0.0, 0.0, 0.0, 0.0

    rep_index_lt18 = round(swab_lt18_share / max(clin_lt18_share, 0.1), 2) if clin_lt18_share > 0 else 1.0

    out["meta"] = {
        "has_lab": has_lab,
        "has_clin": has_clin,
        "tot_swabs": tot_swabs,
        "active_lab_wks": active_lab_wks,
        "quota_den": quota_den,
        "quota_pct": quota_pct,
        "wks_ge15": wks_ge15,
        "tot_done": tot_done,
        "tot_pend": tot_pend,
        "tot_pos": tot_pos,
        "pos_pct_done": pos_pct_done,
        "n_inf_a": int(me_grid["Inf_A"].sum()),
        "n_inf_b": int(me_grid["Inf_B"].sum()),
        "n_covid": int(me_grid["COVID19"].sum()),
        "n_rsv": int(me_grid["RSV"].sum()),
        "latest_pos_ma5": latest_pos_ma5,
        "latest_pos_me": latest_pos_me,
        "n_unnamed_rows": bundle.get("n_unnamed_rows", 0),
        "cur_clin_me": cur_clin_me,
        "cur_ili": cur_ili,
        "cur_opd": cur_opd,
        "cur_rate": cur_rate,
        "cur_ili_ma5": cur_ili_ma5,
        "prev_ili_ma5": prev_ili_ma5,
        "cur_rate_ma5": cur_rate_ma5,
        "prev_rate_ma5": prev_rate_ma5,
        "cur_trend": cur_trend,
        "sum_ili_26": sum_ili_26,
        "sum_opd_26": sum_opd_26,
        "sum_age_26": sum_age_26,
        "overall_rate_26": overall_rate_26,
        "lt18_rate_overall": lt18_rate_overall,
        "gt18_rate_overall": gt18_rate_overall,
        "clin_lt18_share": clin_lt18_share,
        "swab_lt18_share": swab_lt18_share,
        "pos_yield_lt18": pos_yield_lt18,
        "pos_yield_gt18": pos_yield_gt18,
        "rep_index_lt18": rep_index_lt18,
        "highrise_pct": highrise_pct,
        "mon_tue_pct": mon_tue_pct,
        "ili25_alert": round(ili25_m + ili25_sd, 2),
        "ili25_action": round(ili25_m + 2 * ili25_sd, 2),
        "rt25_mean": round(rt25_m, 2),
        "rt25_alert": round(rt25_m + rt25_sd, 2),
        "rt25_action": round(rt25_m + 2 * rt25_sd, 2),
        "age25_mean": round(age25_m, 1),
        "age25_alert": round(age25_m + age25_sd, 1),
        "age25_action": round(age25_m + 2 * age25_sd, 1),
        "r_ili_simka": r_ili_simka,
        "r_ob_simka": r_ob_simka,
    }
    return out


def render_sentinel_surveillance_hub(sent_bundle, sent_analytics, curr_yr=2026):
    """
    Memaparkan Pusat Kecerdasan Survelan Sentinel ILI, SIMKA & AGE (KK Cheras & JKWPKL&P)
    lengkap dengan gelembung audit hover pada setiap kad KPI, graf Plotly, dan jadual data.
    """
    st.markdown("---")
    st.subheader("🧪 Pusat Kecerdasan Survelan Sentinel ILI, Virologi SIMKA & AGE (KK Cheras & JKWPKL&P)")
    st.caption(
        "Menyatukan pemantauan **Kuota Wajib 15 Sampel/Minggu**, **Keputusan Positif SIMKA ('Out of 15') & Tugasan Trace IK**, "
        "serta **Tren Purata Bergerak 5-Minggu (5-WMA) Klinikal ILI & AGE**. Arahkan kursor pada mana-mana kad/graf/jadual untuk audit penuh metodologi & interpretasi."
    )

    sm = sent_analytics.get("meta", {})
    has_lab = sm.get("has_lab", False)
    has_clin = sm.get("has_clin", False)

    if not has_lab and not has_clin:
        st.info(
            "💡 **Muat naik fail `RETEN SENTINEL 2026.xlsx` dan/atau `RETEN SENTINEL ILI & AGE JKWPKL&P 2026.xlsx`** "
            "(pada ruang muat naik utama di atas atau kotak muat naik di bawah) untuk mengaktifkan analisis penuh Sentinel ILI, SIMKA & AGE."
        )
        return

    src_badges = []
    if has_lab:
        src_badges.append(f"🧬 Virologi SIMKA KKC: <b>{html.escape(str(sent_bundle.get('lab_file', '-')))}</b>")
    if has_clin:
        src_badges.append(f"🏥 Reten Klinikal ILI & AGE JKWPKL&P: <b>{html.escape(str(sent_bundle.get('clin_file', '-')))}</b>")
    st.markdown(
        f'<div class="ep-active-banner" style="margin-bottom:10px;"><div>{"  •  ".join(src_badges)}</div>'
        f'<div style="font-weight:800;color:#065f46;">ME 01 – ME {int(sent_analytics.get("max_me", 1)):02d} ({curr_yr})</div></div>',
        unsafe_allow_html=True,
    )

    is_rising_ili = "MENINGKAT" in str(sm.get("cur_trend", ""))
    is_high_simka = float(sm.get("latest_pos_ma5", 0.0)) >= 20.0
    if is_rising_ili and is_high_simka:
        st.markdown(
            f'<div style="background:rgba(254,242,242,0.92);border:1.5px solid rgba(220,38,38,0.45);border-left:5px solid #dc2626;border-radius:14px;padding:11px 15px;margin-bottom:12px;">'
            f'<div style="font-weight:800;color:#991b1b;font-size:0.9rem;">🚨 ISYARAT AMARAN AWAL GELOMBANG RESPIRATORI (KOMPOSIT KLINIKAL + VIROLOGI)</div>'
            f'<div style="font-size:0.81rem;color:#334155;">Tren <b>5-WMA Kes Klinikal ILI KK Cheras</b> sedang <b>MENINGKAT ({sm["prev_ili_ma5"]:.1f} → {sm["cur_ili_ma5"]:.1f} kes pada ME{sm["cur_clin_me"]:02d})</b> '
            f'serentak dengan <b>5-WMA Kadar Positif Makmal SIMKA yang tinggi ({sm["latest_pos_ma5"]:.1f}% pada ME{sm["latest_pos_me"]:02d})</b>. '
            f'Selesaikan segera <b>{sm["tot_pend"]} sampel Pending SIMKA</b> untuk pengesahan sub-jenis patogen minggu terkini.</div></div>',
            unsafe_allow_html=True,
        )

    sk_1, sk_2, sk_3, sk_4 = st.columns(4)
    with sk_1:
        q_pct = sm.get("quota_pct", 0.0)
        st.markdown(
            build_glass_kpi_html(
                "Kuota 15 Sampel/Minggu (POA 3.1)",
                f"{q_pct:.1f}%" if has_lab else "-",
                f"Dihantar: <b>{sm.get('tot_swabs', 0)}/{sm.get('quota_den', 0)}</b> • Patuh ≥15: <b>{sm.get('wks_ge15', 0)}/{sm.get('active_lab_wks', 0)} ME</b>",
                "🧪 Pematuhan Kuota Wajib 15 Sampel Sentinel ILI / Minggu",
                "Memantau ketekalan KK Cheras menghantar sekurang-kurangnya 15 sampel swab respiratori setiap minggu mengikut POA Cawangan Survelan 2026 (Bidang 3, Isu 1 — Sasaran PKD/JKN: ≥90%, KKM: ≥80%).",
                "Pencapaian (%) = [ ∑ Sampel Berdaftar Nama ÷ (15 × Bil. Minggu Epid Aktif) ] × 100%",
                (
                    f"<b>Angka Semasa:</b> Pengangka <b>{sm.get('tot_swabs', 0)} sampel</b> ÷ Penyebut <b>{sm.get('quota_den', 0)} sampel</b> ({sm.get('active_lab_wks', 0)} ME × 15) = <b>{q_pct:.2f}%</b>.<br>"
                    f"<b>📌 Interpretasi:</b> <b>{'TERCAPAI' if q_pct >= 90.0 else 'TIDAK TERCAPAI'}</b> — Melepasi sasaran 90% PKD/JKN ({sm.get('wks_ge15', 0)} daripada {sm.get('active_lab_wks', 0)} minggu capai kuota ≥15 sampel)."
                ),
                accent_color="#059669" if q_pct >= 90.0 else "#dc2626",
            ),
            unsafe_allow_html=True,
        )
    with sk_2:
        p_pct = sm.get("pos_pct_done", 0.0)
        st.markdown(
            build_glass_kpi_html(
                "Positiviti SIMKA ('Out of 15')",
                f"{p_pct:.1f}%" if has_lab else "-",
                f"Positif: <b>{sm.get('tot_pos', 0)}/{sm.get('tot_done', 0)}</b> • 5-WMA: <b>{sm.get('latest_pos_ma5', 0.0):.1f}%</b> (ME{sm.get('latest_pos_me', 0):02d})",
                "🦠 Kadar Positif Makmal SIMKA & Pecahan Patogen",
                "Mengukur peratus sampel sentinel yang disahkan positif virus respiratori di SIMKA. Sampel berstatus 'Pending' dikecualikan daripada penyebut supaya kadar positif minggu terkini tidak jatuh palsu ke 0%.",
                "Kadar Positif (%) = [ (Inf A + Inf B + COVID-19 + RSV) ÷ (Jumlah Sampel − Sampel Pending SIMKA) ] × 100%",
                (
                    f"<b>Angka Semasa:</b> <b>{sm.get('tot_pos', 0)} positif</b> ÷ <b>{sm.get('tot_done', 0)} selesai SIMKA</b> = <b>{p_pct:.2f}%</b> "
                    f"(Influenza A: <b>{sm.get('n_inf_a', 0)}</b>, Influenza B: <b>{sm.get('n_inf_b', 0)}</b>, COVID-19: <b>{sm.get('n_covid', 0)}</b>, RSV: <b>{sm.get('n_rsv', 0)}</b>).<br>"
                    f"<b>📌 Interpretasi:</b> Purata bergerak 5-minggu positiviti kini pada <b>{sm.get('latest_pos_ma5', 0.0):.1f}%</b> — menandakan transmisi virus komuniti {'aktif/tinggi' if sm.get('latest_pos_ma5', 0.0) >= 15.0 else 'terkawal'}."
                ),
                accent_color="#dc2626" if sm.get("latest_pos_ma5", 0.0) >= 20.0 else "#0d9488",
            ),
            unsafe_allow_html=True,
        )
    with sk_3:
        n_pd = sm.get("tot_pend", 0)
        un_r = sm.get("n_unnamed_rows", 0)
        st.markdown(
            build_glass_kpi_html(
                "Tunggakan IK Trace SIMKA",
                f"{n_pd} Sampel" if has_lab else "-",
                f"Selesai Trace: <b>{sm.get('tot_done', 0)}/{sm.get('tot_swabs', 0)}</b>" + (f" • Baris Tanpa Nama: <b>{un_r}</b>" if un_r > 0 else ""),
                "🕵️ Beban Kerja Semasa IK untuk Trace Keputusan SIMKA",
                "Walaupun sampel diambil oleh PPP di KK Cheras, Inspektor Kesihatan (IK) bertanggungjawab menyemak keputusan makmal di dalam portal SIMKA dan mengemas kini linelisting.",
                "Tunggakan Trace IK = Jumlah Sampel Berdaftar − Bil. Keputusan Selesai (Positif + Not Detected)",
                (
                    f"<b>Angka Semasa:</b> <b>{n_pd} sampel</b> masih berstatus <i>Pending</i> dalam linelisting"
                    + (f", selain <b>{un_r} baris tarikh tanpa nama pesakit</b> yang perlu disemak." if un_r > 0 else ".")
                    + f"<br><b>📌 Interpretasi:</b> {'Perlu tindakan trace SIMKA segera oleh IK bertugas supaya status wabak minggu terkini lengkap.' if n_pd > 0 else '100% keputusan SIMKA telah selesai dikemas kini.'}"
                ),
                accent_color="#d97706" if n_pd > 0 else "#059669",
            ),
            unsafe_allow_html=True,
        )
    with sk_4:
        tr_str = sm.get("cur_trend", "-")
        d_ili_v = sm.get("cur_ili_ma5", 0.0) - sm.get("prev_ili_ma5", 0.0)
        st.markdown(
            build_glass_kpi_html(
                f"Tren 5-WMA ILI KKC (ME{sm.get('cur_clin_me', 0):02d})",
                tr_str if has_clin else "-",
                f"ME{sm.get('cur_clin_me', 0):02d}: <b>{sm.get('cur_ili', 0)} kes ({sm.get('cur_rate', 0.0):.2f}%)</b> • 5-WMA: <b>{sm.get('cur_ili_ma5', 0.0):.1f}</b> ({d_ili_v:+.1f})",
                "📈 Arah Tren Purata Bergerak 5-Minggu (5-WMA) Klinikal ILI",
                "Menentukan sama ada beban Influenza-Like Illness (ILI) di KK Cheras sedang meningkat atau menurun selepas meratakan kesan turun naik harian/cuti umum pada kedatangan OPD.",
                "5-WMA(ME_w) = (1/5) × ∑ ILI(ME_{w-4..w})  |  Δ 5-WMA = 5-WMA(ME_w) − 5-WMA(ME_{w-1})",
                (
                    f"<b>Angka Semasa:</b> Kes ILI ME{sm.get('cur_clin_me', 0):02d} = <b>{sm.get('cur_ili', 0)} kes / {sm.get('cur_opd', 0):,} OPD ({sm.get('cur_rate', 0.0):.2f}%)</b>. "
                    f"5-WMA Kes bergerak <b>{sm.get('prev_ili_ma5', 0.0):.1f} → {sm.get('cur_ili_ma5', 0.0):.1f} kes ({d_ili_v:+.1f})</b>; "
                    f"5-WMA Kadar ILI <b>{sm.get('prev_rate_ma5', 0.0):.2f}% → {sm.get('cur_rate_ma5', 0.0):.2f}%</b>.<br>"
                    f"<b>📌 Interpretasi:</b> Tren semasa dikelaskan sebagai <b>{tr_str}</b> (Paras Alert Sejarah 2025 = <b>{sm.get('rt25_alert', 3.50):.2f}%</b>)."
                ),
                accent_color="#dc2626" if "MENINGKAT" in tr_str else "#059669",
            ),
            unsafe_allow_html=True,
        )

    wk_df = sent_analytics["wk_merged"]
    me_labels = [f"ME{int(m):02d}" for m in wk_df["ME"]]

    st_tab1, st_tab2, st_tab3, st_tab4 = st.tabs([
        "📊 1. Kuota 15 Sampel, SIMKA & Korelasi 5-WMA",
        "📈 2. Tren 5-WMA Umur (<18/>18), 5 KK JKWPKL&P & AGE",
        "🕵️ 3. Tugasan IK Trace SIMKA & Sync e-Notis",
        "🧬 4. Audit Kualiti Sampel (POA 3.2a) & Hotspot Lokaliti",
    ])

    with st_tab1:
        if has_lab:
            st.markdown(
                build_graph_info_strip_html(
                    f"🧪 Pemantauan Mingguan Kuota Wajib 15 Sampel, Keputusan Positif SIMKA ('Out of 15') & Pending Trace IK (ME01–ME{sent_analytics['max_me']:02d})",
                    "🧪 Metodologi Visual Bar Bertindan Kuota 15 Sampel & Virologi SIMKA",
                    "Memaparkan berapa sampel positif (Influenza A, Influenza B, COVID-19, RSV), negatif, dan masih Pending SIMKA daripada sasaran wajib 15 sampel setiap minggu.",
                    "Sasaran Mingguan = 15 Sampel  |  Kadar Positif Mingguan (%) = (Positif SIMKA ÷ Sampel Selesai Keputusan) × 100%",
                    (
                        f"<b>Angka Semasa:</b> <b>{sm['wks_ge15']}/{sm['active_lab_wks']} minggu</b> mencapai ≥15 sampel ({sm['tot_swabs']}/{sm['quota_den']} = <b>{sm['quota_pct']:.1f}%</b>). "
                        f"Jumlah positif: <b>{sm['tot_pos']}</b> (Inf A: {sm['n_inf_a']}, Inf B: {sm['n_inf_b']}, COVID-19: {sm['n_covid']}, RSV: {sm['n_rsv']}).<br>"
                        f"<b>📌 Interpretasi:</b> Kuota persampelan sangat konsisten; tumpuan tindakan kini pada <b>{sm['tot_pend']} sampel Pending</b> minggu terkini."
                    ),
                ),
                unsafe_allow_html=True,
            )
            fig_q = go.Figure()
            fig_q.add_trace(go.Bar(
                x=me_labels, y=wk_df["Not_Detected"], name="Not Detected / Negatif",
                marker_color="#a7f3d0",
                hovertemplate="<b>%{x}</b><br>Not Detected: <b>%{y} sampel</b><extra></extra>",
            ))
            fig_q.add_trace(go.Bar(
                x=me_labels, y=wk_df["Inf_A"], name="Positif Influenza A",
                marker_color="#dc2626",
                hovertemplate="<b>%{x}</b><br>Positif Influenza A: <b>%{y} sampel</b><extra></extra>",
            ))
            fig_q.add_trace(go.Bar(
                x=me_labels, y=wk_df["Inf_B"], name="Positif Influenza B",
                marker_color="#fb7185",
                hovertemplate="<b>%{x}</b><br>Positif Influenza B: <b>%{y} sampel</b><extra></extra>",
            ))
            fig_q.add_trace(go.Bar(
                x=me_labels, y=wk_df["COVID19"] + wk_df["RSV"], name="Positif COVID-19 / RSV",
                marker_color="#7c3aed",
                hovertemplate="<b>%{x}</b><br>Positif COVID-19 / RSV: <b>%{y} sampel</b><extra></extra>",
            ))
            fig_q.add_trace(go.Bar(
                x=me_labels, y=wk_df["Pending_SIMKA"], name="Pending Trace SIMKA (Tugasan IK)",
                marker_color="#f59e0b",
                hovertemplate="<b>%{x}</b><br>Pending Trace SIMKA: <b>%{y} sampel</b><extra></extra>",
            ))
            fig_q.add_trace(go.Scatter(
                x=me_labels, y=[15] * len(me_labels), name="Kuota Wajib POA (15 Sampel/Minggu)",
                mode="lines", line=dict(color="#064e3b", width=2.2, dash="dash"),
                hovertemplate="Sasaran Wajib POA Survelan 3.1: <b>15 sampel/minggu</b><extra></extra>",
            ))
            fig_q.update_layout(
                barmode="stack", height=330, margin=dict(t=14, b=10, l=10, r=10),
                yaxis_title="Bilangan Sampel Sentinel",
                paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            )
            st.plotly_chart(fig_q, use_container_width=True, key="sent_fig_quota_stack")

        r_ili_txt = f"r = {sm['r_ili_simka']:+.3f}" if pd.notna(sm.get("r_ili_simka")) else "Data tunggal"
        r_ob_txt = f"r = {sm['r_ob_simka']:+.3f}" if pd.notna(sm.get("r_ob_simka")) else "Tiada rekod wabak"
        st.markdown(
            build_graph_info_strip_html(
                f"📈 Korelasi Tren 5-Minggu (5-WMA) Kes Klinikal ILI KK Cheras vs % Positif SIMKA & Wabak Respiratori Daerah ({r_ili_txt})",
                "📈 Metodologi Korelasi 5-Week Moving Average (5-WMA) Sindromik × Virologi × Wabak",
                "Menunjukkan bagaimana kenaikan purata bergerak 5-minggu (5-WMA) kes klinikal ILI di KK Cheras bergerak seiring dengan kadar positif makmal SIMKA dan kejadian wabak respiratori institusi/sekolah di daerah Cheras.",
                "5-WMA(Y)_w = Purata Y bagi 5 minggu terakhir [ME_{w-4}..ME_w]  |  Korelasi Pearson r mengukur kekuatan hubungan linear (-1 hingga +1)",
                (
                    f"<b>Angka Semasa:</b> Korelasi 5-WMA Kes ILI KKC vs 5-WMA % Positif SIMKA = <b>{r_ili_txt}</b>; "
                    f"Korelasi 5-WMA Positif Influenza A+B vs Wabak Respiratori Daerah = <b>{r_ob_txt}</b>.<br>"
                    f"<b>📌 Interpretasi:</b> Tren 5-WMA ILI KKC kini <b>{sm['cur_trend']} ({sm['cur_ili_ma5']:.1f} kes)</b> manakala 5-WMA Positiviti SIMKA berada pada <b>{sm['latest_pos_ma5']:.1f}%</b>."
                ),
            ),
            unsafe_allow_html=True,
        )
        fig_corr = go.Figure()
        if has_clin:
            fig_corr.add_trace(go.Bar(
                x=me_labels, y=wk_df["Total_ILI"], name="Kes Klinikal ILI Mingguan (KKC)",
                marker_color="rgba(153, 246, 228, 0.55)",
                hovertemplate="<b>%{x}</b><br>Kes Klinikal ILI KKC: <b>%{y:.0f} kes</b><extra></extra>",
            ))
            fig_corr.add_trace(go.Scatter(
                x=me_labels, y=wk_df["ILI_MA5"], name="5-WMA Kes Klinikal ILI (KKC)",
                mode="lines+markers", line=dict(color="#065f46", width=3.0),
                hovertemplate="<b>%{x}</b><br>5-WMA Kes ILI KKC: <b>%{y:.1f} kes</b><extra></extra>",
            ))
        if wk_df["Wabak_Respiratori"].sum() > 0:
            fig_corr.add_trace(go.Bar(
                x=me_labels, y=wk_df["Wabak_Respiratori"] * 8,
                customdata=wk_df["Wabak_Respiratori"],
                name="Isyarat Wabak Respiratori Daerah (LAPORAN WABAK)",
                marker_color="rgba(245, 158, 11, 0.38)",
                hovertemplate="<b>%{x}</b><br>Wabak Respiratori Diisytihar: <b>%{customdata} wabak</b><extra></extra>",
            ))
        if has_lab:
            fig_corr.add_trace(go.Scatter(
                x=me_labels, y=wk_df["Pos_Rate_MA5"], name="5-WMA % Positif Makmal SIMKA",
                mode="lines+markers", yaxis="y2",
                line=dict(color="#dc2626", width=2.6, dash="dash"),
                hovertemplate="<b>%{x}</b><br>5-WMA Positiviti SIMKA: <b>%{y:.1f}%</b><extra></extra>",
            ))
        fig_corr.update_layout(
            height=340, margin=dict(t=14, b=10, l=10, r=14),
            yaxis=dict(title="Kes Klinikal ILI (KK Cheras)"),
            yaxis2=dict(title="Kadar Positif SIMKA 5-WMA (%)", overlaying="y", side="right", range=[0, max(float(wk_df["Pos_Rate_MA5"].max() or 30) + 6, 32)]),
            paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        )
        st.plotly_chart(fig_corr, use_container_width=True, key="sent_fig_5wma_corr")

        wk_disp = pd.DataFrame({
            "ME": me_labels,
            "Sampel / Kuota": [f"{int(s)} / 15" for s in wk_df["Sampel_Dihantar"]],
            "Positif SIMKA": [
                f"{int(p)}/{int(sl)} ({(p/sl*100):.0f}%)" if sl > 0 else ("Pending" if pd_n > 0 else "-")
                for p, sl, pd_n in zip(wk_df["Jumlah_Positif"], wk_df["Selesai_SIMKA"], wk_df["Pending_SIMKA"])
            ],
            "Pecahan Virus": [
                f"A:{int(a)} B:{int(b)} COV:{int(c)} RSV:{int(r)}"
                for a, b, c, r in zip(wk_df["Inf_A"], wk_df["Inf_B"], wk_df["COVID19"], wk_df["RSV"])
            ],
            "Pending IK": wk_df["Pending_SIMKA"].astype(int),
            "5-WMA % SIMKA": [f"{v:.1f}%" if pd.notna(v) else "Pending" for v in wk_df["Pos_Rate_MA5"]],
            "Kes ILI KKC": [f"{int(v)}" if pd.notna(v) else "-" for v in wk_df["Total_ILI"]],
            "5-WMA Kes ILI": [f"{v:.1f}" if pd.notna(v) else "-" for v in wk_df["ILI_MA5"]],
            "Kadar ILI (%)": [f"{v:.2f}%" if pd.notna(v) else "-" for v in wk_df["ILI_Rate_Pct"]],
            "5-WMA Kadar (%)": [f"{v:.2f}%" if pd.notna(v) else "-" for v in wk_df["Rate_MA5"]],
            "Arah Tren 5-WMA": wk_df["Arah_Tren_5WMA"].values,
            "Wabak Resp. Daerah": wk_df["Wabak_Respiratori"].astype(int),
        }).iloc[::-1].reset_index(drop=True)

        tr_badges = {
            "Arah Tren 5-WMA": {
                "🔼 MENINGKAT": ("#fee2e2", "#991b1b"),
                "🔽 MENURUN": ("#dcfce7", "#166534"),
                "➖ STABIL": ("#e0f2fe", "#075985"),
                "➖ ASAS": ("#f1f5f9", "#475569"),
            }
        }
        st.markdown(
            build_ai_hover_card_html(
                "sent_wk_tbl_card",
                "📋 Jadual Mingguan Bersepadu Kuota 15 Sampel, Positiviti SIMKA & Tren 5-WMA ILI (Terbaru → ME01)",
                df_to_styled_html_table(wk_disp.head(20), badge_cols=tr_badges),
                "📋 Audit Mingguan Reten Virologi SIMKA × Reten Klinikal ILI",
                "Menyatukan bilangan sampel dihantar berbanding kuota 15, keputusan positif 'out of 15', tunggakan trace IK, serta arah pergerakan 5-Week Moving Average (5-WMA) setiap minggu.",
                "Arah Tren = 🔼 MENINGKAT jika Δ 5-WMA Kes > +0.4 kes atau Δ 5-WMA Kadar > +0.04%; 🔽 MENURUN jika sebaliknya",
                f"<b>Status Terkini ME{sent_analytics['max_me']:02d}:</b> Arah tren <b>{sm['cur_trend']}</b> | Tunggakan Pending SIMKA: <b>{sm['tot_pend']} sampel</b>.",
            ),
            unsafe_allow_html=True,
        )
        st.download_button(
            "📥 Muat Turun Jadual Mingguan Lengkap Reten Sentinel & Tren 5-WMA (.CSV)",
            data=df_to_excel_safe_csv_bytes(wk_disp),
            file_name=f"Reten_Sentinel_Mingguan_5WMA_PKC_{curr_yr}.csv",
            mime="text/csv",
            key="dl_sent_wk_5wma_csv",
            use_container_width=True,
        )

    with st_tab2:
        if has_clin:
            c_t2a, c_t2b = st.columns(2)
            with c_t2a:
                ratio_age_v = round(sm["lt18_rate_overall"] / max(sm["gt18_rate_overall"], 0.01), 2)
                st.markdown(
                    build_graph_info_strip_html(
                        "👶 Tren 5-WMA Kadar Konsultasi ILI Mengikut Umur (<18 vs >18 Tahun) & Ambang Alert 2025",
                        "👶 Metodologi Stratifikasi Umur (<18 vs >18) & Paras Alert Sejarah 2025",
                        "Memisahkan kadar konsultasi ILI kanak-kanak/remaja (<18 tahun) daripada dewasa (>18 tahun) untuk mengesan penularan aktif dalam kalangan pelajar sekolah/taska sebelum wabak institusi berlaku.",
                        "Kadar ILI Kumpulan Umur (%) = (Jumlah ILI Umur_g ÷ Jumlah OPD Umur_g) × 100%  |  Alert 2025 = Purata_2025 + 1SD",
                        (
                            f"<b>Angka Semasa:</b> Kadar ILI <18 tahun = <b>{sm['lt18_rate_overall']:.2f}%</b> vs Dewasa >18 tahun = <b>{sm['gt18_rate_overall']:.2f}%</b> "
                            f"(<b>{ratio_age_v}× ganda lebih tinggi</b> pada kanak-kanak). Paras Alert Keseluruhan 2025 = <b>{sm['rt25_alert']:.2f}%</b>.<br>"
                            f"<b>📌 Interpretasi:</b> Kumpulan <18 tahun merupakan pemacu utama beban ILI di KK Cheras."
                        ),
                    ),
                    unsafe_allow_html=True,
                )
                fig_age_ili = go.Figure()
                fig_age_ili.add_trace(go.Scatter(
                    x=me_labels, y=wk_df["Rate_lt18_MA5"], name="5-WMA Kadar ILI <18 Tahun (%)",
                    mode="lines+markers", line=dict(color="#e11d48", width=2.6),
                    hovertemplate="<b>%{x}</b><br>5-WMA Kadar ILI <18 Thn: <b>%{y:.2f}%</b><extra></extra>",
                ))
                fig_age_ili.add_trace(go.Scatter(
                    x=me_labels, y=wk_df["Rate_MA5"], name="5-WMA Kadar ILI Keseluruhan KKC (%)",
                    mode="lines+markers", line=dict(color="#065f46", width=2.8),
                    hovertemplate="<b>%{x}</b><br>5-WMA Kadar ILI Keseluruhan: <b>%{y:.2f}%</b><extra></extra>",
                ))
                fig_age_ili.add_trace(go.Scatter(
                    x=me_labels, y=wk_df["Rate_gt18_MA5"], name="5-WMA Kadar ILI Dewasa >18 Tahun (%)",
                    mode="lines", line=dict(color="#0284c7", width=2.0, dash="dashdot"),
                    hovertemplate="<b>%{x}</b><br>5-WMA Kadar ILI >18 Thn: <b>%{y:.2f}%</b><extra></extra>",
                ))
                fig_age_ili.add_trace(go.Scatter(
                    x=me_labels, y=[sm["rt25_alert"]] * len(me_labels),
                    name=f"Paras Alert Keseluruhan 2025 (+1SD = {sm['rt25_alert']:.2f}%)",
                    mode="lines", line=dict(color="#d97706", width=1.8, dash="dash"),
                ))
                fig_age_ili.update_layout(
                    height=330, margin=dict(t=14, b=10, l=10, r=10),
                    yaxis_title="Kadar Konsultasi ILI / OPD (%)",
                    paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                )
                st.plotly_chart(fig_age_ili, use_container_width=True, key="sent_fig_age_ili_5wma")

            with c_t2b:
                st.markdown(
                    build_graph_info_strip_html(
                        "🏛️ Penanda Aras 5-WMA Kadar Konsultasi ILI (%) Merentas 5 KK Sentinel JKWPKL&P",
                        "🏛️ Metodologi Perbandingan Antara Daerah (5 Klinik Sentinel JKWPKL&P)",
                        "Membandingkan tren 5-WMA kadar konsultasi ILI di KK Cheras berbanding KK Kuala Lumpur, KK Batu Muda, KK Tanglin, dan KK Presint 9 (dikira semula secara langsung daripada 5 blok klinik).",
                        "5-WMA Klinik_k(ME_w) = Purata 5-Minggu [ (Total ILI_k ÷ Total OPD_k) × 100% ]",
                        (
                            f"<b>Angka Semasa:</b> Kadar kumulatif KK Cheras = <b>{sm['overall_rate_26']:.2f}%</b> ({sm['sum_ili_26']:,} ILI / {sm['sum_opd_26']:,} OPD).<br>"
                            f"<b>📌 Interpretasi:</b> KK Cheras mencatatkan kadar konsultasi klinikal ILI paling rendah antara 5 KK sentinel negeri — menandakan kepentingan mengekalkan sensitiviti saringan kes ILI di OPD."
                        ),
                    ),
                    unsafe_allow_html=True,
                )
                df_all_cl = sent_analytics["df_clin_2026_all"]
                fig_5kk = go.Figure()
                palette_kk = {
                    "KK CHERAS": ("#059669", 3.2, "solid"),
                    "KK KUALA LUMPUR": ("#64748b", 1.9, "dash"),
                    "KK BATU MUDA": ("#7c3aed", 1.9, "dot"),
                    "KK TANGLIN": ("#d97706", 1.9, "dashdot"),
                    "KK PRESINT 9": ("#0284c7", 1.9, "dash"),
                    "JUMLAH 5 KK SENTINEL": ("#0f172a", 2.2, "solid"),
                }
                for kk_nm, grp_k in df_all_cl[df_all_cl["ME"] <= sent_analytics["max_me"]].groupby("Klinik", sort=False):
                    g_s = grp_k.sort_values("ME")
                    ma5_k = g_s["ILI_Rate_Pct"].rolling(5, min_periods=1).mean()
                    col_k, lw_k, dsh_k = next(
                        (v for k_pat, v in palette_kk.items() if k_pat in kk_nm.upper()),
                        ("#475569", 1.8, "solid"),
                    )
                    fig_5kk.add_trace(go.Scatter(
                        x=[f"ME{int(m):02d}" for m in g_s["ME"]],
                        y=ma5_k,
                        name=kk_nm,
                        mode="lines",
                        line=dict(color=col_k, width=lw_k, dash=dsh_k),
                        hovertemplate=f"<b>{html.escape(kk_nm)}</b> (%{{x}})<br>5-WMA Kadar ILI: <b>%{{y:.2f}}%</b><extra></extra>",
                    ))
                fig_5kk.update_layout(
                    height=330, margin=dict(t=14, b=10, l=10, r=10),
                    yaxis_title="5-WMA Kadar Konsultasi ILI (%)",
                    paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                )
                st.plotly_chart(fig_5kk, use_container_width=True, key="sent_fig_5kk_bench")

            n_age_al = int((wk_df["AGE_Kes"].dropna() >= sm["age25_alert"]).sum())
            st.markdown(
                build_graph_info_strip_html(
                    "🦠 Survelan Sindromik Acute Gastroenteritis (AGE) KK Cheras: Tren 5-WMA vs Paras Alert/Action Sejarah 2025",
                    "🦠 Metodologi Survelan Sindromik Enterik (AGE) & Hubungan Wabak FWBD",
                    "Memantau beban mingguan kes Acute Gastroenteritis (AGE) di KK Cheras sebagai penunjuk amaran awal wabak Keracunan Makanan (KRM), Norovirus, dan Rotavirus di komuniti/sekolah.",
                    f"5-WMA AGE = Purata 5-Minggu Kes AGE  |  Alert 2025 (+1SD) = {sm['age25_alert']:.1f} kes  |  Action 2025 (+2SD) = {sm['age25_action']:.1f} kes",
                    (
                        f"<b>Angka Semasa:</b> Jumlah kumulatif AGE {curr_yr} = <b>{sm['sum_age_26']:,} kes</b>; sebanyak <b>{n_age_al} minggu</b> melepasi Paras Alert ({sm['age25_alert']:.1f} kes).<br>"
                        f"<b>📌 Interpretasi:</b> Sebarang lonjakan kes mingguan AGE melepasi garis Alert memerlukan kesiapsiagaan segera Unit FWBD & saringan kluster institusi."
                    ),
                ),
                unsafe_allow_html=True,
            )
            fig_age_s = go.Figure()
            fig_age_s.add_trace(go.Bar(
                x=me_labels, y=wk_df["AGE_Kes"], name="Kes Klinikal AGE Mingguan (KKC)",
                marker_color="#99f6e4",
                hovertemplate="<b>%{x}</b><br>Kes AGE KKC: <b>%{y:.0f} kes</b><extra></extra>",
            ))
            fig_age_s.add_trace(go.Scatter(
                x=me_labels, y=wk_df["AGE_MA5"], name="5-WMA Kes AGE (KKC)",
                mode="lines+markers", line=dict(color="#0f766e", width=2.8),
                hovertemplate="<b>%{x}</b><br>5-WMA Kes AGE: <b>%{y:.1f} kes</b><extra></extra>",
            ))
            fig_age_s.add_trace(go.Scatter(
                x=me_labels, y=[sm["age25_alert"]] * len(me_labels),
                name=f"Paras Alert AGE 2025 (+1SD = {sm['age25_alert']:.1f})",
                mode="lines", line=dict(color="#d97706", width=1.9, dash="dash"),
            ))
            fig_age_s.add_trace(go.Scatter(
                x=me_labels, y=[sm["age25_action"]] * len(me_labels),
                name=f"Paras Action AGE 2025 (+2SD = {sm['age25_action']:.1f})",
                mode="lines", line=dict(color="#dc2626", width=1.9, dash="dashdot"),
            ))
            fig_age_s.update_layout(
                height=290, margin=dict(t=14, b=10, l=10, r=10),
                yaxis_title="Bilangan Kes AGE / Minggu",
                paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            )
            st.plotly_chart(fig_age_s, use_container_width=True, key="sent_fig_age_5wma")
        else:
            st.info("Muat naik fail `RETEN SENTINEL ILI & AGE JKWPKL&P 2026.xlsx` untuk melihat graf tren 5-WMA mengikut umur (<18/>18), perbandingan 5 KK JKWPKL&P, dan survelan AGE.")

    with st_tab3:
        if has_lab:
            df_pend_ik = sent_analytics["df_pending_ik"]
            df_ik_sum = sent_analytics["df_ik_summary"]
            df_sync = sent_analytics["df_sync_audit"]

            ik_c1, ik_c2 = st.columns([0.95, 1.45])
            with ik_c1:
                st.markdown(
                    build_ai_hover_card_html(
                        "sent_ik_score_card",
                        "🕵️ Papan Skor Penyelesaian Trace SIMKA Mengikut IK",
                        df_to_styled_html_table(df_ik_sum),
                        "🕵️ Audit Beban Kerja & Kadar Selesai Trace SIMKA (IK)",
                        "Memantau bilangan sampel sentinel yang ditugaskan kepada setiap Inspektor Kesihatan (IK) serta baki keputusan yang masih belum ditrace di dalam sistem SIMKA.",
                        "Kadar Selesai Trace (%) = (Bil. Keputusan Selesai ÷ Jumlah Sampel Ditugaskan) × 100%",
                        f"<b>Jumlah Tunggakan Semasa:</b> <b>{sm['tot_pend']} sampel Pending</b> daripada {sm['tot_swabs']} sampel.",
                    ),
                    unsafe_allow_html=True,
                )
                if sm.get("n_unnamed_rows", 0) > 0:
                    st.warning(
                        f"⚠️ Dikesan **{sm['n_unnamed_rows']} baris tarikh persampelan tanpa nama pesakit** dalam helaian `linelisting` "
                        "(dikecualikan secara automatik daripada pengangka POA supaya kiraan tepat). Sila semak baris terakhir buku kerja."
                    )

            with ik_c2:
                if not df_pend_ik.empty:
                    ik_opts = ["Semua IK Bertugas"] + sorted(df_pend_ik["IK Bertugas (Trace SIMKA)"].unique().tolist())
                    sel_ik_f = st.selectbox("🔎 Tapis Senarai Sampel Pending Mengikut IK:", options=ik_opts, key="sent_ik_pend_filter")
                    df_p_view = (
                        df_pend_ik
                        if sel_ik_f == "Semua IK Bertugas"
                        else df_pend_ik[df_pend_ik["IK Bertugas (Trace SIMKA)"] == sel_ik_f].copy()
                    )
                    pend_badges = {"Status SIMKA": {"PENDING TRACE": ("#fef3c7", "#92400e")}}
                    st.markdown(
                        build_ai_hover_card_html(
                            "sent_ik_pend_tbl_card",
                            f"⏳ Senarai Sampel Menunggu IK Trace Keputusan SIMKA ({len(df_p_view)} Sampel)",
                            df_to_styled_html_table(df_p_view, badge_cols=pend_badges),
                            "⏳ Senarai Tindakan Segera Trace SIMKA",
                            "Menyenaraikan pesakit sentinel yang telah diambil swab di KK Cheras tetapi masih berstatus 'Pending' dalam lajur KEPUTUSAN (sumber: SIMKA).",
                            "Tindakan IK: Semak No. KP / Nama di portal SIMKA → Kemas kini keputusan dalam Reten Sentinel",
                            f"<b>Paparan Semasa:</b> <b>{len(df_p_view)} sampel</b> menunggu kemas kini keputusan makmal.",
                        ),
                        unsafe_allow_html=True,
                    )
                    st.download_button(
                        "📥 Muat Turun Senarai Tugasan Trace SIMKA IK (.CSV)",
                        data=df_to_excel_safe_csv_bytes(df_p_view),
                        file_name=f"Senarai_Pending_Trace_SIMKA_IK_{curr_yr}.csv",
                        mime="text/csv",
                        key="dl_sent_ik_pend_csv",
                        use_container_width=True,
                    )
                else:
                    st.success("🎉 Tiada tunggakan! Kesemua sampel sentinel telah selesai ditrace keputusan SIMKA oleh IK.")

            if not df_sync.empty:
                n_cov_miss = int(((df_sync["Keputusan SIMKA"] == "COVID-19") & (df_sync["Status Sync"] != "TELAH SYNC")).sum())
                n_sync_ok = int((df_sync["Status Sync"] == "TELAH SYNC").sum())
                sync_badges = {
                    "Status Sync": {
                        "TELAH SYNC": ("#dcfce7", "#166534"),
                        "SEMAK NOTIFIKASI e-NOTIS": ("#fee2e2", "#991b1b"),
                        "BELUM DALAM IN-HOUSE": ("#fef3c7", "#92400e"),
                    }
                }
                st.markdown(
                    build_ai_hover_card_html(
                        "sent_enotis_sync_card",
                        f"🔗 Audit Penyelarasan Kes Positif SIMKA ({len(df_sync)} Kes) vs Pangkalan Data e-Notis & In-House (Padanan No. KP)",
                        df_to_styled_html_table(df_sync.head(25), badge_cols=sync_badges),
                        "🔗 Metodologi Padanan Silang No. KP (Reten Sentinel × ENOTIS × In-House CDC)",
                        "Memadankan No. KP setiap sampel positif SIMKA (khususnya COVID-19 yang wajib dinotifikasi ≤24 jam di bawah Akta 342 serta Influenza A/B) terhadap rekod kes dalam ENOTIS dan helaian SURVELAN/ZOONOSIS.",
                        "Padanan = Digit No. KP 12-angka (termasuk pemulihan sifar hadapan) wujud dalam ENOTIS ∪ In-House",
                        (
                            f"<b>Angka Semasa:</b> <b>{n_sync_ok}/{len(df_sync)} kes positif</b> ditemui dalam pangkalan data utama; "
                            f"<b>{n_cov_miss} kes positif COVID-19</b> perlu disemak status notifikasi e-Notis.<br>"
                            f"<b>📌 Interpretasi:</b> Menutup jurang pelaporan antara makmal SIMKA KK Cheras dengan sistem e-Notifikasi daerah."
                        ),
                    ),
                    unsafe_allow_html=True,
                )
                st.download_button(
                    "📥 Muat Turun Audit Penyelarasan Kes Positif SIMKA vs e-Notis (.CSV)",
                    data=df_to_excel_safe_csv_bytes(df_sync),
                    file_name=f"Audit_Sync_Positif_SIMKA_eNotis_{curr_yr}.csv",
                    mime="text/csv",
                    key="dl_sent_sync_enotis_csv",
                    use_container_width=True,
                )
        else:
            st.info("Muat naik fail `RETEN SENTINEL 2026.xlsx` untuk mengaktifkan senarai tugasan IK trace SIMKA dan audit padanan e-Notis.")

    with st_tab4:
        if has_lab:
            qa_c1, qa_c2 = st.columns(2)
            with qa_c1:
                st.markdown(
                    build_graph_info_strip_html(
                        "🧬 Audit Kualiti Pemilihan Sampel Mengikut Umur (<18 vs ≥18 Tahun — POA Survelan 3.2a)",
                        "🧬 Metodologi Indeks Representasi Persampelan (POA Survelan 3.2a & 3.2b)",
                        "Menilai sama ada agihan umur sampel swab yang diambil di KK Cheras seimbang dengan beban sebenar kes klinikal ILI dan kadar hasil positif makmal SIMKA.",
                        "Indeks Liputan Swab (<18) = % Sampel Swab <18 Tahun ÷ % Kes Klinikal ILI <18 Tahun (Sasaran Seimbang ≈ 1.00)",
                        (
                            f"<b>Angka Semasa:</b> Kanak-kanak <18 tahun menyumbang <b>{sm['clin_lt18_share']:.1f}%</b> kes klinikal ILI dan menghasilkan kadar positif tertinggi (<b>{sm['pos_yield_lt18']:.1f}%</b> vs dewasa <b>{sm['pos_yield_gt18']:.1f}%</b>), "
                            f"tetapi hanya menerima <b>{sm['swab_lt18_share']:.1f}%</b> sampel swab (Indeks = <b>{sm['rep_index_lt18']:.2f}</b>).<br>"
                            f"<b>📌 Interpretasi:</b> Menambah perkadaran swab pesakit <18 tahun semasa taklimat pengukuhan ILI (POA 3.2b) akan meningkatkan kepekaan pengesanan awal kluster sekolah."
                        ),
                    ),
                    unsafe_allow_html=True,
                )
                cats_ag = ["Kanak-Kanak & Remaja (<18 Thn)", "Dewasa & Warga Emas (≥18 Thn)"]
                clin_sh = [sm["clin_lt18_share"], round(100.0 - sm["clin_lt18_share"], 1)] if has_clin else [0.0, 0.0]
                swab_sh = [sm["swab_lt18_share"], round(100.0 - sm["swab_lt18_share"], 1)]
                pos_sh = [sm["pos_yield_lt18"], sm["pos_yield_gt18"]]

                fig_qa = go.Figure()
                if has_clin:
                    fig_qa.add_trace(go.Bar(x=cats_ag, y=clin_sh, name="% Beban Kes Klinikal ILI (Reten)", marker_color="#0d9488", text=[f"{v:.1f}%" for v in clin_sh], textposition="outside"))
                fig_qa.add_trace(go.Bar(x=cats_ag, y=swab_sh, name="% Agihan Sampel Swab Diambil", marker_color="#6ee7b7", text=[f"{v:.1f}%" for v in swab_sh], textposition="outside"))
                fig_qa.add_trace(go.Bar(x=cats_ag, y=pos_sh, name="% Kadar Positif Makmal SIMKA", marker_color="#dc2626", text=[f"{v:.1f}%" for v in pos_sh], textposition="outside"))
                fig_qa.update_yaxes(range=[0, 92], title="Peratus (%)")
                fig_qa.update_layout(
                    barmode="group", height=320, margin=dict(t=14, b=10, l=10, r=10),
                    paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                )
                st.plotly_chart(fig_qa, use_container_width=True, key="sent_fig_age_quality")

            with qa_c2:
                df_dow = sent_analytics["df_dow"]
                st.markdown(
                    build_graph_info_strip_html(
                        f"📅 Corak Hari Persampelan Mingguan KK Cheras (Isnin–Selasa = {sm['mon_tue_pct']:.1f}%)",
                        "📅 Analisis Ketahanan Kuota 15 Sampel Terhadap Cuti Umum Awal Minggu",
                        "Menganalisis taburan hari pengambilan sampel sentinel bagi mengenal pasti risiko kekurangan kuota 15 sampel apabila cuti umum jatuh pada hari Isnin dan Selasa.",
                        "% Tumpuan Awal Minggu = [ (Sampel Isnin + Sampel Selasa) ÷ Jumlah Sampel ] × 100%",
                        (
                            f"<b>Angka Semasa:</b> Sebanyak <b>{sm['mon_tue_pct']:.1f}%</b> sampel diambil pada hari Isnin & Selasa.<br>"
                            f"<b>📌 Interpretasi:</b> Strategi awal minggu memastikan kuota 15 sampel cepat penuh, namun memerlukan jadual ganti automatik pada Rabu–Jumaat pada minggu cuti perayaan (seperti ME07 = 9/15)."
                        ),
                    ),
                    unsafe_allow_html=True,
                )
                fig_dow = go.Figure(go.Bar(
                    x=df_dow["Hari"],
                    y=df_dow["Bil_Sampel"],
                    marker_color=["#059669" if h in ("Isnin", "Selasa") else "#5eead4" for h in df_dow["Hari"]],
                    text=df_dow["Bil_Sampel"],
                    textposition="outside",
                    hovertemplate="<b>%{x}</b><br>Jumlah Sampel Diambil: <b>%{y} sampel</b><extra></extra>",
                ))
                fig_dow.update_yaxes(range=[0, max(int(df_dow["Bil_Sampel"].max() or 10) + 45, 50)], title="Bilangan Sampel")
                fig_dow.update_layout(
                    height=320, margin=dict(t=14, b=10, l=10, r=10),
                    paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                )
                st.plotly_chart(fig_dow, use_container_width=True, key="sent_fig_dow_dist")

            df_lok_h = sent_analytics["df_lok_hotspots"]
            if not df_lok_h.empty:
                lok_named = df_lok_h[~df_lok_h["Zon_Lokaliti"].isin(["LAIN-LAIN LOKALITI KL", "TIADA ALAMAT", "LUAR DAERAH (SELANGOR/LAIN)"])].head(10).iloc[::-1]
                lh_1, lh_2 = st.columns([1.05, 1.35])
                with lh_1:
                    st.markdown(
                        build_graph_info_strip_html(
                            f"📍 Top 10 Zon Lokaliti Kediaman Sampel Positif Sentinel PK Cheras (Bertingkat: {sm['highrise_pct']:.1f}%)",
                            "📍 Metodologi Pemetaan Alamat Pesakit Sentinel ke Lokaliti PK Cheras",
                            "Menghurai ruangan ALAMAT dalam Reten Sentinel menggunakan kamus 85 lokaliti PK Cheras untuk mengesan takungan komuniti Influenza & COVID-19 sebelum merebak ke sekolah.",
                            "Kadar Positif Lokaliti (%) = (Sampel Positif SIMKA di Lokaliti ÷ Jumlah Sampel Swab Lokaliti) × 100%",
                            (
                                f"<b>Angka Semasa:</b> <b>{sm['highrise_pct']:.1f}%</b> pesakit sentinel tinggal di bangunan bertingkat (PPR/Flat/Kondominium).<br>"
                                f"<b>📌 Interpretasi:</b> Lokaliti perumahan padat dengan bilangan positif tertinggi wajar diberi tumpuan promosi kesihatan & pemantauan kluster."
                            ),
                        ),
                        unsafe_allow_html=True,
                    )
                    if not lok_named.empty:
                        fig_lh = go.Figure()
                        fig_lh.add_trace(go.Bar(
                            y=lok_named["Zon_Lokaliti"], x=lok_named["Jumlah_Sampel"],
                            orientation="h", name="Jumlah Sampel Diambil", marker_color="#a7f3d0",
                        ))
                        fig_lh.add_trace(go.Bar(
                            y=lok_named["Zon_Lokaliti"], x=lok_named["Jumlah_Positif"],
                            orientation="h", name="Positif SIMKA", marker_color="#dc2626",
                        ))
                        fig_lh.update_layout(
                            barmode="overlay", height=320, margin=dict(t=14, b=10, l=10, r=10),
                            xaxis_title="Bilangan Sampel Sentinel",
                            paper_bgcolor="rgba(255,255,255,0.78)", plot_bgcolor="rgba(255,255,255,0.55)",
                            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                        )
                        st.plotly_chart(fig_lh, use_container_width=True, key="sent_fig_lok_hotspot")

                with lh_2:
                    st.markdown(
                        build_ai_hover_card_html(
                            "sent_lok_tbl_card",
                            "🏘️ Jadual Taburan Lokaliti & Kediaman Bertingkat Sampel Sentinel KKC",
                            df_to_styled_html_table(df_lok_h.head(15)),
                            "🏘️ Perincian Virologi Mengikut Zon Lokaliti Kediaman",
                            "Menunjukkan pecahan Influenza A, Influenza B, COVID-19, serta bilangan kediaman bertingkat (PPR/Flat/Kondo) bagi setiap zon lokaliti.",
                            "Kediaman Bertingkat dikesan melalui corak alamat BLOK / PPR / FLAT / KONDO / [Blok-Tingkat-Unit]",
                            f"<b>Jumlah Zon Dikesan:</b> <b>{len(df_lok_h)} kategori zon lokaliti</b>.",
                        ),
                        unsafe_allow_html=True,
                    )
                    st.download_button(
                        "📥 Muat Turun Taburan Lokaliti Sampel Sentinel (.CSV)",
                        data=df_to_excel_safe_csv_bytes(df_lok_h),
                        file_name=f"Hotspot_Lokaliti_Sentinel_PKC_{curr_yr}.csv",
                        mime="text/csv",
                        key="dl_sent_lok_csv",
                        use_container_width=True,
                    )
        else:
            st.info("Muat naik fail `RETEN SENTINEL 2026.xlsx` untuk melihat audit kualiti pemilihan sampel (<18 vs ≥18) dan peta hotspot lokaliti.")
AI_T2_MOD_CDC = "MOD_CDC"
AI_T2_MOD_LAP = "MOD_LAP"
AI_T2_MOD_SENT = "MOD_SENT"
AI_T2_MOD_SURV = "MOD_SURV"
AI_T2_MOD_ALL = "MOD_ALL"


def render_ai_t2_module_navigator(ai_analytics, df_ob, curr_yr, data_ref_date, today_my):
    """
    Bar Pilihan Pantas 5-Butang (Zero-Scroll Segmented Focus Navigator) di bawah Tab Pencapaian POA CDC 2026:
    Memaparkan lencana status langsung merentas 4 modul utama dan membolehkan pertukaran satu-klik tanpa skrol panjang.
    """
    st.markdown(
        """
        <style>
        [data-testid="stVerticalBlock"] > div:not(:has([data-testid="stVerticalBlock"])):has(#sw-mod1-gate),
        [data-testid="stVerticalBlock"] > div:not(:has([data-testid="stVerticalBlock"])):has(#sw-mod1-end) {
            display: none !important;
        }
        [data-testid="stVerticalBlock"] > div:not(:has([data-testid="stVerticalBlock"])):has(#sw-mod1-gate[data-hide="1"]) ~ div:has(~ div:not(:has([data-testid="stVerticalBlock"])) #sw-mod1-end) {
            display: none !important;
        }
        .sw-subnav-shell {
            background: linear-gradient(135deg, rgba(255, 255, 255, 0.95) 0%, rgba(236, 253, 245, 0.90) 100%);
            border: 1.5px solid rgba(13, 148, 136, 0.30);
            border-left: 5px solid #059669;
            border-radius: 14px;
            padding: 9px 14px;
            margin: 2px 0 8px 0;
            box-shadow: 0 8px 20px -10px rgba(6, 78, 59, 0.14);
        }
        .sw-subnav-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 8px;
        }
        .sw-subnav-chips {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 6px;
        }
        .sw-mini-stat-pill {
            display: inline-flex;
            align-items: center;
            gap: 4px;
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.72rem;
            font-weight: 800;
            border: 1px solid;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "ai_t2_active_mod" not in st.session_state:
        st.session_state["ai_t2_active_mod"] = AI_T2_MOD_CDC

    poa_m = (ai_analytics or {}).get("poa_meta", {})
    cdc_met = int(poa_m.get("n_achieved", 0))
    cdc_tot = int(poa_m.get("n_total_ind", 0))
    cdc_unmet = int(poa_m.get("n_unmet", 0))

    eval_dt_q = today_my if today_my >= data_ref_date else data_ref_date
    df_ob_q = df_ob[df_ob["Epid_Tahun"] == curr_yr].copy() if (df_ob is not None and not df_ob.empty) else pd.DataFrame()
    _, _, lap_q = compute_final_report_delay_audit(df_ob_q, pd.Timestamp(eval_dt_q))
    lap_pct = float(lap_q.get("pct_30d", 100.0))
    lap_blm = int(lap_q.get("belum_tamat_total", 0))
    lap_lwt = int(lap_q.get("belum_lewat_30d", 0))

    sent_b_q = load_sentinel_surveillance_bundle(top_uploaded_files=globals().get("uploaded_files"))
    has_sent_q = bool(sent_b_q.get("has_lab") or sent_b_q.get("has_clin"))
    n_pend_ik = (
        int(sent_b_q["df_samples"]["Is_Pending"].sum())
        if (sent_b_q.get("has_lab") and not sent_b_q["df_samples"].empty)
        else 0
    )

    cdc_chip = (
        f'<span class="sw-mini-stat-pill" style="background:{"#fee2e2" if cdc_unmet > 0 else "#dcfce7"};'
        f'color:{"#991b1b" if cdc_unmet > 0 else "#166534"};border-color:{"#fca5a5" if cdc_unmet > 0 else "#86efac"};">'
        f"📋 POA CDC: {cdc_met}/{cdc_tot} Capai</span>"
    )
    lap_chip = (
        f'<span class="sw-mini-stat-pill" style="background:{"#fee2e2" if (lap_lwt > 0 or lap_pct < 95.0) else "#dcfce7"};'
        f'color:{"#991b1b" if (lap_lwt > 0 or lap_pct < 95.0) else "#166534"};border-color:{"#fca5a5" if (lap_lwt > 0 or lap_pct < 95.0) else "#86efac"};">'
        f"📑 Laporan ≤30h: {lap_pct:.1f}% (Belum: {lap_blm})</span>"
    )
    sent_chip = (
        f'<span class="sw-mini-stat-pill" style="background:{"#fef3c7" if n_pend_ik > 0 else ("#dcfce7" if has_sent_q else "#f1f5f9")};'
        f'color:{"#92400e" if n_pend_ik > 0 else ("#166534" if has_sent_q else "#475569")};border-color:{"#fcd34d" if n_pend_ik > 0 else ("#86efac" if has_sent_q else "#cbd5e1")};">'
        + (f"🧪 Sentinel SIMKA: {n_pend_ik} Pending IK" if has_sent_q else "🧪 Sentinel: Sedia Muat Naik")
        + "</span>"
    )

    st.markdown(
        f'<div class="sw-subnav-shell">'
        f'<div class="sw-subnav-top">'
        f'<div style="font-size:0.80rem;font-weight:800;color:#042f2e;">🧭 Pilih Sub-Modul Fokus (Paparan Satu Skrin Tanpa Skrol Panjang):</div>'
        f'<div class="sw-subnav-chips">{cdc_chip}{lap_chip}{sent_chip}</div>'
        f"</div></div>",
        unsafe_allow_html=True,
    )

    cur_m = st.session_state["ai_t2_active_mod"]
    nb1, nb2, nb3, nb4, nb5 = st.columns([1.15, 1.20, 1.20, 1.22, 0.82])
    with nb1:
        if st.button(
            "📋 1. POA CDC & Akta 342",
            key="btn_ait2_mod_cdc",
            type="primary" if cur_m == AI_T2_MOD_CDC else "secondary",
            use_container_width=True,
        ):
            st.session_state["ai_t2_active_mod"] = AI_T2_MOD_CDC
            st.rerun()
    with nb2:
        if st.button(
            f"📑 2. Laporan Wabak ≤30h ({lap_blm})",
            key="btn_ait2_mod_lap",
            type="primary" if cur_m == AI_T2_MOD_LAP else "secondary",
            use_container_width=True,
        ):
            st.session_state["ai_t2_active_mod"] = AI_T2_MOD_LAP
            st.rerun()
    with nb3:
        if st.button(
            "🧪 3. Sentinel ILI & 5-WMA",
            key="btn_ait2_mod_sent",
            type="primary" if cur_m == AI_T2_MOD_SENT else "secondary",
            use_container_width=True,
        ):
            st.session_state["ai_t2_active_mod"] = AI_T2_MOD_SENT
            st.rerun()
    with nb4:
        if st.button(
            "🛡️ 4. Kad Skor 18 POA Survelan",
            key="btn_ait2_mod_surv",
            type="primary" if cur_m == AI_T2_MOD_SURV else "secondary",
            use_container_width=True,
        ):
            st.session_state["ai_t2_active_mod"] = AI_T2_MOD_SURV
            st.rerun()
    with nb5:
        if st.button(
            "📚 Papar Semua",
            key="btn_ait2_mod_all",
            type="primary" if cur_m == AI_T2_MOD_ALL else "secondary",
            use_container_width=True,
        ):
            st.session_state["ai_t2_active_mod"] = AI_T2_MOD_ALL
            st.rerun()

    active_m = st.session_state["ai_t2_active_mod"]
    hide_mod1_flag = "0" if active_m in (AI_T2_MOD_CDC, AI_T2_MOD_ALL) else "1"
    st.markdown(f'<div id="sw-mod1-gate" data-hide="{hide_mod1_flag}"></div>', unsafe_allow_html=True)
    components.html(
        f"""
        <script>
        (function() {{
            const doc = window.parent.document;
            const gate = doc.getElementById('sw-mod1-gate');
            const endEl = doc.getElementById('sw-mod1-end');
            if (!gate || !endEl) return;
            const hide = "{hide_mod1_flag}" === "1";
            let gBox = gate.closest('[data-testid="stVerticalBlock"] > div');
            let eBox = endEl.closest('[data-testid="stVerticalBlock"] > div');
            if (gBox && eBox && gBox.parentElement === eBox.parentElement) {{
                let cur = gBox.nextElementSibling;
                while (cur && cur !== eBox) {{
                    cur.style.display = hide ? 'none' : '';
                    cur = cur.nextElementSibling;
                }}
                if (!hide) {{
                    setTimeout(() => window.parent.dispatchEvent(new Event('resize')), 60);
                }}
            }}
        }})();
        </script>
        """,
        height=0,
    )
    return active_m


def render_poa_cawangan_survelan_2026_scorecard(
    df_all_cases,
    df_ob_eval,
    lap_meta,
    curr_yr,
    max_me_yr,
    eval_date,
    privacy_on=True,
    view_section="ALL",
):
    """
    Kad Skor Interaktif Lengkap POA Cawangan Survelan 2026 (JKWPKL&P):
    Menyokong mod fokus berasingan ('SENTINEL' sahaja, 'POA_SURVELAN' sahaja, atau 'ALL').
    """
    extra_sent_files = None
    if view_section in ("SENTINEL", "ALL"):
        with st.expander("🧪 Muat Naik Fail Reten Sentinel (`RETEN SENTINEL 2026.xlsx` & `RETEN SENTINEL ILI & AGE JKWPKL&P 2026.xlsx`) — atau seret terus ke muat naik utama di atas", expanded=False):
            extra_sent_files = st.file_uploader(
                "Seret & lepas kedua-dua fail Excel Reten Sentinel di sini:",
                type=["xlsx", "xls"],
                accept_multiple_files=True,
                key="sent_inline_uploader_2026",
            )
    sent_bundle = load_sentinel_surveillance_bundle(
        top_uploaded_files=globals().get("uploaded_files"),
        extra_sentinel_files=extra_sent_files,
    )
    sent_analytics = compute_sentinel_integrated_analytics(
        sent_bundle,
        df_all_cases=df_all_cases,
        df_ob_eval=df_ob_eval,
        privacy_on=privacy_on,
    )
    sent_meta = sent_analytics.get("meta", {})
    if sent_meta.get("has_lab") and sent_meta.get("quota_den", 0) > 0:
        st.session_state["ps26_3_1_ili_sent"] = int(sent_meta["tot_swabs"])
        st.session_state["ps26_3_1_ili_exp"] = int(sent_meta["quota_den"])

    if view_section in ("SENTINEL", "ALL"):
        render_sentinel_surveillance_hub(sent_bundle, sent_analytics, curr_yr=curr_yr)

    if view_section == "SENTINEL":
        return

    if view_section == "ALL":
        st.markdown("---")
    st.subheader("🛡️ Kad Skor Lengkap POA Cawangan Survelan 2026 (18 Indikator PKD • 4 Bidang Utama)")
    st.caption(
        "Rujukan rasmi: **Pelan Tindakan 2026 Cawangan Survelan, Bahagian Kesihatan Awam, JKWPKL&P**. "
        "Indikator wabak & FOMEMA dikira secara automatik daripada fail muat naik, manakala indikator latihan, audit, BLESS, PVDK, DRM & MyHDW boleh dikemas kini terus di skrin."
    )

    ob_resp = (
        df_ob_eval[
            df_ob_eval["Penyakit"].astype(str).str.upper().str.contains("INFLUENZA|ILI|SARI|RSV", na=False)
        ].copy()
        if (df_ob_eval is not None and not df_ob_eval.empty)
        else pd.DataFrame()
    )
    n_resp_total = int(len(ob_resp))
    default_mths_due = int(min(max(pd.Timestamp(eval_date).month - 1, 1), 12))

    poa_state_defaults = {
        "ps26_surv2_ip_mode": "10 Hari (Ikut Lajur TEMPOH WABAK Influenza 2×5h)",
        "ps26_show_jkn_ref": False,
        "ps26_1_1a_bwkk": 1,
        "ps26_1_2a_bg_skor": 88.0,
        "ps26_2_1_drm_feb": True,
        "ps26_2_1_drm_jul": True,
        "ps26_2_3_myhdw": True,
        "ps26_2_4_ev_tot": 4,
        "ps26_2_4_ev_24h": 4,
        "ps26_3_1_ili_sent": int(round(max(int(max_me_yr), 1) * 15 * 0.92)),
        "ps26_3_1_ili_exp": int(max(int(max_me_yr), 1) * 15),
        "ps26_3_2a_ili_aud_n": 1,
        "ps26_3_2a_ili_aud_skor": 90.0,
        "ps26_3_2b_ili_taklimat": 1,
        "ps26_3_5_sent_early": int(np.ceil(n_resp_total * 0.85)) if n_resp_total > 0 else 0,
        "ps26_3_6_rumor_tot": 3,
        "ps26_3_6_rumor_act": 3,
        "ps26_4_1a_bless_tot": 70,
        "ps26_4_1a_bless_24h": 70,
        "ps26_4_1b_bless_mth_due": default_mths_due,
        "ps26_4_1b_bless_mth_sent": default_mths_due,
        "ps26_4_2_pvdk_new_tot": 0,
        "ps26_4_2_pvdk_new_25d": 0,
        "ps26_4_3a_pvdk_2yr_due": 2,
        "ps26_4_3a_pvdk_2yr_done": 2,
        "ps26_4_3b_pvdk_prob_tot": 0,
        "ps26_4_3b_pvdk_prob_done": 0,
        "ps26_4_4_fom_biweek_due": 26,
        "ps26_4_4_fom_biweek_sent": int(max(int(max_me_yr) // 2, 1)),
        "ps26_1_1b_cbrne_jkn": 1,
        "ps26_1_2b_girn_jkn": 1,
        "ps26_2_5_edoce_jkn": 1,
        "ps26_3_2c_sari_pktt": 1,
        "ps26_3_3_elderly_vax_pct": 90.0,
    }
    for k_def, v_def in poa_state_defaults.items():
        if k_def not in st.session_state:
            st.session_state[k_def] = v_def

    with st.expander("⚙️ Kemas Kini Input Operasi 18 Indikator POA Survelan 2026 (Klik untuk Ubah Semasa Epid Review)", expanded=False):
        io_top1, io_top2 = st.columns([1.35, 1.65])
        with io_top1:
            up_json = st.file_uploader(
                "📂 Pulihkan Tetapan Skor Tersimpan (.JSON) (Pilihan):",
                type=["json"],
                key="ps26_json_uploader",
            )
            if up_json is not None:
                raw_jb = up_json.getvalue()
                j_sig = f"{up_json.name}_{len(raw_jb)}_{hash(raw_jb)}"
                if st.session_state.get("_ps26_loaded_sig") != j_sig:
                    try:
                        loaded_cfg = json.loads(raw_jb.decode("utf-8"))
                        if isinstance(loaded_cfg, dict):
                            for k_ld, v_ld in loaded_cfg.items():
                                if k_ld in poa_state_defaults:
                                    st.session_state[k_ld] = v_ld
                            st.session_state["_ps26_loaded_sig"] = j_sig
                            st.success("✅ Tetapan skor POA Survelan berjaya dipulihkan!")
                    except Exception as err_j:
                        st.warning(f"Fail JSON tidak sah: {err_j}")

        with io_top2:
            st.checkbox(
                "🏛️ Papar juga 5 Indikator Rujukan Peringkat JKN / PKTT (Lengkap 23/23 Slaid POA)",
                key="ps26_show_jkn_ref",
            )
            st.radio(
                "🦠 Had 2× Tempoh Inkubasi Wabak Respiratori (SURV-2 / Indikator 3.4):",
                options=[
                    "10 Hari (Ikut Lajur TEMPOH WABAK Influenza 2×5h)",
                    "14 Hari (2×7h Jangkitan Respiratori Umum)",
                ],
                horizontal=True,
                key="ps26_surv2_ip_mode",
            )

        b_tab1, b_tab2, b_tab3, b_tab4 = st.tabs([
            "🚨 Bidang 1: BWKK & Bilik Gerakan",
            "📑 Bidang 2: Dokumentasi & Kejadian",
            "🦠 Bidang 3: Survelan Penyakit (ILI/Respiratori/Rumor)",
            "✈️ Bidang 4: IHR, BLESS, PVDK & FOMEMA",
        ])

        with b_tab1:
            c1a, c1b = st.columns(2)
            with c1a:
                st.markdown("**1.1a Latihan / Taklimat Pengurusan BWKK (RAT/RRT/MAT)**")
                st.number_input("Bil. latihan/taklimat BWKK dilaksanakan di PKD (Sasaran: ≥1/PKD):", min_value=0, step=1, key="ps26_1_1a_bwkk")
            with c1b:
                st.markdown("**1.2a Skor Audit Silang Bilik Gerakan Daerah**")
                st.number_input("Skor Audit Silang Bilik Gerakan PK Cheras (%) (Lulus: ≥80%):", min_value=0.0, max_value=100.0, step=1.0, key="ps26_1_2a_bg_skor")
            if st.session_state.get("ps26_show_jkn_ref", False):
                r1a, r1b = st.columns(2)
                with r1a:
                    st.number_input("[Rujukan JKN] 1.1b Latihan/Taklimat CBRNE peringkat JKN (Sasaran: 1/JKN):", min_value=0, step=1, key="ps26_1_1b_cbrne_jkn")
                with r1b:
                    st.number_input("[Rujukan JKN] 1.2b Latihan Komunikasi GIRN peringkat JKN (Sasaran: 1/JKN):", min_value=0, step=1, key="ps26_1_2b_girn_jkn")

        with b_tab2:
            c2a, c2b, c2c = st.columns([1.05, 1.05, 1.3])
            with c2a:
                st.markdown("**2.1 Kemaskini DRM (2 Kali Setahun)**")
                st.checkbox("Kemaskini Sesi 1 (Februari) Selesai", key="ps26_2_1_drm_feb")
                st.checkbox("Kemaskini Sesi 2 (Julai) Selesai", key="ps26_2_1_drm_jul")
            with c2b:
                st.markdown("**2.3 Risk & Resource Mapping (MyHDW)**")
                st.checkbox("Data MyHDW PKD Tahun Semasa Dikemaskini (100%)", key="ps26_2_3_myhdw")
                if st.session_state.get("ps26_show_jkn_ref", False):
                    st.number_input("[Rujukan JKN] 2.5 Taklimat Google Form/eDOCE Anggota Baru:", min_value=0, step=1, key="ps26_2_5_edoce_jkn")
            with c2c:
                st.markdown("**2.4 Pelaporan Kejadian Kesihatan ≤ 24 Jam (Google Form)**")
                st.number_input("Jumlah Kejadian Berkaitan Kesihatan Berlaku:", min_value=0, step=1, key="ps26_2_4_ev_tot")
                st.number_input("Bil. Kejadian Dilaporkan ≤ 24 Jam (Sasaran: 100%):", min_value=0, step=1, key="ps26_2_4_ev_24h")
            st.caption("ℹ️ *Indikator 2.2 (Laporan Akhir Wabak ≤30 Hari dari Tarikh Tamat Wabak) dikira 100% secara automatik daripada helaian `LAPORAN WABAK`.*")

        with b_tab3:
            c3a, c3b, c3c = st.columns(3)
            with c3a:
                st.markdown("**3.1 Sampel Sentinel ILI KKC (15/Minggu)**")
                st.number_input("Bil. Sampel ILI Dihantar (Kumulatif):", min_value=0, step=1, key="ps26_3_1_ili_sent")
                st.number_input("Bil. Sampel Sepatutnya (15 × ME):", min_value=1, step=15, key="ps26_3_1_ili_exp")
            with c3b:
                st.markdown("**3.2a & 3.2b Kualiti Lapangan Survelan ILI**")
                st.number_input("3.2a Bil. Audit ILI di KK Sentinel oleh PKD (Sasaran: ≥1):", min_value=0, step=1, key="ps26_3_2a_ili_aud_n")
                st.number_input("3.2a Skor Pematuhan Audit ILI (%) (KKM ≥70% | JKN 100%):", min_value=0.0, max_value=100.0, step=1.0, key="ps26_3_2a_ili_aud_skor")
                st.number_input("3.2b Bil. Taklimat Pengukuhan ILI KK & PKD (Sasaran: ≥1):", min_value=0, step=1, key="ps26_3_2b_ili_taklimat")
            with c3c:
                st.markdown("**3.5 Pengesanan Awal Sentinel & 3.6 Survelan Rumor**")
                st.number_input(
                    f"3.5 Kluster ILI/SARI Dikesan Awal via Sentinel (Daripada {n_resp_total} Wabak Respiratori):",
                    min_value=0,
                    step=1,
                    key="ps26_3_5_sent_early",
                )
                st.number_input("3.6 Jumlah Rumor Disahkan:", min_value=0, step=1, key="ps26_3_6_rumor_tot")
                st.number_input("3.6 Bil. Rumor Disahkan Diambil Tindakan Serta-Merta (100%):", min_value=0, step=1, key="ps26_3_6_rumor_act")
            if st.session_state.get("ps26_show_jkn_ref", False):
                r3a, r3b = st.columns(2)
                with r3a:
                    st.number_input("[Rujukan PKTT/JKN] 3.2c Audit SARI di HKL & HTA (Sasaran: ≥1):", min_value=0, step=1, key="ps26_3_2c_sari_pktt")
                with r3b:
                    st.number_input("[Rujukan JKN] 3.3 % Institusi Warga Emas Divaksin Tiada Wabak Influenza (≥85%):", min_value=0.0, max_value=100.0, step=1.0, key="ps26_3_3_elderly_vax_pct")

        with b_tab4:
            c4a, c4b, c4c = st.columns(3)
            with c4a:
                st.markdown("**4.1a & 4.1b Sistem BLESS (Mayat/Tisu/Organisma)**")
                st.number_input("4.1a Jumlah Permohonan BLESS:", min_value=0, step=1, key="ps26_4_1a_bless_tot")
                st.number_input("4.1a Permohonan BLESS Diproses ≤ 24 Jam (100%):", min_value=0, step=1, key="ps26_4_1a_bless_24h")
                st.number_input("4.1b Bil. Bulan Laporan BLESS Perlu Dihantar (Setahun = 12):", min_value=1, max_value=12, step=1, key="ps26_4_1b_bless_mth_due")
                st.number_input("4.1b Bil. Laporan Bulanan BLESS Dihantar ≤ 10hb:", min_value=0, step=1, key="ps26_4_1b_bless_mth_sent")
            with c4b:
                st.markdown("**4.2, 4.3a & 4.3b Penyeliaan PVDK (Demam Kuning)**")
                st.number_input("4.2 Bil. Permohonan Baharu PVDK:", min_value=0, step=1, key="ps26_4_2_pvdk_new_tot")
                st.number_input("4.2 Lawatan Penilaian PVDK Baharu ≤ 25 Hari:", min_value=0, step=1, key="ps26_4_2_pvdk_new_25d")
                st.number_input("4.3a PVDK Diiktiraf Perlu Diselia Tahun Ini (Setiap 2 Thn):", min_value=0, step=1, key="ps26_4_3a_pvdk_2yr_due")
                st.number_input("4.3a PVDK Diiktiraf Telah Diselia (100%):", min_value=0, step=1, key="ps26_4_3a_pvdk_2yr_done")
                st.number_input("4.3b Bil. PVDK Bermasalah Perlu Diselia Tahunan:", min_value=0, step=1, key="ps26_4_3b_pvdk_prob_tot")
                st.number_input("4.3b PVDK Bermasalah Telah Diselia (100%):", min_value=0, step=1, key="ps26_4_3b_pvdk_prob_done")
            with c4c:
                st.markdown("**4.4 Penghantaran Dwimingguan Linelisting FOMEMA**")
                st.number_input("Penyebut Penghantaran Dwimingguan (POA = 26/tahun):", min_value=1, max_value=26, step=1, key="ps26_4_4_fom_biweek_due")
                st.number_input("Bil. Linelisting FOMEMA Dihantar ke Bilik Gerakan (≥80%):", min_value=0, step=1, key="ps26_4_4_fom_biweek_sent")

        export_cfg = {k_s: st.session_state.get(k_s) for k_s in poa_state_defaults}
        st.download_button(
            "💾 Simpan Tetapan Input POA Survelan Semasa (.JSON — Boleh Dimuat Naik Semula)",
            data=json.dumps(export_cfg, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name=f"Tetapan_POA_Survelan_PKC_{curr_yr}.json",
            mime="application/json",
            key="dl_ps26_json_cfg",
            use_container_width=True,
        )

    # --- KIRA KESEMUA 18 INDIKATOR PKD (+ 5 RUJUKAN JKN/PKTT JIKA DIAKTIFKAN) ---
    ip_cutoff_days = 10 if "10 Hari" in str(st.session_state.get("ps26_surv2_ip_mode", "10 Hari")) else 14
    if not ob_resp.empty:
        r_ons = pd.to_datetime(ob_resp["Tkh_Onset_Akhir"], errors="coerce").fillna(pd.to_datetime(ob_resp["Tkh_Kejadian"], errors="coerce"))
        r_tmt = pd.to_datetime(ob_resp["Tkh_Tamat"], errors="coerce")
        r_dur = (r_tmt.dt.normalize() - r_ons.dt.normalize()).dt.days
        n_resp_ok = int(((ob_resp["Status_Wabak"] == "TAMAT") & r_dur.notna() & (r_dur <= ip_cutoff_days)).sum())
    else:
        n_resp_ok = 0

    sc_rows = []

    def _add_ind(kod, bidang, indikator, sumber_mod, num_str, pct_val, sasaran_pkd, sasaran_kkm_str, is_met, t_jawab="PKD / JKN", is_pkd=True):
        sc_rows.append({
            "Kod": kod,
            "Bidang Utama": bidang,
            "Indikator POA Survelan 2026": indikator,
            "Sumber Data": sumber_mod,
            "Kiraan (Num/Den)": num_str,
            "Pencapaian (%)": round(float(pct_val), 1),
            "Sasaran PKD/JKN": sasaran_pkd,
            "Sasaran KKM": sasaran_kkm_str,
            "T/Jawab": t_jawab,
            "Status POA": "TERCAPAI" if is_met else "TIDAK TERCAPAI",
            "_is_pkd": is_pkd,
        })

    # BIDANG 1: BWKK & BILIK GERAKAN
    n_bwkk = int(st.session_state.get("ps26_1_1a_bwkk", 1))
    _add_ind("1.1a", "Bidang 1: BWKK & Bilik Gerakan", "Latihan/taklimat gerak balas BWKK (RAT/RRT/MAT)", "Input PKD", f"{n_bwkk}/1 latihan", min(n_bwkk * 100.0, 100.0), "1 / PKD (100%)", "-", n_bwkk >= 1, "PKD / JKN", True)

    bg_skor = float(st.session_state.get("ps26_1_2a_bg_skor", 88.0))
    _add_ind("1.2a", "Bidang 1: BWKK & Bilik Gerakan", "Bilik Gerakan Daerah mencapai skor audit silang ≥ 80%", "Audit PKD", f"Skor {bg_skor:.1f}%", bg_skor, "100% PKD ≥80%", "90% PKD ≥80%", bg_skor >= 80.0, "PKD / JKN", True)

    if st.session_state.get("ps26_show_jkn_ref", False):
        n_cbrne = int(st.session_state.get("ps26_1_1b_cbrne_jkn", 1))
        _add_ind("1.1b", "Bidang 1: BWKK & Bilik Gerakan", "[Rujukan JKN] Latihan/taklimat kesedaran CBRNE", "Rujukan JKN", f"{n_cbrne}/1 latihan", min(n_cbrne * 100.0, 100.0), "1 / JKN", "-", n_cbrne >= 1, "JKN", False)
        n_girn = int(st.session_state.get("ps26_1_2b_girn_jkn", 1))
        _add_ind("1.2b", "Bidang 1: BWKK & Bilik Gerakan", "[Rujukan JKN] Latihan penggunaan komunikasi GIRN", "Rujukan JKN", f"{n_girn}/1 latihan", min(n_girn * 100.0, 100.0), "1 / JKN", "-", n_girn >= 1, "JKN", False)

    # BIDANG 2: DOKUMENTASI & PELAPORAN KEJADIAN
    drm_cnt = int(bool(st.session_state.get("ps26_2_1_drm_feb", True))) + int(bool(st.session_state.get("ps26_2_1_drm_jul", True)))
    _add_ind("2.1", "Bidang 2: Dokumentasi & Pelaporan", "Kemaskini data DRM 2 kali setahun (Feb & Julai)", "Input PKD", f"{drm_cnt}/2 sesi", (drm_cnt / 2.0) * 100.0, "100% (2/2)", "100% (2/2)", drm_cnt >= 2, "PKD / JKN", True)

    num_30 = int(lap_meta.get("patuh_30d_num", 0))
    den_30 = int(lap_meta.get("tamat_den", 0))
    pct_30 = float(lap_meta.get("pct_30d", 100.0)) if den_30 > 0 else 100.0
    _add_ind("2.2", "Bidang 2: Dokumentasi & Pelaporan", "Laporan Akhir Wabak dihantar ke CPRC KKM ≤ 30 hari dari Tamat", "Automatik (Excel)", f"{num_30}/{den_30} wabak", pct_30, "95.0%", "85.0%", (den_30 == 0 or pct_30 >= 95.0), "PKD", True)

    myhdw_ok = bool(st.session_state.get("ps26_2_3_myhdw", True))
    _add_ind("2.3", "Bidang 2: Dokumentasi & Pelaporan", "Kemaskini Risk & Resource Mapping di MyHDW tahun semasa", "Input PKD", "1/1 selesai" if myhdw_ok else "0/1 belum", 100.0 if myhdw_ok else 0.0, "100%", "100%", myhdw_ok, "PKD / JKN", True)

    ev_t = int(st.session_state.get("ps26_2_4_ev_tot", 4))
    ev_ok = min(int(st.session_state.get("ps26_2_4_ev_24h", 4)), ev_t)
    ev_pct = (ev_ok / ev_t) * 100.0 if ev_t > 0 else 100.0
    _add_ind("2.4", "Bidang 2: Dokumentasi & Pelaporan", "Kejadian berkaitan kesihatan dilapor ≤ 24 jam (Google Form)", "Input PKD", f"{ev_ok}/{ev_t} kejadian", ev_pct, "100%", "-", ev_pct >= 100.0, "PKD / JKN", True)

    if st.session_state.get("ps26_show_jkn_ref", False):
        n_edoce = int(st.session_state.get("ps26_2_5_edoce_jkn", 1))
        _add_ind("2.5", "Bidang 2: Dokumentasi & Pelaporan", "[Rujukan JKN] Taklimat sistem pelaporan wabak (Google Form/eDOCE)", "Rujukan JKN", f"{n_edoce}/1 taklimat", min(n_edoce * 100.0, 100.0), "1 / JKN", "-", n_edoce >= 1, "JKN", False)

    # BIDANG 3: SURVELAN PENYAKIT
    ili_s = int(st.session_state.get("ps26_3_1_ili_sent", 0))
    ili_e = max(int(st.session_state.get("ps26_3_1_ili_exp", 15)), 1)
    ili_p = min((ili_s / ili_e) * 100.0, 100.0)
    _add_ind("3.1", "Bidang 3: Survelan Penyakit", "Klinik Sentinel ILI menghantar 15 sampel ILI setiap minggu", "Automatik (Reten Sentinel)" if sent_meta.get("has_lab") else "Log Sentinel", f"{ili_s}/{ili_e} sampel", ili_p, "90.0%", "80.0%", ili_p >= 90.0, "PKD / JKN", True)
    ili_aud_n = int(st.session_state.get("ps26_3_2a_ili_aud_n", 1))
    ili_aud_sk = float(st.session_state.get("ps26_3_2a_ili_aud_skor", 90.0))
    _add_ind("3.2a", "Bidang 3: Survelan Penyakit", "Audit Survelan ILI dijalankan di KK Sentinel oleh PKD (≥1/PKD)", "Audit PKD", f"{ili_aud_n}/1 audit ({ili_aud_sk:.0f}%)", ili_aud_sk if ili_aud_n >= 1 else 0.0, "1/PKD (100%)", "≥70.0%", (ili_aud_n >= 1 and ili_aud_sk >= 70.0), "PKD / JKN", True)

    ili_tak = int(st.session_state.get("ps26_3_2b_ili_taklimat", 1))
    _add_ind("3.2b", "Bidang 3: Survelan Penyakit", "Taklimat pengukuhan Survelan ILI peringkat KK & PKD", "Input PKD", f"{ili_tak}/1 taklimat", min(ili_tak * 100.0, 100.0), "1 / PKD", "1 / PKD", ili_tak >= 1, "PKD / JKN", True)

    if st.session_state.get("ps26_show_jkn_ref", False):
        n_sari = int(st.session_state.get("ps26_3_2c_sari_pktt", 1))
        _add_ind("3.2c", "Bidang 3: Survelan Penyakit", "[Rujukan PKTT/JKN] Audit SARI di Hospital Sentinel (HKL & HTA)", "Rujukan PKTT/JKN", f"{n_sari}/1 audit", min(n_sari * 100.0, 100.0), "1 / PKTT & JKN", "1 / PKTT", n_sari >= 1, "PKTT / JKN", False)
        eld_pct = float(st.session_state.get("ps26_3_3_elderly_vax_pct", 90.0))
        _add_ind("3.3", "Bidang 3: Survelan Penyakit", "[Rujukan JKN] % Institusi warga emas divaksin tiada wabak influenza", "Rujukan JKN", f"{eld_pct:.1f}%", eld_pct, "≥85.0%", "≥85.0%", eld_pct >= 85.0, "JKN", False)

    resp_pct = (n_resp_ok / n_resp_total) * 100.0 if n_resp_total > 0 else 100.0
    _add_ind("3.4", "Bidang 3: Survelan Penyakit", f"Wabak Jangkitan Respiratori terkawal ≤ 2× inkubasi (≤{ip_cutoff_days}h)", "Automatik (Excel)", f"{n_resp_ok}/{n_resp_total} wabak", resp_pct, "90.0%", "90.0%", (n_resp_total == 0 or resp_pct >= 90.0), "PKD", True)

    sent_early = min(int(st.session_state.get("ps26_3_5_sent_early", 0)), max(n_resp_total, 0))
    sent_e_pct = (sent_early / n_resp_total) * 100.0 if n_resp_total > 0 else 100.0
    _add_ind("3.5", "Bidang 3: Survelan Penyakit", "Kluster ILI/SARI dikesan awal melalui Sentinel Surveillance", "Hibrid (Excel+PKD)", f"{sent_early}/{n_resp_total} kluster", sent_e_pct, "80.0%", "80.0%", (n_resp_total == 0 or sent_e_pct >= 80.0), "PKD", True)

    rm_t = int(st.session_state.get("ps26_3_6_rumor_tot", 3))
    rm_ok = min(int(st.session_state.get("ps26_3_6_rumor_act", 3)), rm_t)
    rm_pct = (rm_ok / rm_t) * 100.0 if rm_t > 0 else 100.0
    _add_ind("3.6", "Bidang 3: Survelan Penyakit", "Semua rumor disahkan diambil tindakan kesihatan awam serta-merta", "Input PKD", f"{rm_ok}/{rm_t} rumor", rm_pct, "100%", "100%", rm_pct >= 100.0, "PKD / JKN", True)

    # BIDANG 4: PERATURAN KESIHATAN ANTARABANGSA (IHR) & KESIHATAN PENGEMBARAAN
    bl_t = int(st.session_state.get("ps26_4_1a_bless_tot", 70))
    bl_ok = min(int(st.session_state.get("ps26_4_1a_bless_24h", 70)), bl_t)
    bl_pct = (bl_ok / bl_t) * 100.0 if bl_t > 0 else 100.0
    _add_ind("4.1a", "Bidang 4: IHR & Pengembaraan", "Permohonan BLESS (mayat/tisu/organisma) diproses ≤ 24 jam", "Sistem BLESS", f"{bl_ok}/{bl_t} permit", bl_pct, "100%", "100%", bl_pct >= 100.0, "PKD / JKN", True)

    bl_m_d = max(int(st.session_state.get("ps26_4_1b_bless_mth_due", 11)), 1)
    bl_m_s = min(int(st.session_state.get("ps26_4_1b_bless_mth_sent", 11)), bl_m_d)
    bl_m_pct = (bl_m_s / bl_m_d) * 100.0
    _add_ind("4.1b", "Bidang 4: IHR & Pengembaraan", "Laporan bulanan BLESS dihantar ≤ 10hb setiap bulan (12/tahun)", "Log BLESS", f"{bl_m_s}/{bl_m_d} bulan", bl_m_pct, "100% (12/thn)", "12 laporan/thn", bl_m_s >= bl_m_d, "PKD", True)

    pv_nt = int(st.session_state.get("ps26_4_2_pvdk_new_tot", 0))
    pv_nok = min(int(st.session_state.get("ps26_4_2_pvdk_new_25d", 0)), pv_nt)
    pv_npct = (pv_nok / pv_nt) * 100.0 if pv_nt > 0 else 100.0
    _add_ind("4.2", "Bidang 4: IHR & Pengembaraan", "Lawatan penilaian permohonan baharu PVDK ≤ 25 hari", "Audit PVDK", f"{pv_nok}/{pv_nt} permohonan" if pv_nt > 0 else "Tiada permohonan (Patuh)", pv_npct, "90.0%", "100%", (pv_nt == 0 or pv_npct >= 90.0), "PKD / JKN", True)

    pv_2t = int(st.session_state.get("ps26_4_3a_pvdk_2yr_due", 2))
    pv_2d = min(int(st.session_state.get("ps26_4_3a_pvdk_2yr_done", 2)), pv_2t)
    pv_2pct = (pv_2d / pv_2t) * 100.0 if pv_2t > 0 else 100.0
    _add_ind("4.3a", "Bidang 4: IHR & Pengembaraan", "Penyeliaan fasiliti PVDK diiktiraf (jadual setiap 2 tahun)", "Audit PVDK", f"{pv_2d}/{pv_2t} fasiliti", pv_2pct, "100%", "100%", pv_2pct >= 100.0, "PKD / JKN", True)

    pv_pt = int(st.session_state.get("ps26_4_3b_pvdk_prob_tot", 0))
    pv_pd = min(int(st.session_state.get("ps26_4_3b_pvdk_prob_done", 0)), pv_pt)
    pv_ppct = (pv_pd / pv_pt) * 100.0 if pv_pt > 0 else 100.0
    _add_ind("4.3b", "Bidang 4: IHR & Pengembaraan", "Penyeliaan tahunan fasiliti PVDK bermasalah", "Audit PVDK", f"{pv_pd}/{pv_pt} fasiliti" if pv_pt > 0 else "Tiada bermasalah (Patuh)", pv_ppct, "100%", "100%", pv_ppct >= 100.0, "PKD / JKN", True)

    fom_d = max(int(st.session_state.get("ps26_4_4_fom_biweek_due", 26)), 1)
    fom_s = min(int(st.session_state.get("ps26_4_4_fom_biweek_sent", 20)), fom_d)
    fom_pct = (fom_s / fom_d) * 100.0
    _add_ind("4.4", "Bidang 4: IHR & Pengembaraan", "Linelisting dwimingguan klinik gagal notifikasi FOMEMA ke Bilik Gerakan", "ENOTIS + Log PKD", f"{fom_s}/{fom_d} penghantaran", fom_pct, "80.0% (/26)", "-", fom_pct >= 80.0, "PKD / JKN", True)

    df_sc_all = pd.DataFrame(sc_rows)
    df_sc_pkd = df_sc_all[df_sc_all["_is_pkd"]].copy()

    n_pkd_tot = len(df_sc_pkd)
    n_pkd_met = int((df_sc_pkd["Status POA"] == "TERCAPAI").sum())
    pct_pkd_overall = (n_pkd_met / max(n_pkd_tot, 1)) * 100.0

    # --- 4 KAD RINGKASAN PENCAPAIAN MENGIKUT 4 BIDANG UTAMA ---
    b1_df = df_sc_pkd[df_sc_pkd["Bidang Utama"].str.startswith("Bidang 1")]
    b2_df = df_sc_pkd[df_sc_pkd["Bidang Utama"].str.startswith("Bidang 2")]
    b3_df = df_sc_pkd[df_sc_pkd["Bidang Utama"].str.startswith("Bidang 3")]
    b4_df = df_sc_pkd[df_sc_pkd["Bidang Utama"].str.startswith("Bidang 4")]

    sk1, sk2, sk3, sk4 = st.columns(4)
    for col_w, b_sub, b_lbl, b_desc in [
        (sk1, b1_df, "Bidang 1: BWKK & Bilik Gerakan", "Latihan gerak balas RAT/RRT/MAT & skor audit silang Bilik Gerakan Daerah ≥80%."),
        (sk2, b2_df, "Bidang 2: Dokumentasi & Wabak", "Kemaskini DRM (Feb & Jul), Laporan Akhir ≤30h Tamat, MyHDW & Kejadian ≤24j."),
        (sk3, b3_df, "Bidang 3: Survelan Penyakit", "Sampel Sentinel ILI 15/minggu, Audit/Taklimat ILI, Wabak Respiratori ≤2×IP & Rumor."),
        (sk4, b4_df, "Bidang 4: IHR, BLESS, PVDK & FOMEMA", "Permit BLESS ≤24j, Laporan Bulanan ≤10hb, Penyeliaan PVDK & Linelisting FOMEMA."),
    ]:
        m_cnt = int((b_sub["Status POA"] == "TERCAPAI").sum())
        t_cnt = len(b_sub)
        p_b = (m_cnt / max(t_cnt, 1)) * 100.0
        with col_w:
            st.markdown(
                build_glass_kpi_html(
                    b_lbl,
                    f"{m_cnt}/{t_cnt}",
                    f"Kadar Pencapaian: <b>{p_b:.0f}%</b>",
                    f"🛡️ {b_lbl}",
                    b_desc,
                    "(Bil. Indikator PKD Tercapai ÷ Jumlah Indikator Bidang) × 100%",
                    f"<b>{m_cnt} daripada {t_cnt}</b> indikator PKD mencapai sasaran POA 2026.",
                    accent_color="#059669" if m_cnt == t_cnt else "#dc2626",
                ),
                unsafe_allow_html=True,
            )

    disp_cols_sc = [
        "Kod", "Bidang Utama", "Indikator POA Survelan 2026", "Sumber Data",
        "Kiraan (Num/Den)", "Pencapaian (%)", "Sasaran PKD/JKN", "Sasaran KKM", "T/Jawab", "Status POA",
    ]
    sc_badges = {
        "Status POA": {
            "TERCAPAI": ("#dcfce7", "#166534"),
            "TIDAK TERCAPAI": ("#fee2e2", "#991b1b"),
        }
    }

    fig_ps = go.Figure()
    fig_ps.add_trace(go.Bar(
        x=df_sc_all["Kod"],
        y=df_sc_all["Pencapaian (%)"],
        name="Pencapaian Semasa (%)",
        marker_color=["#10b981" if s == "TERCAPAI" else "#ef4444" for s in df_sc_all["Status POA"]],
        text=df_sc_all["Pencapaian (%)"].apply(lambda v: f"{v:.0f}%"),
        textposition="outside",
        hovertext=df_sc_all["Indikator POA Survelan 2026"],
    ))
    fig_ps.update_yaxes(range=[0, 115], title="Pencapaian (%)")
    fig_ps.update_xaxes(title="Kod Indikator POA Cawangan Survelan 2026")
    fig_ps.update_layout(
        height=310,
        margin=dict(t=18, b=10, l=10, r=10),
        paper_bgcolor="rgba(255,255,255,0.75)",
        plot_bgcolor="rgba(255,255,255,0.55)",
    )
    st.plotly_chart(fig_ps, use_container_width=True, key="ps26_master_bar_chart")

    st.markdown(
        build_ai_hover_card_html(
            "ps26_master_tbl_card",
            f"📋 Jadual Induk Pencapaian POA Cawangan Survelan 2026 — PKD Tercapai: {n_pkd_met}/{n_pkd_tot} ({pct_pkd_overall:.1f}%)",
            df_to_styled_html_table(df_sc_all[disp_cols_sc], badge_cols=sc_badges),
            "📋 Kad Skor Penuh 4 Bidang Utama POA Cawangan Survelan 2026",
            "Menyatukan indikator automatik daripada buku kerja Wabak/ENOTIS bersama indikator operasi PKD (Sentinel ILI, BLESS, DRM, MyHDW, PVDK, Rumor & BWKK).",
            "Status POA dinilai mengikut Sasaran PKD/JKN pada Pelan Tindakan 2026 JKWPKL&P",
            f"<b>Pencapaian Keseluruhan PK Cheras:</b> <b>{n_pkd_met}/{n_pkd_tot} indikator ({pct_pkd_overall:.1f}%)</b> mencapai sasaran.",
        ),
        unsafe_allow_html=True,
    )

    dl_sc1, dl_sc2 = st.columns([1.6, 1.0])
    with dl_sc1:
        st.download_button(
            "📥 Muat Turun Laporan Lengkap POA Cawangan Survelan 2026 (.CSV Rasmi)",
            data=df_to_excel_safe_csv_bytes(df_sc_all[disp_cols_sc]),
            file_name=f"Laporan_Lengkap_POA_Cawangan_Survelan_PKC_{curr_yr}.csv",
            mime="text/csv",
            key="dl_ps26_master_csv",
            use_container_width=True,
        )
    with dl_sc2:
        if st.button("🖨️ Cetak Kad Skor POA Survelan (PDF)", key="btn_print_ps26_pdf", use_container_width=True):
            components.html("<script>window.parent.print();</script>", height=0)

    # --- AUDIT AUTOMATIK & EKSPORT LINELISTING DWIMINGGUAN KLINIK SARINGAN FOMEMA (INDIKATOR 4.4) ---
    with st.expander("🏥 Perincian Automatik Indikator 4.4: Audit Klinik Saringan FOMEMA & Muat Turun Linelisting Dwimingguan (ENOTIS)", expanded=False):
        df_fom_fac, df_fom_det, fom_meta = compute_fomema_clinic_audit(df_all_cases, curr_yr, privacy_on=privacy_on)
        if fom_meta["total_fomema"] > 0:
            st.caption(
                f"Dikesan secara automatik daripada fail ENOTIS (`FOMEMA = Ada`): **{fom_meta['total_fomema']} kes saringan FOMEMA** "
                f"melibatkan **{fom_meta['n_clinics']} klinik/fasiliti** (**{fom_meta['late_24h']} kes lewat >24 jam**, **{fom_meta['late_7d']} kes lewat >7 hari**). "
                f"Rekod penghantaran dwimingguan ke Bilik Gerakan semasa: **{fom_s}/{fom_d} ({fom_pct:.1f}%)** [Sasaran JKN: ≥80%]."
            )
            fc_a, fc_b = st.columns([1.0, 1.35])
            with fc_a:
                st.dataframe(df_fom_fac, use_container_width=True, hide_index=True, height=230)
            with fc_b:
                st.dataframe(df_fom_det, use_container_width=True, hide_index=True, height=230)
            st.download_button(
                "📥 Muat Turun Linelisting Dwimingguan Klinik Saringan FOMEMA (.CSV Bilik Gerakan)",
                data=df_to_excel_safe_csv_bytes(df_fom_det),
                file_name=f"Linelisting_FOMEMA_Bilik_Gerakan_{curr_yr}.csv",
                mime="text/csv",
                key="dl_fomema_poa_csv",
                use_container_width=True,
            )
        else:
            st.info("Tiada rekod bertanda `FOMEMA = Ada` ditemui dalam fail ENOTIS semasa.")


def extract_premise_or_locality(lok_val, addr_val, work_val=""):
    lok_s = str(lok_val or "").strip()
    if lok_s and lok_s.upper() not in {"NAN", "TIADA", "CHERAS", "WP KUALA LUMPUR", "WILAYAH PERSEKUTUAN"}:
        return clean_locality_display(lok_s)
    work_s = str(work_val or "").strip()
    if work_s and work_s.upper() not in {"NAN", "TIADA", "-"} and any(
        k in work_s.upper() for k in ["SEKOLAH", "SK ", "SMK", "SJK", "TASKA", "TADIKA", "KOLEJ", "UNIVERSITI", "ASRAMA"]
    ):
        return clean_locality_display(work_s.split(",")[0])
    addr_s = re.sub(r"\s+", " ", str(addr_val or "").strip().upper())
    if not addr_s or addr_s == "NAN":
        return "TIADA LOKALITI"
    m_bldg = re.search(
        r"\b((?:PPR|PANGSAPURI|FLAT|APARTMENT|KONDO|CONDO|RESIDENSI|RESIDENCE|TAMAN|TMN|KAMPUNG|KG\.?|BANDAR|DESA|SEKOLAH|TASKA|TADIKA)\s+[A-Z0-9\s@/\.\-]{3,38})",
        addr_s,
    )
    if m_bldg:
        cand = re.split(r",|\b(?:5\d{4}|KUALA LUMPUR|WPKL)\b", m_bldg.group(1))[0].strip(" ,.-")
        if len(cand) >= 4:
            return clean_locality_display(cand)
    parts = [p.strip() for p in addr_s.split(",") if len(p.strip()) >= 4]
    if len(parts) >= 2:
        return clean_locality_display(parts[1])
    return clean_locality_display(addr_s[:45])


def standardize_enotis_df(df_raw, source_tag="ENOTIS"):
    df = df_raw.copy()
    df.columns = [str(c).strip() for c in df.columns]

    if "Diagnosis" not in df.columns and "DIAGNOSIS" not in [c.upper() for c in df.columns]:
        _dummy = pd.DataFrame({
            "Notifikasi no": ["0"],
            "Diagnosis": ["HFMD"],
            "Sub Diagnosis": [""],
            "Tkh Input Notifikasi": [pd.Timestamp("2026-01-01")],
            "Tkh Notifikasi": [pd.Timestamp("2026-01-01")],
            "Tarikh Diagnosis": [pd.Timestamp("2026-01-01")],
            "Tarikh Onset": [pd.Timestamp("2026-01-01")],
            "Tkh Daftar": [pd.Timestamp("2026-01-01")],
        })
        return standardize_enotis_df(_dummy, source_tag=source_tag).iloc[0:0].copy()

    n_rows = len(df)
    notif_col = "Notifikasi no" if "Notifikasi no" in df.columns else ("Notifikasi No" if "Notifikasi No" in df.columns else None)
    notif_id = df[notif_col].astype(str).str.strip().str.replace(".0", "", regex=False) if notif_col else pd.Series([f"EN-{i}" for i in range(n_rows)])

    diag_s = df["Diagnosis"] if "Diagnosis" in df.columns else pd.Series([""] * n_rows)
    subdiag_s = df["Sub Diagnosis"] if "Sub Diagnosis" in df.columns else pd.Series([""] * n_rows)
    mapped = [normalize_disease_and_subunit(d, sd) for d, sd in zip(diag_s, subdiag_s)]

    tkh_input = parse_mixed_date_series(df["Tkh Input Notifikasi"]) if "Tkh Input Notifikasi" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_notif = parse_mixed_date_series(df["Tkh Notifikasi"]) if "Tkh Notifikasi" in df.columns else tkh_input
    tkh_diag = parse_mixed_date_series(df["Tarikh Diagnosis"]) if "Tarikh Diagnosis" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_onset = parse_mixed_date_series(df["Tarikh Onset"]) if "Tarikh Onset" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_daf_kes = parse_mixed_date_series(df["Tkh Daftar"]) if "Tkh Daftar" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_daf_not = parse_mixed_date_series(df["Tkh Daftar Notifikasi"]) if "Tkh Daftar Notifikasi" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_batal = parse_mixed_date_series(df["Tarikh Batal"]).dt.normalize() if "Tarikh Batal" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_klas = parse_mixed_date_series(df["Tarikh Klasifikasi"]).dt.normalize() if "Tarikh Klasifikasi" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_lab1_res = parse_mixed_date_series(df["Lab Test Tkh Keputusan Pertama"]) if "Lab Test Tkh Keputusan Pertama" in df.columns else pd.Series([pd.NaT] * n_rows)
    tkh_lab1_smp = parse_mixed_date_series(df["Lab Test Tkh Sample Diambil Pertama"]) if "Lab Test Tkh Sample Diambil Pertama" in df.columns else pd.Series([pd.NaT] * n_rows)

    status_norm = [normalize_case_status(v) for v in (df["Notifikasi Status"] if "Notifikasi Status" in df.columns else ["DAFTAR NOTIFIKASI"] * n_rows)]

    # Tarikh tindakan muktamad (Daftar Kes atau Abai) dan tarikh tindakan awal (termasuk Daftar Notifikasi)
    tkh_final_act = tkh_daf_kes.fillna(tkh_batal).fillna(tkh_klas)
    tkh_first_act = pd.concat([tkh_daf_not, tkh_daf_kes, tkh_batal, tkh_klas], axis=1).min(axis=1)

    me_in = pd.to_numeric(df.get("Epid Minggu (Tkh Input Notifikasi)", pd.Series([np.nan] * n_rows)), errors="coerce")
    yr_in = pd.to_numeric(df.get("Epid Tahun (Tkh Input Notifikasi)", pd.Series([np.nan] * n_rows)), errors="coerce")
    me_daf = pd.to_numeric(df.get("Epid Minggu (Tkh Daftar)", pd.Series([np.nan] * n_rows)), errors="coerce")
    yr_daf = pd.to_numeric(df.get("Epid Tahun (Tkh Daftar)", pd.Series([np.nan] * n_rows)), errors="coerce")
    me_ons = pd.to_numeric(df.get("Epid Minggu (Tkh Onset)", pd.Series([np.nan] * n_rows)), errors="coerce")

    ref_dt = tkh_input.fillna(tkh_notif).fillna(tkh_daf_kes)
    yr_final = yr_in.fillna(yr_daf).fillna(ref_dt.dt.year)
    me_final = me_in.fillna(me_daf).fillna(ref_dt.dt.isocalendar().week.astype(float))

    addr_raw = df["Alamat semasa/kejadian"].fillna("").astype(str).str.strip() if "Alamat semasa/kejadian" in df.columns else pd.Series([""] * n_rows)
    if "Poskod" in df.columns:
        pos_str = df["Poskod"].fillna("").astype(str).str.replace(r"\.0$", "", regex=True).str.strip()
        addr_col = pd.Series(
            [f"{a} {p}".strip() if (p and p not in a) else a for a, p in zip(addr_raw, pos_str)],
            index=df.index,
        )
    else:
        addr_col = addr_raw
    lok_col = df["Lokaliti"] if "Lokaliti" in df.columns else pd.Series([""] * n_rows)
    work_col = df["Alamat Pekerjaan/Institusi/dll"] if "Alamat Pekerjaan/Institusi/dll" in df.columns else pd.Series([""] * n_rows)
    lok_clean = [extract_premise_or_locality(l, a, w) for l, a, w in zip(lok_col, addr_col, work_col)]

    fac_col = df["Kemudahan Kesihatan"] if "Kemudahan Kesihatan" in df.columns else pd.Series(["TIDAK DINYATAKAN"] * n_rows)
    jfac_col = df["Jenis (Kemudahan Kesihatan)"] if "Jenis (Kemudahan Kesihatan)" in df.columns else pd.Series([""] * n_rows)
    sektor_col = [classify_facility_sector(j, f) for j, f in zip(jfac_col, fac_col)]

    klas_kej = df["Klasifikasi Kejadian"].fillna("Single/Sporadic").astype(str) if "Klasifikasi Kejadian" in df.columns else pd.Series(["Single/Sporadic"] * n_rows)
    jenis_kes = ["Wabak" if ("WABAK" in k.upper() or "KLUSTER" in k.upper()) else "Sporadik" for k in klas_kej]

    out = pd.DataFrame({
        "Record_ID": notif_id,
        "Sumber_Fail": source_tag,
        "Saluran_Notifikasi": df["Cara Notifikasi"].fillna("E-NOTIS").astype(str) if "Cara Notifikasi" in df.columns else "E-NOTIS",
        "Penyakit": [m[0] for m in mapped],
        "Sub_Diagnosis": subdiag_s.fillna("-").astype(str).str.strip(),
        "Sub_Unit": [m[1] for m in mapped],
        "SLA_Jam": [m[2] for m in mapped],
        "IP_Wabak_Hari": [m[3] for m in mapped],
        "High_Priority": [m[4] for m in mapped],
        "Status_Kes": status_norm,
        "Jenis_Kes": jenis_kes,
        "Tkh_Input": tkh_input.fillna(tkh_notif),
        "Tkh_Notifikasi": tkh_notif.fillna(tkh_input),
        "Tkh_Diagnosis": tkh_diag,
        "Tkh_Onset": tkh_onset,
        "Tkh_Daftar_Notif": tkh_daf_not,
        "Tkh_Daftar_Kes": tkh_daf_kes,
        "Tkh_Tindakan_Awal": tkh_first_act,
        "Tkh_Tindakan_Akhir": tkh_final_act,
        "Tkh_Sampel_1": tkh_lab1_smp,
        "Tkh_Keputusan_1": tkh_lab1_res,
        "Ujian_Makmal_1": df["Lab Test Pertama"].fillna("-").astype(str).str.strip() if "Lab Test Pertama" in df.columns else "-",
        "Keputusan_Makmal_1": df["Lab Test Status Pertama"].fillna("-").astype(str).str.strip() if "Lab Test Status Pertama" in df.columns else "-",
        "Ujian_Makmal_2": df["Lab Test Kedua"].fillna("-").astype(str).str.strip() if "Lab Test Kedua" in df.columns else "-",
        "Keputusan_Makmal_2": df["Lab Test Status Kedua"].fillna("-").astype(str).str.strip() if "Lab Test Status Kedua" in df.columns else "-",
        "Epid_Tahun": yr_final,
        "Epid_Minggu": me_final,
        "Epid_Minggu_Daftar": me_daf.fillna(me_final),
        "Epid_Minggu_Onset": me_ons,
        "Nama_Pesakit": df["Nama Pesakit"].fillna("").astype(str).str.strip() if "Nama Pesakit" in df.columns else "",
        "No_KP": df["No Pengenalan/No Dokumen Perjalanan Pesakit"].fillna("").astype(str).str.strip() if "No Pengenalan/No Dokumen Perjalanan Pesakit" in df.columns else "",
        "Umur": pd.to_numeric(df["Umur (Tahun)"], errors="coerce") if "Umur (Tahun)" in df.columns else np.nan,
        "Jantina": df["Jantina"].fillna("-").astype(str).str.strip() if "Jantina" in df.columns else "-",
        "Kewarganegaraan": df["Status Kewarganegaraan"].fillna("-").astype(str).str.strip() if "Status Kewarganegaraan" in df.columns else "-",
        "Status_Pesakit": df["Status Pesakit"].fillna("Hidup").astype(str).str.strip() if "Status Pesakit" in df.columns else "Hidup",
        "Alamat": addr_col.fillna("-").astype(str).str.strip(),
        "Lokaliti": lok_clean,
        "Parlimen": df["Mukim/Zon"].fillna("-").astype(str).str.strip() if "Mukim/Zon" in df.columns else "-",
        "Institusi_Kerja": work_col.fillna("-").astype(str).str.strip(),
        "Fasiliti_Pemberitahu": fac_col.fillna("TIDAK DINYATAKAN").astype(str).str.strip(),
        "Jenis_Fasiliti": jfac_col.fillna("-").astype(str).str.strip(),
        "Sektor_Fasiliti": sektor_col,
        "Pegawai_Penyiasat": df["Disemak Oleh"].fillna(df.get("Diubah Oleh", "-")).fillna("-").astype(str).str.strip() if "Disemak Oleh" in df.columns else "-",
        "Lat": pd.to_numeric(df["Latitude (WGS)"], errors="coerce") if "Latitude (WGS)" in df.columns else np.nan,
        "Lng": pd.to_numeric(df["Longitude (WGS)"], errors="coerce") if "Longitude (WGS)" in df.columns else np.nan,
        "FOMEMA_Kes": df["FOMEMA"].fillna("TIADA").astype(str).str.strip().str.upper() if "FOMEMA" in df.columns else "TIADA",
        "Sebab_Abai": df["Sebab-sebab Batal/Abai"].fillna("-").astype(str).str.strip() if "Sebab-sebab Batal/Abai" in df.columns else "-",
        "Komen_Siasatan": df["Komen"].fillna("").astype(str).str.strip() if "Komen" in df.columns else "",
    })
    return out


def parse_local_cdc_workbook(raw_bytes, source_name="Local_CDC"):
    xls = pd.ExcelFile(io.BytesIO(raw_bytes))
    sheets = xls.sheet_names
    local_cases_list = []

    subunit_sheet_specs = [
        ("SURVELAN", 1, "SURVELAN"),
        ("FWBD", 1, "FWBD"),
        ("ZOONOSIS", 0, "HFMD & ZOONOSIS"),
        ("VPD", 1, "VPD"),
    ]

    for sh_name, skip_n, default_su in subunit_sheet_specs:
        if sh_name not in sheets:
            continue
        df_s = pd.read_excel(xls, sheet_name=sh_name, skiprows=skip_n)
        seen_cols = {}
        dedup_cols = []
        for c in df_s.columns:
            base_c = re.sub(r"\s+", " ", str(c).strip().upper())
            if base_c not in seen_cols:
                seen_cols[base_c] = 0
                dedup_cols.append(base_c)
            else:
                seen_cols[base_c] += 1
                dedup_cols.append(f"{base_c}.{seen_cols[base_c]}")
        df_s.columns = dedup_cols

        diag_col = next((c for c in df_s.columns if c in {"DIAGNOSA", "JENIS KES", "JENIS PENYAKIT"}), None)
        name_col = next((c for c in df_s.columns if "NAMA KES" in c), None)
        if not diag_col or not name_col:
            continue

        df_s = df_s.dropna(subset=[diag_col, name_col], how="all").copy()
        df_s = df_s[df_s[diag_col].astype(str).str.strip().str.upper() != diag_col].copy()
        if df_s.empty:
            continue

        n_r = len(df_s)
        st_col = next((c for c in df_s.columns if c in {"STATUS TINDAKAN", "STATUS NOTIFIKASI", "STATUS KES"}), None)
        vital_col = "STATUS KES.1" if "STATUS KES.1" in df_s.columns else (
            "STATUS KES" if ("STATUS KES" in df_s.columns and st_col != "STATUS KES") else None
        )
        ic_col = next((c for c in df_s.columns if "KAD PENGENALAN" in c), None)
        addr_col = next((c for c in df_s.columns if c == "ALAMAT"), None)
        premis_col = next((c for c in df_s.columns if "NAMA PREMIS" in c), None)
        lok_col = next((c for c in df_s.columns if c == "LOKALITI"), None)
        work_col = next((c for c in df_s.columns if "INSTITUSI" in c or "PEKERJAAN" in c or "PERKERJAAN" in c), None)
        io_col = next((c for c in df_s.columns if "PEGAWAI PENYIASAT" in c), None)
        sumber_col = next((c for c in df_s.columns if "SUMBER NOTIFIKASI" in c), None)
        kat_col = next((c for c in df_s.columns if c in {"KATEGORI KES", "KLASIFIKASI KES"}), None)
        fac_col = (
            next((c for c in df_s.columns if "MAKLUMAT KEMUDAHAN KESIHATAN" in c), None)
            or next((c for c in df_s.columns if "MAKLUMAT PEMBERITAHU" in c), None)
        )
        jfac_col = next((c for c in df_s.columns if "JENIS KEMUDAHAN KESIHATAN" in c), None)
        t_in_col = next((c for c in df_s.columns if "TARIKH INPUT" in c), None)
        t_rec_col = next((c for c in df_s.columns if "TARIKH TERIMA" in c), None)
        t_diag_col = next((c for c in df_s.columns if "TARIKH DIAGNOSA" in c), None)
        t_act_col = next((c for c in df_s.columns if "TARIKH TINDAKAN" in c), None)
        t_ons_col = next((c for c in df_s.columns if "TARIKH ONSET" in c), None)
        t_res_col = next((c for c in df_s.columns if "TARIKH KEPUTUSAN" in c), None)
        u_mak_col = next((c for c in df_s.columns if "JENIS UJIAN MAKMAL" in c), None)
        k_mak_col = next((c for c in df_s.columns if c == "KEPUTUSAN"), None)

        mapped = [normalize_disease_and_subunit(d, "", default_su) for d in df_s[diag_col]]
        me_hint = extract_valid_me_series(df_s["ME"]) if "ME" in df_s.columns else pd.Series([np.nan] * n_r, index=df_s.index)
        me_daf_hint = extract_valid_me_series(df_s["ME DAFTAR KES"]).fillna(me_hint) if "ME DAFTAR KES" in df_s.columns else me_hint

        tkh_in_raw = parse_mixed_date_series(df_s[t_in_col]) if t_in_col else pd.Series([pd.NaT] * n_r, index=df_s.index)
        tkh_rc_raw = parse_mixed_date_series(df_s[t_rec_col]) if t_rec_col else pd.Series([pd.NaT] * n_r, index=df_s.index)
        tkh_in = harmonize_date_with_me(tkh_in_raw.fillna(tkh_rc_raw), me_hint)
        tkh_dg = harmonize_date_with_me(parse_mixed_date_series(df_s[t_diag_col]), me_hint) if t_diag_col else pd.Series([pd.NaT] * n_r, index=df_s.index)
        tkh_ac = harmonize_date_with_me(parse_mixed_date_series(df_s[t_act_col]), me_daf_hint) if t_act_col else pd.Series([pd.NaT] * n_r, index=df_s.index)
        tkh_in, tkh_ac = reconcile_input_and_action_dates(tkh_in, tkh_ac)
        tkh_on = harmonize_date_with_me(parse_mixed_date_series(df_s[t_ons_col]), me_hint) if t_ons_col else pd.Series([pd.NaT] * n_r, index=df_s.index)
        tkh_rs = harmonize_date_with_me(parse_mixed_date_series(df_s[t_res_col]), me_daf_hint) if t_res_col else pd.Series([pd.NaT] * n_r, index=df_s.index)

        me_num = me_hint.fillna(tkh_in.dt.isocalendar().week.astype(float))
        me_daf_num = me_daf_hint.fillna(me_num)
        yr_num = tkh_in.fillna(tkh_ac).fillna(tkh_on).dt.year.fillna(2026)

        st_vals = [normalize_case_status(v) for v in (df_s[st_col] if st_col else ["DAFTAR KES"] * n_r)]
        kat_vals = df_s[kat_col].fillna("SPORADIK").astype(str) if kat_col else pd.Series(["SPORADIK"] * n_r, index=df_s.index)
        j_kes = ["Wabak" if ("WABAK" in str(k).upper() or "KLUSTER" in str(k).upper()) else "Sporadik" for k in kat_vals]

        lok_src = df_s[premis_col] if premis_col else (df_s[lok_col] if lok_col else pd.Series([""] * n_r, index=df_s.index))
        addr_s = df_s[addr_col].fillna("-") if addr_col else pd.Series(["-"] * n_r, index=df_s.index)
        work_s = df_s[work_col].fillna("-") if work_col else pd.Series(["-"] * n_r, index=df_s.index)
        lok_clean = [extract_premise_or_locality(l, a, w) for l, a, w in zip(lok_src, addr_s, work_s)]

        fac_s = df_s[fac_col].fillna("TIDAK DINYATAKAN").astype(str).str.strip() if fac_col else pd.Series(["TIDAK DINYATAKAN"] * n_r, index=df_s.index)
        jfac_s = df_s[jfac_col].fillna("-").astype(str).str.strip() if jfac_col else pd.Series(["-"] * n_r, index=df_s.index)
        sektor_s = [classify_facility_sector(j, f) for j, f in zip(jfac_s, fac_s)]

        umur_raw = df_s["UMUR"].astype(str).str.extract(r"(\d+)")[0] if "UMUR" in df_s.columns else pd.Series([np.nan] * n_r, index=df_s.index)

        sub_out = pd.DataFrame({
            "Record_ID": [f"LOC-{sh_name[:3]}-{i+1}" for i in range(n_r)],
            "Sumber_Fail": f"INHOUSE ({sh_name})",
            "Saluran_Notifikasi": df_s[sumber_col].fillna("INHOUSE").astype(str).str.strip().str.upper() if sumber_col else "INHOUSE",
            "Penyakit": [m[0] for m in mapped],
            "Sub_Diagnosis": "-",
            "Sub_Unit": [m[1] for m in mapped],
            "SLA_Jam": [m[2] for m in mapped],
            "IP_Wabak_Hari": [m[3] for m in mapped],
            "High_Priority": [m[4] for m in mapped],
            "Status_Kes": st_vals,
            "Jenis_Kes": j_kes,
            "Tkh_Input": tkh_in.values,
            "Tkh_Notifikasi": tkh_in.values,
            "Tkh_Diagnosis": tkh_dg.values,
            "Tkh_Onset": tkh_on.values,
            "Tkh_Daftar_Notif": tkh_ac.values,
            "Tkh_Daftar_Kes": [a if s == "DAFTAR KES" else pd.NaT for a, s in zip(tkh_ac, st_vals)],
            "Tkh_Tindakan_Awal": tkh_ac.values,
            "Tkh_Tindakan_Akhir": [a if s in {"DAFTAR KES", "ABAI", "PINDAH"} else pd.NaT for a, s in zip(tkh_ac, st_vals)],
            "Tkh_Sampel_1": pd.NaT,
            "Tkh_Keputusan_1": tkh_rs.values,
            "Ujian_Makmal_1": df_s[u_mak_col].fillna("-").astype(str).str.strip().values if u_mak_col else "-",
            "Keputusan_Makmal_1": df_s[k_mak_col].fillna("-").astype(str).str.strip().values if k_mak_col else "-",
            "Ujian_Makmal_2": "-",
            "Keputusan_Makmal_2": "-",
            "Epid_Tahun": yr_num.values,
            "Epid_Minggu": me_num.values,
            "Epid_Minggu_Daftar": me_daf_num.values,
            "Epid_Minggu_Onset": tkh_on.dt.isocalendar().week.astype(float).values,
            "Nama_Pesakit": df_s[name_col].fillna("").astype(str).str.strip().values,
            "No_KP": df_s[ic_col].fillna("").astype(str).str.strip().values if ic_col else "",
            "Umur": pd.to_numeric(umur_raw, errors="coerce").values,
            "Jantina": df_s["JANTINA"].fillna("-").astype(str).str.strip().values if "JANTINA" in df_s.columns else "-",
            "Kewarganegaraan": df_s[next((c for c in df_s.columns if "WARGA" in c), "")].fillna("-").astype(str).str.strip().values if any("WARGA" in c for c in df_s.columns) else "-",
            "Status_Pesakit": df_s[vital_col].fillna("HIDUP").astype(str).str.strip().values if vital_col else "HIDUP",
            "Alamat": addr_s.astype(str).str.strip().values,
            "Lokaliti": lok_clean,
            "Parlimen": "-",
            "Institusi_Kerja": work_s.astype(str).str.strip().values,
            "Fasiliti_Pemberitahu": fac_s.values,
            "Jenis_Fasiliti": jfac_s.values,
            "Sektor_Fasiliti": sektor_s,
            "Pegawai_Penyiasat": df_s[io_col].fillna("-").astype(str).str.strip().values if io_col else "-",
            "Lat": np.nan,
            "Lng": np.nan,
            "Sebab_Abai": "-",
            "Komen_Siasatan": df_s["KOMEN"].fillna("").astype(str).str.strip().values if "KOMEN" in df_s.columns else "",
        })
        local_cases_list.append(sub_out)

    # Semak DASHBOARD-BAT untuk notifikasi harian terkini yang belum masuk helaian sub-unit
    if "DASHBOARD-BAT" in sheets:
        df_bat = pd.read_excel(xls, sheet_name="DASHBOARD-BAT", skiprows=1)
        if len(df_bat.columns) >= 6:
            df_bat = df_bat.iloc[:, :6].copy()
            df_bat.columns = ["BIL", "NAMA", "IC", "JENIS_KES", "IO", "TKH_INPUT"]
            df_bat = df_bat[df_bat["NAMA"].notna() & (df_bat["NAMA"].astype(str).str.upper() != "NAMA KES")].copy()
            if not df_bat.empty:
                mapped_b = [normalize_disease_and_subunit(d) for d in df_bat["JENIS_KES"]]
                t_b = parse_mixed_date_series(df_bat["TKH_INPUT"])
                bat_df = pd.DataFrame({
                    "Record_ID": [f"BAT-{i+1}" for i in range(len(df_bat))],
                    "Sumber_Fail": "INHOUSE (BAT)",
                    "Saluran_Notifikasi": "E-NOTIS (BAT)",
                    "Penyakit": [m[0] for m in mapped_b],
                    "Sub_Diagnosis": "-",
                    "Sub_Unit": [m[1] for m in mapped_b],
                    "SLA_Jam": [m[2] for m in mapped_b],
                    "IP_Wabak_Hari": [m[3] for m in mapped_b],
                    "High_Priority": [m[4] for m in mapped_b],
                    "Status_Kes": "BELUM AMBIL TINDAKAN",
                    "Jenis_Kes": "Sporadik",
                    "Tkh_Input": t_b.values,
                    "Tkh_Notifikasi": t_b.values,
                    "Tkh_Diagnosis": pd.NaT,
                    "Tkh_Onset": pd.NaT,
                    "Tkh_Daftar_Notif": pd.NaT,
                    "Tkh_Daftar_Kes": pd.NaT,
                    "Tkh_Tindakan_Awal": pd.NaT,
                    "Tkh_Tindakan_Akhir": pd.NaT,
                    "Tkh_Sampel_1": pd.NaT,
                    "Tkh_Keputusan_1": pd.NaT,
                    "Ujian_Makmal_1": "-",
                    "Keputusan_Makmal_1": "-",
                    "Ujian_Makmal_2": "-",
                    "Keputusan_Makmal_2": "-",
                    "Epid_Tahun": t_b.dt.year.fillna(2026).values,
                    "Epid_Minggu": t_b.dt.isocalendar().week.astype(float).values,
                    "Epid_Minggu_Daftar": np.nan,
                    "Epid_Minggu_Onset": np.nan,
                    "Nama_Pesakit": df_bat["NAMA"].astype(str).str.strip().values,
                    "No_KP": df_bat["IC"].fillna("").astype(str).str.strip().values,
                    "Umur": np.nan,
                    "Jantina": "-",
                    "Kewarganegaraan": "-",
                    "Status_Pesakit": "HIDUP",
                    "Alamat": "-",
                    "Lokaliti": "DALAM SIASATAN (BAT)",
                    "Parlimen": "-",
                    "Institusi_Kerja": "-",
                    "Fasiliti_Pemberitahu": "DALAM SEMAKAN",
                    "Jenis_Fasiliti": "-",
                    "Sektor_Fasiliti": "LAIN-LAIN",
                    "Pegawai_Penyiasat": df_bat["IO"].fillna("-").astype(str).str.strip().values,
                    "Lat": np.nan,
                    "Lng": np.nan,
                    "Sebab_Abai": "-",
                    "Komen_Siasatan": "Senarai BAT Harian",
                })
                local_cases_list.append(bat_df)

    df_local_cases = pd.concat(local_cases_list, ignore_index=True) if local_cases_list else pd.DataFrame()

    # Ekstrak LAPORAN WABAK (106+ rekod wabak rasmi PKC)
    df_outbreaks = pd.DataFrame()
    if "LAPORAN WABAK" in sheets:
        df_lw = pd.read_excel(xls, sheet_name="LAPORAN WABAK", skiprows=5)
        df_lw.columns = [str(c).strip() for c in df_lw.columns]
        if "NO RUJUKAN WABAK" in df_lw.columns:
            df_lw = df_lw[df_lw["NO RUJUKAN WABAK"].notna()].copy()
            df_lw = df_lw[~df_lw["NO RUJUKAN WABAK"].astype(str).str.upper().str.contains("NO RUJUKAN|MINGGU EPID|BIL WABAK")].copy()
            if not df_lw.empty:
                mapped_w = [normalize_disease_and_subunit(w, fd) for w, fd in zip(df_lw.get("JENIS WABAK", ""), df_lw.get("FINAL DIAGNOSA", ""))]
                me_w_hint = extract_valid_me_series(df_lw["ME WABAK"]) if "ME WABAK" in df_lw.columns else pd.Series([np.nan] * len(df_lw), index=df_lw.index)
                t_kej = harmonize_date_with_me(parse_mixed_date_series(df_lw.get("TARIKH KEJADIAN")), me_w_hint)
                t_ons_last = harmonize_date_with_me(parse_mixed_date_series(df_lw.get("ONSET TERAKHIR")), me_w_hint).fillna(t_kej)
                t_tamat = parse_mixed_date_series(df_lw.get("TARIKH TAMAT WABAK"))
                due_u6 = parse_mixed_date_series(df_lw.iloc[:, 17]) if df_lw.shape[1] > 17 else (t_tamat + pd.Timedelta(days=10))
                due_jkn_raw = parse_mixed_date_series(df_lw.iloc[:, 18]) if df_lw.shape[1] > 18 else pd.Series([pd.NaT] * len(df_lw), index=df_lw.index)
                due_kkm_raw = parse_mixed_date_series(df_lw.iloc[:, 19]) if df_lw.shape[1] > 19 else pd.Series([pd.NaT] * len(df_lw), index=df_lw.index)
                due_jkn = due_jkn_raw.dt.normalize().fillna((t_tamat + pd.Timedelta(days=25)).dt.normalize())
                due_kkm = due_kkm_raw.dt.normalize().fillna((t_tamat + pd.Timedelta(days=29)).dt.normalize())
                due_kkm = (t_tamat + pd.Timedelta(days=30)).dt.normalize()
                due_kkm = parse_mixed_date_series(df_lw.iloc[:, 19]) if df_lw.shape[1] > 19 else due_jkn
                st_lap_raw = df_lw.iloc[:, 20].fillna("BELUM").astype(str).str.strip().str.upper() if df_lw.shape[1] > 20 else pd.Series(["BELUM"] * len(df_lw), index=df_lw.index)
                t_upload_raw = parse_mixed_date_series(df_lw.iloc[:, 21]) if df_lw.shape[1] > 21 else pd.Series([pd.NaT] * len(df_lw), index=df_lw.index)
                t_upload = fix_upload_date_vs_onset(t_ons_last, t_upload_raw)
                st_wbk_raw = df_lw.iloc[:, 23].fillna("").astype(str).str.strip().str.upper() if df_lw.shape[1] > 23 else pd.Series([""] * len(df_lw), index=df_lw.index)

                me_w = pd.to_numeric(df_lw["ME WABAK"].astype(str).str.extract(r"(\d+)")[0], errors="coerce") if "ME WABAK" in df_lw.columns else t_kej.dt.isocalendar().week.astype(float)
                bil_kes_w = pd.to_numeric(df_lw.get("BIL KES"), errors="coerce").fillna(1).astype(int)
                terdedah_w = pd.to_numeric(df_lw.get("JUMLAH YANG TERDEDAH"), errors="coerce")
                ar_raw = pd.to_numeric(df_lw.get("ATTACK RATE"), errors="coerce")
                ar_pct = np.where(ar_raw.notna() & (ar_raw <= 1.0), ar_raw * 100.0, ar_raw)
                calc_ar = np.where(terdedah_w > 0, (bil_kes_w / terdedah_w) * 100.0, np.nan)
                ar_final = pd.Series(ar_pct, index=df_lw.index).fillna(pd.Series(calc_ar, index=df_lw.index))

                lok_w = [
                    clean_locality_display(l) if pd.notna(l) and str(l).strip() else f"LOKALITI {r}"
                    for l, r in zip(df_lw.get("LOKASI/LOKALITI", ""), df_lw["NO RUJUKAN WABAK"].astype(str).str.strip())
                ]

                df_outbreaks = pd.DataFrame({
                    "No_Rujukan": df_lw["NO RUJUKAN WABAK"].astype(str).str.strip().values,
                    "Epid_Tahun": t_kej.fillna(t_tamat).dt.year.fillna(2026).astype(int).values,
                    "ME_Wabak": me_w.fillna(1).astype(int).values,
                    "Penyakit": [m[0] for m in mapped_w],
                    "Sub_Unit": [m[1] for m in mapped_w],
                    "IP_Wabak_Hari": [m[3] for m in mapped_w],
                    "High_Priority": [m[4] for m in mapped_w],
                    "Final_Diagnosa": df_lw.get("FINAL DIAGNOSA", pd.Series(["-"] * len(df_lw))).fillna("-").astype(str).str.strip().values,
                    "Pegawai_Penyiasat": df_lw.get("PEGAWAI PENYIASAT", pd.Series(["-"] * len(df_lw))).fillna("-").astype(str).str.strip().values,
                    "Tkh_Kejadian": t_kej.values,
                    "Tkh_Onset_Akhir": t_ons_last.values,
                    "Tkh_Tamat": t_tamat.values,
                    "Lokaliti": lok_w,
                    "Jenis_Premis": df_lw.get("JENIS FASILITI", pd.Series(["LAIN-LAIN"] * len(df_lw))).fillna("LAIN-LAIN").astype(str).str.strip().str.upper().values,
                    "Penutupan": df_lw.get("PENUTUPAN", pd.Series(["TIDAK"] * len(df_lw))).fillna("TIDAK").astype(str).str.strip().str.upper().values,
                    "Terdedah": terdedah_w.values,
                    "Bil_Kes": bil_kes_w.values,
                    "Attack_Rate_Pct": np.round(ar_final.values, 2),
                    "Due_U6": due_u6.values,
                    "Due_JKN": due_jkn.values,
                    "Due_KKM": due_kkm.values,
                    "Status_Laporan": ["SELESAI" if "SELESAI" in s else "BELUM" for s in st_lap_raw],
                    "Tkh_Upload_Laporan": t_upload.values,
                    "Status_Wabak": ["AKTIF" if "AKTIF" in s else "TAMAT" for s in st_wbk_raw],
                })

    # Ekstrak Penutupan Premis Akta 342
    df_closures = pd.DataFrame()
    if "LINELISTING PENUTUPAN AKTA 342" in sheets:
        df_342 = pd.read_excel(xls, sheet_name="LINELISTING PENUTUPAN AKTA 342", skiprows=3)
        df_342.columns = [str(c).strip().upper() for c in df_342.columns]
        if "MINGGU EPID" in df_342.columns:
            df_closures = df_342[df_342["MINGGU EPID"].notna()].copy().reset_index(drop=True)

    # Ekstrak Penguatkuasaan Klinik Seksyen 10(2) Akta 342
    df_enf = pd.DataFrame()
    if "LINELISTING - KESALAHAN AKTA 34" in sheets:
        df_k34 = pd.read_excel(xls, sheet_name="LINELISTING - KESALAHAN AKTA 34")
        df_k34.columns = [str(c).strip().upper() for c in df_k34.columns]
        if "NAMA KLINIK" in df_k34.columns:
            df_enf = df_k34[df_k34["NAMA KLINIK"].notna()].copy().reset_index(drop=True)

    return {
        "local_cases": df_local_cases,
        "outbreaks": df_outbreaks,
        "closures_342": df_closures,
        "enforcement_342": df_enf,
        "source_name": source_name,
    }


@st.cache_data(show_spinner="Memproses fail data survelan...")
def read_any_surveillance_bytes(raw_bytes, file_name, _cache_v="v9_tamat_due_28nov"):
    fname_low = file_name.lower()

    def try_csv(b_data):
        for enc in ["utf-8-sig", "utf-8", "cp1252", "latin1"]:
            try:
                tmp = pd.read_csv(io.BytesIO(b_data), encoding=enc, sep=None, engine="python")
                if tmp is not None and len(tmp.columns) > 3:
                    return tmp
            except Exception:
                continue
        return None

    if fname_low.endswith(".csv"):
        df_c = try_csv(raw_bytes)
        if df_c is not None:
            return {"kind": "enotis", "df": standardize_enotis_df(df_c, file_name)}
        raise ValueError(f"Fail CSV {file_name} tidak dapat dibaca.")

    xls_probe = None
    try:
        xls_probe = pd.ExcelFile(io.BytesIO(raw_bytes))
    except Exception:
        xls_probe = None

    if xls_probe is not None:
        sh_names = xls_probe.sheet_names
        if any(s in sh_names for s in ["LAPORAN WABAK", "SURVELAN", "ZOONOSIS", "FWBD", "VPD"]):
            return {"kind": "local_bundle", "bundle": parse_local_cdc_workbook(raw_bytes, file_name)}
        df_e = pd.read_excel(xls_probe, sheet_name=sh_names[0])
        return {"kind": "enotis", "df": standardize_enotis_df(df_e, file_name)}

    df_fallback = try_csv(raw_bytes)
    if df_fallback is not None:
        return {"kind": "enotis", "df": standardize_enotis_df(df_fallback, file_name)}

    html_tbls = pd.read_html(io.BytesIO(raw_bytes))
    if html_tbls:
        return {"kind": "enotis", "df": standardize_enotis_df(html_tbls[0], file_name)}
    raise ValueError(f"Format fail {file_name} tidak dikenali.")


@st.cache_data(show_spinner="Memuatkan pangkalan data sejarah / tempatan...")
def load_repo_baseline_files():
    enotis_list, local_bundles, loaded_names = [], [], []
    candidates = [
        "data_sejarah.csv",
        "data_sejarah.xlsx",
        "data_sejarah.xls",
        "historical_data.csv",
        "historical_data.xlsx",
    ]
    for fn in candidates:
        if os.path.exists(fn):
            try:
                with open(fn, "rb") as f:
                    parsed = read_any_surveillance_bytes(f.read(), fn)
                if parsed["kind"] == "enotis":
                    enotis_list.append(parsed["df"])
                else:
                    local_bundles.append(parsed["bundle"])
                loaded_names.append(fn)
            except Exception:
                continue
    return enotis_list, local_bundles, loaded_names


PKC_LANDMARK_GAZETTEER = {
    "BANDAR SRI PERMAISURI": (3.1008, 101.7118),
    "SRI PERMAISURI": (3.1008, 101.7118),
    "CEMARA": (3.1017, 101.7094),
    "CENDANA": (3.0976, 101.7130),
    "SRI PENARA": (3.0978, 101.7093),
    "BAYU TASIK": (3.1032, 101.7112),
    "QUEENSVILLE": (3.1022, 101.7120),
    "SUASANA LUMAYAN": (3.0963, 101.7178),
    "DWITASIK": (3.0998, 101.7126),
    "KOMUNE LIVING": (3.0958, 101.7186),
    "M VERTICA": (3.1191, 101.7275),
    "M-VERTICA": (3.1191, 101.7275),
    "SUNWAY VELOCITY": (3.1281, 101.7247),
    "V RESIDENCE": (3.1285, 101.7248),
    "WARISAN CITYVIEW": (3.1268, 101.7214),
    "TAMAN MALURI": (3.1292, 101.7305),
    "MALURI": (3.1292, 101.7305),
    "TAMAN MIHARJA": (3.1223, 101.7205),
    "MIHARJA": (3.1223, 101.7205),
    "TAMAN SHAMELIN": (3.1228, 101.7371),
    "SHAMELIN": (3.1228, 101.7371),
    "PUDU ULU": (3.1198, 101.7308),
    "PUDU IMPIAN": (3.1188, 101.7313),
    "D'ALAMANDA": (3.1205, 101.7313),
    "TAMAN PERTAMA": (3.1135, 101.7305),
    "TAMAN KOBENA": (3.1162, 101.7306),
    "TAMAN TENAGA": (3.1127, 101.7255),
    "TAMAN IKAN EMAS": (3.1154, 101.7206),
    "SRI SABAH": (3.1173, 101.7261),
    "SRI PULAU PINANG": (3.1159, 101.7241),
    "SRI MELAKA": (3.1103, 101.7217),
    "SRI JOHOR": (3.1141, 101.7185),
    "SRI KOTA": (3.0892, 101.7137),
    "TAMAN MULIA": (3.0906, 101.7145),
    "BANDAR TUN RAZAK": (3.0888, 101.7208),
    "DESA TUN RAZAK": (3.0789, 101.7165),
    "TASIKMAS": (3.0806, 101.7161),
    "RAZAKMAS": (3.0905, 101.7212),
    "HOSPITAL REHABILITASI": (3.1034, 101.7302),
    "SM SAINS SELANGOR": (3.1039, 101.7204),
    "SAINS SELANGOR": (3.1039, 101.7204),
    "TEKNIK KUALA LUMPUR": (3.1055, 101.7212),
    "HUKM": (3.0995, 101.7239),
    "HCTM": (3.0995, 101.7239),
    "TAMAN JAYA": (3.0942, 101.7235),
    "TAMAN MIDAH": (3.0998, 101.7290),
    "EKO CHERAS": (3.0913, 101.7398),
    "TAMAN MUTIARA": (3.0918, 101.7375),
    "TAMAN SEGAR": (3.0905, 101.7445),
    "BUKIT SEGAR": (3.0917, 101.7467),
    "TAYNTON VIEW": (3.0878, 101.7378),
    "TAYTON VIEW": (3.0878, 101.7378),
    "TAMAN CONNAUGHT": (3.0795, 101.7385),
    "CONNAUGHT": (3.0795, 101.7385),
    "MAJESTIC MAXIM": (3.0779, 101.7424),
    "TAMAN LEN SENG": (3.0742, 101.7417),
    "LEN SENG": (3.0742, 101.7417),
    "BUKIT MANDARINA": (3.0762, 101.7389),
    "MANDARINA": (3.0762, 101.7389),
    "ORKID DESA": (3.0758, 101.7404),
    "ALAM DAMAI": (3.0635, 101.7405),
    "BUKIT ANGGERIK": (3.0625, 101.7480),
    "BUKIT CHERAS": (3.0710, 101.7480),
    "DESA CHERAS": (3.0585, 101.7375),
    "TAMAN DELIMA": (3.0552, 101.7471),
    "CHERAS BARU": (3.1065, 101.7475),
    "KETUMBAR": (3.1030, 101.7480),
    "TAMAN CHERAS UTAMA": (3.1048, 101.7485),
    "TAMAN CHERAS": (3.1015, 101.7445),
    "SRI BAHTERA": (3.1040, 101.7380),
    "BANDAR TASIK SELATAN": (3.0738, 101.7168),
    "TASIK SELATAN": (3.0738, 101.7168),
    "RESIDENSI SATERIA": (3.0751, 101.7149),
    "SASAR": (3.0751, 101.7149),
    "DESA TASIK": (3.0685, 101.7150),
    "LAKE FIELD": (3.0605, 101.7128),
    "LAKEFIELD": (3.0605, 101.7128),
    "SUNGAI BESI": (3.0705, 101.7125),
    "SG BESI": (3.0705, 101.7125),
    "KEM PERDANA": (3.0725, 101.7185),
    "UPNM": (3.0531, 101.7234),
    "KAMPUNG MALAYSIA": (3.0765, 101.7070),
    "KG MALAYSIA": (3.0765, 101.7070),
    "SRI MALAYSIA": (3.0808, 101.7090),
    "SERI MALAYSIA": (3.0808, 101.7090),
    "SERI ALAM": (3.1268, 101.7090),
    "SRI ALAM": (3.1268, 101.7090),
    "CHAN SOW LIN": (3.1205, 101.7120),
    "TRION": (3.1252, 101.7129),
    "JALAN JUBILEE": (3.1290, 101.7088),
    "JUBILEE": (3.1290, 101.7088),
    "TSUN JIN": (3.1332, 101.7098),
    "LOKE YEW": (3.1335, 101.7075),
    "SAN PENG": (3.1342, 101.7105),
    "SRI SELANGOR": (3.1353, 101.7094),
    "SRI SARAWAK": (3.1369, 101.7061),
    "IXORA": (3.1380, 101.7190),
    "JALAN PUDU": (3.1330, 101.7145),
    "TAMAN DESA AMAN": (3.0995, 101.7395),
    "DESA AMAN": (3.0995, 101.7395),
    "RAYA PERMAI": (3.0638, 101.7102),
    "SALAK SELATAN": (3.0985, 101.7035),
    "SALAK JAYA": (3.0955, 101.7025),
    "TRINITY AQUATA": (3.0762, 101.7092),
    "TENGKU BUDRIAH": (3.1058, 101.7295),
}

PKC_POSKOD_GAZETTEER = {
    "55100": (3.1327, 101.7160),
    "55200": (3.1299, 101.7109),
    "55300": (3.1220, 101.7188),
    "56000": (3.0976, 101.7224),
    "56100": (3.1055, 101.7415),
    "57000": (3.0735, 101.7162),
    "57100": (3.0802, 101.7085),
    "50460": (3.1294, 101.7031),
    "58200": (3.0885, 101.6915),
    "43200": (3.0450, 101.7580),
}


def enrich_missing_gps_coordinates(df_cases):
    if df_cases is None or df_cases.empty:
        return df_cases

    df_out = df_cases.copy()
    valid_gps_mask = (
        df_out["Lat"].notna()
        & df_out["Lng"].notna()
        & df_out["Lat"].between(1.0, 8.0)
        & df_out["Lng"].between(99.0, 120.0)
    )

    enotis_lok_map = {}
    if valid_gps_mask.any():
        sub_g = df_out[valid_gps_mask & (df_out["Lokaliti"] != "TIADA LOKALITI")]
        if not sub_g.empty:
            med_df = sub_g.groupby("Lokaliti")[["Lat", "Lng"]].median()
            for lk_nm, r_m in med_df.iterrows():
                enotis_lok_map[str(lk_nm).upper().strip()] = (float(r_m["Lat"]), float(r_m["Lng"]))

    sorted_landmarks = sorted(PKC_LANDMARK_GAZETTEER.items(), key=lambda x: len(x[0]), reverse=True)

    new_lats = df_out["Lat"].tolist()
    new_lngs = df_out["Lng"].tolist()
    gps_src = ["GPS Tepat (WGS84)" if ok else "Tiada GPS" for ok in valid_gps_mask]

    for i, ok in enumerate(valid_gps_mask):
        if ok:
            continue
        lok_u = str(df_out["Lokaliti"].iloc[i] or "").upper().strip()
        addr_u = str(df_out["Alamat"].iloc[i] or "").upper().strip()
        inst_u = str(df_out["Institusi_Kerja"].iloc[i] or "").upper().strip()
        blob = f"{lok_u} | {addr_u} | {inst_u}"

        base_coord = None
        src_lbl = "Tiada GPS"

        if lok_u in enotis_lok_map:
            base_coord = enotis_lok_map[lok_u]
            src_lbl = "Padanan Lokaliti ENOTIS"
        else:
            for kw, crd in sorted_landmarks:
                if kw in blob:
                    base_coord = crd
                    src_lbl = "Padanan Lokaliti PKC"
                    break

        if base_coord is None:
            m_pos = re.search(r"\b(5[05678]\d{3}|43200)\b", blob)
            if m_pos and m_pos.group(1) in PKC_POSKOD_GAZETTEER:
                base_coord = PKC_POSKOD_GAZETTEER[m_pos.group(1)]
                src_lbl = f"Zon Poskod ({m_pos.group(1)})"

        if base_coord is not None:
            seed_txt = lok_u if (lok_u and lok_u != "TIADA LOKALITI") else addr_u[:32]
            h_val = 2166136261
            for ch in seed_txt:
                h_val = ((h_val ^ ord(ch)) * 16777619) & 0xFFFFFFFF
            d_lat = (((h_val % 1000) / 1000.0) - 0.5) * 0.0011
            d_lng = ((((h_val // 1000) % 1000) / 1000.0) - 0.5) * 0.0011
            new_lats[i] = round(base_coord[0] + d_lat, 6)
            new_lngs[i] = round(base_coord[1] + d_lng, 6)
            gps_src[i] = src_lbl

    df_out["Lat"] = new_lats
    df_out["Lng"] = new_lngs
    df_out["Sumber_GPS"] = gps_src
    return df_out


def build_unified_surveillance_dataset(enotis_dfs, local_bundles, fallback_today):
    df_enotis = pd.concat(enotis_dfs, ignore_index=True) if enotis_dfs else pd.DataFrame()
    if not df_enotis.empty:
        df_enotis = df_enotis.drop_duplicates(subset=["Record_ID"], keep="last").reset_index(drop=True)

    local_case_dfs = [b["local_cases"] for b in local_bundles if not b["local_cases"].empty]
    df_local = pd.concat(local_case_dfs, ignore_index=True) if local_case_dfs else pd.DataFrame()

    if not df_enotis.empty and not df_local.empty:
        df_enotis["_ic_key"] = df_enotis["No_KP"].astype(str).str.replace(r"[^A-Z0-9]", "", regex=True)
        df_enotis["_nm_key"] = df_enotis["Nama_Pesakit"].astype(str).str.upper().str.strip()
        df_local["_ic_key"] = df_local["No_KP"].astype(str).str.replace(r"[^A-Z0-9]", "", regex=True)
        df_local["_nm_key"] = df_local["Nama_Pesakit"].astype(str).str.upper().str.strip()

        # Perkaya rekod ENOTIS dengan Pegawai Penyiasat (IO) & Lokaliti/Premis daripada buku kerja tempatan
        loc_valid_ic = df_local[df_local["_ic_key"].str.len() >= 6].drop_duplicates(subset=["_ic_key", "Penyakit"], keep="last")
        io_map_ic = loc_valid_ic.set_index(["_ic_key", "Penyakit"])["Pegawai_Penyiasat"].to_dict()
        lok_map_ic = loc_valid_ic.set_index(["_ic_key", "Penyakit"])["Lokaliti"].to_dict()

        e_keys_ic = set(zip(df_enotis["_ic_key"], df_enotis["Penyakit"]))
        e_keys_nm = set(zip(df_enotis["_nm_key"], df_enotis["Penyakit"]))

        new_ios, new_loks = [], []
        for _, r in df_enotis.iterrows():
            k_ic = (r["_ic_key"], r["Penyakit"])
            io_v = io_map_ic.get(k_ic, r["Pegawai_Penyiasat"])
            lk_v = lok_map_ic.get(k_ic, r["Lokaliti"])
            new_ios.append(io_v if (io_v and io_v != "-") else r["Pegawai_Penyiasat"])
            new_loks.append(lk_v if (r["Lokaliti"] == "TIADA LOKALITI" and lk_v and lk_v != "TIADA LOKALITI") else r["Lokaliti"])
        df_enotis["Pegawai_Penyiasat"] = new_ios
        df_enotis["Lokaliti"] = new_loks

        # Tambah hanya kes In-House yang tiada dalam ENOTIS (cth: Influenza Email, Chicken Pox Email, Kes Pindah, BAT baharu)
        keep_mask = []
        for _, lr in df_local.iterrows():
            matched_ic = (len(lr["_ic_key"]) >= 6) and ((lr["_ic_key"], lr["Penyakit"]) in e_keys_ic)
            matched_nm = (len(lr["_nm_key"]) >= 4) and ((lr["_nm_key"], lr["Penyakit"]) in e_keys_nm)
            keep_mask.append(not (matched_ic or matched_nm))

        df_local_unique = df_local[keep_mask].copy()
        df_cases = pd.concat(
            [df_enotis.drop(columns=["_ic_key", "_nm_key"]), df_local_unique.drop(columns=["_ic_key", "_nm_key"])],
            ignore_index=True,
        )
    elif not df_enotis.empty:
        df_cases = df_enotis.copy()
    else:
        df_cases = df_local.copy()

    # Gabungkan jadual Wabak, Penutupan Akta 342 & Penguatkuasaan
    ob_dfs = [b["outbreaks"] for b in local_bundles if not b["outbreaks"].empty]
    df_outbreaks = pd.concat(ob_dfs, ignore_index=True).drop_duplicates(subset=["No_Rujukan"], keep="last").reset_index(drop=True) if ob_dfs else pd.DataFrame()

    cl_dfs = [b["closures_342"] for b in local_bundles if not b["closures_342"].empty]
    df_closures = pd.concat(cl_dfs, ignore_index=True) if cl_dfs else pd.DataFrame()

    ef_dfs = [b["enforcement_342"] for b in local_bundles if not b["enforcement_342"].empty]
    df_enforcement = pd.concat(ef_dfs, ignore_index=True) if ef_dfs else pd.DataFrame()

    # Tentukan tarikh rujukan laporan (anchor date) mengikut rekod terkini dalam dataset
    anchor_candidates = []
    if not df_cases.empty:
        for c in ["Tkh_Input", "Tkh_Notifikasi", "Tkh_Daftar_Kes"]:
            if c in df_cases.columns and df_cases[c].notna().any():
                anchor_candidates.append(df_cases[c].max().normalize())
    if not df_outbreaks.empty and df_outbreaks["Tkh_Kejadian"].notna().any():
        anchor_candidates.append(df_outbreaks["Tkh_Kejadian"].max().normalize())
    anchor_date = max(anchor_candidates) if anchor_candidates else fallback_today

    # Kira tempoh Daftar Kes (khusus DAFTAR KES sahaja untuk analisa 72 jam; BUKAN Daftar Notifikasi / Abai)
    if not df_cases.empty:
        start_ref = df_cases["Tkh_Input"].fillna(df_cases["Tkh_Notifikasi"])
        is_dk = df_cases["Status_Kes"] == "DAFTAR KES"
        is_dn = df_cases["Status_Kes"] == "DAFTAR NOTIFIKASI"

        raw_dk_dt = df_cases["Tkh_Daftar_Kes"].fillna(df_cases["Tkh_Tindakan_Akhir"])
        has_dk_dt = raw_dk_dt.notna() & start_ref.notna()
        end_dk = raw_dk_dt.fillna(start_ref)
        end_dn = df_cases["Tkh_Daftar_Notif"].fillna(df_cases["Tkh_Tindakan_Awal"]).fillna(start_ref)
        end_other = df_cases["Tkh_Tindakan_Akhir"].fillna(anchor_date)

        end_effective = end_other.where(~is_dn, end_dn).where(~is_dk, end_dk)
        hari_tindakan = (end_effective.dt.normalize() - start_ref.dt.normalize()).dt.days.clip(lower=0)
        df_cases["Hari_Tindakan"] = hari_tindakan.fillna(0).astype(int)

        sla_hari = np.ceil(df_cases["SLA_Jam"] / 24.0).astype(int)
        df_cases["Lewat_72Jam"] = is_dk & has_dk_dt & (df_cases["Hari_Tindakan"] > 3)
        df_cases["Lewat_SLA_POA"] = is_dk & has_dk_dt & (df_cases["Hari_Tindakan"] > sla_hari)

    df_cases = enrich_missing_gps_coordinates(df_cases)
    return df_cases, df_outbreaks, df_closures, df_enforcement, anchor_date


# =========================================================
# KOMPONEN UI LIQUID-GLASS, SENARAI NAMA KES, RADAR RISIKO & PNG WHATSAPP
# =========================================================
def render_ai_conclusion_box(title, body_html):
    return (
        f'<div class="ai-conclusion-box">'
        f'<div class="ai-conclusion-title">📌 {html.escape(title)}</div>'
        f"<div>{body_html}</div>"
        f"</div>"
    )


def build_glass_kpi_html(
    label,
    value_str,
    sub_str,
    tooltip_title,
    relevance_html,
    formula_html,
    current_calc_html,
    accent_color="#0f172a",
    extra_linelist_html="",
):
    extra_blk = f'<div class="tooltip-section" style="margin-top:8px;">{extra_linelist_html}</div>' if extra_linelist_html else ""
    return (
        f'<div class="metric-hover-card">'
        f'<div class="metric-hover-label"><span>{html.escape(label)}</span><span class="metric-hover-badge">?</span></div>'
        f'<div class="metric-hover-value" style="color:{accent_color};">{html.escape(str(value_str))}</div>'
        f'<div class="metric-hover-sub">{sub_str}</div>'
        f'<div class="metric-tooltip-bubble">'
        f'<div class="tooltip-title">{tooltip_title}</div>'
        f'<div class="tooltip-section"><b>Maksud & Relevansi:</b> {relevance_html}</div>'
        f'<div class="tooltip-section"><b>Formula & Cara Kira:</b>'
        f'<div class="tooltip-formula">{formula_html}</div></div>'
        f'<div class="tooltip-current">{current_calc_html}</div>'
        f"{extra_blk}"
        f"</div>"
        f"</div>"
    )


def build_graph_info_strip_html(
    strip_title,
    tooltip_title,
    relevance_html,
    formula_html,
    current_calc_html,
):
    return (
        f'<div class="ai-graph-info-strip">'
        f"<span>{html.escape(strip_title)}</span>"
        f'<span class="ai-card-pill">? Formula & Relevansi</span>'
        f'<div class="ai-tooltip-bubble">'
        f'<div class="tooltip-title">{tooltip_title}</div>'
        f'<div class="tooltip-section"><b>Maksud & Relevansi:</b> {relevance_html}</div>'
        f'<div class="tooltip-section"><b>Formula & Cara Kira:</b>'
        f'<div class="tooltip-formula">{formula_html}</div></div>'
        f'<div class="tooltip-current">{current_calc_html}</div>'
        f"</div>"
        f"</div>"
    )


def df_to_styled_html_table(df_in, badge_cols=None, red_if_gt3_col=None):
    if df_in is None or df_in.empty:
        return '<div style="padding:8px; font-size:0.84rem; opacity:0.8;">Tiada data tersedia untuk paparan ini.</div>'
    badge_cols = badge_cols or {}
    ths = "".join(f"<th>{html.escape(str(c))}</th>" for c in df_in.columns)
    rows_html = []
    for _, r in df_in.iterrows():
        tds = []
        for c in df_in.columns:
            val = r[c]
            val_str = "-" if pd.isna(val) else str(val)
            if c == red_if_gt3_col and isinstance(val, (int, float, np.integer, np.floating)) and not pd.isna(val):
                pill_cls = "sla-pill-red" if float(val) > 3 else "sla-pill-ok"
                tds.append(f'<td style="text-align:center;"><span class="{pill_cls}">{int(val)} hari</span></td>')
            elif c in badge_cols and val_str in badge_cols[c]:
                bg, fg = badge_cols[c][val_str]
                tds.append(
                    f'<td style="text-align:center;"><span style="background:{bg};color:{fg};padding:2px 8px;border-radius:999px;font-weight:700;font-size:0.75rem;display:inline-block;">{html.escape(val_str)}</span></td>'
                )
            else:
                align = (
                    "right"
                    if isinstance(val, (int, float, np.integer, np.floating)) and not pd.isna(val)
                    else "left"
                )
                tds.append(f'<td style="text-align:{align};">{html.escape(val_str)}</td>')
        rows_html.append(f"<tr>{''.join(tds)}</tr>")
    return (
        '<div style="overflow-x:auto;">'
        f'<table class="ai-data-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(rows_html)}</tbody></table>'
        "</div>"
    )


def build_ai_hover_card_html(
    zone_id,
    card_title,
    body_html,
    tooltip_title,
    relevance_html,
    formula_html,
    current_calc_html,
    conclusion_html="",
):
    conc_block = f'<div class="ai-table-conclusion">{conclusion_html}</div>' if conclusion_html else ""
    return (
        f'<div class="ai-hover-card" data-ai-zone="{html.escape(zone_id)}">'
        f'<div class="ai-card-header">'
        f"<span>{html.escape(card_title)}</span>"
        f'<span class="ai-card-pill">? Info & Formula</span>'
        f"</div>"
        f"{body_html}"
        f"{conc_block}"
        f'<div class="ai-tooltip-bubble">'
        f'<div class="tooltip-title">{tooltip_title}</div>'
        f'<div class="tooltip-section"><b>Maksud & Relevansi:</b> {relevance_html}</div>'
        f'<div class="tooltip-section"><b>Formula & Cara Kira:</b>'
        f'<div class="tooltip-formula">{formula_html}</div></div>'
        f'<div class="tooltip-current">{current_calc_html}</div>'
        f"</div>"
        f"</div>"
    )


def build_scrollable_case_linelist_html(sub_df, privacy_on=True, list_title="Senarai Kes"):
    if sub_df is None or sub_df.empty:
        return "<div style='opacity:0.8;'>Tiada rekod kes dalam kategori ini.</div>"

    sub_s = sub_df.sort_values(
        by=["Lewat_72Jam", "Hari_Tindakan", "Tkh_Input"],
        ascending=[False, False, False],
    )
    cards = []
    for idx_c, (_, rc) in enumerate(sub_s.iterrows(), start=1):
        nm_disp = html.escape(mask_patient_name(rc.get("Nama_Pesakit", ""), privacy_on))
        ic_disp = html.escape(mask_ic_no(rc.get("No_KP", ""), privacy_on))
        penyakit = html.escape(str(rc.get("Penyakit", "-")))
        st_kes = html.escape(str(rc.get("Status_Kes", "-")))
        lok = html.escape(str(rc.get("Lokaliti", "-")))
        io_nm = html.escape(str(rc.get("Pegawai_Penyiasat", "-")))
        fac_nm = html.escape(str(rc.get("Fasiliti_Pemberitahu", "-")))
        d_in = fmt_date_short(rc.get("Tkh_Input"))
        d_ons = fmt_date_short(rc.get("Tkh_Onset"))
        raw_st = str(rc.get("Status_Kes", "-")).upper()
        hari_t = int(rc.get("Hari_Tindakan", 0))
        is_red = bool(rc.get("Lewat_72Jam", False))
        border_c = "#ef4444" if is_red else "#38bdf8"

        if raw_st == "DAFTAR KES":
            d_end = fmt_date_short(rc.get("Tkh_Daftar_Kes") if pd.notna(rc.get("Tkh_Daftar_Kes")) else rc.get("Tkh_Tindakan_Akhir"))
            end_lbl = "Daftar Kes"
            sla_tag = (
                f"<span style='background:#dc2626;color:#fff;padding:1px 6px;border-radius:999px;font-size:0.7rem;font-weight:800;'>🔴 Daftar: {hari_t} Hari (>72j)</span>"
                if is_red
                else f"<span style='background:rgba(16,185,129,0.28);color:#a7f3d0;padding:1px 6px;border-radius:999px;font-size:0.7rem;font-weight:700;'>✅ Daftar: {hari_t} Hari (≤72j)</span>"
            )
        elif raw_st == "DAFTAR NOTIFIKASI":
            d_end = fmt_date_short(rc.get("Tkh_Daftar_Notif"))
            end_lbl = "Daftar Notif"
            sla_tag = "<span style='background:rgba(56,189,248,0.22);color:#bae6fd;padding:1px 6px;border-radius:999px;font-size:0.7rem;font-weight:700;'>⏳ Dalam Siasatan</span>"
        else:
            d_end = fmt_date_short(rc.get("Tkh_Tindakan_Akhir"))
            end_lbl = "Tindakan"
            sla_tag = f"<span style='background:rgba(148,163,184,0.25);color:#e2e8f0;padding:1px 6px;border-radius:999px;font-size:0.7rem;font-weight:600;'>{st_kes} ({hari_t}h)</span>"

        hp_tag = (
            " <span style='background:#f59e0b;color:#0f172a;padding:1px 5px;border-radius:4px;font-size:0.68rem;font-weight:800;'>HIGH PRIORITY</span>"
            if bool(rc.get("High_Priority", False))
            else ""
        )
        cards.append(
            f"<div style='background:rgba(255,255,255,0.07);border-left:3px solid {border_c};border-radius:6px;padding:6px 8px;margin-bottom:6px;'>"
            f"<div style='display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:2px;'>"
            f"<span style='font-weight:700;color:#fde68a;'>#{idx_c} • {nm_disp}{hp_tag}</span>{sla_tag}</div>"
            f"<div><b>No. KP/Dokumen:</b> {ic_disp} • <b>Penyakit:</b> {penyakit} ({st_kes})</div>"
            f"<div><b>Lokaliti/Premis:</b> {lok}</div>"
            f"<div><b>Onset:</b> {d_ons} • <b>Input Notif:</b> {d_in} • <b>{end_lbl}:</b> {d_end}</div>"
            f"<div style='color:#cbd5e1;font-size:0.75rem;'><b>IO:</b> {io_nm} • <b>Fasiliti:</b> {fac_nm}</div>"
            f"</div>"
        )
    return (
        f"<div style='font-weight:700;color:#7dd3fc;margin-bottom:5px;'>📋 {html.escape(list_title)} ({len(sub_s):,} Kes — Skrol Penuh):</div>"
        f"{''.join(cards)}"
    )


def render_subunit_pipeline_html(df_period, privacy_on=True, period_label="Semasa"):
    if df_period is None or df_period.empty:
        return '<div class="sw-wrapper"><div class="sw-tiada">Tiada rekod notifikasi bagi tempoh ini.</div></div>'

    subunits_present = [su for su in CDC_CORE_SUBUNITS if su in df_period["Sub_Unit"].values]
    other_sus = sorted([su for su in df_period["Sub_Unit"].dropna().unique() if su not in CDC_CORE_SUBUNITS])
    ordered_sus = subunits_present + other_sus

    def make_cnt_cell(sub_slice, title_lbl, bg_hex="#ffffff", fg_hex="#0f172a", force_red_pill=False):
        cnt = len(sub_slice)
        if cnt == 0:
            return f'<td style="background:{bg_hex};color:#94a3b8;text-align:right;">0</td>'
        linelist_body = build_scrollable_case_linelist_html(sub_slice, privacy_on, title_lbl)
        disp_val = (
            f'<span class="sla-pill-red">{cnt:,}</span>'
            if force_red_pill
            else f"<b>{cnt:,}</b>"
        )
        return (
            f'<td class="sw-cnt-link" style="background:{bg_hex};color:{fg_hex};text-align:right;" title="Klik atau arah kursor untuk senarai nama kes">'
            f"{disp_val}"
            f'<div class="ai-tooltip-bubble">'
            f'<div class="tooltip-title">🗂️ {html.escape(title_lbl)}</div>'
            f'<div class="tooltip-section">{linelist_body}</div>'
            f"</div></td>"
        )

    rows_html = []
    for su in ordered_sus:
        df_su = df_period[df_period["Sub_Unit"] == su]
        rows_html.append(
            f'<tr><td colspan="8" style="background:#0f172a;color:#ffffff;font-weight:800;text-align:left;padding:6px 10px;">🔹 SUB-UNIT: {html.escape(su)} ({len(df_su):,} Notifikasi)</td></tr>'
        )
        for diag, grp in df_su.groupby("Penyakit"):
            s_bat = grp[grp["Status_Kes"] == "BELUM AMBIL TINDAKAN"]
            s_dn = grp[grp["Status_Kes"] == "DAFTAR NOTIFIKASI"]
            s_dk = grp[grp["Status_Kes"] == "DAFTAR KES"]
            s_ab = grp[grp["Status_Kes"] == "ABAI"]
            s_pi = grp[grp["Status_Kes"] == "PINDAH"]
            s_gt72 = grp[grp["Lewat_72Jam"]]
            hp_badge = (
                ' <span style="background:#fef3c7;color:#92400e;border:1px solid #f59e0b;padding:1px 6px;border-radius:999px;font-size:0.68rem;font-weight:800;">KEUTAMAAN</span>'
                if grp["High_Priority"].any()
                else ""
            )
            rows_html.append(
                f"<tr>"
                f'<td style="text-align:left;font-weight:700;background:#ffffff;">{html.escape(str(diag))}{hp_badge}</td>'
                f'{make_cnt_cell(grp, f"{diag} — Jumlah Notifikasi ({period_label})")}'
                f'{make_cnt_cell(s_bat, f"{diag} — Belum Ambil Tindakan / BAT", "#fffbeb" if len(s_bat) > 0 else "#ffffff")}'
                f'{make_cnt_cell(s_dn, f"{diag} — Daftar Notifikasi / Dalam Siasatan", "#f0f9ff" if len(s_dn) > 0 else "#ffffff")}'
                f'{make_cnt_cell(s_dk, f"{diag} — Daftar Kes Disahkan", "#f0fdf4" if len(s_dk) > 0 else "#ffffff")}'
                f'{make_cnt_cell(s_ab, f"{diag} — Kes Abai / Batal")}'
                f'{make_cnt_cell(s_pi, f"{diag} — Pindah Keluar PKD")}'
                f'{make_cnt_cell(s_gt72, f"{diag} — Tindakan >72 Jam (>3 Hari)", "#fef2f2" if len(s_gt72) > 0 else "#ffffff", "#991b1b", force_red_pill=True)}'
                f"</tr>"
            )

    # Baris Jumlah Keseluruhan
    rows_html.append(
        f'<tr style="border-top:2px solid #0f172a;">'
        f'<td style="background:#e2e8f0;font-weight:800;text-align:left;">JUMLAH KESELURUHAN ({html.escape(period_label)})</td>'
        f'{make_cnt_cell(df_period, f"Semua Penyakit — Jumlah Notifikasi ({period_label})", "#e2e8f0")}'
        f'{make_cnt_cell(df_period[df_period["Status_Kes"] == "BELUM AMBIL TINDAKAN"], "Semua Penyakit — BAT", "#fde68a")}'
        f'{make_cnt_cell(df_period[df_period["Status_Kes"] == "DAFTAR NOTIFIKASI"], "Semua Penyakit — Daftar Notifikasi", "#bae6fd")}'
        f'{make_cnt_cell(df_period[df_period["Status_Kes"] == "DAFTAR KES"], "Semua Penyakit — Daftar Kes", "#bbf7d0")}'
        f'{make_cnt_cell(df_period[df_period["Status_Kes"] == "ABAI"], "Semua Penyakit — Kes Abai", "#e2e8f0")}'
        f'{make_cnt_cell(df_period[df_period["Status_Kes"] == "PINDAH"], "Semua Penyakit — Pindah Keluar", "#e2e8f0")}'
        f'{make_cnt_cell(df_period[df_period["Lewat_72Jam"]], "Semua Penyakit — Tindakan Melebihi 72 Jam (>3 Hari)", "#fee2e2", "#991b1b", force_red_pill=True)}'
        f"</tr>"
    )

    return (
        '<div class="sw-wrapper">'
        f'<div class="sw-title-banner">📊 PEMANTAUAN PIPELINE KES PENYAKIT BERJANGKIT MENGIKUT SUB-UNIT ({html.escape(period_label.upper())})</div>'
        '<div style="font-size:0.78rem;color:#475569;margin-bottom:6px;text-align:center;">💡 <i>Klik atau arahkan kursor pada mana-mana angka untuk memaparkan <b>Senarai Nama Kes & Butiran Hari Tindakan</b> (Merah jika >72 jam / >3 hari).</i></div>'
        '<table class="sw-table">'
        '<thead><tr>'
        '<th class="sw-col-hdr" style="text-align:left;">PENYAKIT / SUB-UNIT</th>'
        '<th class="sw-col-hdr" style="width:95px;">JUMLAH<br>NOTIFIKASI</th>'
        '<th class="sw-col-hdr" style="width:88px;">BELUM AMBIL<br>TINDAKAN</th>'
        '<th class="sw-col-hdr" style="width:105px;">DAFTAR<br>NOTIFIKASI</th>'
        '<th class="sw-col-hdr" style="width:92px;">DAFTAR<br>KES</th>'
        '<th class="sw-col-hdr" style="width:82px;">KES<br>ABAI</th>'
        '<th class="sw-col-hdr" style="width:82px;">PINDAH<br>KELUAR</th>'
        '<th class="sw-col-hdr" style="width:112px;background:#fecaca !important;color:#7f1d1d !important;">DAFTAR KES<br>>72 JAM (MERAH)</th>'
        "</tr></thead>"
        f'<tbody>{"".join(rows_html)}</tbody></table></div>'
    )


def compute_active_surveillance_risk_items(df_cases, df_outbreaks, report_date):
    report_date = pd.Timestamp(report_date).normalize()
    risk_items = []
    seen_loks = set()

    def _get_case_slice_stats(lok_target, peny_target):
        """Mengumpul statistik kes individu khusus bagi lokaliti & penyakit ini daripada pangkalan data kes."""
        info = {
            "n_dk": 0,
            "n_pend": 0,
            "n_ab": 0,
            "c_7d": 0,
            "c_prev7d": 0,
            "n_gt72": 0,
            "top_fac": "-",
            "age_txt": "-",
            "sla_jam": DISEASE_META.get(peny_target, ("-", 72, 14, False, None, None))[1],
            "ip_hari": DISEASE_META.get(peny_target, ("-", 72, 14, False, None, None))[2],
        }
        if df_cases is None or df_cases.empty:
            return info
        sub = df_cases[
            (df_cases["Lokaliti"].astype(str).str.strip().str.upper() == str(lok_target).strip().upper())
            & (df_cases["Penyakit"] == peny_target)
        ]
        if sub.empty:
            return info
        info["n_dk"] = int((sub["Status_Kes"] == "DAFTAR KES").sum())
        info["n_pend"] = int(sub["Status_Kes"].isin(["BELUM AMBIL TINDAKAN", "DAFTAR NOTIFIKASI"]).sum())
        info["n_ab"] = int((sub["Status_Kes"] == "ABAI").sum())
        info["n_gt72"] = int(sub["Lewat_72Jam"].sum()) if "Lewat_72Jam" in sub.columns else 0
        if sub["Tkh_Input"].notna().any():
            info["c_7d"] = int(((sub["Tkh_Input"] >= (report_date - pd.Timedelta(days=6))) & (sub["Tkh_Input"] <= report_date)).sum())
            info["c_prev7d"] = int(
                ((sub["Tkh_Input"] >= (report_date - pd.Timedelta(days=13))) & (sub["Tkh_Input"] <= (report_date - pd.Timedelta(days=7)))).sum()
            )
        valid_fac = sub["Fasiliti_Pemberitahu"][
            ~sub["Fasiliti_Pemberitahu"].astype(str).str.upper().isin(["TIDAK DINYATAKAN", "DALAM SEMAKAN", "-", "NAN", ""])
        ]
        if not valid_fac.empty:
            info["top_fac"] = str(valid_fac.mode().iloc[0])
        ages = pd.to_numeric(sub["Umur"], errors="coerce").dropna()
        if not ages.empty:
            info["age_txt"] = (
                f"{int(round(ages.median()))} thn"
                if len(ages) == 1
                else f"Median {int(round(ages.median()))} thn ({int(ages.min())}–{int(ages.max())} thn)"
            )
        return info

    # 1. Wabak Aktif, Wabak Terkini atau Laporan Akhir Tertunggak daripada LAPORAN WABAK
    if df_outbreaks is not None and not df_outbreaks.empty:
        for _, rw in df_outbreaks.iterrows():
            is_act = str(rw["Status_Wabak"]).upper() == "AKTIF"
            due_dt = pd.Timestamp(rw["Due_JKN"]) if pd.notna(rw["Due_JKN"]) else pd.NaT
            st_lap_up = str(rw["Status_Laporan"]).strip().upper()
            is_overdue_rep = (st_lap_up == "BELUM") and pd.notna(due_dt) and (due_dt.normalize() <= report_date + pd.Timedelta(days=3))
            is_recent_w = pd.notna(rw["Tkh_Kejadian"]) and ((report_date - pd.Timestamp(rw["Tkh_Kejadian"]).normalize()).days <= 21)

            if not (is_act or is_overdue_rep or is_recent_w):
                continue

            peny_str = str(rw["Penyakit"])
            lok_raw = str(rw["Lokaliti"]).strip()
            c_stats = _get_case_slice_stats(lok_raw, peny_str)

            t_mula = pd.Timestamp(rw["Tkh_Kejadian"]).normalize() if pd.notna(rw["Tkh_Kejadian"]) else report_date
            t_ons_last = pd.Timestamp(rw["Tkh_Onset_Akhir"]).normalize() if pd.notna(rw["Tkh_Onset_Akhir"]) else pd.NaT
            t_tamat = pd.Timestamp(rw["Tkh_Tamat"]).normalize() if pd.notna(rw["Tkh_Tamat"]) else pd.NaT

            # Penyebut tempoh penularan: guna tarikh tamat sebenar jika wabak telah TAMAT, atau tarikh laporan jika masih AKTIF
            end_vel_dt = report_date if is_act else (t_tamat if (pd.notna(t_tamat) and t_tamat >= t_mula) else report_date)
            tempoh = max(int((end_vel_dt - t_mula).days), 1)
            kes = max(int(rw["Bil_Kes"]), 1)
            vel = kes / tempoh

            terdedah_val = int(rw["Terdedah"]) if (pd.notna(rw["Terdedah"]) and float(rw["Terdedah"]) > 0) else None
            ar_val = float(rw["Attack_Rate_Pct"]) if pd.notna(rw["Attack_Rate_Pct"]) else (
                round((kes / terdedah_val) * 100.0, 2) if terdedah_val else 0.0
            )
            premis = str(rw["Jenis_Premis"]).upper()
            penutupan_str = str(rw.get("Penutupan", "TIDAK")).upper()
            final_diag = str(rw.get("Final_Diagnosa", peny_str))
            is_inst = any(k in premis for k in ["SEK", "TASKA", "TADIKA", "ASRAMA", "PUSAT JAGAAN", "INSTITUSI"])
            hp = bool(rw["High_Priority"])
            ip_days = int(rw["IP_Wabak_Hari"]) if pd.notna(rw["IP_Wabak_Hari"]) else c_stats["ip_hari"]

            vel_pts = vel * 30.0
            ar_pts = ar_val * 0.8
            p_vel = min(max(vel_pts, ar_pts), 35.0)
            p_cas = min(kes * 3.5, 30.0)
            p_exp = 20.0 if is_inst else min(tempoh * 0.7, 20.0)
            p_bon = 15 if (is_act and hp) else (12 if is_act else (10 if is_overdue_rep else 5))
            score = min(100, int(round(p_vel + p_cas + p_exp + p_bon)))

            rate_d = max(vel * 0.6, kes / 14.0)
            proj_14d = rate_d * 14.0 if is_act else 0.0
            ci_l = max(0.0, proj_14d - 1.96 * np.sqrt(max(proj_14d, 0.5))) if is_act else 0.0
            ci_u = (proj_14d + 1.96 * np.sqrt(max(proj_14d, 0.5))) if is_act else 0.0

            seen_loks.add((lok_raw, peny_str))

            ar_denom_txt = (
                f"Attack Rate = Pengangka <b>{kes} kes</b> ÷ Penyebut <b>{terdedah_val:,} orang terdedah</b> di {html.escape(premis)} × 100 = <b>{ar_val:.2f}%</b> (skor AR = {ar_val:.2f} × 0.8 = {ar_pts:.1f})"
                if terdedah_val
                else f"Attack Rate = <b>{ar_val:.2f}%</b> (populasi terdedah tidak dinyatakan; skor AR = {ar_pts:.1f})"
            )
            vel_explain = (
                f"Velocity = Pengangka <b>{kes} kes</b> ÷ Penyebut <b>{tempoh} hari aktif</b> ({fmt_date_short(t_mula)} → {fmt_date_short(end_vel_dt)}) = <b>{vel:.2f} kes/hari</b> "
                f"(skor Velocity = {vel:.2f} × 30 = {vel_pts:.1f}).<br>"
                f"{ar_denom_txt}.<br>"
                f"Formula mengambil nilai tertinggi: min(max({vel_pts:.1f}, {ar_pts:.1f}), 35) = <b>{p_vel:.1f} / 35</b>."
            )
            cas_explain = (
                f"min(Pengangka <b>{kes} kes wabak</b> × 3.5 mata/kes, Penyebut had 30) = <b>{p_cas:.1f} / 30</b> "
                f"(mencapai had penuh 30/30 pada ≥9 kes kerana setiap kes menggandakan beban saringan kontak rapat PPKP)."
            )
            exp_explain = (
                f"Premis <b>{html.escape(premis)}</b> dikelaskan sebagai <b>Institusi Berketumpatan Tinggi</b> → diberi skor penuh <b>20.0 / 20</b> "
                f"(kontak rapat berterusan dalam ruang tertutup & risiko penutupan Seksyen 18 Akta 342; pemantauan wajib 2× inkubasi = <b>{ip_days} hari</b>)."
                if is_inst
                else f"Premis bukan institusi (<b>{html.escape(premis)}</b>): min(Tempoh <b>{tempoh} hari</b> × 0.7, 20) = <b>{p_exp:.1f} / 20</b> "
                f"(diukur berbanding tempoh pemantauan 2× inkubasi {html.escape(peny_str)} selama <b>{ip_days} hari</b>)."
            )
            if is_act and hp:
                bon_explain = f"<b>+15 / 15</b> kerana <b>{html.escape(peny_str)}</b> ialah Penyakit Keutamaan Tinggi POA CDC yang masih berstatus <b>WABAK AKTIF</b> (wajib respon kecemasan segera)."
            elif is_act:
                bon_explain = f"<b>+12 / 15</b> kerana rantaian penularan wabak masih <b>AKTIF</b> (belum melepasi tarikh tamat pemantauan {fmt_date_short(t_tamat)})."
            elif is_overdue_rep:
                bon_explain = f"<b>+10 / 15</b> kerana <b>Laporan Akhir Wabak BELUM dihantar</b> dan menghampiri/melepasi tarikh akhir 1 bulan dari Last Onset ({fmt_date_short(due_dt)})."
            else:
                bon_explain = "<b>+5 / 15</b> bagi pemantauan pasca-wabak terkini dalam tempoh 21 hari terakhir."

            pois_explain = (
                f"Kadar harian λ = max(0.6 × Velocity {vel:.2f}, Pengangka {kes} kes ÷ Penyebut 14 hari) = <b>{rate_d:.2f} kes/hari</b>; "
                f"Unjuran +14h = 14 hari × {rate_d:.2f} = <b>{proj_14d:.1f} kes</b> (95% CI: <b>{ci_l:.1f} – {ci_u:.1f} kes</b>)."
                if is_act
                else "Wabak telah berstatus <b>TAMAT</b> → unjuran kes baharu +14 hari ditetapkan <b>0.0 kes</b> (fokus pada penghantaran Laporan Akhir & pemantauan semula)."
            )

            risk_items.append({
                "source_type": "WABAK RASMI (BUKU KERJA WABAK)",
                "score": score,
                "vel": round(vel, 2),
                "lok_raw": lok_raw,
                "lok_disp": clean_locality_display(lok_raw),
                "penyakit": peny_str,
                "final_diag": final_diag,
                "sub_unit": str(rw["Sub_Unit"]),
                "ref_id": str(rw["No_Rujukan"]),
                "status_label": "WABAK AKTIF" if is_act else ("LAPORAN BELUM HANTAR" if is_overdue_rep else "WABAK TERKINI"),
                "kes": kes,
                "terdedah": terdedah_val,
                "tempoh": tempoh,
                "ar_pct": ar_val,
                "premis": premis,
                "penutupan": penutupan_str,
                "st_laporan": st_lap_up,
                "due_str": fmt_date_short(due_dt),
                "t_ons_str": fmt_date_short(t_ons_last),
                "t_tamat_str": fmt_date_short(t_tamat),
                "io": str(rw["Pegawai_Penyiasat"]),
                "sla_jam": c_stats["sla_jam"],
                "ip_days": ip_days,
                "high_prio": hp,
                "c_stats": c_stats,
                "p_vel": p_vel,
                "p_cas": p_cas,
                "p_exp": p_exp,
                "p_bon": p_bon,
                "vel_explain": vel_explain,
                "cas_explain": cas_explain,
                "exp_explain": exp_explain,
                "bon_explain": bon_explain,
                "pois_explain": pois_explain,
                "proj_14d": round(proj_14d, 1),
                "ci_l": round(ci_l, 1),
                "ci_u": round(ci_u, 1),
                "t_mula_str": fmt_date_short(t_mula),
            })

    # 2. Kluster Aktif Semasa & Kes Keutamaan Tinggi / Daftar >72j daripada pangkalan data kes harian
    if df_cases is not None and not df_cases.empty:
        recent_win = df_cases[
            (df_cases["Tkh_Input"].notna())
            & (df_cases["Tkh_Input"] >= (report_date - pd.Timedelta(days=28)))
            & (df_cases["Tkh_Input"] <= report_date)
            & (df_cases["Status_Kes"].isin(["DAFTAR KES", "DAFTAR NOTIFIKASI", "BELUM AMBIL TINDAKAN"]))
            & (df_cases["Lokaliti"] != "TIADA LOKALITI")
        ].copy()

        for (lok, peny), grp in recent_win.groupby(["Lokaliti", "Penyakit"]):
            if (lok, peny) in seen_loks:
                continue
            ip_days = int(grp["IP_Wabak_Hari"].iloc[0]) if grp["IP_Wabak_Hari"].notna().any() else 14
            sla_jam = int(grp["SLA_Jam"].iloc[0]) if grp["SLA_Jam"].notna().any() else 72
            sub_ip = grp[grp["Tkh_Input"] >= (report_date - pd.Timedelta(days=ip_days))]
            if sub_ip.empty:
                continue

            is_hp = bool(sub_ip["High_Priority"].any())
            n_gt72 = int(sub_ip["Lewat_72Jam"].sum()) if "Lewat_72Jam" in sub_ip.columns else 0
            if len(sub_ip) < 2 and not is_hp and n_gt72 == 0:
                continue

            c_stats = _get_case_slice_stats(lok, peny)
            t_m = sub_ip["Tkh_Input"].min().normalize()
            t_ons_max = sub_ip["Tkh_Onset"].max() if sub_ip["Tkh_Onset"].notna().any() else pd.NaT
            t_end_est = t_m + pd.Timedelta(days=ip_days)
            tempoh = max(int((report_date - t_m).days), 1)
            kes = len(sub_ip)
            vel = kes / tempoh
            c_7d = int((sub_ip["Tkh_Input"] >= (report_date - pd.Timedelta(days=6))).sum())

            vel_pts = vel * 32.0
            cas_pts = c_7d * 7.5 + n_gt72 * 8.0
            p_vel = min(vel_pts, 35.0)
            p_cas = min(cas_pts, 30.0)
            p_exp = min(tempoh * 0.8, 20.0)
            p_bon = 15 if is_hp else (10 if n_gt72 > 0 else 5)
            score = min(100, int(round(p_vel + p_cas + p_exp + p_bon)))

            rate_d = max(c_7d / 7.0, vel * 0.5)
            proj_14d = rate_d * 14.0
            ci_l = max(0.0, proj_14d - 1.96 * np.sqrt(max(proj_14d, 0.5)))
            ci_u = proj_14d + 1.96 * np.sqrt(max(proj_14d, 0.5))

            st_lbl = "KEUTAMAAN TINGGI" if is_hp else ("DAFTAR >72J" if n_gt72 > 0 else "KLUSTER AKTIF")

            vel_explain = (
                f"Velocity = Pengangka <b>{kes} kes dalam tetingkap 2× inkubasi ({ip_days}h)</b> ÷ Penyebut <b>{tempoh} hari penularan</b> "
                f"(sejak kes pertama {fmt_date_short(t_m)} hingga {fmt_date_short(report_date)}) = <b>{vel:.2f} kes/hari</b>.<br>"
                f"Formula: min({vel:.2f} × 32, Penyebut had 35) = <b>{p_vel:.1f} / 35</b>."
            )
            cas_explain = (
                f"min((Kes 7-Hari Terkini <b>{c_7d}</b> × 7.5) + (Daftar Kes >72j <b>{n_gt72}</b> × 8.0), Penyebut had 30) = "
                f"min({cas_pts:.1f}, 30) = <b>{p_cas:.1f} / 30</b> "
                f"(mengukur pecutan kes baharu minggu ini serta risiko kelewatan pendaftaran kes)."
            )
            exp_explain = (
                f"min(Tempoh aktif <b>{tempoh} hari</b> × 0.8, Penyebut had 20) = <b>{p_exp:.1f} / 20</b> "
                f"(diukur berbanding tetingkap pemantauan wajib 2× tempoh inkubasi <b>{html.escape(str(peny))}</b> iaitu <b>{ip_days} hari</b>)."
            )
            if is_hp:
                bon_explain = f"<b>+15 / 15</b> kerana <b>{html.escape(str(peny))}</b> tersenarai sebagai Penyakit Keutamaan Tinggi CDC (wajib siasatan/kawalan ≤{sla_jam} jam walaupun 1 kes)."
            elif n_gt72 > 0:
                bon_explain = f"<b>+10 / 15</b> kerana terdapat <b>{n_gt72} Daftar Kes melebihi SLA 72 jam</b> di lokaliti ini."
            else:
                bon_explain = f"<b>+5 / 15</b> kerana pengelompokan ≥2 kes aktif dikesan dalam tempoh 2× inkubasi ({ip_days} hari)."

            pois_explain = (
                f"Kadar harian λ = max(Pengangka <b>{c_7d} kes 7h</b> ÷ Penyebut <b>7 hari</b>, 0.5 × Velocity {vel:.2f}) = <b>{rate_d:.2f} kes/hari</b> "
                f"(penyebut 7 menormalkan purata kes harian minggu terkini).<br>"
                f"Unjuran +14h = 14 hari × {rate_d:.2f} = <b>{proj_14d:.1f} kes</b> (95% CI: 14λ ± 1.96√14λ = <b>{ci_l:.1f} – {ci_u:.1f} kes</b>)."
            )

            risk_items.append({
                "source_type": "KLUSTER KES HARIAN (E-NOTIS / IN-HOUSE)",
                "score": score,
                "vel": round(vel, 2),
                "lok_raw": str(lok),
                "lok_disp": clean_locality_display(lok),
                "penyakit": str(peny),
                "final_diag": str(peny),
                "sub_unit": str(sub_ip["Sub_Unit"].iloc[0]),
                "ref_id": f"KLUSTER-{str(peny)[:5]}",
                "status_label": st_lbl,
                "kes": kes,
                "terdedah": None,
                "tempoh": tempoh,
                "ar_pct": 0.0,
                "premis": "KOMUNITI / LOKALITI",
                "penutupan": "-",
                "st_laporan": "-",
                "due_str": "-",
                "t_ons_str": fmt_date_short(t_ons_max),
                "t_tamat_str": fmt_date_short(t_end_est),
                "io": str(sub_ip["Pegawai_Penyiasat"].iloc[0]),
                "sla_jam": sla_jam,
                "ip_days": ip_days,
                "high_prio": is_hp,
                "c_stats": c_stats,
                "p_vel": p_vel,
                "p_cas": p_cas,
                "p_exp": p_exp,
                "p_bon": p_bon,
                "vel_explain": vel_explain,
                "cas_explain": cas_explain,
                "exp_explain": exp_explain,
                "bon_explain": bon_explain,
                "pois_explain": pois_explain,
                "proj_14d": round(proj_14d, 1),
                "ci_l": round(ci_l, 1),
                "ci_u": round(ci_u, 1),
                "t_mula_str": fmt_date_short(t_mula if "t_mula" in locals() else t_m),
            })
            risk_items[-1]["t_mula_str"] = fmt_date_short(t_m)

    for it in risk_items:
        sc = it["score"]
        if sc >= 70:
            it["tier"] = "KRITIKAL"
            it["tier_cls"] = "risk-card-kritikal"
            it["tier_icon"] = "🔴"
            it["badge_bg"] = "#fee2e2"
            it["badge_fg"] = "#991b1b"
            it["tier_reason"] = (
                f"Skor Pengangka <b>{sc}</b> melepasi ambang ≥70 daripada Penyebut <b>100</b>: menandakan penularan berkelajuan tinggi, "
                f"premis institusi berisiko tinggi, atau penyakit keutamaan segera ({html.escape(it['penyakit'])} — SLA ≤{it['sla_jam']} jam). "
                "Wajib mobilisasi siasatan lapangan, saringan kontak & kawalan sanitasi segera."
            )
        elif sc >= 45:
            it["tier"] = "TINGGI"
            it["tier_cls"] = "risk-card-tinggi"
            it["tier_icon"] = "🟠"
            it["badge_bg"] = "#fef3c7"
            it["badge_fg"] = "#92400e"
            it["tier_reason"] = (
                f"Skor Pengangka <b>{sc}</b> berada dalam julat 45–69 daripada Penyebut <b>100</b>: kluster institusi/komuniti aktif atau "
                "tindakan laporan/SLA yang memerlukan pemantauan rapi PPKP supaya tidak meningkat ke tahap Kritikal."
            )
        else:
            it["tier"] = "SEDERHANA"
            it["tier_cls"] = "risk-card-sederhana"
            it["tier_icon"] = "🔵"
            it["badge_bg"] = "#e0f2fe"
            it["badge_fg"] = "#075985"
            it["tier_reason"] = (
                f"Skor Pengangka <b>{sc}</b> berada dalam julat 0–44 daripada Penyebut <b>100</b>: kluster terkawal dalam tempoh pemantauan "
                f"2× tempoh inkubasi ({it['ip_days']} hari bagi {html.escape(it['penyakit'])})."
            )

    risk_items.sort(key=lambda x: (x["score"], x["kes"]), reverse=True)
    return risk_items[:16]


def render_front_risk_radar_html(df_cases, df_outbreaks, report_date):
    risk_items = compute_active_surveillance_risk_items(df_cases, df_outbreaks, report_date)
    if not risk_items:
        return "", []

    cards_html = []
    clickable_items = []

    for idx_rk, it in enumerate(risk_items):
        clickable_items.append((it["lok_raw"], it["penyakit"]))
        lok_esc = html.escape(it["lok_disp"])
        peny_esc = html.escape(it["penyakit"])
        cs = it["c_stats"]
        terdedah_disp = f"{it['terdedah']:,} orang" if it["terdedah"] else "Tiada rekod populasi tertutup"
        mom_diff = cs["c_7d"] - cs["c_prev7d"]
        mom_lbl = f"{mom_diff:+d} kes ({cs['c_7d']} kes 7H kini vs {cs['c_prev7d']} kes 7H lalu)"
        hp_txt = "YA (Respon Segera Wajib)" if it["high_prio"] else "Piawai mengikut garis panduan CDC"

        extra_ob_line = (
            f"• <b>Populasi Terdedah & Attack Rate:</b> {it['kes']} kes / {terdedah_disp} (AR: <b>{it['ar_pct']:.2f}%</b>) | Penutupan Akta 342: <b>{html.escape(it['penutupan'])}</b><br>"
            f"• <b>Status Laporan Akhir:</b> <b>{html.escape(it['st_laporan'])}</b> (Due +1 Bulan Last Onset: <b>{html.escape(it['due_str'])}</b>)<br>"
            if "WABAK RASMI" in it["source_type"]
            else ""
        )

        bubble_html = (
            f'<div class="ai-tooltip-bubble">'
            f'<div class="tooltip-title">{it["tier_icon"]} #{idx_rk + 1} [{peny_esc}] {lok_esc} — {it["tier"]} ({it["score"]}/100)</div>'
            f'<div class="tooltip-section">'
            f'<b>📍 Profil Spesifik Lokaliti & Penyakit Ini:</b><br>'
            f'• <b>Sumber Pengesanan:</b> {html.escape(it["source_type"])} (Rujukan: <b>{html.escape(it["ref_id"])}</b>)<br>'
            f'• <b>Sub-Unit & Penyakit:</b> {html.escape(it["sub_unit"])} — <b>{peny_esc}</b> (Diagnosa: {html.escape(it["final_diag"])})<br>'
            f'• <b>Parameter POA Penyakit Ini:</b> SLA Tindakan <b>≤{it["sla_jam"]} jam</b> | Pemantauan 2× Inkubasi: <b>{it["ip_days"]} hari</b> | Keutamaan Tinggi: <b>{hp_txt}</b><br>'
            f'• <b>Jenis Premis & Garis Masa:</b> <b>{html.escape(it["premis"])}</b> | Mula: <b>{it["t_mula_str"]}</b> | Onset Akhir: <b>{it["t_ons_str"]}</b> | Tamat/Jangkaan: <b>{it["t_tamat_str"]}</b><br>'
            f'{extra_ob_line}'
            f'• <b>Rekod Kes di Lokaliti Ini:</b> Daftar Kes: <b>{cs["n_dk"]}</b> • Dalam Siasatan: <b>{cs["n_pend"]}</b> • Abai: <b>{cs["n_ab"]}</b> • Daftar >72j: <b>{cs["n_gt72"]}</b><br>'
            f'• <b>Momentum Mingguan & Demografi:</b> {mom_lbl} | Umur: <b>{html.escape(cs["age_txt"])}</b><br>'
            f'• <b>Fasiliti Pemberitahu Utama:</b> {html.escape(cs["top_fac"])} | <b>Pegawai Penyiasat (IO):</b> {html.escape(it["io"])}'
            f'</div>'
            f'<div class="tooltip-section">'
            f'<b>🧭 Mengapa Skor Dikira Begini & Rasional Penyebut (/100)?</b><br>'
            f'{it["tier_reason"]}<br>'
            f'<span style="color:#cbd5e1;font-size:0.77rem;"><i>Mengapa Penyebut Ditetapkan 100?</i> Indeks triaj membahagikan <b>100 mata</b> kepada 4 pemberat epidemiologi '
            f'(<b>35</b> Kelajuan + <b>30</b> Beban Kes + <b>20</b> Risiko Premis/Tempoh + <b>15</b> Keutamaan Klinikal = <b>100</b>) supaya pelbagai penyakit berbeza '
            f'(cth: Influenza di sekolah vs Mpox/Difteria vs HFMD di Taska) dapat dibandingkan secara adil di atas satu skala tindakan yang seragam.</span>'
            f'</div>'
            f'<div class="tooltip-section"><b>🧮 Audit Pengangka (Numerator) & Penyebut (Denominator) 4 Komponen:</b>'
            f'<div class="tooltip-formula">'
            f'<b>1. Halaju (Velocity) / Attack Rate — [{it["p_vel"]:.1f} / 35 mata]:</b><br>'
            f'{it["vel_explain"]}<br>'
            f'<i>Sebab Penyebut 35:</i> Pemberat terbesar (35%) kerana kelajuan jangkitan harian menentukan risiko letusan luar kawalan.<br><br>'
            f'<b>2. Beban Kes, Lonjakan 7H & Tunggakan SLA — [{it["p_cas"]:.1f} / 30 mata]:</b><br>'
            f'{it["cas_explain"]}<br>'
            f'<i>Sebab Penyebut 30:</i> Mewakili 30% skor untuk menggambarkan beban sebenar saringan kontak & keperluan kawalan di lokasi.<br><br>'
            f'<b>3. Risiko Premis Institusi & Tempoh 2× Inkubasi — [{it["p_exp"]:.1f} / 20 mata]:</b><br>'
            f'{it["exp_explain"]}<br>'
            f'<i>Sebab Penyebut 20:</i> Mewakili 20% skor kerana institusi padat (Sekolah/Taska) mempunyai kontak rapat berterusan yang tinggi.<br><br>'
            f'<b>4. Bonus Keutamaan Penyakit POA & Status Operasi — [+{it["p_bon"]} / 15 mata]:</b><br>'
            f'{it["bon_explain"]}<br>'
            f'<i>Sebab Penyebut 15:</i> Mewakili 15% skor sebagai pemecah seri klinikal supaya penyakit berbahaya kekal diberi keutamaan tertinggi.<br><br>'
            f'<b>JUMLAH SKOR TRIAJ = round({it["p_vel"]:.1f} + {it["p_cas"]:.1f} + {it["p_exp"]:.1f} + {it["p_bon"]}) = {it["score"]} / 100 ({it["tier"]})</b>'
            f'</div></div>'
            f'<div class="tooltip-current">'
            f'<b>📈 Metodologi Unjuran Poisson (+14 Hari) di Lokaliti Ini:</b><br>'
            f'{it["pois_explain"]}'
            f'<div style="margin-top:6px;color:#7dd3fc;font-weight:700;">👆 Klik kad ini untuk membuka Analisis Lokaliti / Institusi penuh →</div>'
            f'</div></div>'
        )
        cards_html.append(
            f'<div class="ai-hover-card risk-exec-card {it["tier_cls"]}" data-rk-idx="{idx_rk}" title="Klik untuk analisis {lok_esc}">'
            f'<span class="risk-card-shine"></span>'
            f'<div class="risk-card-top">'
            f'<span class="risk-card-rank">#{idx_rk + 1} • {peny_esc}</span>'
            f'<span class="risk-card-badge" style="background:{it["badge_bg"]};color:{it["badge_fg"]};">{it["tier"]}</span>'
            f'<span class="risk-card-score">{it["score"]}<small>/100</small></span>'
            f"</div>"
            f'<div class="risk-card-lok">{lok_esc}</div>'
            f'<div class="risk-card-meta">'
            f'<span><b>{it["kes"]}</b> kes • {html.escape(it["status_label"])}</span>'
            f'<span class="risk-card-proj">+14h: <b>{it["proj_14d"]:.1f}</b> ↗</span>'
            f"</div>"
            f"{bubble_html}"
            f"</div>"
        )

    n_k = sum(1 for x in risk_items if x["tier"] == "KRITIKAL")
    n_t = sum(1 for x in risk_items if x["tier"] == "TINGGI")
    n_s = sum(1 for x in risk_items if x["tier"] == "SEDERHANA")

    radar_html = (
        '<div class="risk-radar-strip">'
        '<div class="risk-radar-header">'
        '<div class="risk-radar-title-group">'
        '<span class="risk-radar-eyebrow">LIVE TRIAGE • SURVEILLANCEWATCH</span>'
        '<span class="risk-radar-title">Radar Risiko Wabak, Institusi & Kes Keutamaan CDC</span>'
        '<span class="risk-radar-sub">(Arah kursor untuk audit penuh pengangka/penyebut • Klik kad untuk buka lokaliti/premis)</span>'
        "</div>"
        '<div class="risk-radar-counts">'
        f'<span class="rc-chip rc-krit">● {n_k} Kritikal</span>'
        f'<span class="rc-chip rc-tinggi">● {n_t} Tinggi</span>'
        f'<span class="rc-chip rc-sed">● {n_s} Sederhana</span>'
        "</div></div>"
        f'<div class="risk-radar-grid">{"".join(cards_html)}</div>'
        "</div>"
    )
    return radar_html, clickable_items


def build_survelan_wabak_tables(df_outbreaks, df_cases, report_date):
    report_date = pd.Timestamp(report_date).normalize()
    aktif_rows, tamat_rows, belum_lap_rows = [], [], []

    if df_outbreaks is not None and not df_outbreaks.empty:
        for _, r in df_outbreaks.iterrows():
            st_w = str(r["Status_Wabak"]).upper()
            st_lap = str(r["Status_Laporan"]).upper()
            t_m = pd.Timestamp(r["Tkh_Kejadian"]).normalize() if pd.notna(r["Tkh_Kejadian"]) else pd.NaT
            t_ons = pd.Timestamp(r["Tkh_Onset_Akhir"]).normalize() if pd.notna(r["Tkh_Onset_Akhir"]) else t_m
            t_end = pd.Timestamp(r["Tkh_Tamat"]).normalize() if pd.notna(r["Tkh_Tamat"]) else pd.NaT
            due_jkn = (
                pd.Timestamp(r["Due_JKN"]).normalize()
                if ("Due_JKN" in r and pd.notna(r["Due_JKN"]))
                else ((t_end + pd.Timedelta(days=25)).normalize() if pd.notna(t_end) else pd.NaT)
            )
            due_kkm = (
                pd.Timestamp(r["Due_KKM"]).normalize()
                if ("Due_KKM" in r and pd.notna(r["Due_KKM"]))
                else ((t_end + pd.Timedelta(days=29)).normalize() if pd.notna(t_end) else pd.NaT)
            )

            if st_w != "TAMAT":
                baki_akt = int((due_kkm - report_date).days) if pd.notna(due_kkm) else 0
                lewat_txt = f"WABAK AKTIF (BAKI {max(baki_akt, 0)}H)" if pd.notna(due_kkm) else "WABAK AKTIF"
                lewat_state = "AKTIF"
                diff_kkm = -999
            elif pd.notna(due_kkm):
                diff_kkm = int((report_date - due_kkm).days)
                diff_jkn = int((report_date - due_jkn).days) if pd.notna(due_jkn) else -1
                if diff_kkm > 0:
                    lewat_txt = f"LEWAT {diff_kkm} HARI"
                    lewat_state = "LEWAT"
                elif diff_kkm == 0:
                    lewat_txt = "DUE HARI INI"
                    lewat_state = "DUE"
                elif diff_jkn > 0:
                    lewat_txt = f"ZON JKN (BAKI {abs(diff_kkm)}H)"
                    lewat_state = "DUE"
                else:
                    lewat_txt = f"BAKI {abs(diff_kkm)} HARI"
                    lewat_state = "DALAM_TEMPOH"
            else:
                lewat_txt = "-"
                lewat_state = "DALAM_TEMPOH"
                diff_kkm = -99

            row_dict = {
                "NO RUJUKAN": str(r["No_Rujukan"]),
                "ME": f"ME{int(r['ME_Wabak']):02d}",
                "SUB-UNIT": str(r["Sub_Unit"]),
                "PENYAKIT": str(r["Penyakit"]),
                "LOKALITI / PREMIS": clean_locality_display(r["Lokaliti"]),
                "_lok_raw": str(r["Lokaliti"]).strip(),
                "JENIS PREMIS": str(r["Jenis_Premis"]),
                "BIL KES": int(r["Bil_Kes"]),
                "TARIKH MULA": fmt_date_short(t_m),
                "ONSET TERAKHIR": fmt_date_short(t_ons),
                "TARIKH TAMAT": fmt_date_short(t_end),
                "DUE JKN (+25H)": fmt_date_short(due_jkn),
                "LAST HANTAR LAPORAN": fmt_date_short(due_kkm),
                "STATUS LEWAT": lewat_txt,
                "_lewat_state": lewat_state,
                "_diff_due": diff_kkm,
                "IO": str(r["Pegawai_Penyiasat"]),
                "STATUS": st_w,
            }
            if st_w == "AKTIF":
                aktif_rows.append(row_dict)
            elif pd.notna(t_end) and (report_date - pd.Timedelta(days=21) <= t_end <= report_date + pd.Timedelta(days=7)):
                tamat_rows.append(row_dict)

            if st_lap == "BELUM":
                belum_lap_rows.append(row_dict)

    if df_cases is not None and not df_cases.empty:
        hp_rec = df_cases[
            df_cases["High_Priority"]
            & (df_cases["Status_Kes"].isin(["DAFTAR KES", "DAFTAR NOTIFIKASI", "BELUM AMBIL TINDAKAN"]))
            & (df_cases["Tkh_Input"].notna())
            & (df_cases["Tkh_Input"] >= (report_date - pd.Timedelta(days=14)))
        ]
        existing_loks = {x["_lok_raw"] for x in aktif_rows}
        for (lok, peny), grp in hp_rec.groupby(["Lokaliti", "Penyakit"]):
            if str(lok) in existing_loks:
                continue
            t_in_m = grp["Tkh_Input"].min()
            ip_d = int(grp["IP_Wabak_Hari"].iloc[0])
            aktif_rows.append({
                "NO RUJUKAN": f"ALERT/{peny[:5]}/{int(grp['Epid_Minggu'].iloc[0]):02d}",
                "ME": f"ME{int(grp['Epid_Minggu'].iloc[0]):02d}",
                "SUB-UNIT": str(grp["Sub_Unit"].iloc[0]),
                "PENYAKIT": str(peny),
                "LOKALITI / PREMIS": clean_locality_display(lok),
                "_lok_raw": str(lok),
                "JENIS PREMIS": "KES KEUTAMAAN",
                "BIL KES": len(grp),
                "TARIKH MULA": fmt_date_short(t_in_m),
                "ONSET TERAKHIR": fmt_date_short(grp["Tkh_Onset"].max() if grp["Tkh_Onset"].notna().any() else t_in_m),
                "TARIKH TAMAT": fmt_date_short(t_in_m + pd.Timedelta(days=ip_d)),
                "DUE JKN (+25H)": "-",
                "LAST HANTAR LAPORAN": "-",
                "STATUS LEWAT": "-",
                "_lewat_state": "AKTIF",
                "_diff_due": -999,
                "IO": str(grp["Pegawai_Penyiasat"].iloc[0]),
                "STATUS": "KEUTAMAAN",
            })

    df_akt = pd.DataFrame(aktif_rows)
    if not df_akt.empty:
        df_akt["BIL"] = range(1, len(df_akt) + 1)
    df_tmt = pd.DataFrame(tamat_rows)
    if not df_tmt.empty:
        df_tmt["BIL"] = range(1, len(df_tmt) + 1)
    df_blm = pd.DataFrame(belum_lap_rows)
    if not df_blm.empty:
        df_blm = df_blm.sort_values(by="_diff_due", ascending=False).reset_index(drop=True)
        df_blm["BIL"] = range(1, len(df_blm) + 1)

    return df_akt, df_tmt, df_blm


def render_survelan_wabak_html(df_akt, df_tmt, df_blm, report_date):
    clickable_rows = []
    row_idx = 0

    hdr_cells = (
        '<th class="sw-col-hdr" style="width:38px;">BIL</th>'
        '<th class="sw-col-hdr" style="width:62px;">ME</th>'
        '<th class="sw-col-hdr" style="width:125px;">PENYAKIT</th>'
        '<th class="sw-col-hdr" style="width:115px;">SUB-UNIT</th>'
        '<th class="sw-col-hdr">LOKALITI / INSTITUSI KEJADIAN</th>'
        '<th class="sw-col-hdr" style="width:115px;">JENIS PREMIS</th>'
        '<th class="sw-col-hdr" style="width:62px;">BIL<br>KES</th>'
        '<th class="sw-col-hdr" style="width:86px;">TARIKH<br>KEJADIAN</th>'
        '<th class="sw-col-hdr" style="width:86px;">TARIKH<br>TAMAT</th>'
        '<th class="sw-col-hdr" style="width:135px;">PEGAWAI<br>PENYIASAT (IO)</th>'
    )

    hdr_lap_cells = (
        '<th class="sw-col-hdr" style="width:38px;">BIL</th>'
        '<th class="sw-col-hdr" style="width:56px;">ME</th>'
        '<th class="sw-col-hdr" style="width:116px;">PENYAKIT</th>'
        '<th class="sw-col-hdr">LOKALITI / INSTITUSI KEJADIAN</th>'
        '<th class="sw-col-hdr" style="width:88px;">ONSET<br>TERAKHIR</th>'
        '<th class="sw-col-hdr" style="width:88px;">TARIKH TAMAT<br>WABAK (2×IP)</th>'
        '<th class="sw-col-hdr" style="width:94px;">LAST HANTAR<br>LAPORAN (30H)</th>'
        '<th class="sw-col-hdr" style="width:142px;background:#fecaca !important;color:#7f1d1d !important;">STATUS KELEWATAN<br>(HARI)</th>'
        '<th class="sw-col-hdr" style="width:54px;">BIL<br>KES</th>'
        '<th class="sw-col-hdr" style="width:132px;">PEGAWAI<br>PENYIASAT (IO)</th>'
    )

    def build_sec_rows(df_sec, status_bg, status_fg):
        nonlocal row_idx
        if df_sec is None or df_sec.empty:
            return '<tr><td colspan="10" class="sw-tiada">TIADA REKOD SEMASA</td></tr>'
        parts = []
        for _, r in df_sec.iterrows():
            lok_raw = str(r.get("_lok_raw", r["LOKALITI / PREMIS"]))
            lok_disp = str(r["LOKALITI / PREMIS"])
            clickable_rows.append((lok_raw, str(r["PENYAKIT"])))
            c_idx = row_idx
            row_idx += 1
            parts.append(
                f"<tr>"
                f'<td style="background:{status_bg};color:{status_fg};font-weight:700;text-align:center;">{int(r["BIL"])}</td>'
                f'<td style="background:#f8fafc;font-weight:700;text-align:center;">{html.escape(str(r["ME"]))}</td>'
                f'<td style="background:{status_bg};color:{status_fg};font-weight:700;text-align:left;">{html.escape(str(r["PENYAKIT"]))}</td>'
                f'<td style="background:#f1f5f9;text-align:center;font-weight:600;">{html.escape(str(r["SUB-UNIT"]))}</td>'
                f'<td class="sw-lok-link" data-sw-idx="{c_idx}" title="Klik untuk analisis lokaliti/institusi">{html.escape(lok_disp)}</td>'
                f'<td style="background:#ffffff;text-align:center;">{html.escape(str(r["JENIS PREMIS"]))}</td>'
                f'<td style="background:#ffffff;font-weight:700;text-align:right;">{int(r["BIL KES"])}</td>'
                f'<td style="background:#ffffff;text-align:center;">{html.escape(str(r["TARIKH MULA"]))}</td>'
                f'<td style="background:#ffffff;text-align:center;">{html.escape(str(r["TARIKH TAMAT"]))}</td>'
                f'<td style="background:#ffffff;text-align:left;font-size:0.78rem;">{html.escape(str(r["IO"]))}</td>'
                f"</tr>"
            )
        return "".join(parts)

    def build_belum_lap_rows(df_sec):
        nonlocal row_idx
        if df_sec is None or df_sec.empty:
            return '<tr><td colspan="10" class="sw-tiada">TIADA LAPORAN AKHIR TERTUNGGAK (100% SELESAI)</td></tr>'
        parts = []
        for _, r in df_sec.iterrows():
            lok_raw = str(r.get("_lok_raw", r["LOKALITI / PREMIS"]))
            lok_disp = str(r["LOKALITI / PREMIS"])
            clickable_rows.append((lok_raw, str(r["PENYAKIT"])))
            c_idx = row_idx
            row_idx += 1

            l_state = str(r.get("_lewat_state", "DALAM_TEMPOH"))
            l_txt = html.escape(str(r.get("STATUS LEWAT", "-")))
            if l_state == "LEWAT":
                badge_html = f'<span class="sla-pill-red">🔴 {l_txt}</span>'
                row_tint = "#fef2f2"
                fg_tint = "#991b1b"
            elif l_state == "DUE":
                badge_html = f'<span style="background:#f59e0b;color:#fff;padding:2px 8px;border-radius:999px;font-weight:800;font-size:0.73rem;">🟠 {l_txt}</span>'
                row_tint = "#fffbeb"
                fg_tint = "#92400e"
            elif l_state == "AKTIF":
                badge_html = f'<span style="background:#e0f2fe;color:#0369a1;padding:2px 8px;border-radius:999px;font-weight:700;font-size:0.73rem;">🔵 {l_txt}</span>'
                row_tint = "#f8fafc"
                fg_tint = "#0369a1"
            else:
                badge_html = f'<span class="sla-pill-ok">🟢 {l_txt}</span>'
                row_tint = "#f0fdf4"
                fg_tint = "#166534"

            parts.append(
                f"<tr>"
                f'<td style="background:{row_tint};color:{fg_tint};font-weight:700;text-align:center;">{int(r["BIL"])}</td>'
                f'<td style="background:#f8fafc;font-weight:700;text-align:center;">{html.escape(str(r["ME"]))}</td>'
                f'<td style="background:{row_tint};color:{fg_tint};font-weight:700;text-align:left;">{html.escape(str(r["PENYAKIT"]))}</td>'
                f'<td class="sw-lok-link" data-sw-idx="{c_idx}" title="Klik untuk analisis lokaliti/institusi">{html.escape(lok_disp)}</td>'
                f'<td style="background:#ffffff;text-align:center;">{html.escape(str(r["ONSET TERAKHIR"]))}</td>'
                f'<td style="background:#ffffff;text-align:center;font-weight:600;">{html.escape(str(r["TARIKH TAMAT"]))}</td>'
                f'<td style="background:#ffffff;text-align:center;font-weight:700;">{html.escape(str(r["LAST HANTAR LAPORAN"]))}</td>'
                f'<td style="background:{row_tint};text-align:center;">{badge_html}</td>'
                f'<td style="background:#ffffff;font-weight:700;text-align:right;">{int(r["BIL KES"])}</td>'
                f'<td style="background:#ffffff;text-align:left;font-size:0.78rem;">{html.escape(str(r["IO"]))}</td>'
                f"</tr>"
            )
        return "".join(parts)

    akt_body = build_sec_rows(df_akt, "#fee2e2", "#991b1b")
    tmt_body = build_sec_rows(df_tmt, "#dcfce7", "#166534")
    blm_body = build_belum_lap_rows(df_blm)

    html_out = (
        '<div class="sw-wrapper">'
        f'<div class="sw-title-banner">STATUS WABAK & KEUTAMAAN PENYAKIT BERJANGKIT (PK CHERAS • {fmt_date_short(report_date)})</div>'
        '<table class="sw-table">'
        '<thead><tr><th colspan="10" class="sw-sec-aktif">🚨 SENARAI WABAK AKTIF & KES KEUTAMAAN TINGGI</th></tr>'
        f"<tr>{hdr_cells}</tr></thead><tbody>{akt_body}</tbody></table>"
        '<table class="sw-table">'
        '<thead><tr><th colspan="10" class="sw-sec-tamat">✅ WABAK TAMAT TERKINI (DALAM TEMPOH 21 HARI)</th></tr>'
        f"<tr>{hdr_cells}</tr></thead><tbody>{tmt_body}</tbody></table>"
        '<table class="sw-table">'
        '<thead><tr><th colspan="10" class="sw-sec-lap">⏳ PEMANTAUAN KELEWATAN LAPORAN AKHIR WABAK BELUM HANTAR (KRITERIA: ≤ 30 HARI DARI TARIKH TAMAT WABAK)</th></tr>'
        f"<tr>{hdr_lap_cells}</tr></thead><tbody>{blm_body}</tbody></table>"
        "</div>"
    )
    return html_out, clickable_rows


def render_survelan_wabak_png(df_akt, df_tmt, df_blm, report_date):
    font_dir = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
    f_reg_p = os.path.join(font_dir, "DejaVuSans.ttf")
    f_bld_p = os.path.join(font_dir, "DejaVuSans-Bold.ttf")

    scale = 2
    f_title = ImageFont.truetype(f_bld_p, 15 * scale)
    f_sec = ImageFont.truetype(f_bld_p, 11 * scale)
    f_hdr = ImageFont.truetype(f_bld_p, 9 * scale)
    f_cell = ImageFont.truetype(f_reg_p, 9 * scale)
    f_cell_b = ImageFont.truetype(f_bld_p, 9 * scale)

    col_widths = [w * scale for w in [36, 52, 114, 336, 92, 92, 96, 134, 46, 152]]
    total_w = sum(col_widths)
    headers_std = [
        ["BIL"], ["ME"], ["PENYAKIT"], ["LOKALITI / PREMIS"], ["SUB-UNIT"],
        ["JENIS PREMIS"], ["TKH MULA"], ["TKH TAMAT"], ["KES"], ["IO PENYIASAT"]
    ]
    headers_lap = [
        ["BIL"], ["ME"], ["PENYAKIT"], ["LOKALITI / PREMIS"], ["LAST ONSET"],
        ["TKH TAMAT"], ["LAST HANTAR"], ["KELEWATAN"], ["KES"], ["IO PENYIASAT"]
    ]

    h_title, h_gap, h_sec, h_hdr, h_row, h_tiada, h_space, pad = (
        34 * scale, 6 * scale, 24 * scale, 30 * scale, 24 * scale, 25 * scale, 16 * scale, 10 * scale
    )

    secs = [
        ("WABAK AKTIF & KES KEUTAMAAN TINGGI", "#991b1b", "#fee2e2", df_akt, False),
        ("WABAK TAMAT TERKINI (21 HARI)", "#065f46", "#dcfce7", df_tmt, False),
        ("KELEWATAN LAPORAN AKHIR BELUM HANTAR (<= 30 HARI DARI TARIKH TAMAT WABAK)", "#7c2d12", "#fef3c7", df_blm, True),
    ]

    body_h = sum((len(d) * h_row if (d is not None and not d.empty) else h_tiada) + h_sec + h_hdr for _, _, _, d, _ in secs)
    total_h = pad * 2 + h_title + h_gap + body_h + h_space * 2

    img = Image.new("RGB", (total_w + pad * 2, total_h), "#ffffff")
    draw = ImageDraw.Draw(img)
    b_col = "#334155"
    lw = max(1, scale // 2)

    def draw_c(box, lines, font, fill="#000000"):
        x1, y1, x2, y2 = box
        lhs = [draw.textbbox((0, 0), ln, font=font)[3] - draw.textbbox((0, 0), ln, font=font)[1] for ln in lines]
        sp = 2 * scale
        tot_th = sum(lhs) + sp * (len(lines) - 1)
        cy = y1 + ((y2 - y1) - tot_th) / 2
        for idx, ln in enumerate(lines):
            tw = draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]
            draw.text((x1 + ((x2 - x1) - tw) / 2, cy), ln, font=font, fill=fill)
            cy += lhs[idx] + sp

    def draw_l(box, text, font, fill="#000000"):
        x1, y1, x2, y2 = box
        txt = text[:44] + ".." if len(text) > 46 else text
        th = draw.textbbox((0, 0), txt, font=font)[3] - draw.textbbox((0, 0), txt, font=font)[1]
        draw.text((x1 + 6 * scale, y1 + ((y2 - y1) - th) / 2), txt, font=font, fill=fill)

    y = pad
    x0, x_end = pad, pad + total_w
    draw.rectangle([x0, y, x_end, y + h_title], fill="#065f46", outline=b_col, width=lw)
    draw_c((x0, y, x_end, y + h_title), [f"SURVEILLANCEWATCH PK CHERAS — STATUS WABAK ({fmt_date_short(report_date)})"], f_title, "#ffffff")
    y += h_title + h_gap

    for idx_s, (s_title, s_bg, cell_tint, df_s, is_lap_sec) in enumerate(secs):
        draw.rectangle([x0, y, x_end, y + h_sec], fill=s_bg, outline=b_col, width=lw)
        draw_c((x0, y, x_end, y + h_sec), [s_title], f_sec, "#ffffff")
        y += h_sec

        cx = x0
        active_hdrs = headers_lap if is_lap_sec else headers_std
        for cw, h_lines in zip(col_widths, active_hdrs):
            draw.rectangle([cx, y, cx + cw, y + h_hdr], fill="#d1fae5", outline=b_col, width=lw)
            draw_c((cx, y, cx + cw, y + h_hdr), h_lines, f_hdr, "#064e3b")
            cx += cw
        y += h_hdr

        if df_s is None or df_s.empty:
            draw.rectangle([x0, y, x_end, y + h_tiada], fill="#ffffff", outline=b_col, width=lw)
            draw_c((x0, y, x_end, y + h_tiada), ["TIADA REKOD SEMASA"], f_cell_b, "#475569")
            y += h_tiada
        else:
            for _, r in df_s.iterrows():
                cx = x0
                if is_lap_sec:
                    l_st = str(r.get("_lewat_state", "DALAM_TEMPOH"))
                    st_bg_c = "#fecaca" if l_st == "LEWAT" else ("#fde68a" if l_st == "DUE" else ("#e0f2fe" if l_st == "AKTIF" else "#dcfce7"))
                    st_fg_c = "#991b1b" if l_st == "LEWAT" else ("#92400e" if l_st == "DUE" else ("#0369a1" if l_st == "AKTIF" else "#166534"))
                    vals = [
                        (str(int(r["BIL"])), st_bg_c, "c", f_cell_b, st_fg_c),
                        (str(r["ME"]), "#f8fafc", "c", f_cell_b, "#0f172a"),
                        (str(r["PENYAKIT"]), st_bg_c, "l", f_cell_b, st_fg_c),
                        (str(r["LOKALITI / PREMIS"]), "#ffffff", "l", f_cell, "#0f172a"),
                        (str(r["ONSET TERAKHIR"]), "#ffffff", "c", f_cell, "#0f172a"),
                        (str(r["TARIKH TAMAT"]), "#ffffff", "c", f_cell_b, "#0f172a"),
                        (str(r["LAST HANTAR LAPORAN"]), "#ffffff", "c", f_cell_b, "#0f172a"),
                        (str(r["STATUS LEWAT"]), st_bg_c, "c", f_cell_b, st_fg_c),
                        (str(int(r["BIL KES"])), "#ffffff", "c", f_cell_b, "#0f172a"),
                        (str(r["IO"])[:21], "#ffffff", "l", f_cell, "#0f172a"),
                    ]
                else:
                    vals = [
                        (str(int(r["BIL"])), cell_tint, "c", f_cell_b, "#0f172a"),
                        (str(r["ME"]), "#f8fafc", "c", f_cell_b, "#0f172a"),
                        (str(r["PENYAKIT"]), cell_tint, "l", f_cell_b, "#0f172a"),
                        (str(r["LOKALITI / PREMIS"]), "#ffffff", "l", f_cell, "#0f172a"),
                        (str(r["SUB-UNIT"]), "#f1f5f9", "c", f_cell, "#0f172a"),
                        (str(r["JENIS PREMIS"])[:13], "#ffffff", "c", f_cell, "#0f172a"),
                        (str(r["TARIKH MULA"]), "#ffffff", "c", f_cell, "#0f172a"),
                        (str(r["TARIKH TAMAT"]), "#ffffff", "c", f_cell, "#0f172a"),
                        (str(int(r["BIL KES"])), "#ffffff", "c", f_cell_b, "#0f172a"),
                        (str(r["IO"])[:21], "#ffffff", "l", f_cell, "#0f172a"),
                    ]
                for cw, (txt, bg, al, fn, fg_col) in zip(col_widths, vals):
                    draw.rectangle([cx, y, cx + cw, y + h_row], fill=bg, outline=b_col, width=lw)
                    if al == "c":
                        draw_c((cx, y, cx + cw, y + h_row), [txt], fn, fg_col)
                    else:
                        draw_l((cx, y, cx + cw, y + h_row), txt, fn, fg_col)
                    cx += cw
                y += h_row
        if idx_s < len(secs) - 1:
            y += h_space

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# =========================================================
# ENJIN ANALITIK AI SURVELAN, KPI POA CDC 2026 & AUDIT AKTA 342 / >72 JAM
# =========================================================
def compute_poa_cdc_summary(df_sub, df_ob_sub=None, privacy_on=True, eval_date=None):
    empty_meta = {
        "sla_72j_pct": 0.0,
        "sla_72j_num": 0,
        "sla_72j_den": 0,
        "sla_72j_late": 0,
        "n_achieved": 0,
        "n_total_ind": 0,
        "n_unmet": 0,
        "poa_breach_map": {},
    }
    if df_sub is None or df_sub.empty:
        return pd.DataFrame(), empty_meta

    ref_eval_dt = pd.Timestamp(eval_date).normalize() if eval_date is not None else get_today_malaysia()

    # Analisa Pematuhan Kes Daftar <= 72 jam (<= 3 hari) KHUSUS ke atas DAFTAR KES sahaja
    df_dk_72 = df_sub[df_sub["Status_Kes"] == "DAFTAR KES"]
    den_72 = len(df_dk_72)
    num_72 = int((~df_dk_72["Lewat_72Jam"]).sum())
    late_72 = int(df_dk_72["Lewat_72Jam"].sum())
    pct_72 = round((num_72 / max(den_72, 1)) * 100.0, 1) if den_72 > 0 else 100.0

    breach_map = {}

    def build_case_breach_df(df_bad, start_col, end_col, days_ser, start_hdr, end_hdr, had_label, extra_note_fn=None):
        if df_bad is None or df_bad.empty:
            return pd.DataFrame()
        tmp = df_bad.copy()
        tmp["_days_poa"] = pd.to_numeric(days_ser.loc[tmp.index], errors="coerce").fillna(0).astype(int)
        tmp = tmp.sort_values(by="_days_poa", ascending=False)
        notes = []
        for _, rr in tmp.iterrows():
            if extra_note_fn is not None:
                notes.append(extra_note_fn(rr))
            else:
                u1 = str(rr.get("Ujian_Makmal_1", "-"))
                k1 = str(rr.get("Keputusan_Makmal_1", "-"))
                notes.append(f"{u1}: {k1}" if u1 != "-" else str(rr.get("Status_Kes", "-")))
        return pd.DataFrame({
            "Bil": range(1, len(tmp) + 1),
            "ID Rekod": tmp["Record_ID"].astype(str).values,
            "Nama Kes": [mask_patient_name(n, privacy_on) for n in tmp["Nama_Pesakit"]],
            "No. KP": [mask_ic_no(ic, privacy_on) for ic in tmp["No_KP"]],
            "Penyakit": tmp["Penyakit"].astype(str).values,
            start_hdr: [fmt_date_short(d) for d in tmp[start_col]],
            end_hdr: [fmt_date_short(d) for d in tmp[end_col]],
            "Tempoh (Hari)": tmp["_days_poa"].values,
            "Had Sasaran POA": [had_label] * len(tmp),
            "Pegawai Penyiasat (IO)": tmp["Pegawai_Penyiasat"].astype(str).values,
            "Fasiliti Pemberitahu": tmp["Fasiliti_Pemberitahu"].astype(str).values,
            "Lokaliti": tmp["Lokaliti"].astype(str).values,
            "Maklumat Makmal / Catatan": notes,
        })

    def make_poa_row(kod, label, num, den, target_pct, breach_df, rule_desc):
        if den <= 0:
            pct = 100.0
            gap = 0
            req = 0
            st_poa = "TIADA KES (PATUH)"
        else:
            pct = round((num / den) * 100.0, 1)
            req = int(np.ceil((target_pct / 100.0) * den))
            gap = int(num - req)
            st_poa = "TERCAPAI" if pct >= target_pct else "TIDAK TERCAPAI"

        breach_map[kod] = {
            "kod": kod,
            "label": label,
            "pct": pct,
            "target_pct": float(target_pct),
            "num": int(num),
            "den": int(den),
            "req": int(req),
            "gap": int(gap),
            "status": st_poa,
            "n_breach": int(len(breach_df)) if breach_df is not None else 0,
            "rule_desc": rule_desc,
            "df_breach": breach_df if breach_df is not None else pd.DataFrame(),
        }
        return {
            "Kod": kod,
            "Indikator POA CDC 2026": label,
            "Pencapaian (%)": pct,
            "Sasaran (%)": float(target_pct),
            "Bilangan": f"{num:,}/{den:,}",
            "Varians": f"{gap:+d}",
            "Status POA": st_poa,
        }

    rows = []

    # 1. POA FWBD 1: Kes KRM diambil tindakan <= 24 jam dari Tkh Input Notifikasi (Sasaran >= 95%)
    krm = df_sub[df_sub["Penyakit"] == "KERACUNAN MAKANAN"].copy()
    if not krm.empty:
        krm["_t_act_poa"] = krm["Tkh_Tindakan_Awal"].fillna(krm["Tkh_Tindakan_Akhir"])
        d_krm = (krm["_t_act_poa"].dt.normalize() - krm["Tkh_Input"].dt.normalize()).dt.days
        ok_krm = d_krm.notna() & (d_krm <= 1)
        n_krm = int(ok_krm.sum())
        bad_krm = build_case_breach_df(krm[~ok_krm], "Tkh_Input", "_t_act_poa", d_krm.fillna(999), "Tkh Input Notif", "Tkh Tindakan", "≤ 1 Hari (24 Jam)")
    else:
        n_krm, bad_krm = 0, pd.DataFrame()
    rows.append(make_poa_row("FWBD-1", "KRM Diambil Tindakan ≤ 24 Jam (eNotis)", n_krm, len(krm), 95.0, bad_krm, "Tkh Tindakan Awal − Tkh Input Notifikasi ≤ 1 hari (24 jam)"))

    # 2. POA FWBD 2: Kes Tifoid diambil tindakan <= 24 jam dari Tkh Input Notifikasi (Sasaran >= 95%)
    tif = df_sub[df_sub["Penyakit"] == "TIFOID"].copy()
    if not tif.empty:
        tif["_t_act_poa"] = tif["Tkh_Tindakan_Awal"].fillna(tif["Tkh_Tindakan_Akhir"])
        d_tif = (tif["_t_act_poa"].dt.normalize() - tif["Tkh_Input"].dt.normalize()).dt.days
        ok_tif = d_tif.notna() & (d_tif <= 1)
        n_tif = int(ok_tif.sum())
        bad_tif = build_case_breach_df(tif[~ok_tif], "Tkh_Input", "_t_act_poa", d_tif.fillna(999), "Tkh Input Notif", "Tkh Tindakan", "≤ 1 Hari (24 Jam)")
    else:
        n_tif, bad_tif = 0, pd.DataFrame()
    rows.append(make_poa_row("FWBD-2", "Tifoid Diambil Tindakan ≤ 24 Jam (eNotis)", n_tif, len(tif), 95.0, bad_tif, "Tkh Tindakan Awal − Tkh Input Notifikasi ≤ 1 hari (24 jam)"))

    # 3. POA Zoonosis 3: Kes HFMD didaftar <= 72 jam (3 hari) dari Tkh Input Notifikasi (Sasaran >= 90%)
    hfmd_dk = df_sub[(df_sub["Penyakit"] == "HFMD") & (df_sub["Status_Kes"] == "DAFTAR KES")].copy()
    if not hfmd_dk.empty:
        hfmd_dk["_t_reg_poa"] = hfmd_dk["Tkh_Daftar_Kes"].fillna(hfmd_dk["Tkh_Tindakan_Akhir"])
        d_hfmd_reg = (hfmd_dk["_t_reg_poa"].dt.normalize() - hfmd_dk["Tkh_Input"].dt.normalize()).dt.days
        ok_hfmd_reg = d_hfmd_reg.notna() & (d_hfmd_reg <= 3)
        n_hfmd_reg = int(ok_hfmd_reg.sum())
        bad_hfmd_reg = build_case_breach_df(hfmd_dk[~ok_hfmd_reg], "Tkh_Input", "_t_reg_poa", d_hfmd_reg.fillna(999), "Tkh Input Notif", "Tkh Daftar Kes", "≤ 3 Hari (72 Jam)")
    else:
        n_hfmd_reg, bad_hfmd_reg = 0, pd.DataFrame()
    rows.append(make_poa_row("ZOO-3", "HFMD Daftar Kes ≤ 72 Jam (3 Hari)", n_hfmd_reg, len(hfmd_dk), 90.0, bad_hfmd_reg, "Tkh Daftar Kes − Tkh Input Notifikasi ≤ 3 hari (72 jam)"))

    # 4. POA Zoonosis 4: Kes Daftar HFMD dinotifikasi <= 24 jam dari Tarikh Diagnosis (Sasaran >= 97%)
    hfmd_diag = hfmd_dk[hfmd_dk["Tkh_Diagnosis"].notna() & hfmd_dk["Tkh_Notifikasi"].notna()].copy()
    if not hfmd_diag.empty:
        d_h24 = (hfmd_diag["Tkh_Notifikasi"].dt.normalize() - hfmd_diag["Tkh_Diagnosis"].dt.normalize()).dt.days
        ok_h24 = d_h24 <= 1
        n_hfmd_24 = int(ok_h24.sum())
        bad_h24 = build_case_breach_df(hfmd_diag[~ok_h24], "Tkh_Diagnosis", "Tkh_Notifikasi", d_h24, "Tkh Diagnosis", "Tkh Notifikasi", "≤ 1 Hari (24 Jam)")
    else:
        n_hfmd_24, bad_h24 = 0, pd.DataFrame()
    rows.append(make_poa_row("ZOO-4", "HFMD Dinotifikasi ≤ 24 Jam dari Diagnosis", n_hfmd_24, len(hfmd_diag), 97.0, bad_h24, "Tkh Notifikasi − Tarikh Diagnosis ≤ 1 hari (24 jam)"))

    # 5. POA Zoonosis 5: Kes Daftar COVID-19 dinotifikasi <= 24 jam dari Tarikh Diagnosis (Sasaran >= 70%)
    cov_dk = df_sub[(df_sub["Penyakit"] == "COVID-19") & (df_sub["Status_Kes"] == "DAFTAR KES")].copy()
    cov_diag = cov_dk[cov_dk["Tkh_Diagnosis"].notna() & cov_dk["Tkh_Notifikasi"].notna()].copy()
    if not cov_diag.empty:
        d_c24 = (cov_diag["Tkh_Notifikasi"].dt.normalize() - cov_diag["Tkh_Diagnosis"].dt.normalize()).dt.days
        ok_c24 = d_c24 <= 1
        n_cov_24 = int(ok_c24.sum())
        bad_c24 = build_case_breach_df(cov_diag[~ok_c24], "Tkh_Diagnosis", "Tkh_Notifikasi", d_c24, "Tkh Diagnosis", "Tkh Notifikasi", "≤ 1 Hari (24 Jam)")
    else:
        n_cov_24, bad_c24 = 0, pd.DataFrame()
    rows.append(make_poa_row("ZOO-5", "COVID-19 Dinotifikasi ≤ 24 Jam dari Diagnosis", n_cov_24, len(cov_diag), 70.0, bad_c24, "Tkh Notifikasi − Tarikh Diagnosis ≤ 1 hari (24 jam)"))

    # 6. POA Zoonosis 1: Kes Daftar Leptospirosis didaftar <= 7 hari selepas keputusan makmal (Sasaran >= 95%)
    lepto_dk = df_sub[(df_sub["Penyakit"] == "LEPTOSPIROSIS") & (df_sub["Status_Kes"] == "DAFTAR KES")].copy()
    if not lepto_dk.empty:
        lepto_dk["_ref_lab1"] = lepto_dk["Tkh_Keputusan_1"].fillna(lepto_dk["Tkh_Input"])
        lepto_dk["_t_reg_lep"] = lepto_dk["Tkh_Daftar_Kes"].fillna(lepto_dk["Tkh_Tindakan_Akhir"])
        d_lep = (lepto_dk["_t_reg_lep"].dt.normalize() - lepto_dk["_ref_lab1"].dt.normalize()).dt.days
        ok_lep = d_lep.notna() & (d_lep <= 7)
        n_lep = int(ok_lep.sum())
        bad_lep = build_case_breach_df(
            lepto_dk[~ok_lep],
            "_ref_lab1",
            "_t_reg_lep",
            d_lep.fillna(999),
            "Tkh Keputusan Makmal 1",
            "Tkh Daftar Kes",
            "≤ 7 Hari Selepas Makmal",
            extra_note_fn=lambda rr: f"Ujian 1: {rr.get('Ujian_Makmal_1','-')} ({rr.get('Keputusan_Makmal_1','-')}) | Pengesahan: {rr.get('Ujian_Makmal_2','-')} ({rr.get('Keputusan_Makmal_2','-')})",
        )
    else:
        n_lep, bad_lep = 0, pd.DataFrame()
    rows.append(make_poa_row("ZOO-1", "Leptospirosis Daftar ≤ 7 Hari Selepas Makmal", n_lep, len(lepto_dk), 95.0, bad_lep, "Tkh Daftar Kes − Tkh Keputusan Ujian Makmal Pertama ≤ 7 hari"))

    # 7. POA Zoonosis 2: Kes Daftar Probable Leptospirosis dibuat ujian pengesahan MAT/PCR (Sasaran >= 85%)
    if not lepto_dk.empty:
        has_conf = (
            lepto_dk["Ujian_Makmal_2"].notna()
            & (~lepto_dk["Ujian_Makmal_2"].astype(str).str.strip().str.upper().isin(["", "-", "NAN", "NONE", "TIADA", "NIL"]))
        ) | (
            lepto_dk["Ujian_Makmal_1"].astype(str).str.upper().str.contains("MAT|PCR", na=False)
        )
        n_lep_conf = int(has_conf.sum())
        lep_no_conf = lepto_dk[~has_conf].copy()
        if not lep_no_conf.empty:
            bad_lep_conf = pd.DataFrame({
                "Bil": range(1, len(lep_no_conf) + 1),
                "ID Rekod": lep_no_conf["Record_ID"].astype(str).values,
                "Nama Kes": [mask_patient_name(n, privacy_on) for n in lep_no_conf["Nama_Pesakit"]],
                "No. KP": [mask_ic_no(ic, privacy_on) for ic in lep_no_conf["No_KP"]],
                "Penyakit": lep_no_conf["Penyakit"].astype(str).values,
                "Tkh Daftar Kes": [fmt_date_short(d) for d in lep_no_conf["Tkh_Daftar_Kes"].fillna(lep_no_conf["Tkh_Input"])],
                "Ujian Pertama": [f"{u} ({k})" for u, k in zip(lep_no_conf["Ujian_Makmal_1"], lep_no_conf["Keputusan_Makmal_1"])],
                "Ujian Pengesahan (MAT/PCR)": ["BELUM DIREKOD / TIADA"] * len(lep_no_conf),
                "Pegawai Penyiasat (IO)": lep_no_conf["Pegawai_Penyiasat"].astype(str).values,
                "Fasiliti Pemberitahu": lep_no_conf["Fasiliti_Pemberitahu"].astype(str).values,
                "Lokaliti": lep_no_conf["Lokaliti"].astype(str).values,
            })
        else:
            bad_lep_conf = pd.DataFrame()
    else:
        n_lep_conf, bad_lep_conf = 0, pd.DataFrame()
    rows.append(make_poa_row("ZOO-2", "Leptospirosis Dibuat Ujian Pengesahan (MAT/PCR)", n_lep_conf, len(lepto_dk), 85.0, bad_lep_conf, "Kes daftar probable leptospirosis wajib mempunyai sampel ujian pengesahan MAT atau PCR"))

    # 8. POA VPD 2: Kes Disyaki Measles disiasat / diambil tindakan <= 48 jam (Sasaran >= 85%)
    msl = df_sub[df_sub["Penyakit"] == "MEASLES"].copy()
    if not msl.empty:
        msl["_t_act_msl"] = msl["Tkh_Tindakan_Awal"].fillna(msl["Tkh_Tindakan_Akhir"])
        d_msl = (msl["_t_act_msl"].dt.normalize() - msl["Tkh_Notifikasi"].dt.normalize()).dt.days
        ok_msl = d_msl.notna() & (d_msl <= 2)
        n_msl = int(ok_msl.sum())
        bad_msl = build_case_breach_df(msl[~ok_msl], "Tkh_Notifikasi", "_t_act_msl", d_msl.fillna(999), "Tkh Notifikasi", "Tkh Siasatan/Tindakan", "≤ 2 Hari (48 Jam)")
    else:
        n_msl, bad_msl = 0, pd.DataFrame()
    rows.append(make_poa_row("VPD-2", "Measles Disiasat / Tindakan ≤ 48 Jam", n_msl, len(msl), 85.0, bad_msl, "Tkh Siasatan / Tindakan − Tkh Notifikasi ≤ 2 hari (48 jam)"))

    # 9. POA Survelan 2026 (Bidang 2, Isu 2 — SURV-1): Laporan Akhir Wabak <= 30 Hari dari Tarikh Tamat Wabak (PKD 95% | KKM 85%)
    if df_ob_sub is not None and not df_ob_sub.empty:
        ob_tamat = df_ob_sub[df_ob_sub["Status_Wabak"] == "TAMAT"].copy()
        den_ob = len(ob_tamat)
        t_lo_all = pd.to_datetime(ob_tamat["Tkh_Onset_Akhir"], errors="coerce").fillna(pd.to_datetime(ob_tamat["Tkh_Kejadian"], errors="coerce"))
        t_tmt_all = pd.to_datetime(ob_tamat["Tkh_Tamat"], errors="coerce").dt.normalize()
        t_due_jkn_all = (
            pd.to_datetime(ob_tamat["Due_JKN"], errors="coerce").dt.normalize()
            if "Due_JKN" in ob_tamat.columns
            else pd.Series([pd.NaT] * len(ob_tamat), index=ob_tamat.index)
        ).fillna((t_tmt_all + pd.Timedelta(days=25)).dt.normalize())
        t_due_kkm_all = (
            pd.to_datetime(ob_tamat["Due_KKM"], errors="coerce").dt.normalize()
            if "Due_KKM" in ob_tamat.columns
            else pd.Series([pd.NaT] * len(ob_tamat), index=ob_tamat.index)
        ).fillna((t_tmt_all + pd.Timedelta(days=29)).dt.normalize())
        t_upl_all = fix_upload_date_vs_onset(t_lo_all, pd.to_datetime(ob_tamat["Tkh_Upload_Laporan"], errors="coerce")).dt.normalize()

        ok_ob = (ob_tamat["Status_Laporan"] == "SELESAI") & t_upl_all.notna() & t_due_kkm_all.notna() & (t_upl_all <= t_due_kkm_all)
        num_ob = int(ok_ob.sum())
        ob_bad_raw = ob_tamat[~ok_ob].copy()

        if not ob_bad_raw.empty:
            b_tmt = t_tmt_all.loc[ob_bad_raw.index]
            b_upl = t_upl_all.loc[ob_bad_raw.index]
            b_due_jkn = t_due_jkn_all.loc[ob_bad_raw.index]
            b_due_kkm = t_due_kkm_all.loc[ob_bad_raw.index]
            cmp_s = b_upl.where((ob_bad_raw["Status_Laporan"] == "SELESAI") & b_upl.notna(), ref_eval_dt)
            lewat_kkm_s = (cmp_s - b_due_kkm).dt.days.fillna(0).astype(int)

            sebab_list = []
            for st_l, lw_d, dk_d in zip(ob_bad_raw["Status_Laporan"], lewat_kkm_s, b_due_kkm):
                if st_l == "SELESAI":
                    sebab_list.append(f"Selesai tetapi dihantar lewat {max(lw_d, 1)} hari (> Last Hantar {fmt_date_short(dk_d)})")
                elif lw_d > 0:
                    sebab_list.append(f"Belum dihantar & lewat {lw_d} hari (> Last Hantar {fmt_date_short(dk_d)})")
                else:
                    sebab_list.append(f"Belum dihantar (Baki {abs(lw_d)} hari ke {fmt_date_short(dk_d)})")

            bad_ob = pd.DataFrame({
                "Bil": range(1, len(ob_bad_raw) + 1),
                "No. Rujukan Wabak": ob_bad_raw["No_Rujukan"].astype(str).values,
                "ME": [f"ME{int(m):02d}" for m in ob_bad_raw["ME_Wabak"]],
                "Penyakit": ob_bad_raw["Penyakit"].astype(str).values,
                "Lokaliti / Premis": ob_bad_raw["Lokaliti"].astype(str).values,
                "Tarikh Tamat Wabak": [fmt_date_short(d) for d in b_tmt],
                "Due JKN (+25h)": [fmt_date_short(d) for d in b_due_jkn],
                "Last Hantar Laporan": [fmt_date_short(d) for d in b_due_kkm],
                "Tkh Hantar": [fmt_date_short(u) if s == "SELESAI" else "-" for u, s in zip(b_upl, ob_bad_raw["Status_Laporan"])],
                "Tempoh (Hari)": [max(int(x), 0) for x in lewat_kkm_s],
                "Pegawai Penyiasat (IO)": ob_bad_raw["Pegawai_Penyiasat"].astype(str).values,
                "Sebab Tidak Capai POA": sebab_list,
            })
        else:
            bad_ob = pd.DataFrame()

        kkm_85_status = "TERCAPAI" if (den_ob == 0 or (num_ob / max(den_ob, 1)) * 100.0 >= 85.0) else "TIDAK TERCAPAI"
        rows.append(
            make_poa_row(
                "SURV-1",
                "Laporan Akhir Wabak ≤ 30 Hari dari Tamat (PKD 95% | KKM 85%)",
                num_ob,
                den_ob,
                95.0,
                bad_ob,
                f"Laporan akhir wabak diterima ke CPRC KKM ≤ 30 hari inklusif dari Tarikh Tamat Wabak (Sasaran PKD/JKN: 95% | Sasaran KKM: 85% [{kkm_85_status}])",
            )
        )

        # 10. POA Survelan 2026 (Bidang 3, Isu 4 — SURV-2): Wabak Jangkitan Respiratori Dikawal <= 2 Tempoh Inkubasi (Sasaran 90%)
        surv2_ip_lim = 10 if "10 Hari" in str(st.session_state.get("ps26_surv2_ip_mode", "10 Hari")) else 14
        ob_resp = df_ob_sub[
            df_ob_sub["Penyakit"].astype(str).str.upper().str.contains("INFLUENZA|ILI|SARI|RSV", na=False)
        ].copy()
        if not ob_resp.empty:
            r_ons = pd.to_datetime(ob_resp["Tkh_Onset_Akhir"], errors="coerce").fillna(pd.to_datetime(ob_resp["Tkh_Kejadian"], errors="coerce"))
            r_tmt = pd.to_datetime(ob_resp["Tkh_Tamat"], errors="coerce")
            r_dur_ctrl = (r_tmt.dt.normalize() - r_ons.dt.normalize()).dt.days
            ok_resp = (ob_resp["Status_Wabak"] == "TAMAT") & r_dur_ctrl.notna() & (r_dur_ctrl <= surv2_ip_lim)
            num_resp = int(ok_resp.sum())
            resp_bad_raw = ob_resp[~ok_resp].copy()
            if not resp_bad_raw.empty:
                rb_ons = r_ons.loc[resp_bad_raw.index]
                rb_tmt = r_tmt.loc[resp_bad_raw.index]
                rb_days = r_dur_ctrl.loc[resp_bad_raw.index].fillna(99).astype(int)
                bad_resp = pd.DataFrame({
                    "Bil": range(1, len(resp_bad_raw) + 1),
                    "No. Rujukan Wabak": resp_bad_raw["No_Rujukan"].astype(str).values,
                    "ME": [f"ME{int(m):02d}" for m in resp_bad_raw["ME_Wabak"]],
                    "Penyakit Respiratori": resp_bad_raw["Penyakit"].astype(str).values,
                    "Lokaliti / Institusi": resp_bad_raw["Lokaliti"].astype(str).values,
                    "Onset Terakhir": [fmt_date_short(d) for d in rb_ons],
                    "Tarikh Tamat Wabak": [fmt_date_short(d) for d in rb_tmt],
                    "Tempoh (Hari)": rb_days.values,
                    "Had Sasaran POA": [f"≤ {surv2_ip_lim} Hari (2× Tempoh Inkubasi)"] * len(resp_bad_raw),
                    "Pegawai Penyiasat (IO)": resp_bad_raw["Pegawai_Penyiasat"].astype(str).values,
                })
            else:
                bad_resp = pd.DataFrame()
            rows.append(
                make_poa_row(
                    "SURV-2",
                    f"Wabak Respiratori (ILI/Influenza) Terkawal ≤ 2× Inkubasi (≤{surv2_ip_lim}h)",
                    num_resp,
                    len(ob_resp),
                    90.0,
                    bad_resp,
                    f"Bilangan wabak jangkitan respiratori (ILI/SARI/Influenza) dikawal & tamat dalam tempoh ≤ {surv2_ip_lim} hari (2× kitaran inkubasi; Sasaran PKD & KKM: 90%)",
                )
            )

    df_poa = pd.DataFrame(rows)
    n_ach = int(df_poa["Status POA"].isin(["TERCAPAI", "TIADA KES (PATUH)"]).sum()) if not df_poa.empty else 0
    n_unm = int((df_poa["Status POA"] == "TIDAK TERCAPAI").sum()) if not df_poa.empty else 0
    meta = {
        "sla_72j_pct": pct_72,
        "sla_72j_num": num_72,
        "sla_72j_den": den_72,
        "sla_72j_late": late_72,
        "n_achieved": n_ach,
        "n_total_ind": len(df_poa),
        "n_unmet": n_unm,
        "poa_breach_map": breach_map,
    }
    return df_poa, meta


def _open_poa_unmet_panel(panel_key, sel_key, default_kod=None):
    st.session_state[panel_key] = not st.session_state.get(panel_key, False)
    if st.session_state[panel_key] and default_kod and not st.session_state.get(sel_key):
        st.session_state[sel_key] = default_kod


def _select_poa_indicator_detail(panel_key, sel_key, kod):
    st.session_state[panel_key] = True
    st.session_state[sel_key] = kod


def render_poa_interactive_table_and_drilldown(df_poa_kpis, poa_meta, period_label="Semasa", key_prefix="tab2"):
    """Memaparkan Jadual Pencapaian KPI POA CDC 2026 yang boleh diklik berserta antaramuka Senarai POA Tidak Tercapai & Perincian Kes."""
    if df_poa_kpis is None or df_poa_kpis.empty:
        st.info("Tiada rekod kes bagi tempoh penilaian POA yang dipilih.")
        return

    breach_map = poa_meta.get("poa_breach_map", {})
    panel_key = f"poa_unmet_open_{key_prefix}"
    sel_key = f"poa_selected_kod_{key_prefix}"

    unmet_kods = [
        str(r["Kod"]) for _, r in df_poa_kpis.iterrows() if str(r["Status POA"]) == "TIDAK TERCAPAI"
    ]
    default_kod = unmet_kods[0] if unmet_kods else str(df_poa_kpis["Kod"].iloc[0])

    if panel_key not in st.session_state:
        st.session_state[panel_key] = False
    if sel_key not in st.session_state:
        st.session_state[sel_key] = default_kod if unmet_kods else None

    st.markdown(
        """
        <style>
        [class*="st-key-poa_jump_trigger_"] {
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
        tr.poa-click-row {
            cursor: pointer;
            transition: background-color 0.16s ease;
        }
        tr.poa-click-row:hover td {
            background-color: #e0f2fe !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    ths = "".join(f"<th>{html.escape(str(c))}</th>" for c in df_poa_kpis.columns)
    rows_html = []
    for _, r in df_poa_kpis.iterrows():
        kod_str = str(r["Kod"])
        st_str = str(r["Status POA"])
        is_unmet = st_str == "TIDAK TERCAPAI"
        is_selected = st.session_state.get(panel_key, False) and (st.session_state.get(sel_key) == kod_str)
        row_style = "outline: 2px solid #0284c7; background: #f0f9ff;" if is_selected else ""

        if st_str == "TIDAK TERCAPAI":
            st_pill = '<span style="background:#fee2e2;color:#991b1b;padding:2px 8px;border-radius:999px;font-weight:800;font-size:0.74rem;display:inline-block;">🔴 TIDAK TERCAPAI 👆</span>'
        elif st_str == "TERCAPAI":
            st_pill = '<span style="background:#dcfce7;color:#166534;padding:2px 8px;border-radius:999px;font-weight:700;font-size:0.74rem;display:inline-block;">✅ TERCAPAI</span>'
        else:
            st_pill = '<span style="background:#e0f2fe;color:#075985;padding:2px 8px;border-radius:999px;font-weight:700;font-size:0.74rem;display:inline-block;">ℹ️ TIADA KES</span>'

        ind_lbl = html.escape(str(r["Indikator POA CDC 2026"]))
        ind_cell = (
            f'<td style="text-align:left;font-weight:700;color:#991b1b;">{ind_lbl}</td>'
            if is_unmet
            else f'<td style="text-align:left;font-weight:600;">{ind_lbl}</td>'
        )

        rows_html.append(
            f'<tr class="poa-click-row" data-poa-kod="{html.escape(kod_str)}" data-poa-pfx="{html.escape(key_prefix)}" style="{row_style}" title="Klik baris ini untuk melihat perincian kes {html.escape(kod_str)}">'
            f'<td style="text-align:center;font-weight:700;">{html.escape(kod_str)}</td>'
            f"{ind_cell}"
            f'<td style="text-align:right;font-weight:700;">{float(r["Pencapaian (%)"]):.1f}%</td>'
            f'<td style="text-align:right;">{float(r["Sasaran (%)"]):.1f}%</td>'
            f'<td style="text-align:right;">{html.escape(str(r["Bilangan"]))}</td>'
            f'<td style="text-align:right;font-weight:700;color:{"#dc2626" if is_unmet else "#0f172a"};">{html.escape(str(r["Varians"]))}</td>'
            f'<td style="text-align:center;">{st_pill}</td>'
            f"</tr>"
        )

    poa_tbl_html = (
        '<div style="font-size:0.77rem;color:#475569;margin-bottom:6px;">💡 <i>Klik mana-mana baris dalam jadual di bawah atau gunakan butang <b>Senarai POA Tidak Tercapai</b> untuk melihat perincian kes yang gagal mencapai sasaran.</i></div>'
        '<div style="overflow-x:auto;">'
        f'<table class="ai-data-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(rows_html)}</tbody></table>'
        "</div>"
    )

    n_ach = poa_meta.get("n_achieved", 0)
    n_tot = poa_meta.get("n_total_ind", len(df_poa_kpis))
    n_unm = len(unmet_kods)

    st.markdown(
        build_ai_hover_card_html(
            f"ai_poa_tbl_card_{key_prefix}",
            f"📋 Jadual Pencapaian Indikator POA CDC 2026 ({period_label})",
            poa_tbl_html,
            "📋 Audit Indikator POA CDC 2026 (Boleh Klik)",
            "Memaparkan pencapaian rasmi setiap indikator POA CDC 2026 berserta varians kes. Klik pada mana-mana baris atau butang di bawah untuk melihat senarai nama kes yang tidak mencapai sasaran.",
            "Pencapaian (%) = (Numerator ÷ Denominator) × 100  |  Varians = Numerator − ⌈Sasaran% × Denominator⌉",
            f"<b>{n_ach} daripada {n_tot}</b> indikator mencapai sasaran; <b>{n_unm} indikator TIDAK TERCAPAI</b>.",
        ),
        unsafe_allow_html=True,
    )

    for idx_k, r_k in df_poa_kpis.iterrows():
        k_val = str(r_k["Kod"])
        st.button(
            f"POA_JUMP_{key_prefix}_{k_val}",
            key=f"poa_jump_trigger_{key_prefix}_{idx_k}_{k_val}",
            on_click=_select_poa_indicator_detail,
            args=(panel_key, sel_key, k_val),
        )

    components.html(
        f"""
        <script>
        (function() {{
            const doc = window.parent.document;
            const pfx = {json.dumps(key_prefix)};
            function bindPoaRows() {{
                doc.querySelectorAll('button').forEach(b => {{
                    const t = (b.textContent || '').trim();
                    if (t.startsWith('POA_JUMP_')) {{
                        const c = b.closest('[data-testid="stElementContainer"], .element-container') || b.parentElement;
                        if (c) c.style.cssText = 'position:absolute;left:-9999px;top:0;width:1px;height:1px;overflow:hidden;opacity:0.01;margin:0;padding:0;';
                    }}
                }});
                doc.querySelectorAll('tr.poa-click-row[data-poa-pfx="' + pfx + '"]').forEach(row => {{
                    if (row.dataset.poaBound === '1') return;
                    row.dataset.poaBound = '1';
                    row.addEventListener('click', function() {{
                        const kod = this.getAttribute('data-poa-kod');
                        const target = 'POA_JUMP_' + pfx + '_' + kod;
                        for (const b of doc.querySelectorAll('button')) {{
                            if ((b.textContent || '').trim() === target) {{
                                b.click();
                                break;
                            }}
                        }}
                    }});
                }});
            }}
            bindPoaRows();
            const tm = setInterval(bindPoaRows, 250);
            setTimeout(() => clearInterval(tm), 5000);
        }})();
        </script>
        """,
        height=0,
    )

    is_open = st.session_state.get(panel_key, False)
    if n_unm > 0:
        btn_lbl = (
            f"🔼 Tutup Senarai POA Tidak Tercapai ({n_unm} Indikator)"
            if is_open
            else f"🚨 Klik untuk Senarai POA Tidak Tercapai ({n_unm} Indikator Gagal Capai Sasaran)"
        )
    else:
        btn_lbl = (
            "🔼 Tutup Semakan Perincian Kes POA"
            if is_open
            else "✅ Semua POA Tercapai — Klik untuk Semak Rekod Kes Lewat Individu"
        )

    st.button(
        btn_lbl,
        key=f"btn_toggle_unmet_poa_{key_prefix}",
        type="primary" if (n_unm > 0 and not is_open) else "secondary",
        on_click=_open_poa_unmet_panel,
        args=(panel_key, sel_key, default_kod),
        use_container_width=True,
    )

    if st.session_state.get(panel_key, False):
        st.markdown(
            '<div style="background:rgba(254,242,242,0.88);border:1.5px solid rgba(239,68,68,0.45);border-left:5px solid #dc2626;border-radius:14px;padding:12px 15px;margin:8px 0 10px 0;">'
            '<div style="font-weight:800;font-size:0.9rem;color:#991b1b;margin-bottom:4px;">🔎 Senarai Indikator POA Tidak Tercapai — Pilih Indikator untuk Lihat Perincian Lanjut</div>'
            '<div style="font-size:0.8rem;color:#475569;">Klik pada mana-mana butang indikator di bawah (contoh: <b>Leptospirosis</b>) untuk memaparkan jadual penuh kes/rekod yang gagal mematuhi sasaran SLA POA.</div>'
            "</div>",
            unsafe_allow_html=True,
        )

        show_all_with_breach = st.checkbox(
            "Papar juga indikator berstatus TERCAPAI yang mempunyai kes lewat individu",
            value=(n_unm == 0),
            key=f"chk_all_poa_breach_{key_prefix}",
        )

        if show_all_with_breach:
            cand_kods = [
                str(r["Kod"])
                for _, r in df_poa_kpis.iterrows()
                if (str(r["Status POA"]) == "TIDAK TERCAPAI") or (breach_map.get(str(r["Kod"]), {}).get("n_breach", 0) > 0)
            ]
        else:
            cand_kods = list(unmet_kods)

        if cand_kods:
            if st.session_state.get(sel_key) not in cand_kods:
                st.session_state[sel_key] = cand_kods[0]

            b_cols = st.columns(min(len(cand_kods), 2))
            for i_c, k_c in enumerate(cand_kods):
                info_c = breach_map.get(k_c, {})
                is_active_btn = st.session_state.get(sel_key) == k_c
                icon_c = "🔴" if info_c.get("status") == "TIDAK TERCAPAI" else "🟠"
                lbl_btn = (
                    f"{icon_c} {k_c}: {info_c.get('label', k_c)} "
                    f"({info_c.get('pct', 0):.1f}% vs {info_c.get('target_pct', 0):.0f}% • {info_c.get('n_breach', 0)} Rekod)"
                )
                with b_cols[i_c % len(b_cols)]:
                    st.button(
                        lbl_btn,
                        key=f"btn_pick_poa_{key_prefix}_{k_c}",
                        type="primary" if is_active_btn else "secondary",
                        on_click=_select_poa_indicator_detail,
                        args=(panel_key, sel_key, k_c),
                        use_container_width=True,
                    )

            chosen_kod = st.session_state.get(sel_key)
            chosen_info = breach_map.get(chosen_kod, {})
            if chosen_info:
                df_b = chosen_info.get("df_breach", pd.DataFrame())
                st_tag = chosen_info.get("status", "-")
                gap_v = chosen_info.get("gap", 0)
                need_txt = (
                    f"Kekurangan <b>{abs(gap_v)} kes patuh</b> untuk mencapai sasaran minimum <b>{chosen_info.get('req', 0)}/{chosen_info.get('den', 0)} kes ({chosen_info.get('target_pct', 0):.1f}%)</b>."
                    if gap_v < 0
                    else f"Indikator mencapai sasaran keseluruhan ({chosen_info.get('pct', 0):.1f}%), namun terdapat <b>{len(df_b)} rekod lewat individu</b> untuk semakan kualiti."
                )

                st.markdown(
                    f'<div class="ep-active-banner" style="border-left-color:{"#dc2626" if st_tag == "TIDAK TERCAPAI" else "#f59e0b"};margin-top:8px;">'
                    f'<div><b>📌 Perincian Indikator [{html.escape(str(chosen_kod))}]:</b> '
                    f'<span style="color:#0369a1;font-weight:800;">{html.escape(str(chosen_info.get("label", "")))}</span><br>'
                    f'<span style="font-size:0.81rem;color:#334155;"><b>Kriteria SLA:</b> {html.escape(str(chosen_info.get("rule_desc", "-")))} • {need_txt}</span></div>'
                    f'<div style="font-weight:800;color:{"#991b1b" if st_tag == "TIDAK TERCAPAI" else "#92400e"};">'
                    f'Pencapaian: {chosen_info.get("pct", 0):.1f}% ({chosen_info.get("num", 0)}/{chosen_info.get("den", 0)})</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

                if df_b is not None and not df_b.empty:
                    red_col_name = "Tempoh (Hari)" if "Tempoh (Hari)" in df_b.columns else None
                    ths_b = "".join(f"<th>{html.escape(str(c))}</th>" for c in df_b.columns)
                    r_b_html = []
                    for _, rb in df_b.iterrows():
                        tds_b = []
                        for col_b in df_b.columns:
                            v_b = rb[col_b]
                            v_b_str = "-" if pd.isna(v_b) else str(v_b)
                            if col_b == red_col_name and isinstance(v_b, (int, float, np.integer, np.floating)):
                                tds_b.append(f'<td style="text-align:center;"><span class="sla-pill-red">{int(v_b)} hari</span></td>')
                            else:
                                al_b = "right" if isinstance(v_b, (int, float, np.integer, np.floating)) else "left"
                                tds_b.append(f'<td style="text-align:{al_b};">{html.escape(v_b_str)}</td>')
                        r_b_html.append(f"<tr>{''.join(tds_b)}</tr>")

                    breach_tbl_html = (
                        '<div style="overflow-x:auto;background:rgba(255,255,255,0.96);border-radius:12px;padding:8px;border:1px solid #fecaca;margin-bottom:8px;">'
                        f'<table class="ai-data-table"><thead><tr>{ths_b}</tr></thead><tbody>{"".join(r_b_html)}</tbody></table>'
                        "</div>"
                    )
                    st.markdown(breach_tbl_html, unsafe_allow_html=True)
                    st.download_button(
                        label=f"📥 Muat Turun Perincian Kes Gagal POA [{chosen_kod}] (.CSV)",
                        data=df_to_excel_safe_csv_bytes(df_b),
                        file_name=f"Perincian_POA_Tidak_Tercapai_{chosen_kod}.csv",
                        mime="text/csv",
                        key=f"dl_poa_breach_{key_prefix}_{chosen_kod}",
                        use_container_width=True,
                    )
                else:
                    st.success(f"Tiada kes yang gagal mematuhi kriteria bagi indikator {chosen_kod} dalam tempoh ini.")
        else:
            st.success("🎉 Semua indikator POA CDC 2026 mencapai 100% tanpa sebarang kes lewat dalam tempoh ini!")


def compute_late_notification_and_sla_audits(df_period, df_all_history, privacy_on=True, target_yr=None):
    empty_meta = {
        "total_late": 0,
        "total_facilities": 0,
        "n_repeated_period": 0,
        "n_repeated_hist": 0,
        "n_public": 0,
        "n_private": 0,
        "internal_gt72": 0,
    }
    if df_period is None or df_period.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame(), empty_meta

    if target_yr is None:
        target_yr = (
            int(df_period["Epid_Tahun"].dropna().max())
            if df_period["Epid_Tahun"].notna().any()
            else int(pd.Timestamp.today().year)
        )

    invalid_fac_names = {
        "TIDAK DINYATAKAN", "DALAM SEMAKAN", "-", "NAN", "NONE", "",
        "PESAKIT LUAR", "WAD", "JABATAN KECEMASAN", "LAIN-LAIN",
    }

    # 1. Semakan Sejarah (termasuk tahun-tahun sebelumnya bagi status BERULANG SEJARAH)
    hist_map = {}
    if df_all_history is not None and not df_all_history.empty:
        h_24 = df_all_history[
            df_all_history["Penyakit"].isin(STATUTORY_24H_DISEASES)
            & (df_all_history["Status_Kes"] != "PINDAH")
            & df_all_history["Tkh_Notifikasi"].notna()
            & df_all_history["Tkh_Diagnosis"].notna()
            & (df_all_history["Tkh_Diagnosis"].dt.year == df_all_history["Tkh_Notifikasi"].dt.year)
        ].copy()
        if not h_24.empty:
            h_delay = (h_24["Tkh_Notifikasi"].dt.normalize() - h_24["Tkh_Diagnosis"].dt.normalize()).dt.days
            h_late = h_24[
                (h_delay > 1)
                & (~h_24["Fasiliti_Pemberitahu"].astype(str).str.strip().str.upper().isin(invalid_fac_names))
            ]
            if not h_late.empty:
                hist_map = h_late["Fasiliti_Pemberitahu"].value_counts().to_dict()

    # 2. Audit Fasiliti Tahun Semasa: WAJIB Tkh_Diagnosis & Tkh_Notifikasi dalam tahun semasa (2026)
    p_24 = df_period[
        df_period["Penyakit"].isin(STATUTORY_24H_DISEASES)
        & (df_period["Status_Kes"] != "PINDAH")
        & df_period["Tkh_Notifikasi"].notna()
        & df_period["Tkh_Diagnosis"].notna()
        & (df_period["Tkh_Diagnosis"].dt.year == int(target_yr))
        & (df_period["Tkh_Notifikasi"].dt.year == int(target_yr))
    ].copy()
    p_24["_fac_clean"] = p_24["Fasiliti_Pemberitahu"].astype(str).str.strip()
    p_24 = p_24[~p_24["_fac_clean"].str.upper().isin(invalid_fac_names)].copy()
    p_24["_delay_days"] = (p_24["Tkh_Notifikasi"].dt.normalize() - p_24["Tkh_Diagnosis"].dt.normalize()).dt.days
    df_late = p_24[p_24["_delay_days"] > 1].copy()

    off_rows = []
    if not df_late.empty:
        for (fac, sek), grp in df_late.groupby(["_fac_clean", "Sektor_Fasiliti"]):
            cnt_p = int(len(grp))
            cnt_h = max(int(hist_map.get(fac, cnt_p)), cnt_p)
            max_d = int(grp["_delay_days"].max())
            last_dt = grp["Tkh_Notifikasi"].max()
            top_dis = ", ".join(grp["Penyakit"].value_counts().head(2).index.tolist())

            if cnt_p >= 2:
                st_off = "PESALAH BERULANG"
                cadangan = "Siasatan Sek. 10(2) Akta 342 / Surat Teguran"
                rk = 0
            elif cnt_h >= 2:
                st_off = "BERULANG (SEJARAH)"
                cadangan = "Surat Peringatan & Pemantauan"
                rk = 1
            else:
                st_off = "KESALAHAN PERTAMA"
                cadangan = "Makluman Pematuhan Akta 342"
                rk = 2

            off_rows.append({
                "Fasiliti Pemberitahu": fac,
                "Sektor": sek,
                "Penyakit Terlibat": top_dis,
                "Bil. Lewat": cnt_p,
                "Sejarah": cnt_h,
                "Maks (Hari)": max_d,
                "Tkh Terakhir": fmt_date_short(last_dt),
                "Status Pesalah": st_off,
                "Cadangan Tindakan": cadangan,
                "_rk": rk,
            })

    df_off_sum = (
        pd.DataFrame(off_rows)
        .sort_values(by=["_rk", "Bil. Lewat", "Maks (Hari)"], ascending=[True, False, False])
        .drop(columns=["_rk"])
        .reset_index(drop=True)
        if off_rows
        else pd.DataFrame()
    )

    if not df_late.empty:
        det_s = df_late.sort_values(by=["_delay_days", "Tkh_Notifikasi"], ascending=[False, False])
        df_off_det = pd.DataFrame({
            "Bil": range(1, len(det_s) + 1),
            "ID Rekod": det_s["Record_ID"].values,
            "Nama Kes": [mask_patient_name(n, privacy_on) for n in det_s["Nama_Pesakit"]],
            "Penyakit": det_s["Penyakit"].values,
            "Fasiliti Pemberitahu": det_s["_fac_clean"].values,
            "Sektor": det_s["Sektor_Fasiliti"].values,
            "Tkh Diagnosis": [fmt_date_short(d) for d in det_s["Tkh_Diagnosis"]],
            "Tkh Notifikasi": [fmt_date_short(d) for d in det_s["Tkh_Notifikasi"]],
            "Lengah Notif (Hari)": det_s["_delay_days"].astype(int).values,
            "Lokaliti": det_s["Lokaliti"].values,
        })
    else:
        df_off_det = pd.DataFrame()

    # 3. Audit Dalaman Daftar Kes >72 Jam (Hanya DAFTAR KES tahun semasa yang mempunyai tarikh daftar/tindakan sah)
    t_end_dk = df_period["Tkh_Daftar_Kes"].fillna(df_period["Tkh_Tindakan_Akhir"])
    df_gt72 = df_period[
        (df_period["Status_Kes"] == "DAFTAR KES")
        & df_period["Lewat_72Jam"]
        & df_period["Tkh_Input"].notna()
        & t_end_dk.notna()
        & (df_period["Tkh_Input"].dt.year == int(target_yr))
        & (t_end_dk.dt.year == int(target_yr))
    ].copy()
    df_gt72["_t_end_dk"] = t_end_dk.loc[df_gt72.index]
    df_gt72 = df_gt72.sort_values(by=["Hari_Tindakan", "Tkh_Input"], ascending=[False, False])

    if not df_gt72.empty:
        df_sla_int = pd.DataFrame({
            "Bil": range(1, len(df_gt72) + 1),
            "Sub-Unit": df_gt72["Sub_Unit"].values,
            "Penyakit": df_gt72["Penyakit"].values,
            "Nama Kes": [mask_patient_name(n, privacy_on) for n in df_gt72["Nama_Pesakit"]],
            "Status Semasa": df_gt72["Status_Kes"].values,
            "Tkh Input": [fmt_date_short(d) for d in df_gt72["Tkh_Input"]],
            "Tkh Tindakan": [fmt_date_short(d) for d in df_gt72["_t_end_dk"]],
            "Hari Tindakan": df_gt72["Hari_Tindakan"].astype(int).values,
            "Pegawai Penyiasat (IO)": df_gt72["Pegawai_Penyiasat"].values,
            "Lokaliti": df_gt72["Lokaliti"].values,
        })
    else:
        df_sla_int = pd.DataFrame()

    meta_out = {
        "total_late": int(len(df_late)),
        "total_facilities": int(len(df_off_sum)),
        "n_repeated_period": int((df_off_sum["Status Pesalah"] == "PESALAH BERULANG").sum()) if not df_off_sum.empty else 0,
        "n_repeated_hist": int((df_off_sum["Status Pesalah"] == "BERULANG (SEJARAH)").sum()) if not df_off_sum.empty else 0,
        "n_public": int((df_late["Sektor_Fasiliti"] == "AWAM").sum()) if not df_late.empty else 0,
        "n_private": int((df_late["Sektor_Fasiliti"] == "SWASTA").sum()) if not df_late.empty else 0,
        "internal_gt72": int(len(df_gt72)),
    }
    return df_off_sum, df_off_det, df_sla_int, meta_out


def compute_ai_surveillance_analytics(
    df_cases,
    df_outbreaks,
    df_lok,
    pilihan_lokaliti,
    anchor_date,
    poa_period_code="ALL",
    focus_disease="SEMUA PENYAKIT",
    privacy_on=True,
):
    df_c = df_cases.copy() if df_cases is not None else pd.DataFrame()
    if focus_disease and focus_disease != "SEMUA PENYAKIT" and not df_c.empty:
        df_trend_src = df_c[df_c["Penyakit"] == focus_disease].copy()
    else:
        df_trend_src = df_c.copy()

    # Fokus trend mingguan pada kes disahkan / aktif (bukan Abai/Pindah)
    if not df_trend_src.empty:
        valid_w = df_trend_src[
            df_trend_src["Status_Kes"].isin(["DAFTAR KES", "DAFTAR NOTIFIKASI", "BELUM AMBIL TINDAKAN"])
            & df_trend_src["Epid_Tahun"].notna()
            & df_trend_src["Epid_Minggu"].notna()
        ].copy()
        valid_w["_yr"] = valid_w["Epid_Tahun"].astype(int)
        valid_w["_me"] = valid_w["Epid_Minggu"].astype(int).clip(1, 53)
        weekly_df = (
            valid_w.groupby(["_yr", "_me"])
            .size()
            .reset_index(name="Kes")
            .sort_values(["_yr", "_me"])
            .reset_index(drop=True)
        )
        weekly_df["Minggu"] = weekly_df["_yr"].astype(str) + "-ME" + weekly_df["_me"].astype(str).str.zfill(2)
        weekly_df["MA_5W"] = weekly_df["Kes"].rolling(window=5, min_periods=1).mean().round(1)
    else:
        weekly_df = pd.DataFrame(columns=["_yr", "_me", "Kes", "Minggu", "MA_5W"])

    forecast_rows = []
    slope_per_week, s_err, r_squared, n_fit_weeks = 0.0, 0.0, 0.0, 0
    if len(weekly_df) >= 4:
        recent = weekly_df.tail(min(12, len(weekly_df))).copy()
        n_fit_weeks = len(recent)
        x = np.arange(n_fit_weeks, dtype=float)
        y = recent["Kes"].values.astype(float)
        slope_per_week, intercept = np.polyfit(x, y, 1)
        y_hat = intercept + slope_per_week * x
        resid = y - y_hat
        dof = max(n_fit_weeks - 2, 1)
        s_err = float(np.sqrt(np.sum(resid**2) / dof))
        ss_tot = float(np.sum((y - np.mean(y)) ** 2))
        r_squared = float(1.0 - np.sum(resid**2) / ss_tot) if ss_tot > 1e-6 else 0.0
        x_mean = float(np.mean(x))
        sxx = float(np.sum((x - x_mean) ** 2))
        t_crit = 2.228 if dof >= 10 else (2.306 if dof >= 8 else 2.776)

        last_yr = int(recent["_yr"].iloc[-1])
        last_me = int(recent["_me"].iloc[-1])
        for step in range(1, 5):
            xf = float(n_fit_weeks - 1 + step)
            yf = max(0.0, float(intercept + slope_per_week * xf))
            se_pred = s_err * np.sqrt(1.0 + 1.0 / n_fit_weeks + ((xf - x_mean) ** 2) / max(sxx, 1e-6))
            ci_low = max(0.0, yf - t_crit * se_pred)
            ci_high = yf + t_crit * se_pred
            f_me = last_me + step
            f_yr = last_yr
            if f_me > 52:
                f_me -= 52
                f_yr += 1
            forecast_rows.append({
                "Minggu": f"{f_yr}-ME{f_me:02d}",
                "Unjuran Kes": round(yf, 1),
                "95% CI Bawah": round(ci_low, 1),
                "95% CI Atas": round(ci_high, 1),
            })
    df_forecast = pd.DataFrame(forecast_rows)

    # Tapis tempoh POA tahun semasa
    target_yr = int(df_c["Epid_Tahun"].dropna().max()) if (not df_c.empty and df_c["Epid_Tahun"].notna().any()) else anchor_date.year
    df_poa_base = df_c[df_c["Epid_Tahun"] == target_yr].copy() if not df_c.empty else pd.DataFrame()
    df_ob_base = df_outbreaks[df_outbreaks["Epid_Tahun"] == target_yr].copy() if (df_outbreaks is not None and not df_outbreaks.empty) else pd.DataFrame()

    me_bounds = {"Q1": (1, 13), "Q2": (14, 26), "Q3": (27, 39), "Q4": (40, 53), "Q1_Q3": (1, 39)}.get(poa_period_code)
    if me_bounds and not df_poa_base.empty:
        df_poa_base = df_poa_base[df_poa_base["Epid_Minggu"].between(me_bounds[0], me_bounds[1])]
    if me_bounds and not df_ob_base.empty:
        df_ob_base = df_ob_base[df_ob_base["ME_Wabak"].between(me_bounds[0], me_bounds[1])]

    df_poa_kpis, poa_meta = compute_poa_cdc_summary(
        df_poa_base, df_ob_base, privacy_on=privacy_on, eval_date=anchor_date
    )
    df_off_sum, df_off_det, df_sla_int, off_meta = compute_late_notification_and_sla_audits(
        df_poa_base, df_c, privacy_on=privacy_on, target_yr=target_yr
    )

    # Perbandingan Sub-Unit & Korelasi Pearson Wabak
    su_rows, pearson_rows = [], []
    if not df_poa_base.empty:
        for su_name, grp in df_poa_base.groupby("Sub_Unit"):
            lag_on = (grp["Tkh_Notifikasi"] - grp["Tkh_Onset"]).dt.days
            lag_v = lag_on[(lag_on >= 0) & (lag_on <= 45)].dropna()
            grp_dk = grp[grp["Status_Kes"] == "DAFTAR KES"]
            pct_dk_72 = round(float((~grp_dk["Lewat_72Jam"]).mean() * 100.0), 1) if not grp_dk.empty else 100.0
            su_rows.append({
                "Sub-Unit": str(su_name),
                "Jumlah Notifikasi": int(len(grp)),
                "Daftar Kes": int(len(grp_dk)),
                "Pematuhan ≤72j (%)": pct_dk_72,
                "Lengah Onset→Notif (Hari)": round(float(lag_v.mean()), 1) if not lag_v.empty else 0.0,
            })
    df_subunit_corr = pd.DataFrame(su_rows)

    if df_outbreaks is not None and not df_outbreaks.empty and len(df_outbreaks) >= 4:
        ob_calc = df_outbreaks.copy()
        ob_calc["_dur"] = (
            (pd.to_datetime(ob_calc["Tkh_Tamat"]) - pd.to_datetime(ob_calc["Tkh_Kejadian"])).dt.days.clip(lower=1).fillna(10)
        )
        for p_lbl, p_col in [
            ("Saiz Wabak (Kes) vs Jumlah Terdedah", "Terdedah"),
            ("Saiz Wabak (Kes) vs Attack Rate (%)", "Attack_Rate_Pct"),
            ("Saiz Wabak (Kes) vs Tempoh Wabak (Hari)", "_dur"),
        ]:
            sub_p = ob_calc[["Bil_Kes", p_col]].dropna()
            if len(sub_p) >= 3 and sub_p[p_col].std() > 0 and sub_p["Bil_Kes"].std() > 0:
                r_v = float(sub_p["Bil_Kes"].corr(sub_p[p_col]))
                str_lbl = "Kuat" if abs(r_v) >= 0.5 else ("Sederhana" if abs(r_v) >= 0.25 else "Lemah")
                pearson_rows.append({
                    "Pasangan Pembolehubah": p_lbl,
                    "Pekali Korelasi (r)": round(r_v, 3),
                    "Kekuatan Hubungan": str_lbl,
                    "Bil. Wabak (n)": int(len(sub_p)),
                })
    df_pearson = pd.DataFrame(pearson_rows)

    # Matriks Risiko Aktif
    rk_list = compute_active_surveillance_risk_items(df_c, df_outbreaks, anchor_date)
    ar_rows = []
    for it in rk_list:
        ar_rows.append({
            "Rujukan": it["ref_id"],
            "Penyakit": it["penyakit"],
            "Sub-Unit": it["sub_unit"],
            "Lokaliti": it["lok_disp"],
            "Status Semasa": it["status_label"],
            "Jumlah Kes": it["kes"],
            "Tempoh (Hari)": it["tempoh"],
            "Velocity (Kes/Hari)": it["vel"],
            "Unjuran +14 Hari": it["proj_14d"],
            "CI Bawah": it["ci_l"],
            "CI Atas": it["ci_u"],
            "95% CI (+14 Hari)": f"{it['ci_l']:.1f} – {it['ci_u']:.1f}",
            "Skor Risiko": it["score"],
            "Tahap Risiko": it["tier"],
        })
    df_active_risk = pd.DataFrame(ar_rows)

    # Ringkasan Lokaliti / Premis Dipilih
    lok_summary = {}
    if df_lok is not None and not df_lok.empty and pilihan_lokaliti:
        df_l = df_lok.copy()
        df_l[["_Blok", "_Tingkat"]] = df_l["Alamat"].apply(parse_address)
        valid_bt = df_l[(df_l["_Blok"] != "TIDAK PASTI") & (df_l["_Tingkat"] != "TIDAK PASTI")]
        top_cluster = "Premis / Jalan Setempat"
        if not valid_bt.empty:
            grp_bt = valid_bt.groupby(["_Blok", "_Tingkat"]).size().sort_values(ascending=False)
            b0, t0 = grp_bt.index[0]
            top_cluster = f"Blok {b0}, Tingkat {t0} ({int(grp_bt.iloc[0])} kes)"
        top_dis_l = str(df_l["Penyakit"].mode().iloc[0]) if not df_l["Penyakit"].dropna().empty else "-"
        lok_summary = {
            "lokaliti": pilihan_lokaliti,
            "jumlah_kes": int(len(df_l)),
            "daftar_kes": int((df_l["Status_Kes"] == "DAFTAR KES").sum()),
            "penyakit_dominan": top_dis_l,
            "kluster_utama": top_cluster,
            "kes_lewat_72j": int(df_l["Lewat_72Jam"].sum()),
        }

    return {
        "weekly_df": weekly_df,
        "df_forecast": df_forecast,
        "slope_per_week": slope_per_week,
        "s_err": s_err,
        "r_squared": r_squared,
        "n_fit_weeks": n_fit_weeks,
        "df_poa_kpis": df_poa_kpis,
        "poa_meta": poa_meta,
        "df_offenders_sum": df_off_sum,
        "df_offenders_det": df_off_det,
        "df_sla_internal": df_sla_int,
        "offenders_meta": off_meta,
        "target_yr": target_yr,
        "df_subunit_corr": df_subunit_corr,
        "df_pearson": df_pearson,
        "df_active_risk": df_active_risk,
        "lok_summary": lok_summary,
        "focus_disease": focus_disease,
    }


def call_gemini_thinking_free_tier(key_clean, system_prompt, user_prompt):
    models_to_try = [
        ("gemini-2.5-flash", True, "Gemini 2.5 Flash"),
        ("gemini-2.0-flash", False, "Gemini 2.0 Flash"),
    ]
    last_http_code = None
    for model_id, use_thinking, label in models_to_try:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={key_clean}"
            gen_cfg = {"temperature": 0.0}
            if use_thinking:
                gen_cfg["thinkingConfig"] = {"thinkingBudget": 1024}
            payload = {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                "generationConfig": gen_cfg,
            }
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                res_json = json.loads(resp.read().decode("utf-8"))
            parts = res_json.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            text_out = "\n".join(p.get("text", "") for p in parts if not p.get("thought", False)).strip()
            if text_out:
                return text_out, label, None
        except urllib.error.HTTPError as he:
            last_http_code = he.code
            if he.code == 429:
                return "", None, 429
            continue
        except Exception:
            continue
    return "", None, last_http_code


def render_ai_qa_visuals_and_response(question, analytics, anchor_date, embedded_api_key):
    q_low = question.lower().strip()
    df_forecast = analytics["df_forecast"]
    df_poa_kpis = analytics["df_poa_kpis"]
    poa_meta = analytics["poa_meta"]
    df_off_sum = analytics["df_offenders_sum"]
    df_active_risk = analytics["df_active_risk"]
    lok_sum = analytics["lok_summary"]
    slope = analytics["slope_per_week"]
    s_err = analytics["s_err"]
    r_sq = analytics["r_squared"]
    n_fit = analytics["n_fit_weeks"]
    f_dis = analytics["focus_disease"]

    is_fc = any(k in q_low for k in ["ramal", "forecast", "ci", "trend", "minggu", "unjuran"])
    is_poa = any(k in q_low for k in ["poa", "kpi", "72", "24", "lewat", "pesalah", "akta 342", "klinik", "sla"])

    c_qa1, c_qa2 = st.columns([1.15, 1.0])

    if is_fc:
        with c_qa1:
            fc_html = df_to_styled_html_table(df_forecast)
            if not df_forecast.empty:
                tot_fc = round(float(df_forecast["Unjuran Kes"].sum()), 1)
                f0, f3 = df_forecast.iloc[0], df_forecast.iloc[-1]
                fc_conc = (
                    f"<b>📌 Kesimpulan Unjuran ({html.escape(f_dis)}):</b> Jumlah keseluruhan 4 minggu hadapan "
                    f"(<b>{f0['Minggu']}</b>–<b>{f3['Minggu']}</b>) diunjurkan sebanyak <b>{tot_fc} kes</b>."
                )
            else:
                fc_conc = "<b>📌 Kesimpulan:</b> Data mingguan tidak mencukupi untuk unjuran 4 minggu."
            st.markdown(
                build_ai_hover_card_html(
                    "qa_fc_tbl",
                    f"📅 Jadual Unjuran 4 Minggu ({f_dis}) — 95% CI",
                    fc_html,
                    "📈 Regresi Linear OLS & 95% CI",
                    "Menganggarkan beban kes penyakit berjangkit 4 minggu epid hadapan untuk kesiapsiagaan PPKP & logistik.",
                    "ŷ = a + bx  |  95% CI = ŷ ± t · s_e√(1 + 1/n + (x−x̄)²/Sxx)",
                    f"Kecerunan b = <b>{slope:+.2f} kes/minggu</b> | s_e = <b>{s_err:.2f}</b> | R² = <b>{r_sq:.3f}</b> ({n_fit} minggu)",
                    fc_conc,
                ),
                unsafe_allow_html=True,
            )
        with c_qa2:
            if not df_active_risk.empty:
                top_p = df_active_risk.head(8).copy()
                t1 = top_p.iloc[0]
                st.markdown(
                    build_graph_info_strip_html(
                        "📊 Unjuran Kes Baharu (+14 Hari) Mengikut Kluster / Lokaliti",
                        "🎯 Unjuran Poisson +14 Hari (95% CI)",
                        "Mengira jangkaan kes tambahan dalam 14 hari akan datang bagi wabak/kluster aktif.",
                        "Unjuran = 14λ ± 1.96√(14λ)",
                        f"Tertinggi: <b>{html.escape(t1['Lokaliti'])} ({t1['Penyakit']})</b> = <b>{t1['Unjuran +14 Hari']} kes</b>",
                    ),
                    unsafe_allow_html=True,
                )
                fig_q = go.Figure()
                fig_q.add_trace(go.Bar(
                    x=top_p["Lokaliti"],
                    y=top_p["Unjuran +14 Hari"],
                    marker_color="#ef4444",
                    error_y=dict(
                        type="data",
                        symmetric=False,
                        array=(top_p["CI Atas"] - top_p["Unjuran +14 Hari"]).tolist(),
                        arrayminus=(top_p["Unjuran +14 Hari"] - top_p["CI Bawah"]).tolist(),
                    ),
                ))
                fig_q.update_layout(height=320, margin=dict(t=14, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)")
                st.plotly_chart(fig_q, use_container_width=True, key="qa_fc_bar_tdpb")
                st.markdown(
                    render_ai_conclusion_box(
                        "Kesimpulan Graf Unjuran +14 Hari",
                        f"Keutamaan pemantauan ialah <b>{html.escape(t1['Lokaliti'])} ({html.escape(t1['Penyakit'])})</b> dengan unjuran <b>{t1['Unjuran +14 Hari']} kes</b> (95% CI: <b>{t1['95% CI (+14 Hari)']}</b>).",
                    ),
                    unsafe_allow_html=True,
                )
    elif is_poa:
        with c_qa1:
            render_poa_interactive_table_and_drilldown(
                df_poa_kpis, poa_meta, "Tempoh Dipilih", key_prefix="qa_tab3"
            )
        with c_qa2:
            if not df_poa_kpis.empty:
                fig_qp = go.Figure()
                fig_qp.add_trace(go.Bar(
                    x=df_poa_kpis["Kod"],
                    y=df_poa_kpis["Pencapaian (%)"],
                    marker_color=["#ef4444" if s == "TIDAK TERCAPAI" else "#10b981" for s in df_poa_kpis["Status POA"]],
                    text=df_poa_kpis["Pencapaian (%)"].apply(lambda v: f"{v:.1f}%"),
                    textposition="outside",
                    name="Pencapaian (%)",
                ))
                fig_qp.add_trace(go.Scatter(
                    x=df_poa_kpis["Kod"],
                    y=df_poa_kpis["Sasaran (%)"],
                    mode="lines+markers",
                    line=dict(color="#0f172a", width=2.2, dash="dash"),
                    name="Sasaran POA (%)",
                ))
                fig_qp.update_yaxes(range=[0, 115])
                fig_qp.update_layout(height=320, margin=dict(t=14, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)")
                st.plotly_chart(fig_qp, use_container_width=True, key="qa_poa_bar_tdpb")
    else:
        lok_nm = lok_sum.get("lokaliti", "Lokaliti / Premis Dipilih")
        dis_dom = lok_sum.get("penyakit_dominan", "Penyakit Berjangkit")
        kluster_u = lok_sum.get("kluster_utama", "Premis / Lokaliti")
        plan_df = pd.DataFrame([
            {
                "Keutamaan": "KEUTAMAAN 1 (SLA ≤72J)",
                "Tindakan Operasi": "Selesaikan Kes BAT & Daftar Notifikasi >72 Jam (Merah)",
                "Sasaran Spesifik": f"Kes >72j semasa: {poa_meta['sla_72j_late']} kes (Kadar Patuh: {poa_meta['sla_72j_pct']}%)",
                "Rujukan": "Garis Panduan T-DPB & POA CDC 2026",
            },
            {
                "Keutamaan": "KEUTAMAAN 2 (SIASATAN)",
                "Tindakan Operasi": f"Siasatan Lapangan, Pengesanan Kontak & Sanitasi ({dis_dom})",
                "Sasaran Spesifik": f"{lok_nm} — Fokus: {kluster_u}",
                "Rujukan": "2× Tempoh Inkubasi & Akta 342",
            },
            {
                "Keutamaan": "KEUTAMAAN 3 (AUDIT)",
                "Tindakan Operasi": "Penguatkuasaan Seksyen 10(2) Akta 342 & Penghantaran Laporan Akhir Wabak",
                "Sasaran Spesifik": f"{len(df_off_sum)} fasiliti lewat notifikasi (>24j)",
                "Rujukan": "SLA Laporan +10h U6 / +25h JKN",
            },
        ])
        with c_qa1:
            p_badge = {
                "Keutamaan": {
                    "KEUTAMAAN 1 (SLA ≤72J)": ("#fee2e2", "#991b1b"),
                    "KEUTAMAAN 2 (SIASATAN)": ("#fef3c7", "#92400e"),
                    "KEUTAMAAN 3 (AUDIT)": ("#e0f2fe", "#075985"),
                }
            }
            st.markdown(
                build_ai_hover_card_html(
                    "qa_plan_tbl",
                    f"🎯 Pelan Tindakan Taktikal CDC & Survelan: {lok_nm}",
                    df_to_styled_html_table(plan_df, badge_cols=p_badge),
                    "🎯 Matriks Tindakan Berpandukan POA CDC 2026",
                    "Menyusun tindakan segera PPKP mengikut keutamaan SLA 24j/48j/72j, kawalan institusi & penguatkuasaan Akta 342.",
                    "SLA Tindakan = Tkh Tindakan Akhir − Tkh Input Notifikasi ≤ 3 Hari (72 Jam)",
                    f"Lokaliti: <b>{html.escape(lok_nm)}</b> | Penyakit Utama: <b>{html.escape(dis_dom)}</b>",
                    f"<b>📌 Kesimpulan:</b> Utamakan penyelesaian kes tertunggak & kawalan kluster di <b>{html.escape(kluster_u)}</b>.",
                ),
                unsafe_allow_html=True,
            )
        with c_qa2:
            if not df_active_risk.empty:
                top_r = df_active_risk.head(8).sort_values("Skor Risiko", ascending=True)
                fig_rk = px.bar(
                    top_r,
                    x="Skor Risiko",
                    y="Lokaliti",
                    orientation="h",
                    color="Tahap Risiko",
                    text="Skor Risiko",
                    color_discrete_map={"KRITIKAL": "#dc2626", "TINGGI": "#f59e0b", "SEDERHANA": "#0ea5e9"},
                )
                fig_rk.update_traces(textposition="outside")
                fig_rk.update_xaxes(range=[0, 114])
                fig_rk.update_layout(height=320, margin=dict(t=14, b=10, l=10, r=10), yaxis_title="", paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)")
                st.plotly_chart(fig_rk, use_container_width=True, key="qa_rk_bar_tdpb")

    if embedded_api_key:
        poa_meta_clean = {k: v for k, v in poa_meta.items() if k != "poa_breach_map"}
        poa_meta_clean["ringkasan_kes_gagal_poa"] = [
            {
                "kod": info.get("kod", ""),
                "indikator": info.get("label", ""),
                "status": info.get("status", ""),
                "bil_rekod_gagal": int(info.get("n_breach", 0)),
            }
            for info in poa_meta.get("poa_breach_map", {}).values()
            if info.get("n_breach", 0) > 0
        ]
        fact_packet = {
            "tarikh_laporan": fmt_date_short(anchor_date),
            "penyakit_fokus": f_dis,
            "kecerunan_mingguan": round(slope, 2),
            "ramalan_4_minggu_95CI": df_forecast.to_dict(orient="records") if not df_forecast.empty else [],
            "kpi_poa_cdc_2026": df_poa_kpis.to_dict(orient="records") if not df_poa_kpis.empty else [],
            "pematuhan_72_jam": poa_meta_clean,
            "fasiliti_lewat_akta342": df_off_sum.head(8).to_dict(orient="records") if not df_off_sum.empty else [],
            "risiko_wabak_tertinggi": df_active_risk.head(8).to_dict(orient="records") if not df_active_risk.empty else [],
            "ringkasan_lokaliti": lok_sum,
        }
        cache_k = f"{question.strip()}|{fmt_date_short(anchor_date)}|{f_dis}|{lok_sum.get('lokaliti', '')}"
        if "ai_tdpb_cache" not in st.session_state:
            st.session_state.ai_tdpb_cache = {}
        if cache_k in st.session_state.ai_tdpb_cache:
            txt_ai, lbl_ai = st.session_state.ai_tdpb_cache[cache_k]
            err_c = None
        else:
            sys_p = (
                "Anda ialah Pakar Epidemiologi Unit Survelan & CDC Pejabat Kesihatan Cheras (PKC). "
                "Jawab dalam Bahasa Melayu yang padat, profesional dan HANYA berdasarkan angka dalam JSON DATA_SAHIH. "
                "Jangan reka sebarang angka di luar JSON."
            )
            usr_p = f"DATA_SAHIH:\n{json.dumps(fact_packet, ensure_ascii=False, indent=2, default=str)}\n\nSOALAN: {question}"
            txt_ai, lbl_ai, err_c = call_gemini_thinking_free_tier(embedded_api_key, sys_p, usr_p)
            if txt_ai and lbl_ai:
                st.session_state.ai_tdpb_cache[cache_k] = (txt_ai, lbl_ai)

        if txt_ai:
            st.caption(f"⚙️ Ulasan Tambahan AI: **{lbl_ai} (100% Grounded pada DATA_SAHIH)**")
            st.markdown(txt_ai)
        elif err_c == 429:
            st.warning("⚠️ Kuota percuma harian Gemini dicapai sementara waktu. Jadual & graf di atas dijana 100% secara deterministik oleh Enjin Statistik SurveillanceWatch.")
        else:
            st.caption("⚙️ Sumber Analisis: **Enjin Statistik Deterministik SurveillanceWatch (100% Data-Driven, Sifar Halusinasi)**")
    else:
        st.caption("⚙️ Sumber Analisis: **Enjin Statistik Deterministik SurveillanceWatch (100% Data-Driven, Sifar Halusinasi)**")


        # =========================================================
# PENGURUSAN STATE, MUAT NAIK DWI-FAIL & BAR KAWALAN EKSEKUTIF
# =========================================================

# =========================================================
# TEMA VISUAL KHAS SURVEILLANCEWATCH (EMERALD BIO-SHIELD & DEEP TEAL)
# + ENJIN HOVER SIFAR-LINDUNG GRAF & PANEL INSPEKTOR BAR TERPERINCI
# =========================================================
st.markdown(
    """
    <style>
    /* 1. Latar Belakang Mesh Eksekutif: Emerald Mist, Seafoam Jade & Warm Pearl */
    .stApp, [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 8% 12%, rgba(16, 185, 129, 0.16) 0%, transparent 42%),
            radial-gradient(circle at 92% 10%, rgba(13, 148, 136, 0.15) 0%, transparent 40%),
            radial-gradient(circle at 82% 85%, rgba(245, 158, 11, 0.09) 0%, transparent 45%),
            radial-gradient(circle at 18% 88%, rgba(20, 184, 166, 0.12) 0%, transparent 42%),
            linear-gradient(160deg, #f0fdf4 0%, #f0fdfa 48%, #f8fafc 100%) !important;
    }

    /* 2. Pentas Utama (Hero Landing Stage) & Banner Aktif */
    .lg-landing-stage, .lg-banner {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.88) 0%, rgba(236, 253, 245, 0.82) 55%, rgba(240, 253, 250, 0.88) 100%) !important;
        border: 1.5px solid rgba(13, 148, 136, 0.28) !important;
        box-shadow: 0 20px 44px -14px rgba(6, 78, 59, 0.14), inset 0 1px 0 rgba(255, 255, 255, 0.92) !important;
    }
    .lg-eyebrow {
        background: rgba(209, 250, 229, 0.90) !important;
        color: #065f46 !important;
        border: 1px solid rgba(16, 185, 129, 0.35) !important;
    }
    .lg-live-dot {
        background: #059669 !important;
        box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.25) !important;
    }
    .lg-hero-title {
        background: linear-gradient(92deg, #022c22 0%, #065f46 38%, #0d9488 75%, #059669 100%) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }
    .lg-feature-pill {
        background: rgba(240, 253, 250, 0.92) !important;
        border: 1px solid rgba(13, 148, 136, 0.26) !important;
        color: #064e3b !important;
    }

    /* 3. Zon Muat Naik Dwi-Fail (Drag & Drop) */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.80) !important;
        border: 1.5px solid rgba(13, 148, 136, 0.26) !important;
        border-radius: 18px !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: linear-gradient(135deg, rgba(240, 253, 250, 0.72), rgba(236, 253, 245, 0.60)) !important;
        border: 1.5px dashed rgba(13, 148, 136, 0.48) !important;
    }

    /* 4. Butang Navigasi Ruang Kerja & Tindakan Utama */
    div.stButton > button[kind="primary"],
    [data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #064e3b 0%, #0f766e 52%, #059669 100%) !important;
        color: #ffffff !important;
        border: 1px solid rgba(5, 150, 105, 0.65) !important;
        box-shadow: 0 10px 22px -6px rgba(6, 95, 70, 0.42) !important;
    }
    div.stButton > button[kind="primary"]:hover,
    [data-testid="stBaseButton-primary"]:hover {
        background: linear-gradient(135deg, #022c22 0%, #065f46 52%, #0d9488 100%) !important;
        box-shadow: 0 12px 26px -5px rgba(6, 95, 70, 0.52) !important;
    }
    div.stButton > button[kind="secondary"],
    [data-testid="stBaseButton-secondary"],
    div.stDownloadButton > button {
        background: rgba(255, 255, 255, 0.86) !important;
        color: #064e3b !important;
        border: 1px solid rgba(13, 148, 136, 0.30) !important;
    }
    div.stButton > button[kind="secondary"]:hover,
    [data-testid="stBaseButton-secondary"]:hover,
    div.stDownloadButton > button:hover {
        background: rgba(204, 251, 241, 0.65) !important;
        border-color: #0d9488 !important;
        color: #022c22 !important;
    }

    /* 5. Kad KPI Liquid-Glass, Kad Analisis AI & Tab */
    .ai-hover-card:not(.risk-exec-card):not(.sw-strip-badge-trigger) {
        background: linear-gradient(145deg, rgba(255, 255, 255, 0.90) 0%, rgba(240, 253, 250, 0.78) 100%) !important;
        border: 1px solid rgba(13, 148, 136, 0.24) !important;
        box-shadow: 0 10px 26px -8px rgba(6, 78, 59, 0.10) !important;
    }
    .ai-hover-card:not(.risk-exec-card):not(.sw-strip-badge-trigger):hover {
        border-color: rgba(5, 150, 105, 0.52) !important;
        box-shadow: 0 16px 32px -8px rgba(6, 95, 70, 0.18) !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        color: #065f46 !important;
        border-bottom-color: #059669 !important;
        font-weight: 800 !important;
    }

    /* 6. Radar Risiko Wabak & Triaj */
    .risk-radar-strip {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.90) 0%, rgba(236, 253, 245, 0.80) 100%) !important;
        border: 1.5px solid rgba(13, 148, 136, 0.28) !important;
    }
    .risk-radar-eyebrow {
        background: #d1fae5 !important;
        color: #065f46 !important;
        border: 1px solid rgba(5, 150, 105, 0.32) !important;
    }
    .rc-sed {
        background: #ccfbf1 !important;
        color: #0f766e !important;
        border-color: rgba(13, 148, 136, 0.35) !important;
    }
    .risk-card-sederhana {
        border-left: 4px solid #0d9488 !important;
    }

    /* 7. Jadual Pipeline Harian, Status Wabak & Jadual Data POA */
    .sw-wrapper {
        background: rgba(255, 255, 255, 0.94) !important;
        border: 1.5px solid rgba(13, 148, 136, 0.28) !important;
        box-shadow: 0 12px 28px -10px rgba(6, 78, 59, 0.12) !important;
    }
    .sw-title-banner {
        background: linear-gradient(90deg, #042f2e 0%, #065f46 52%, #0f766e 100%) !important;
        color: #ffffff !important;
        letter-spacing: 0.03em !important;
    }
    .sw-col-hdr {
        background: linear-gradient(180deg, #d1fae5 0%, #a7f3d0 100%) !important;
        color: #064e3b !important;
    }
    .sw-lok-link, .sw-cnt-link {
        color: #0f766e !important;
    }
    .sw-lok-link:hover, .sw-cnt-link:hover {
        background-color: #ccfbf1 !important;
        color: #022c22 !important;
    }
    .ai-data-table thead th {
        background: linear-gradient(180deg, #d1fae5 0%, #a7f3d0 100%) !important;
        color: #064e3b !important;
        border-bottom: 2px solid #0d9488 !important;
    }
    body .stApp tr.poa-click-row:hover td {
        background-color: #ccfbf1 !important;
    }
    .ep-active-banner {
        background: linear-gradient(90deg, rgba(236, 253, 245, 0.95), rgba(240, 253, 250, 0.92)) !important;
        border: 1px solid rgba(13, 148, 136, 0.30) !important;
        border-left: 5px solid #0d9488 !important;
    }

    /* 8. Portal Gelembung Audit Terapung — Kalis-Lindung Graf (Chart-Safe) */
    .ai-tooltip-bubble {
        background: linear-gradient(165deg, rgba(4, 47, 46, 0.97) 0%, rgba(15, 23, 42, 0.97) 100%) !important;
        border: 1px solid rgba(45, 212, 191, 0.38) !important;
        box-shadow: 0 22px 44px -10px rgba(2, 44, 34, 0.65) !important;
    }
    .ai-tooltip-bubble .tooltip-title {
        color: #6ee7b7 !important;
        border-bottom-color: rgba(45, 212, 191, 0.28) !important;
    }
    body.sw-cursor-on-chart .ai-tooltip-bubble {
        opacity: 0 !important;
        visibility: hidden !important;
        pointer-events: none !important;
    }

    /* 9. Jalur Tajuk Graf Baharu — Hanya Lencana Kanan Membuka Info ke ATAS (Tidak Menutup Graf!) */
    .sw-graph-strip-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        background: linear-gradient(90deg, rgba(255, 255, 255, 0.92) 0%, rgba(236, 253, 245, 0.88) 100%);
        border: 1px solid rgba(13, 148, 136, 0.28);
        border-left: 4px solid #059669;
        border-radius: 12px;
        padding: 7px 12px;
        margin: 6px 0 4px 0;
    }
    .sw-graph-strip-title {
        font-weight: 800;
        font-size: 0.86rem;
        color: #064e3b;
        line-height: 1.3;
    }
    .sw-strip-badge-trigger {
        position: relative !important;
        display: inline-flex !important;
        align-items: center !important;
        gap: 5px !important;
        background: #d1fae5 !important;
        color: #065f46 !important;
        border: 1px solid rgba(5, 150, 105, 0.38) !important;
        border-radius: 999px !important;
        padding: 3px 10px !important;
        font-size: 0.73rem !important;
        font-weight: 800 !important;
        cursor: help !important;
        white-space: nowrap !important;
        flex-shrink: 0 !important;
        box-shadow: none !important;
    }
    .sw-strip-badge-trigger:hover {
        background: #059669 !important;
        color: #ffffff !important;
    }
    .sw-strip-badge-trigger > .ai-tooltip-bubble {
        top: auto !important;
        bottom: calc(100% + 10px) !important;
        right: 0 !important;
        left: auto !important;
        width: min(430px, 88vw) !important;
        z-index: 99999 !important;
    }

    /* 10. Panel Inspektor Bar & Titik Graf (Sifar Lindung Kanvas Graf!) */
    .js-plotly-plot.sw-hide-svg-hover .hoverlayer {
        opacity: 0 !important;
        pointer-events: none !important;
    }
    .js-plotly-plot .hoverlayer .hovertext {
        opacity: 0.85 !important;
        pointer-events: none !important;
    }
    .sw-chart-hud-bar {
        background: linear-gradient(135deg, rgba(240, 253, 250, 0.96) 0%, rgba(255, 255, 255, 0.96) 100%);
        border: 1px solid rgba(13, 148, 136, 0.32);
        border-left: 4px solid #0d9488;
        border-radius: 11px;
        padding: 7px 12px;
        margin: -6px 0 12px 0;
        font-size: 0.78rem;
        color: #1e293b;
        box-shadow: 0 4px 14px -6px rgba(6, 78, 59, 0.14);
        transition: border-color 0.15s ease, background 0.15s ease;
    }
    .sw-chart-hud-bar.sw-hud-pinned {
        border-left-color: #d97706 !important;
        background: linear-gradient(135deg, rgba(255, 251, 235, 0.97) 0%, rgba(255, 255, 255, 0.97) 100%) !important;
    }
    .sw-hud-idle {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
        color: #475569;
        font-size: 0.76rem;
    }
    .sw-hud-top-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 5px;
    }
    .sw-hud-metrics-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-bottom: 4px;
    }
    .sw-hud-chip {
        background: #ffffff;
        border: 1px solid rgba(13, 148, 136, 0.25);
        border-radius: 7px;
        padding: 2px 8px;
        font-size: 0.75rem;
        color: #0f172a;
    }
    .sw-hud-chip b {
        color: #065f46;
    }
    .sw-hud-siblings {
        font-size: 0.74rem;
        color: #334155;
        background: rgba(204, 251, 241, 0.38);
        border-radius: 6px;
        padding: 3px 8px;
    }
    .sw-hud-btn {
        background: #e2e8f0;
        color: #334155;
        border: 1px solid #cbd5e1;
        border-radius: 999px;
        padding: 1px 8px;
        font-size: 0.70rem;
        font-weight: 700;
        cursor: pointer;
    }
    .sw-hud-btn:hover {
        background: #ccfbf1;
        color: #064e3b;
        border-color: #0d9488;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def build_graph_info_strip_html(
    title_html,
    tooltip_title="",
    relevance_html="",
    formula_html="",
    current_calc_html="",
    conclusion_html="",
    *extra_args,
    **extra_kwargs,
):
    """
    Jalur tajuk graf kalis-lindung: tajuk dipaparkan jelas di sebelah kiri tanpa menghalang kursor,
    manakala gelembung metodologi hanya muncul apabila kursor menyentuh lencana 'ℹ️ Metodologi & Formula' di kanan
    dan terbuka ke ATAS supaya tidak sesekali menutup bar atau garisan graf di bawahnya.
    """
    conc_block = f'<div class="tooltip-section" style="margin-top:6px;">{conclusion_html}</div>' if conclusion_html else ""
    bubble = (
        f'<div class="ai-tooltip-bubble">'
        f'<div class="tooltip-title">{tooltip_title}</div>'
        f'<div class="tooltip-section"><b>🎯 Kepentingan & Tujuan:</b><br>{relevance_html}</div>'
        f'<div class="tooltip-section"><b>🧮 Formula & Pengiraan:</b><div class="tooltip-formula">{formula_html}</div></div>'
        f'<div class="tooltip-current"><b>📊 Angka Semasa & Interpretasi:</b><br>{current_calc_html}{conc_block}</div>'
        f"</div>"
    )
    return (
        f'<div class="sw-graph-strip-bar">'
        f'<div class="sw-graph-strip-title">{title_html}</div>'
        f'<div class="ai-hover-card sw-strip-badge-trigger" title="Arahkan kursor untuk metodologi & formula">'
        f'<span>ℹ️ Metodologi & Formula</span>'
        f"{bubble}"
        f"</div></div>"
    )


def _sw_is_chronological_label(s):
    u = str(s).strip().upper()
    if re.match(r"^(ME|EW)\s*\d+", u):
        return True
    if re.match(r"^\d{4}[-/]\d{1,2}", u) or re.match(r"^\d{1,2}[-/]\d{1,2}[-/]\d{2,4}", u):
        return True
    if u in {
        "ISNIN", "SELASA", "RABU", "KHAMIS", "JUMAAT", "SABTU", "AHAD",
        "JAN", "FEB", "MAC", "APR", "MEI", "JUN", "JUL", "OGO", "SEP", "OKT", "NOV", "DIS",
    }:
        return True
    return False


def _sw_enrich_plotly_figure(fig, hud_id):
    """Memperkaya setiap bar & titik graf dengan konteks penuh untuk Panel Inspektor Bar tanpa menutup kanvas graf."""
    if fig is None or not hasattr(fig, "data") or len(fig.data) == 0:
        return fig, False

    has_map = any(
        getattr(tr, "type", "") in ("scattermapbox", "choroplethmapbox", "scattergeo", "choropleth")
        for tr in fig.data
    )
    if has_map:
        return fig, False

    barmode = getattr(fig.layout, "barmode", None) or "group"
    y_title = str(getattr(getattr(fig.layout, "yaxis", None), "title", None) and getattr(fig.layout.yaxis.title, "text", "") or "")
    x_title = str(getattr(getattr(fig.layout, "xaxis", None), "title", None) and getattr(fig.layout.xaxis.title, "text", "") or "")

    cat_lookup = {}
    trace_stats = []

    for t_idx, tr in enumerate(fig.data):
        t_type = getattr(tr, "type", "")
        if t_type not in ("bar", "scatter", "scattergl"):
            trace_stats.append({"t_type": t_type, "n_valid": 0})
            continue

        is_horiz = (t_type == "bar") and (getattr(tr, "orientation", "v") == "h")
        raw_cats = tr.y if is_horiz else tr.x
        raw_vals = tr.x if is_horiz else tr.y
        cats = list(raw_cats) if raw_cats is not None else []
        vals_raw = list(raw_vals) if raw_vals is not None else []

        num_vals = []
        for v in vals_raw:
            try:
                fv = float(v) if v is not None else np.nan
            except Exception:
                fv = np.nan
            num_vals.append(fv)

        t_name = re.sub(r"<[^>]+>", "", str(getattr(tr, "name", None) or f"Siri {t_idx + 1}")).strip()
        htext_raw = getattr(tr, "hovertext", None)
        htext_list = list(htext_raw) if isinstance(htext_raw, (list, tuple, np.ndarray, pd.Series)) else None

        old_ht = str(getattr(tr, "hovertemplate", None) or "")
        existing_cd = getattr(tr, "customdata", None)
        true_vals = []
        for i_p, fv in enumerate(num_vals):
            if (
                existing_cd is not None
                and i_p < len(existing_cd)
                and not isinstance(existing_cd[i_p], (list, tuple, dict, np.ndarray))
                and "%{customdata}" in old_ht
            ):
                try:
                    true_vals.append(float(existing_cd[i_p]))
                    continue
                except Exception:
                    pass
            true_vals.append(fv)

        for c_val, f_val in zip(cats, true_vals):
            c_key = str(c_val)
            if pd.notna(f_val):
                cat_lookup.setdefault(c_key, []).append((t_idx, t_name, t_type, f_val))

        valid_pairs = [(str(c), v) for c, v in zip(cats, true_vals) if pd.notna(v)]
        valid_arr = np.array([v for _, v in valid_pairs], dtype=float)
        if len(valid_arr) > 0:
            s_sum = float(np.sum(valid_arr))
            s_mean = float(np.mean(valid_arr))
            s_med = float(np.median(valid_arr))
            max_pair = max(valid_pairs, key=lambda x: x[1])
            order_desc = sorted(set(valid_arr), reverse=True)
            rank_map = {vu: rk + 1 for rk, vu in enumerate(order_desc)}
            n_valid = len(valid_arr)
        else:
            s_sum, s_mean, s_med, max_pair, rank_map, n_valid = 0.0, 0.0, 0.0, ("-", 0.0), {}, 0

        is_chrono = sum(1 for c in cats[:6] if _sw_is_chronological_label(c)) >= max(1, min(len(cats[:6]), 2))

        trace_stats.append({
            "t_type": t_type,
            "is_horiz": is_horiz,
            "cats": cats,
            "true_vals": true_vals,
            "t_name": t_name,
            "htext_list": htext_list,
            "old_ht": old_ht,
            "sum": s_sum,
            "mean": s_mean,
            "median": s_med,
            "max_cat": max_pair[0],
            "max_val": float(max_pair[1]),
            "rank_map": rank_map,
            "n_valid": n_valid,
            "is_chrono": is_chrono,
        })

    for t_idx, tr in enumerate(fig.data):
        ts = trace_stats[t_idx]
        if ts.get("n_valid", 0) == 0:
            continue

        is_yaxis2 = getattr(tr, "yaxis", "y") == "y2"
        y2_title = str(getattr(getattr(fig.layout, "yaxis2", None), "title", None) and getattr(fig.layout.yaxis2.title, "text", "") or "")
        ax_title = x_title if ts["is_horiz"] else (y2_title if is_yaxis2 else y_title)
        is_pct = (
            ("%" in ax_title)
            or ("%" in ts["t_name"])
            or any(k in ts["t_name"].upper() for k in ["KADAR", "PENCAPAIAN", "SASARAN", "POSITIVITI"])
        )
        unit_s = "%" if is_pct else ""

        rich_payloads = []
        for i_pt, (c_val, f_val) in enumerate(zip(ts["cats"], ts["true_vals"])):
            c_key = str(c_val)
            desc_extra = ""
            if ts["htext_list"] is not None and i_pt < len(ts["htext_list"]) and pd.notna(ts["htext_list"][i_pt]):
                desc_extra = str(ts["htext_list"][i_pt]).strip()

            if pd.isna(f_val):
                rich_payloads.append({
                    "cat": c_key,
                    "series": ts["t_name"],
                    "desc": desc_extra,
                    "val_str": "Tiada Data",
                    "share_str": "-",
                    "stack_str": "",
                    "vs_mean_str": "-",
                    "delta_str": "-",
                    "rank_str": "-",
                    "siblings_str": "-",
                })
                continue

            is_int_like = (not is_pct) and (abs(f_val - round(f_val)) < 1e-6)
            if is_pct:
                val_str = f"{f_val:.2f}%" if abs(f_val) < 10 and (abs(f_val - round(f_val, 1)) > 0.01) else f"{f_val:.1f}%"
            elif is_int_like:
                val_str = f"{int(round(f_val)):,}"
            else:
                val_str = f"{f_val:,.2f}"

            if (not is_pct) and ts["sum"] > 0 and ts["t_type"] == "bar":
                sh_pct = (f_val / ts["sum"]) * 100.0
                tot_fmt = f"{int(round(ts['sum'])):,}" if abs(ts["sum"] - round(ts["sum"])) < 1e-6 else f"{ts['sum']:,.1f}"
                share_str = f"{sh_pct:.1f}% drpd jumlah siri ({tot_fmt})"
            else:
                share_str = f"Purata: {ts['mean']:.1f}{unit_s} • Median: {ts['median']:.1f}{unit_s}"

            peers = cat_lookup.get(c_key, [])
            bar_peers = [(nm, vl) for (_, nm, tp, vl) in peers if tp == "bar"]
            line_peers = [(nm, vl) for (_, nm, tp, vl) in peers if tp != "bar"]
            stack_tot = sum(vl for _, vl in bar_peers) if (barmode == "stack" and len(bar_peers) > 1) else None

            if stack_tot is not None and ts["t_type"] == "bar":
                st_pct = (f_val / stack_tot * 100.0) if stack_tot > 0 else 0.0
                st_tot_fmt = f"{int(round(stack_tot)):,}" if abs(stack_tot - round(stack_tot)) < 1e-6 else f"{stack_tot:,.1f}"
                stack_str = f"{val_str} drpd {st_tot_fmt} ({st_pct:.1f}% dlm bar ini)"
            elif barmode == "overlay" and len(bar_peers) == 2 and ts["t_type"] == "bar":
                max_b = max(vl for _, vl in bar_peers)
                min_b = min(vl for _, vl in bar_peers)
                ov_pct = (min_b / max_b * 100.0) if max_b > 0 else 0.0
                stack_str = f"Nisbah: {ov_pct:.1f}% ({min_b:g}/{max_b:g})"
            else:
                stack_str = ""

            diff_m = f_val - ts["mean"]
            vs_mean_str = f"{diff_m:+.1f}{unit_s} vs purata ({ts['mean']:.1f}{unit_s})"

            if ts["is_chrono"]:
                prev_val = ts["true_vals"][i_pt - 1] if i_pt > 0 else np.nan
                prev_cat = str(ts["cats"][i_pt - 1]) if i_pt > 0 else ""
                if pd.notna(prev_val):
                    d_prev = f_val - prev_val
                    if is_pct:
                        delta_str = f"{d_prev:+.2f} mata% vs {prev_cat} ({prev_val:.1f}%)"
                    elif is_int_like and abs(prev_val - round(prev_val)) < 1e-6:
                        pct_c = f" ({(d_prev / prev_val * 100):+.0f}%)" if prev_val > 0 else ""
                        delta_str = f"{int(round(d_prev)):+d} vs {prev_cat} ({int(round(prev_val))}){pct_c}"
                    else:
                        delta_str = f"{d_prev:+.2f} vs {prev_cat} ({prev_val:.2f})"
                else:
                    delta_str = "Titik permulaan siri"
            else:
                if f_val >= ts["max_val"] - 1e-9:
                    delta_str = f"Tertinggi dalam siri ({val_str})"
                else:
                    d_top = f_val - ts["max_val"]
                    top_fmt = f"{ts['max_val']:.1f}%" if is_pct else (f"{int(round(ts['max_val'])):,}" if is_int_like else f"{ts['max_val']:.1f}")
                    delta_str = f"{d_top:+.1f}{unit_s} vs tertinggi ({ts['max_cat']}: {top_fmt})"

            rk = ts["rank_map"].get(f_val, "-")
            rank_str = f"#{rk} / {ts['n_valid']}"

            sib_parts = []
            for nm_p, vl_p in bar_peers:
                if vl_p > 0 or len(bar_peers) <= 3:
                    vp_s = f"{vl_p:.1f}%" if ("%" in nm_p or is_pct) else (f"{int(round(vl_p)):,}" if abs(vl_p - round(vl_p)) < 1e-6 else f"{vl_p:.1f}")
                    sib_parts.append(f"{nm_p}: {vp_s}")
            if stack_tot is not None:
                st_tot_s = f"{int(round(stack_tot)):,}" if abs(stack_tot - round(stack_tot)) < 1e-6 else f"{stack_tot:.1f}"
                sib_parts.append(f"Jumlah Bar: {st_tot_s}")
            for nm_l, vl_l in line_peers:
                l_is_pct = ("%" in nm_l) or is_pct
                vl_s = f"{vl_l:.1f}%" if l_is_pct else (f"{int(round(vl_l)):,}" if abs(vl_l - round(vl_l)) < 1e-6 else f"{vl_l:.2f}")
                if any(k in nm_l.upper() for k in ["SASARAN", "KUOTA", "ALERT", "ACTION"]):
                    ref_base = stack_tot if (stack_tot is not None and "KUOTA" in nm_l.upper()) else f_val
                    if l_is_pct == is_pct:
                        gap_l = ref_base - vl_l
                        gap_s = f"{gap_l:+.1f}{'%' if l_is_pct else ''}"
                        sib_parts.append(f"{nm_l}: {vl_s} [Varians {gap_s}]")
                    else:
                        sib_parts.append(f"{nm_l}: {vl_s}")
                else:
                    sib_parts.append(f"{nm_l}: {vl_s}")
            siblings_str = "  |  ".join(sib_parts[:8]) if sib_parts else "-"

            rich_payloads.append({
                "cat": c_key,
                "series": ts["t_name"],
                "desc": desc_extra,
                "val_str": val_str,
                "share_str": share_str,
                "stack_str": stack_str,
                "vs_mean_str": vs_mean_str,
                "delta_str": delta_str,
                "rank_str": rank_str,
                "siblings_str": siblings_str,
            })

        old_meta = getattr(tr, "meta", None)
        meta_dict = dict(old_meta) if isinstance(old_meta, dict) else {}
        meta_dict["sw_bar_details"] = rich_payloads
        tr.meta = meta_dict

        if "%{customdata" not in ts["old_ht"]:
            tr.customdata = [[p["val_str"], p["stack_str"] or p["share_str"], p["delta_str"]] for p in rich_payloads]
            cat_tok = "%{y}" if ts["is_horiz"] else "%{x}"
            tr.hovertemplate = (
                f"<b>{cat_tok}</b> • {ts['t_name']}: <b>%{{customdata[0]}}</b><br>"
                "<span style='font-size:10px;color:#a7f3d0;'>%{customdata[1]} | %{customdata[2]}</span><extra></extra>"
            )

    old_lmeta = getattr(fig.layout, "meta", None)
    lmeta_dict = dict(old_lmeta) if isinstance(old_lmeta, dict) else {}
    lmeta_dict["sw_hud_id"] = hud_id
    fig.update_layout(meta=lmeta_dict)

    cur_hm = getattr(fig.layout, "hovermode", None)
    if cur_hm in (None, "x unified", "y unified", "x", "y"):
        fig.update_layout(hovermode="closest")

    fig.update_layout(
        hoverlabel=dict(
            bgcolor="rgba(4, 47, 46, 0.84)",
            bordercolor="rgba(45, 212, 191, 0.55)",
            font=dict(size=10.5, color="#f8fafc", family="sans-serif"),
            align="left",
        )
    )
    try:
        fig.update_xaxes(showspikes=True, spikemode="across", spikesnap="cursor", spikethickness=1, spikedash="dot", spikecolor="#0d9488")
    except Exception:
        pass

    return fig, True


st.markdown(
    """
    <style>
    .sw-crit-interp-box {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.96) 0%, rgba(240, 253, 244, 0.92) 100%);
        border: 1px solid rgba(13, 148, 136, 0.28);
        border-left: 5px solid #059669;
        border-radius: 12px;
        padding: 10px 14px;
        margin: -6px 0 16px 0;
        box-shadow: 0 8px 20px -10px rgba(6, 78, 59, 0.14);
    }
    .sw-crit-hdr {
        display: flex;
        align-items: center;
        justify-content: space-between;
        flex-wrap: wrap;
        gap: 8px;
        padding-bottom: 6px;
        margin-bottom: 6px;
        border-bottom: 1px dashed rgba(13, 148, 136, 0.25);
        font-size: 0.82rem;
        color: #042f2e;
    }
    .sw-crit-badge {
        border: 1px solid;
        border-radius: 999px;
        padding: 2px 10px;
        font-size: 0.71rem;
        font-weight: 800;
        letter-spacing: 0.02em;
    }
    .sw-crit-body {
        display: flex;
        flex-direction: column;
        gap: 4px;
        font-size: 0.78rem;
        line-height: 1.42;
        color: #1e293b;
    }
    .sw-crit-body b {
        color: #064e3b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _sw_build_critical_interpretation_html(fig, chart_key=""):
    """
    Menjana Panel Ulasan Analitikal Kritikal & Implikasi Tindakan Kesihatan Awam secara deterministik
    di bahagian bawah setiap graf Plotly (tanpa menutup sebarang visual graf).
    """
    if fig is None or not hasattr(fig, "data") or len(fig.data) == 0:
        return ""

    if any(getattr(tr, "type", "") in ("scattermapbox", "choroplethmapbox", "scattergeo", "choropleth") for tr in fig.data):
        return ""

    ck = str(chart_key or "").lower()
    barmode = getattr(fig.layout, "barmode", None) or "group"
    y_title = str(getattr(getattr(fig.layout, "yaxis", None), "title", None) and getattr(fig.layout.yaxis.title, "text", "") or "")
    x_title = str(getattr(getattr(fig.layout, "xaxis", None), "title", None) and getattr(fig.layout.xaxis.title, "text", "") or "")

    # --- 1. MATRIKS HABA (HEATMAP: Tingkat x Blok ATAU Matriks Korelasi Pearson) ---
    heat_traces = [tr for tr in fig.data if getattr(tr, "type", "") == "heatmap"]
    if heat_traces:
        ht = heat_traces[0]
        z_arr = np.array(ht.z, dtype=float) if getattr(ht, "z", None) is not None else np.array([[]])
        x_lbls = list(ht.x) if getattr(ht, "x", None) is not None else []
        y_lbls = list(ht.y) if getattr(ht, "y", None) is not None else []
        if z_arr.size == 0 or np.all(np.isnan(z_arr)):
            return ""

        is_corr_mat = (
            ("corr" in ck)
            or (np.nanmin(z_arr) < 0)
            or (
                z_arr.shape[0] == z_arr.shape[1]
                and np.nanmax(z_arr) <= 1.0001
                and np.allclose(np.diag(z_arr), 1.0, equal_nan=True)
            )
        )
        if is_corr_mat and z_arr.shape[0] >= 2:
            best_pair, best_r = ("-", "-"), 0.0
            for i_r in range(z_arr.shape[0]):
                for j_c in range(i_r + 1, z_arr.shape[1]):
                    rv = z_arr[i_r, j_c]
                    if pd.notna(rv) and abs(rv) > abs(best_r):
                        best_r = float(rv)
                        r_nm = str(y_lbls[i_r]) if i_r < len(y_lbls) else f"Siri {i_r+1}"
                        c_nm = str(x_lbls[j_c]) if j_c < len(x_lbls) else f"Siri {j_c+1}"
                        best_pair = (r_nm, c_nm)
            abs_r = abs(best_r)
            sev_lbl, sev_bg, sev_fg, sev_bd = (
                ("🟠 KO-SIRKULASI AKTIF", "#fffbeb", "#92400e", "#f59e0b")
                if abs_r >= 0.45
                else ("🟢 BEBAS / TERKAWAL", "#ecfdf5", "#065f46", "#10b981")
            )
            f_stat = f"Pasangan korelasi paling dominan ialah <b>{html.escape(best_pair[0])} × {html.escape(best_pair[1])}</b> dengan pekali Pearson <b>r = {best_r:+.2f}</b>."
            f_diag = (
                f"Nilai <b>|r| = {abs_r:.2f}</b> menunjukkan "
                + (
                    "pergerakan beban kes serentak (kemungkinan ko-transmisi bermusim atau faktor risiko institusi sepunya)."
                    if best_r >= 0.45
                    else ("hubungan songsang antara sub-unit." if best_r <= -0.45 else "corak penularan bergerak secara bebas tanpa lonjakan serentak merentas sub-unit.")
                )
            )
            f_act = "Selaraskan jadual pasukan siasatan lapangan merentas sub-unit yang berkorelasi positif tinggi supaya kapasiti PPKP tidak terbeban pada minggu puncak yang sama."
        else:
            tot_hm = float(np.nansum(z_arr))
            max_idx = np.unravel_index(int(np.nanargmax(z_arr)), z_arr.shape)
            max_v = float(z_arr[max_idx])
            flr_nm = str(y_lbls[max_idx[0]]) if max_idx[0] < len(y_lbls) else f"Aras {max_idx[0]+1}"
            blk_nm = str(x_lbls[max_idx[1]]) if max_idx[1] < len(x_lbls) else f"Blok {max_idx[1]+1}"
            col_sums = np.nansum(z_arr, axis=0)
            dom_blk_i = int(np.argmax(col_sums)) if col_sums.size > 0 else 0
            dom_blk_nm = str(x_lbls[dom_blk_i]) if dom_blk_i < len(x_lbls) else "Utama"
            dom_blk_pct = (float(col_sums[dom_blk_i]) / max(tot_hm, 1.0)) * 100.0
            active_cells = int(np.sum(z_arr > 0))
            sev_lbl, sev_bg, sev_fg, sev_bd = (
                ("🔴 KLUSTER MIKRO-MENEGAK", "#fef2f2", "#991b1b", "#dc2626")
                if max_v >= 3 or dom_blk_pct >= 60.0
                else ("🟠 TUMPUAN ARAS", "#fffbeb", "#92400e", "#f59e0b")
            )
            f_stat = (
                f"Jumlah <b>{int(round(tot_hm))} kes</b> tersebar merentas <b>{active_cells} sel (Blok × Tingkat)</b>; "
                f"sel tertinggi ialah <b>{html.escape(blk_nm)} • {html.escape(flr_nm)} ({int(round(max_v))} kes)</b>."
            )
            f_diag = (
                f"<b>{html.escape(dom_blk_nm)}</b> menyumbang <b>{dom_blk_pct:.1f}%</b> daripada keseluruhan kes bertingkat — "
                + (
                    "menunjukkan corak penularan menegak tertumpu (berkemungkinan melalui titik sentuhan bersama seperti lif, tangga, atau pengudaraan koridor)."
                    if dom_blk_pct >= 55.0
                    else "menunjukkan taburan kes berselerak merentas beberapa blok kediaman."
                )
            )
            f_act = f"Fokuskan saringan kontak rapat, pendidikan kesihatan, dan disinfeksi permukaan sentuhan tinggi di {html.escape(dom_blk_nm)} (khususnya sekitar {html.escape(flr_nm)})."

        return (
            f'<div class="sw-crit-interp-box" style="border-left-color:{sev_bd};">'
            f'<div class="sw-crit-hdr">'
            f'<span>🧠 <b>Ulasan Analitikal Kritikal & Implikasi Tindakan</b></span>'
            f'<span class="sw-crit-badge" style="background:{sev_bg};color:{sev_fg};border-color:{sev_bd};">{sev_lbl}</span>'
            f"</div>"
            f'<div class="sw-crit-body">'
            f"<div>📊 <b>Dapatan Matriks:</b> {f_stat}</div>"
            f"<div>🩺 <b>Diagnosis Kritikal:</b> {f_diag}</div>"
            f"<div>⚡ <b>Syor Tindakan:</b> {f_act}</div>"
            f"</div></div>"
        )

    # --- 2. CARTA PAI / DONUT ---
    pie_traces = [tr for tr in fig.data if getattr(tr, "type", "") == "pie"]
    if pie_traces:
        pt = pie_traces[0]
        lbls = [str(x) for x in (getattr(pt, "labels", None) or [])]
        vals = [float(v) for v in (getattr(pt, "values", None) or []) if v is not None]
        if not vals or sum(vals) <= 0:
            return ""
        tot_p = sum(vals)
        pairs = sorted(zip(lbls, vals), key=lambda x: x[1], reverse=True)
        top_l, top_v = pairs[0]
        top_pct = (top_v / tot_p) * 100.0
        top2_pct = (sum(v for _, v in pairs[:2]) / tot_p) * 100.0
        sev_lbl, sev_bg, sev_fg, sev_bd = (
            ("🟠 DOMINASI TERTUMPU", "#fffbeb", "#92400e", "#f59e0b")
            if top_pct >= 55.0
            else ("🟢 AGIHAN SEIMBANG", "#ecfdf5", "#065f46", "#10b981")
        )
        return (
            f'<div class="sw-crit-interp-box" style="border-left-color:{sev_bd};">'
            f'<div class="sw-crit-hdr">'
            f'<span>🧠 <b>Ulasan Analitikal Kritikal & Implikasi Tindakan</b></span>'
            f'<span class="sw-crit-badge" style="background:{sev_bg};color:{sev_fg};border-color:{sev_bd};">{sev_lbl}</span>'
            f"</div>"
            f'<div class="sw-crit-body">'
            f"<div>📊 <b>Dapatan Komposisi:</b> Daripada keseluruhan <b>{int(round(tot_p)):,} rekod</b> ({len(pairs)} kategori), <b>{html.escape(top_l)}</b> mendominasi pada <b>{top_pct:.1f}% ({int(round(top_v)):,})</b>, manakala 2 kategori teratas merangkumi <b>{top2_pct:.1f}%</b>.</div>"
            f"<div>🩺 <b>Diagnosis Kritikal:</b> {'Beban kes sangat tertumpu pada satu kumpulan utama (kepekatan Pareto tinggi), menandakan risiko penularan khusus kumpulan/saluran.' if top_pct >= 55.0 else 'Beban tersebar merentas beberapa kategori tanpa satu punca tunggal yang memonopoli keseluruhan kes.'}</div>"
            f"<div>⚡ <b>Syor Tindakan:</b> Utamakan peruntukan masa siasatan & intervensi sasaran kepada kumpulan <b>{html.escape(top_l)}</b> untuk impak penurunan beban kes paling pantas.</div>"
            f"</div></div>"
        )

    # --- 3. EKSTRAK SEMUA SIRI BAR & GARISAN ---
    parsed_traces = []
    for t_i, tr in enumerate(fig.data):
        t_type = getattr(tr, "type", "")
        if t_type not in ("bar", "scatter", "scattergl"):
            continue
        is_h = (t_type == "bar") and (getattr(tr, "orientation", "v") == "h")
        rc = tr.y if is_h else tr.x
        rv = tr.x if is_h else tr.y
        cats = [str(c) for c in (list(rc) if rc is not None else [])]
        raw_v = list(rv) if rv is not None else []
        old_ht = str(getattr(tr, "hovertemplate", None) or "")
        ex_cd = getattr(tr, "customdata", None)

        vals = []
        for idx_v, v in enumerate(raw_v):
            if (
                ex_cd is not None
                and idx_v < len(ex_cd)
                and not isinstance(ex_cd[idx_v], (list, tuple, dict, np.ndarray))
                and "%{customdata}" in old_ht
            ):
                try:
                    vals.append(float(ex_cd[idx_v]))
                    continue
                except Exception:
                    pass
            try:
                vals.append(float(v) if v is not None else np.nan)
            except Exception:
                vals.append(np.nan)

        t_nm = re.sub(r"<[^>]+>", "", str(getattr(tr, "name", None) or f"Siri {t_i+1}")).strip()
        valid_v = np.array([v for v in vals if pd.notna(v)], dtype=float)
        if len(valid_v) == 0:
            continue

        is_ref_line = (t_type != "bar") and (
            len(set(np.round(valid_v, 4))) == 1
            and any(k in t_nm.upper() for k in ["SASARAN", "KUOTA", "ALERT", "ACTION", "EPID", "AMBANG", "PURATA"])
        )
        is_ma_line = (t_type != "bar") and any(k in t_nm.upper() for k in ["5-WMA", "MOVING", "MA5", "PURATA BERGERAK", "RAMALAN", "UNJURAN"])
        parsed_traces.append({
            "name": t_nm,
            "type": t_type,
            "is_h": is_h,
            "cats": cats,
            "vals": vals,
            "valid": valid_v,
            "is_ref": is_ref_line,
            "is_ma": is_ma_line,
        })

    if not parsed_traces:
        return ""

    data_traces = [t for t in parsed_traces if not t["is_ref"]] or parsed_traces
    ref_traces = [t for t in parsed_traces if t["is_ref"]]
    bar_traces = [t for t in data_traces if t["type"] == "bar"]
    ma_traces = [t for t in data_traces if t["is_ma"]]

    prim = bar_traces[0] if bar_traces else data_traces[0]
    is_chrono = sum(1 for c in prim["cats"][:6] if _sw_is_chronological_label(c)) >= max(1, min(len(prim["cats"][:6]), 2))

    if barmode == "stack" and len(bar_traces) > 1:
        stack_totals_map, cat_order = {}, []
        for bt in bar_traces:
            for c_k, v_k in zip(bt["cats"], bt["vals"]):
                if c_k not in stack_totals_map:
                    stack_totals_map[c_k] = 0.0
                    cat_order.append(c_k)
                if pd.notna(v_k):
                    stack_totals_map[c_k] += float(v_k)
        agg_cats = cat_order
        agg_vals = [stack_totals_map[c] for c in agg_cats]
    else:
        agg_cats = [c for c, v in zip(prim["cats"], prim["vals"]) if pd.notna(v)]
        agg_vals = [float(v) for v in prim["vals"] if pd.notna(v)]

    arr = np.array(agg_vals, dtype=float)
    if len(arr) == 0:
        return ""

    ax_txt = x_title if prim["is_h"] else y_title
    is_pct = ("%" in ax_txt) or ("%" in prim["name"]) or any(k in prim["name"].upper() for k in ["KADAR", "PENCAPAIAN", "POSITIVITI"])
    u_sym = "%" if is_pct else ""

    n_pts = len(arr)
    v_sum = float(np.sum(arr))
    v_mean = float(np.mean(arr))
    v_med = float(np.median(arr))
    v_std = float(np.std(arr, ddof=1)) if n_pts > 1 else 0.0
    max_i, min_i = int(np.argmax(arr)), int(np.argmin(arr))
    max_c, max_v = agg_cats[max_i], float(arr[max_i])
    min_c, min_v = agg_cats[min_i], float(arr[min_i])

    def _fmt(val):
        if is_pct:
            return f"{val:.2f}%" if abs(val) < 10 else f"{val:.1f}%"
        if abs(val - round(val)) < 1e-6:
            return f"{int(round(val)):,}"
        return f"{val:,.1f}"

    sev_lbl, sev_bg, sev_fg, sev_bd = ("🟢 TERKAWAL & STABIL", "#ecfdf5", "#065f46", "#10b981")
    stat_line, trend_line, diag_line, act_line = "", "", "", ""

    if "sent_fig_quota_stack" in ck:
        tr_by_nm = {t["name"].upper(): dict(zip(t["cats"], t["vals"])) for t in bar_traces}
        inf_a_tot = int(sum(v for v in tr_by_nm.get("POSITIF INFLUENZA A", {}).values() if pd.notna(v)))
        inf_b_tot = int(sum(v for v in tr_by_nm.get("POSITIF INFLUENZA B", {}).values() if pd.notna(v)))
        cov_tot = int(sum(v for v in tr_by_nm.get("POSITIF COVID-19 / RSV", {}).values() if pd.notna(v)))
        pend_map = next((mp for nm_k, mp in tr_by_nm.items() if "PENDING" in nm_k), {})
        pend_tot = int(sum(v for v in pend_map.values() if pd.notna(v)))
        pos_tot = inf_a_tot + inf_b_tot + cov_tot
        done_tot = int(round(v_sum)) - pend_tot
        wks_met = int(np.sum(arr >= 15))
        under_wks = [c for c, v in zip(agg_cats, arr) if v < 15]
        pos_rate_overall = (pos_tot / max(done_tot, 1)) * 100.0

        if pend_tot > 0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 TUNGGAKAN TRACE SIMKA", "#fffbeb", "#92400e", "#f59e0b")
        elif wks_met / max(n_pts, 1) < 0.90:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 KUOTA DI BAWAH SASARAN", "#fef2f2", "#991b1b", "#dc2626")

        stat_line = (
            f"Jumlah kumulatif <b>{int(round(v_sum)):,} sampel</b> merentas <b>{n_pts} minggu</b> "
            f"(Purata <b>{v_mean:.2f} ± {v_std:.2f}</b> sampel/minggu; Median <b>{v_med:.1f}</b>; Julat <b>{int(min_v)}–{int(max_v)}</b>). "
            f"Sebanyak <b>{wks_met}/{n_pts} minggu ({wks_met/max(n_pts,1)*100:.1f}%)</b> mencapai kuota wajib ≥15 sampel"
            + (f" (kecuali <b>{', '.join(under_wks)}</b>)." if under_wks else ".")
        )
        dom_v = max([("Influenza A", inf_a_tot), ("Influenza B", inf_b_tot), ("COVID-19/RSV", cov_tot)], key=lambda x: x[1])
        trend_line = (
            f"Daripada <b>{done_tot:,} keputusan selesai SIMKA</b>, sebanyak <b>{pos_tot} positif ({pos_rate_overall:.1f}%)</b> dikesan — "
            f"didominasi oleh <b>{dom_v[0]} ({dom_v[1]} kes; {dom_v[1]/max(pos_tot,1)*100:.1f}% daripada positif)</b>, "
            f"diikuti Influenza B ({inf_b_tot}) dan COVID-19/RSV ({cov_tot})."
        )
        diag_line = (
            f"Walaupun disiplin pengambilan swab oleh PPP di KK Cheras tinggi ({v_sum/(n_pts*15)*100:.1f}% daripada sasaran tahunan), "
            + (
                f"terdapat <b>{pend_tot} sampel masih berstatus Pending SIMKA</b> pada minggu terkini yang mewujudkan 'titik buta virologi' sementara sehingga ditrace oleh IK."
                if pend_tot > 0
                else "keputusan SIMKA telah dikemas kini tanpa tunggakan semasa."
            )
        )
        act_line = (
            f"IK bertugas perlu menyemak segera <b>{pend_tot} keputusan Pending</b> di portal SIMKA dan memastikan kes positif COVID-19 disemak silang dengan notifikasi e-Notis ≤24 jam."
            if pend_tot > 0
            else "Kekalkan jadual persampelan awal minggu dan pantau kemunculan sub-jenis Influenza A/B pada minggu puncak."
        )

    elif "sent_fig_5wma_corr" in ck:
        ili_ma_tr = next((t for t in data_traces if "5-WMA KES" in t["name"].upper()), prim)
        pos_ma_tr = next((t for t in data_traces if "POSITIF" in t["name"].upper()), None)
        ili_v = ili_ma_tr["valid"]
        last_ili = float(ili_v[-1])
        prev_ili = float(ili_v[-2]) if len(ili_v) >= 2 else last_ili
        d_ili = last_ili - prev_ili
        last_pos = float(pos_ma_tr["valid"][-1]) if (pos_ma_tr and len(pos_ma_tr["valid"]) > 0) else 0.0

        if d_ili > 0.3 and last_pos >= 20.0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 AMARAN GELOMBANG VIRUS", "#fef2f2", "#991b1b", "#dc2626")
        elif d_ili > 0.3 or last_pos >= 15.0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 TRANSMISI AKTIF", "#fffbeb", "#92400e", "#f59e0b")

        stat_line = f"Kes klinikal ILI KK Cheras berpurata <b>{v_mean:.1f} ± {v_std:.1f} kes/minggu</b> (Median <b>{v_med:.1f}</b>; Puncak <b>{_fmt(max_v)}</b> pada <b>{max_c}</b>; Terendah <b>{_fmt(min_v)}</b> pada <b>{min_c}</b>)."
        trend_line = (
            f"Pada minggu terkini (<b>{agg_cats[-1]}</b>), garis 5-WMA Kes ILI bergerak <b>{prev_ili:.1f} → {last_ili:.1f} kes ({d_ili:+.1f})</b>, "
            f"manakala 5-WMA Kadar Positif Makmal SIMKA berada pada <b>{last_pos:.1f}%</b>."
        )
        diag_line = (
            "Kenaikan serentak 5-WMA kes klinikal ILI di OPD bersama kadar positif makmal SIMKA ≥20% menandakan peningkatan ini berkemungkinan besar dipacu oleh <b>penularan aktif patogen respiratori (Influenza A/B)</b> dan bukannya turun naik biasa lawatan klinik."
            if (d_ili > 0 and last_pos >= 20.0)
            else "Perbandingan dwi-paksi membolehkan unit membezakan sama ada kenaikan kes ILI di OPD berpunca daripada gelombang virus sebenar (SIMKA tinggi) atau faktor bukan infeksi."
        )
        act_line = "Aktifkan kesiapsiagaan kawalan kluster respiratori di sekolah/institusi berasrama di Cheras dan sasarkan kawalan wabak ILI/Influenza dalam tempoh ≤2× inkubasi (POA SURV-2: ≥90%)."

    elif "sent_fig_age_ili_5wma" in ck:
        lt_tr = next((t for t in data_traces if "<18" in t["name"]), None)
        gt_tr = next((t for t in data_traces if ">18" in t["name"]), None)
        lt_m = float(np.mean(lt_tr["valid"])) if lt_tr else 0.0
        gt_m = float(np.mean(gt_tr["valid"])) if gt_tr else 1.0
        lt_last = float(lt_tr["valid"][-1]) if lt_tr else 0.0
        lt_prev = float(lt_tr["valid"][-2]) if (lt_tr and len(lt_tr["valid"]) >= 2) else lt_last
        ratio_ag = lt_m / max(gt_m, 0.01)
        al_val = float(ref_traces[0]["valid"][0]) if ref_traces else 3.50
        sev_lbl, sev_bg, sev_fg, sev_bd = (
            ("🟠 RISIKO PEDAGOGI / SEKOLAH", "#fffbeb", "#92400e", "#f59e0b")
            if lt_last > lt_prev
            else ("🟢 TERKAWAL BAWAH ALERT", "#ecfdf5", "#065f46", "#10b981")
        )
        stat_line = f"Purata 5-WMA kadar konsultasi ILI kanak-kanak <b><18 tahun ({lt_m:.2f}%)</b> adalah <b>{ratio_ag:.2f}× ganda lebih tinggi</b> berbanding dewasa <b>>18 tahun ({gt_m:.2f}%)</b>."
        trend_line = f"Minggu terkini menyaksikan 5-WMA <18 tahun pada <b>{lt_last:.2f}% ({lt_last - lt_prev:+.2f} mata%)</b>, manakala kadar keseluruhan KKC kekal di bawah Paras Alert 2025 (<b>{al_val:.2f}%</b>)."
        diag_line = "Kumpulan umur <18 tahun lazimnya bertindak sebagai <b>penguat penularan utama (amplifying group)</b> di daerah Cheras; kenaikan tren <18 tahun sering mendahului pelaporan kluster sekolah dan taska sebanyak 1–2 minggu."
        act_line = "Tingkatkan perkadaran persampelan sentinel pada pesakit <18 tahun di OPD KK Cheras dan pantau ketidakhadiran pelajar bergejala di sekolah hotspot."

    elif "sent_fig_5kk_bench" in ck:
        kk_means = sorted(
            [(t["name"], float(np.mean(t["valid"])), float(t["valid"][-1])) for t in data_traces if "JUMLAH" not in t["name"].upper()],
            key=lambda x: x[1],
            reverse=True,
        )
        kkc_tup = next((x for x in kk_means if "CHERAS" in x[0].upper()), ("KK CHERAS", v_mean, float(arr[-1])))
        top_kk = kk_means[0] if kk_means else kkc_tup
        gap_ratio = top_kk[1] / max(kkc_tup[1], 0.01)
        sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 SEMAK SENSITIVITI SARINGAN", "#fffbeb", "#92400e", "#f59e0b")
        stat_line = f"Antara {len(kk_means)} KK Sentinel JKWPKL&P, <b>{html.escape(top_kk[0])}</b> mencatatkan purata 5-WMA tertinggi (<b>{top_kk[1]:.2f}%</b>), manakala <b>KK Cheras</b> berada pada <b>{kkc_tup[1]:.2f}%</b> ({gap_ratio:.1f}× lebih rendah)."
        trend_line = f"Kadar 5-WMA semasa KK Cheras ialah <b>{kkc_tup[2]:.2f}%</b> berbanding julat klinik rakan setara negeri (<b>{kk_means[-1][1]:.2f}%–{top_kk[1]:.2f}%</b>)."
        diag_line = "Jurang besar antara kadar klinikal ILI KK Cheras (~2.5%) dengan klinik sentinel KL/Putrajaya lain (10%–17%) berkemungkinan mencerminkan <b>perbezaan amalan pengekodan diagnosis sindromik ILI di kaunter triaj/OPD</b> berbanding beban penyakit sebenar."
        act_line = "Gunakan dapatan ini semasa <b>Audit Survelan ILI Tahunan (POA 3.2a)</b> dan <b>Taklimat Pengukuhan ILI (POA 3.2b)</b> bersama Pegawai Perubatan KK Cheras bagi menyeragamkan definisi kes ILI."

    elif "sent_fig_age_5wma" in ck:
        al_tr = next((t for t in ref_traces if "ALERT" in t["name"].upper()), None)
        al_v = float(al_tr["valid"][0]) if al_tr else (v_mean + v_std)
        breach_al = [c for c, v in zip(agg_cats, arr) if v >= al_v]
        ma_v = ma_traces[0]["valid"] if ma_traces else arr
        d_ma = float(ma_v[-1] - ma_v[-2]) if len(ma_v) >= 2 else 0.0
        if arr[-1] >= al_v:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 MELEPASI PARAS ALERT AGE", "#fef2f2", "#991b1b", "#dc2626")
        elif d_ma > 1.0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 TREN AGE MENINGKAT", "#fffbeb", "#92400e", "#f59e0b")
        stat_line = (
            f"Jumlah <b>{int(round(v_sum)):,} kes AGE</b> direkodkan (Purata <b>{v_mean:.1f} ± {v_std:.1f} kes/minggu</b>; Puncak <b>{int(round(max_v))} kes</b> pada <b>{max_c}</b>). "
            f"Sebanyak <b>{len(breach_al)} minggu</b> melepasi Paras Alert ({al_v:.1f} kes)"
            + (f": <b>{', '.join(breach_al[:5])}</b>." if breach_al else ".")
        )
        trend_line = f"Minggu terkini (<b>{agg_cats[-1]}</b>) mencatatkan <b>{int(round(arr[-1]))} kes</b> dengan 5-WMA pada <b>{float(ma_v[-1]):.1f} kes ({d_ma:+.1f} vs minggu lalu)</b>."
        diag_line = "Lonjakan kes AGE klinikal melepasi garis Alert sejarah (+1SD) lazimnya berhubung kait dengan risiko wabak Keracunan Makanan (KRM) dan jangkitan enterik viral (Norovirus/Rotavirus) di sekolah serta taska."
        act_line = "Pantau silang notifikasi KRM/AGE dalam tempoh ≤24 jam (POA FWBD-1: ≥95%) apabila kes mingguan menghampiri ambang Alert."

    elif "sent_fig_age_quality" in ck and len(bar_traces) >= 2:
        clin_b = next((t for t in bar_traces if "BEBAN" in t["name"].upper()), None)
        swab_b = next((t for t in bar_traces if "AGIHAN SAMPEL" in t["name"].upper()), bar_traces[0])
        pos_b = next((t for t in bar_traces if "POSITIF" in t["name"].upper()), bar_traces[-1])
        sw_lt18 = float(swab_b["valid"][0])
        cl_lt18 = float(clin_b["valid"][0]) if clin_b else sw_lt18
        ps_lt18 = float(pos_b["valid"][0])
        ps_gt18 = float(pos_b["valid"][1]) if len(pos_b["valid"]) > 1 else 0.0
        rep_idx = sw_lt18 / max(cl_lt18, 0.1)
        sev_lbl, sev_bg, sev_fg, sev_bd = (
            ("🟠 KETIDAKSEIMBANGAN SAMPEL <18", "#fffbeb", "#92400e", "#f59e0b")
            if rep_idx < 0.80
            else ("🟢 REPRESENTASI SEIMBANG", "#ecfdf5", "#065f46", "#10b981")
        )
        stat_line = f"Pesakit <b><18 tahun</b> merangkumi <b>{cl_lt18:.1f}%</b> beban klinikal ILI dan memberikan hasil positif makmal tertinggi (<b>{ps_lt18:.1f}%</b> vs dewasa <b>{ps_gt18:.1f}%</b>), tetapi hanya menerima <b>{sw_lt18:.1f}%</b> agihan swab (Indeks Representasi = <b>{rep_idx:.2f}</b>)."
        trend_line = f"Kadar penemuan positif virus dalam kalangan kanak-kanak adalah <b>{ps_lt18/max(ps_gt18,0.1):.2f}× lebih tinggi</b> berbanding pesakit dewasa."
        diag_line = "Persampelan semasa cenderung memilih pesakit dewasa kerana prosedur pengambilan swab biasanya lebih mudah berbanding kanak-kanak kecil, menyebabkan potensi kurang-pengesanan awal strain pediatrik."
        act_line = "Tetapkan sasaran dalaman sekurang-kurangnya <b>5 daripada 15 sampel mingguan (~33%)</b> diambil daripada pesakit berumur <18 tahun selaras dengan beban klinikal sebenar."

    elif "sent_fig_dow_dist" in ck:
        mon_tue = sum(v for c, v in zip(agg_cats, arr) if c.upper() in ("ISNIN", "SELASA"))
        mt_pct = (mon_tue / max(v_sum, 1.0)) * 100.0
        sev_lbl, sev_bg, sev_fg, sev_bd = (
            ("🟠 KERENTANAN CUTI AWAL MINGGU", "#fffbeb", "#92400e", "#f59e0b")
            if mt_pct >= 60.0
            else ("🟢 TABURAN HARI SEIMBANG", "#ecfdf5", "#065f46", "#10b981")
        )
        stat_line = f"Daripada <b>{int(round(v_sum)):,} sampel</b>, sebanyak <b>{int(round(mon_tue)):,} sampel ({mt_pct:.1f}%)</b> diambil pada hari <b>Isnin dan Selasa</b> sahaja (Puncak: <b>{max_c} = {int(round(max_v))} sampel</b>)."
        trend_line = f"Pengambilan sampel menurun menjelang Rabu–Jumaat (baki hari minggu hanya menyumbang <b>{(100.0 - mt_pct):.1f}%</b>)."
        diag_line = "Strategi 'front-loading' pada Isnin–Selasa membantu kuota 15 sampel cepat dicapai, tetapi meningkatkan risiko kekurangan kuota apabila cuti umum jatuh pada awal minggu (contoh: ME07 = 9/15 sampel)."
        act_line = "Wujudkan protokol 'kuota ganti Rabu–Khamis' setiap kali minggu epidemiologi mempunyai cuti umum pada hari Isnin atau Selasa."

    elif any(k in ck for k in ["poa_cdc_bar", "ps26_master_bar", "qa_poa"]):
        tgt_map = dict(zip(ref_traces[0]["cats"], ref_traces[0]["vals"])) if ref_traces else {}
        if not tgt_map and len(data_traces) >= 2 and "SASARAN" in data_traces[1]["name"].upper():
            tgt_map = dict(zip(data_traces[1]["cats"], data_traces[1]["vals"]))
        unmet = []
        for c_k, v_k in zip(agg_cats, arr):
            t_v = tgt_map.get(c_k, 90.0 if "ps26" not in ck else 95.0)
            if pd.notna(t_v) and v_k + 1e-6 < float(t_v):
                unmet.append((c_k, v_k, float(t_v), v_k - float(t_v)))
        met_cnt = n_pts - len(unmet)
        if unmet:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 INDIKATOR BAWAH SASARAN", "#fef2f2", "#991b1b", "#dc2626")
        stat_line = f"Sebanyak <b>{met_cnt}/{n_pts} indikator ({met_cnt/max(n_pts,1)*100:.1f}%)</b> mencapai sasaran POA (Purata pencapaian <b>{v_mean:.1f}%</b>; Median <b>{v_med:.1f}%</b>; Terendah <b>{min_c} = {min_v:.1f}%</b>)."
        if unmet:
            u_txt = ", ".join([f"<b>{html.escape(c)}</b> ({v:.1f}% vs {t:.0f}%, jurang {g:+.1f}%)" for c, v, t, g in unmet[:4]])
            trend_line = f"Indikator yang belum mencapai sasaran: {u_txt}."
            diag_line = "Jurang prestasi tertumpu pada indikator berkebergantungan masa semakan makmal/pelaporan akhir; indikator dengan jurang kecil (<2%) lazimnya boleh dipulihkan segera dalam kitaran ME seterusnya."
            act_line = "Klik terus baris merah 'TIDAK TERCAPAI' pada jadual di bawah graf ini untuk membuka senarai kes/wabak individu yang terlibat dan laksanakan semakan pembetulan bersama IO."
        else:
            trend_line = "Kesemua indikator berada pada atau melepasi penanda aras sasaran rasmi JKWPKL&P / KKM."
            diag_line = "Pematuhan SLA pendaftaran, siasatan lapangan, dan pelaporan beroperasi pada tahap baik tanpa tunggakan kritikal."
            act_line = "Kekalkan semakan mingguan ke atas kes baharu supaya tiada gelinciran SLA berlaku pada penghujung suku tahun."

    elif "lap_akhir_io_bar" in ck:
        tr_nm_map = {t["name"].upper(): dict(zip(t["cats"], t["vals"])) for t in bar_traces}
        lwt_mp = next((mp for nm_k, mp in tr_nm_map.items() if "BELUM HANTAR (>30H" in nm_k or "LEWAT >30H" in nm_k), {})
        sel_lwt_mp = next((mp for nm_k, mp in tr_nm_map.items() if "SELESAI (LEWAT" in nm_k), {})
        blm_ok_mp = next((mp for nm_k, mp in tr_nm_map.items() if "BELUM HANTAR (≤30H" in nm_k), {})
        tot_blm_lwt = int(sum(v for v in lwt_mp.values() if pd.notna(v)))
        tot_sel_lwt = int(sum(v for v in sel_lwt_mp.values() if pd.notna(v)))
        tot_blm_ok = int(sum(v for v in blm_ok_mp.values() if pd.notna(v)))
        top_overdue_ios = [f"{html.escape(k)} ({int(v)})" for k, v in sorted(lwt_mp.items(), key=lambda x: x[1], reverse=True) if pd.notna(v) and v > 0]
        if tot_blm_lwt > 0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 TUNGGAKAN >30 HARI KKM", "#fef2f2", "#991b1b", "#dc2626")
        elif tot_blm_ok > 0:
            sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 DALAM TEMPOH AKTIF ≤30H", "#fffbeb", "#92400e", "#f59e0b")
        stat_line = f"Jumlah keseluruhan <b>{int(round(v_sum))} wabak tamat</b> diagihkan merentas <b>{n_pts} Pegawai Penyiasat (IO)</b> (Beban tertinggi: <b>{html.escape(max_c)} = {int(round(max_v))} wabak</b>; Purata <b>{v_mean:.1f} wabak/IO</b>)."
        trend_line = (
            f"Pecahan ketidakpatuhan semasa: Belum Hantar >30h = <b>{tot_blm_lwt}</b>"
            + (f" [{', '.join(top_overdue_ios[:3])}]" if top_overdue_ios else "")
            + f", Belum Hantar ≤30h (aktif) = <b>{tot_blm_ok}</b>, Selesai Lewat >30h = <b>{tot_sel_lwt}</b>."
        )
        diag_line = "Laporan yang melepasi tarikh akhir +30 hari inklusif dari Tarikh Tamat Wabak akan mengurangkan pengangka pencapaian tahunan POA Survelan 2.2 (Sasaran PKD 95% | KKM 85%)."
        act_line = f"Utamakan penghantaran <b>{tot_blm_ok} laporan yang masih dalam tetingkap ≤30 hari</b> sebelum melepasi buffer JKN (+25 hari) supaya peratus pencapaian daerah meningkat melepasi 95%, sambil menutup {tot_blm_lwt} laporan tertunggak."

    else:
        if is_chrono and n_pts >= 3:
            x_idx = np.arange(n_pts, dtype=float)
            slope = float(np.polyfit(x_idx, arr, 1)[0]) if n_pts >= 2 else 0.0
            w_sz = min(4, max(1, n_pts // 2))
            rec_m = float(np.mean(arr[-w_sz:]))
            prv_m = float(np.mean(arr[-2 * w_sz : -w_sz])) if n_pts >= 2 * w_sz else float(np.mean(arr[:-w_sz]))
            mom_pct = ((rec_m - prv_m) / max(prv_m, 0.01)) * 100.0 if prv_m > 0 else 0.0
            outliers = [c for c, v in zip(agg_cats, arr) if v_std > 0 and v > v_mean + 1.8 * v_std]

            al_breach_cnt = 0
            for rt in ref_traces:
                if any(k in rt["name"].upper() for k in ["ALERT", "ACTION", "EPID", "SASARAN"]):
                    al_breach_cnt = max(al_breach_cnt, int(np.sum(arr >= float(rt["valid"][0]))))

            if mom_pct >= 15.0 or (v_std > 0 and arr[-1] > v_mean + 1.5 * v_std):
                sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 PECUTAN TREN MENINGKAT", "#fef2f2", "#991b1b", "#dc2626")
            elif mom_pct >= 5.0 or slope > 0.15:
                sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 TREN MENAIK SEDERHANA", "#fffbeb", "#92400e", "#f59e0b")

            stat_line = f"Merangkumi <b>{n_pts} tempoh masa</b> (Jumlah <b>{_fmt(v_sum)}</b>; Purata <b>{_fmt(v_mean)} ± {_fmt(v_std)}</b>; Median <b>{_fmt(v_med)}</b>; Puncak <b>{html.escape(max_c)} = {_fmt(max_v)}</b>; Terendah <b>{html.escape(min_c)} = {_fmt(min_v)}</b>)."
            trend_line = (
                f"Momentum {w_sz}-tempoh terkini berbanding sebelumnya ialah <b>{mom_pct:+.1f}%</b> ({_fmt(prv_m)} → {_fmt(rec_m)}) "
                f"dengan kecerunan linear <b>{slope:+.2f}{u_sym}/tempoh</b>"
                + (f"; lonjakan anomali (>+1.8SD) dikesan pada <b>{', '.join(outliers[:4])}</b>." if outliers else ".")
            )
            diag_line = (
                f"Corak semasa menunjukkan {'pecutan penularan aktif yang berisiko mencetuskan kluster baharu jika tiada intervensi awal' if mom_pct >= 10.0 else ('penurunan beban kes secara konsisten hasil kawalan lapangan' if mom_pct <= -10.0 else 'endemisiti terkawal dalam julat turun naik biasa daerah')}"
                + (f" ({al_breach_cnt} titik menyentuh/melepasi garis ambang rujukan)." if al_breach_cnt > 0 else ".")
            )
            act_line = (
                "Perketatkan pemantauan kluster aktif di lokaliti penyumbang tertinggi serta pastikan pendaftaran kes diselesaikan ≤72 jam."
                if mom_pct > 5.0
                else "Teruskan survelan pasif-aktif rutin dan audit kualiti masa pelaporan fasiliti pemberitahu."
            )
        else:
            pairs_sorted = sorted(zip(agg_cats, arr), key=lambda x: x[1], reverse=True)
            top1_c, _ = pairs_sorted[0]
            k_top = min(3, n_pts)
            top_k_sum = sum(v for _, v in pairs_sorted[:k_top])
            pareto_pct = (top_k_sum / max(v_sum, 0.0001)) * 100.0 if (not is_pct and v_sum > 0) else 0.0

            if (not is_pct) and pareto_pct >= 65.0 and n_pts >= 4:
                sev_lbl, sev_bg, sev_fg, sev_bd = ("🟠 TUMPUAN PARETO TINGGI", "#fffbeb", "#92400e", "#f59e0b")

            if is_pct:
                stat_line = f"Merangkumi <b>{n_pts} kategori</b> dengan purata <b>{v_mean:.1f}% ± {v_std:.1f}%</b> (Median <b>{v_med:.1f}%</b>; Tertinggi: <b>{html.escape(max_c)} = {max_v:.1f}%</b>; Terendah: <b>{html.escape(min_c)} = {min_v:.1f}%</b>)."
                trend_line = f"Julat sebaran prestasi antara kategori tertinggi dan terendah ialah <b>{(max_v - min_v):.1f} mata peratus</b>."
            else:
                top_names = ", ".join([f"<b>{html.escape(c)}</b> ({_fmt(v)})" for c, v in pairs_sorted[:k_top]])
                stat_line = f"Jumlah keseluruhan <b>{_fmt(v_sum)}</b> merentas <b>{n_pts} kategori</b> (Purata <b>{_fmt(v_mean)} ± {_fmt(v_std)}</b>; Median <b>{_fmt(v_med)}</b>)."
                trend_line = f"Top {k_top} penyumbang utama ({top_names}) merangkumi <b>{pareto_pct:.1f}%</b> daripada keseluruhan beban dalam graf ini."

            if any(k in ck for k in ["off", "342", "klinik", "fomema"]):
                sev_lbl, sev_bg, sev_fg, sev_bd = ("🔴 SASARAN PENGUATKUASAAN AKTA 342", "#fef2f2", "#991b1b", "#dc2626")
                diag_line = f"Kelewatan notifikasi tertumpu pada segelintir fasiliti berulang (diketuai oleh <b>{html.escape(top1_c)}</b>), yang melambatkan tetingkap kawalan lapangan PPKP."
                act_line = f"Keluarkan surat peringatan rasmi / jadualkan lawatan pemeriksaan Seksyen 10(2) Akta 342 ke atas {k_top} fasiliti teratas."
            elif any(k in ck for k in ["lok", "hotspot", "rk_bar"]):
                diag_line = f"Kepekatan kes yang tinggi pada <b>{html.escape(top1_c)}</b> dan {k_top} lokaliti teratas menunjukkan kewujudan takungan transmisi komuniti/institusi yang aktif."
                act_line = f"Sasarkan saringan kontak, promosi kesihatan, dan pemeriksaan premis berisiko di {html.escape(top1_c)} terlebih dahulu untuk impak kawalan wabak tertinggi."
            else:
                diag_line = (
                    f"Taburan menunjukkan kepekatan Pareto ({pareto_pct:.1f}% pada {k_top} kategori teratas), membolehkan sumber daerah difokuskan secara bersasar."
                    if (not is_pct and pareto_pct >= 60.0)
                    else "Taburan merentas kategori menunjukkan variasi sederhana yang memerlukan pemantauan seimbang mengikut SOP sub-unit."
                )
                act_line = f"Beri keutamaan semakan operasi kepada <b>{html.escape(top1_c)}</b> sambil mengekalkan pematuhan SLA merentas kategori lain."

    hover_audit_bubble = (
        '<div class="ai-tooltip-bubble">'
        '<div class="tooltip-title">🧠 Metodologi Enjin Ulasan Analitikal Kritikal</div>'
        '<div class="tooltip-section"><b>🎯 Tujuan & Relevansi:</b><br>Menilai setiap visual secara automatik daripada sudut taburan statistik, dinamika tren/kecerunan, pelanggaran ambang epidemiologi, dan kepekatan Pareto untuk memandu keputusan taktikal PKD.</div>'
        '<div class="tooltip-section"><b>🧮 Formula Statistik Digunakan:</b><div class="tooltip-formula">'
        '• Purata (μ) ± Sisihan Piawai (σ), Median & Julat [Min–Maks]<br>'
        '• Momentum = [(Purata 4-Tempoh Kini − 4-Tempoh Lalu) ÷ 4-Tempoh Lalu] × 100%<br>'
        '• Kecerunan OLS (b) = ∑(x−x̄)(y−ȳ) ÷ ∑(x−x̄)² & Z-Skor Anomali (> μ + 1.8σ)<br>'
        '• Nisbah Pareto = (∑ Top 3 Kategori ÷ Jumlah Keseluruhan) × 100%'
        "</div></div>"
        f'<div class="tooltip-current"><b>📊 Status Semasa Visual Ini:</b><br>Diklasifikasikan sebagai <b>{sev_lbl}</b> berdasarkan data sebenar yang sedang ditapis.</div>'
        "</div>"
    )

    return (
        f'<div class="sw-crit-interp-box" style="border-left-color:{sev_bd};">'
        f'<div class="sw-crit-hdr">'
        f'<span>🧠 <b>Ulasan Analitikal Kritikal & Implikasi Tindakan</b></span>'
        f'<div style="display:flex;align-items:center;gap:6px;">'
        f'<span class="sw-crit-badge" style="background:{sev_bg};color:{sev_fg};border-color:{sev_bd};">{sev_lbl}</span>'
        f'<div class="ai-hover-card sw-strip-badge-trigger" style="padding:2px 8px !important;font-size:0.69rem !important;">'
        f"<span>ℹ️ Metodologi</span>{hover_audit_bubble}</div>"
        f"</div></div>"
        f'<div class="sw-crit-body">'
        f"<div>📊 <b>Dapatan Statistik:</b> {stat_line}</div>"
        + (f"<div>📈 <b>Dinamika & Jurang:</b> {trend_line}</div>" if trend_line else "")
        + f"<div>🩺 <b>Diagnosis Kritikal:</b> {diag_line}</div>"
        f"<div>⚡ <b>Syor Tindakan:</b> {act_line}</div>"
        f"</div></div>"
    )


_SW_ORIG_PLOTLY_CHART = getattr(st, "_sw_orig_plotly_chart", st.plotly_chart)
st._sw_orig_plotly_chart = _SW_ORIG_PLOTLY_CHART
st.session_state["_sw_chart_seq"] = 0


def _sw_enhanced_plotly_chart(fig, *args, **kwargs):
    seq = int(st.session_state.get("_sw_chart_seq", 0)) + 1
    st.session_state["_sw_chart_seq"] = seq
    raw_k = kwargs.get("key") or f"plot_{seq}"
    hud_id = re.sub(r"[^a-zA-Z0-9_-]", "_", f"swhud_{raw_k}_{seq}")
    fig_out, use_hud = _sw_enrich_plotly_figure(fig, hud_id)
    res = _SW_ORIG_PLOTLY_CHART(fig_out, *args, **kwargs)
    if use_hud:
        st.markdown(
            f'<div class="sw-chart-hud-bar" data-sw-hud-id="{hud_id}">'
            f'<div class="sw-hud-idle">'
            f'<span>🔍 <b>Inspektor Bar & Graf:</b> Sentuh mana-mana bar/titik pada graf di atas untuk melihat perincian penuh di sini tanpa melindungi graf (klik bar untuk kunci).</span>'
            f'<button type="button" class="sw-hud-btn sw-toggle-cursor-tag" title="Tukar paparan tag mini pada kursor">💬 Tag Kursor: Mati</button>'
            f"</div></div>",
            unsafe_allow_html=True,
        )
        crit_html = _sw_build_critical_interpretation_html(fig_out, str(raw_k))
        if crit_html:
            st.markdown(crit_html, unsafe_allow_html=True)
    return res


st.plotly_chart = _sw_enhanced_plotly_chart

@st.cache_data(show_spinner=False)
def _sw_classify_bytes_cached(raw_b, nm):
    """Mengenal pasti kategori setiap fail dalam kotak muat naik 4-fail dengan pantas (bercache)."""
    nm_up = str(nm or "").strip().upper()
    if nm_up.endswith(".CSV"):
        return "enotis"

    try:
        xls = pd.ExcelFile(io.BytesIO(raw_b))
        sh_up = [str(s).strip().upper() for s in xls.sheet_names]
    except Exception:
        return "enotis"

    if any("KUALA LUMPUR" in s for s in sh_up) or ("ILI" in nm_up and "AGE" in nm_up):
        return "clin_sentinel"
    if any("LINELIST" in s and "AKTA" not in s for s in sh_up) and (
        any("SENTINEL" in s for s in sh_up) or "SENTINEL" in nm_up
    ):
        return "lab_sentinel"
    if any(s in sh_up for s in ["LAPORAN WABAK", "DB-NOTIFIKASI", "POA CDC", "FWBD", "ZOONOSIS", "VPD"]):
        return "local_cdc"
    return "enotis"


def _sw_render_4file_checklist_html(uploaded_list):
    """Menjana jalur status visual 4-Fail di bawah kotak Drag & Drop lengkap dengan gelembung audit hover."""
    detected = {"enotis": [], "local_cdc": [], "lab_sentinel": [], "clin_sentinel": []}
    for uf in (uploaded_list or []):
        try:
            f_nm = str(getattr(uf, "name", "") or "").strip()
            cat_k = _sw_classify_bytes_cached(uf.getvalue(), f_nm)
            detected[cat_k].append(f_nm)
        except Exception:
            pass

    slots = [
        (
            "enotis",
            "1️⃣ ENOTIS (e-Notifikasi)",
            ".xls / .xlsx / .csv",
            "Pangkalan data notifikasi berkanun KKM (kes harian, SLA pendaftaran ≤72j, kelewatan klinik Akta 342 & saringan FOMEMA).",
            "Digunakan sebagai pengangka & penyebut utama Kad KPI Atas, Peta GPS Daerah, Keluk Epidemik, dan Audit Klinik Lewat >24 Jam.",
        ),
        (
            "local_cdc",
            "2️⃣ Data Local CDC & Survelan",
            ".xlsx (Buku Kerja PKC)",
            "Buku kerja operasi dalaman PKC merangkumi helaian LAPORAN WABAK, SURVELAN, FWBD, ZOONOSIS, VPD & Penguatkuasaan Akta 342.",
            "Memacu Radar Risiko Wabak, Jadual PNG WhatsApp, Laporan Akhir Wabak ≤30 Hari dari Tarikh Tamat (POA 2.2), serta Wabak Respiratori ≤2×IP.",
        ),
        (
            "lab_sentinel",
            "3️⃣ Reten Sentinel Virologi KKC",
            ".xlsx (Linelist SIMKA)",
            "Linelisting persampelan swab respiratori KK Cheras dan keputusan makmal SIMKA (Influenza A, Influenza B, COVID-19, RSV & Pending).",
            "Memacu pemantauan Kuota Wajib 15 Sampel/Minggu (POA 3.1), kadar positif 'Out of 15', senarai tugasan IK Trace SIMKA, dan padanan No. KP e-Notis.",
        ),
        (
            "clin_sentinel",
            "4️⃣ Reten Sentinel ILI & AGE",
            ".xlsx (5 KK JKWPKL&P)",
            "Reten sindromik klinikal harian/mingguan OPD, kadar konsultasi ILI (<18 & >18 tahun), serta kes AGE bagi 5 KK Sentinel KL & Putrajaya (2025–2026).",
            "Memacu analisis arah tren Purata Bergerak 5-Minggu (5-WMA) ILI & AGE, paras Alert/Action sejarah 2025 (+1SD/+2SD), dan penanda aras 5 daerah.",
        ),
    ]

    n_ready = sum(1 for k, *_ in slots if detected[k])
    cards = []
    for k_slot, title_s, ext_s, rel_s, calc_s in slots:
        files_here = detected[k_slot]
        is_ok = len(files_here) > 0
        bg_c = "rgba(236, 253, 245, 0.95)" if is_ok else "rgba(255, 255, 255, 0.88)"
        bd_c = "#059669" if is_ok else "rgba(148, 163, 184, 0.45)"
        st_pill = (
            f'<span style="background:#dcfce7;color:#166534;border:1px solid #86efac;border-radius:999px;padding:1px 8px;font-size:0.68rem;font-weight:800;">✅ AKTIF ({len(files_here)})</span>'
            if is_ok
            else '<span style="background:#f1f5f9;color:#64748b;border:1px solid #cbd5e1;border-radius:999px;padding:1px 8px;font-size:0.68rem;font-weight:700;">⏳ MENUNGGU</span>'
        )
        fn_disp = html.escape(", ".join(files_here)) if is_ok else f"Seret masuk fail {html.escape(ext_s)}"
        fn_col = "#065f46" if is_ok else "#64748b"

        bubble = (
            '<div class="ai-tooltip-bubble">'
            f'<div class="tooltip-title">{html.escape(title_s)} ({html.escape(ext_s)})</div>'
            f'<div class="tooltip-section"><b>🎯 Kandungan & Kepentingan Fail:</b><br>{html.escape(rel_s)}</div>'
            f'<div class="tooltip-section"><b>🧮 Modul & Pengiraan Berkaitan:</b><div class="tooltip-formula">{html.escape(calc_s)}</div></div>'
            f'<div class="tooltip-current"><b>📊 Status Muat Naik Semasa:</b><br>'
            + (
                f"Dikesan & disambungkan: <b>{html.escape(', '.join(files_here))}</b>"
                if is_ok
                else "Belum dimuat naik dalam sesi ini (seret masuk ke kotak di atas untuk aktifkan)."
            )
            + "</div></div>"
        )

        cards.append(
            f'<div class="ai-hover-card" style="background:{bg_c} !important;border:1.5px solid {bd_c} !important;border-radius:12px !important;padding:8px 11px !important;">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:3px;">'
            f'<span style="font-weight:800;font-size:0.77rem;color:#042f2e;">{html.escape(title_s)}</span>'
            f"{st_pill}"
            f"</div>"
            f'<div style="font-size:0.72rem;color:{fn_col};font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{fn_disp}</div>'
            f"{bubble}"
            f"</div>"
        )

    return (
        f'<div style="margin:4px 0 12px 0;">'
        f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:5px;padding:0 2px;">'
        f'<span style="font-size:0.75rem;font-weight:800;color:#065f46;">🗂️ Senarai Semak Integrasi 4-Fail SurveillanceWatch (Arah kursor pada setiap slot untuk perincian modul)</span>'
        f'<span style="font-size:0.74rem;font-weight:800;color:#0f766e;">Status: {n_ready}/4 Kategori Fail Aktif</span>'
        f"</div>"
        f'<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:8px;">{"".join(cards)}</div>'
        f"</div>"
    )


_SW_ORIG_FILE_UPLOADER = getattr(st, "_sw_orig_file_uploader", st.file_uploader)
st._sw_orig_file_uploader = _SW_ORIG_FILE_UPLOADER


def _sw_enhanced_file_uploader(label, *args, **kwargs):
    lbl_str = str(label or "")
    is_main_box = ("ENOTIS" in lbl_str.upper()) and bool(kwargs.get("accept_multiple_files", False))
    if is_main_box:
        label = (
            "📂 Seret & Lepas (Drag & Drop) Kesemua 4 Fail Sekali Gus: "
            "(1) ENOTIS (.xls/.xlsx/.csv) • "
            "(2) Data Local CDC & Survelan (.xlsx) • "
            "(3) Reten Sentinel Virologi KKC (.xlsx) • "
            "(4) Reten Sentinel ILI & AGE JKWPKL&P (.xlsx)"
        )
        t_list = list(kwargs.get("type") or ["xls", "xlsx", "csv"])
        for ext_req in ["xls", "xlsx", "csv"]:
            if ext_req not in [str(x).lower() for x in t_list]:
                t_list.append(ext_req)
        kwargs["type"] = t_list

    uploaded_res = _SW_ORIG_FILE_UPLOADER(label, *args, **kwargs)

    if is_main_box:
        st.markdown(_sw_render_4file_checklist_html(uploaded_res), unsafe_allow_html=True)
    return uploaded_res


st.file_uploader = _sw_enhanced_file_uploader

components.html(
    """
    <script>
    (function() {
        const win = window.parent;
        const doc = win.document;

        function esc(s) {
            const d = doc.createElement('div');
            d.textContent = (s === null || s === undefined) ? '' : String(s);
            return d.innerHTML;
        }

        if (win.__swHudTimer) {
            clearInterval(win.__swHudTimer);
        }
        if (win.__swShowCursorTag === undefined) {
            win.__swShowCursorTag = false;
        }

        function syncCursorTagMode() {
            doc.querySelectorAll('.js-plotly-plot.sw-hud-bound').forEach(p => {
                if (win.__swShowCursorTag) {
                    p.classList.remove('sw-hide-svg-hover');
                } else {
                    p.classList.add('sw-hide-svg-hover');
                }
            });
            doc.querySelectorAll('.sw-toggle-cursor-tag').forEach(btn => {
                btn.textContent = win.__swShowCursorTag ? '💬 Tag Kursor: Mini' : '💬 Tag Kursor: Mati';
            });
        }

        function buildHudHtml(d, isPinned) {
            const pinBadge = isPinned
                ? '<span style="background:#fef3c7;color:#92400e;border:1px solid #f59e0b;border-radius:999px;padding:1px 8px;font-size:0.71rem;font-weight:800;">📌 DIKUNCI (Klik bar / butang untuk lepas)</span>'
                : '<span style="color:#0f766e;font-size:0.71rem;font-weight:700;">🟢 Fokus Langsung (Klik bar untuk kunci)</span>';
            const unpinBtn = isPinned
                ? '<button type="button" class="sw-hud-btn sw-unpin-btn">✖ Lepas Kunci</button> '
                : '';
            const tagLbl = win.__swShowCursorTag ? '💬 Tag Kursor: Mini' : '💬 Tag Kursor: Mati';
            const descPart = d.desc ? (' <span style="color:#475569;font-weight:600;">— ' + esc(d.desc) + '</span>') : '';
            const stackChip = d.stack_str
                ? ('<span class="sw-hud-chip">🧩 Pecahan Bar: <b>' + esc(d.stack_str) + '</b></span>')
                : '';

            return (
                '<div class="sw-hud-top-row">' +
                    '<div><span style="background:#065f46;color:#fff;border-radius:6px;padding:2px 8px;font-weight:800;font-size:0.77rem;">' + esc(d.cat) + '</span> ' +
                    '<b style="color:#042f2e;font-size:0.82rem;margin-left:4px;">' + esc(d.series) + ':</b> ' +
                    '<span style="color:#dc2626;font-weight:900;font-size:0.86rem;margin-left:3px;">' + esc(d.val_str) + '</span>' + descPart + '</div>' +
                    '<div>' + pinBadge + ' ' + unpinBtn + '<button type="button" class="sw-hud-btn sw-toggle-cursor-tag">' + tagLbl + '</button></div>' +
                '</div>' +
                '<div class="sw-hud-metrics-grid">' +
                    stackChip +
                    '<span class="sw-hud-chip">📊 Agihan Siri: <b>' + esc(d.share_str) + '</b></span>' +
                    '<span class="sw-hud-chip">⚖️ Vs Purata: <b>' + esc(d.vs_mean_str) + '</b></span>' +
                    '<span class="sw-hud-chip">🔄 Perubahan / Puncak: <b>' + esc(d.delta_str) + '</b></span>' +
                    '<span class="sw-hud-chip">🏆 Kedudukan: <b>' + esc(d.rank_str) + '</b></span>' +
                '</div>' +
                '<div class="sw-hud-siblings">🎯 <b>Semua Metrik & Penanda Aras pada [' + esc(d.cat) + ']:</b> ' + esc(d.siblings_str) + '</div>'
            );
        }

        function extractPointDetail(pt) {
            const tr = pt.data || {};
            const idx = (typeof pt.pointIndex === 'number') ? pt.pointIndex : pt.pointNumber;
            if (tr.meta && Array.isArray(tr.meta.sw_bar_details) && tr.meta.sw_bar_details[idx]) {
                return tr.meta.sw_bar_details[idx];
            }
            if (tr.type === 'heatmap') {
                return {
                    cat: String(pt.x || '-') + ' × ' + String(pt.y || '-'),
                    series: tr.name || 'Matriks Haba',
                    desc: '',
                    val_str: String(pt.z !== undefined ? pt.z : '-') + ' kes',
                    stack_str: '',
                    share_str: 'Lajur: ' + String(pt.x || '-'),
                    vs_mean_str: 'Baris: ' + String(pt.y || '-'),
                    delta_str: 'Sel matriks aktif',
                    rank_str: '-',
                    siblings_str: 'Klik atau rujuk jadual di bawah untuk senarai kes pada sel ini.'
                };
            }
            if (tr.type === 'pie') {
                return {
                    cat: String(pt.label || '-'),
                    series: tr.name || 'Pecahan Kategori',
                    desc: '',
                    val_str: String(pt.value !== undefined ? pt.value : '-'),
                    stack_str: pt.percent ? ('Peratus: ' + (pt.percent * 100).toFixed(1) + '%') : '',
                    share_str: '-',
                    vs_mean_str: '-',
                    delta_str: '-',
                    rank_str: '-',
                    siblings_str: String(pt.label || '-') + ': ' + String(pt.value || '-')
                };
            }
            return {
                cat: String(pt.x !== undefined ? pt.x : (pt.y || '-')),
                series: tr.name || 'Data Graf',
                desc: '',
                val_str: String(pt.y !== undefined ? pt.y : (pt.x || '-')),
                stack_str: '',
                share_str: '-',
                vs_mean_str: '-',
                delta_str: '-',
                rank_str: '-',
                siblings_str: (tr.name || 'Nilai') + ': ' + String(pt.y !== undefined ? pt.y : '')
            };
        }

        function wireHudButtons(hudEl, plotEl) {
            const tg = hudEl.querySelector('.sw-toggle-cursor-tag');
            if (tg && !tg.dataset.swWired) {
                tg.dataset.swWired = '1';
                tg.addEventListener('click', function(ev) {
                    ev.stopPropagation();
                    win.__swShowCursorTag = !win.__swShowCursorTag;
                    syncCursorTagMode();
                });
            }
            const up = hudEl.querySelector('.sw-unpin-btn');
            if (up && !up.dataset.swWired) {
                up.dataset.swWired = '1';
                up.addEventListener('click', function(ev) {
                    ev.stopPropagation();
                    hudEl.dataset.swPinned = '0';
                    hudEl.classList.remove('sw-hud-pinned');
                    if (hudEl._lastDetail) {
                        hudEl.innerHTML = buildHudHtml(hudEl._lastDetail, false);
                        wireHudButtons(hudEl, plotEl);
                    }
                });
            }
        }

        function bindCharts() {
            doc.querySelectorAll('[data-testid="stPlotlyChart"]').forEach(box => {
                if (box.dataset.swChartSafe !== '1') {
                    box.dataset.swChartSafe = '1';
                    box.addEventListener('mouseenter', () => doc.body.classList.add('sw-cursor-on-chart'));
                    box.addEventListener('mouseleave', () => doc.body.classList.remove('sw-cursor-on-chart'));
                }
            });

            doc.querySelectorAll('.js-plotly-plot').forEach(plotEl => {
                if (plotEl.dataset.swHudBound === '1') return;
                if (typeof plotEl.on !== 'function' || !plotEl.layout) return;

                const hudId = plotEl.layout.meta && plotEl.layout.meta.sw_hud_id;
                if (!hudId) return;
                const hudEl = doc.querySelector('.sw-chart-hud-bar[data-sw-hud-id="' + hudId + '"]');
                if (!hudEl) return;

                plotEl.dataset.swHudBound = '1';
                plotEl.classList.add('sw-hud-bound');
                if (!win.__swShowCursorTag) {
                    plotEl.classList.add('sw-hide-svg-hover');
                }
                wireHudButtons(hudEl, plotEl);

                plotEl.on('plotly_hover', function(evData) {
                    if (!evData || !evData.points || !evData.points.length) return;
                    if (hudEl.dataset.swPinned === '1') return;
                    const d = extractPointDetail(evData.points[0]);
                    hudEl._lastDetail = d;
                    hudEl.innerHTML = buildHudHtml(d, false);
                    wireHudButtons(hudEl, plotEl);
                });

                plotEl.on('plotly_click', function(evData) {
                    if (!evData || !evData.points || !evData.points.length) return;
                    const d = extractPointDetail(evData.points[0]);
                    const wasPinned = hudEl.dataset.swPinned === '1' && hudEl._pinnedKey === (d.cat + '|' + d.series);
                    if (wasPinned) {
                        hudEl.dataset.swPinned = '0';
                        hudEl._pinnedKey = '';
                        hudEl.classList.remove('sw-hud-pinned');
                        hudEl.innerHTML = buildHudHtml(d, false);
                    } else {
                        hudEl.dataset.swPinned = '1';
                        hudEl._pinnedKey = d.cat + '|' + d.series;
                        hudEl._lastDetail = d;
                        hudEl.classList.add('sw-hud-pinned');
                        hudEl.innerHTML = buildHudHtml(d, true);
                    }
                    wireHudButtons(hudEl, plotEl);
                });
            });
        }

        bindCharts();
        win.__swHudTimer = setInterval(bindCharts, 350);
    })();
    </script>
    """,
    height=0,
)
VIEW_DAILY = "📋 Status Harian, Pipeline & Peta GPS"
VIEW_LOCALITY = "📍 Analisis Lokaliti, Institusi & Trend"
VIEW_AI = "🧠 Pusat Analisis AI, POA CDC & Audit"

if "selected_lokaliti" not in st.session_state:
    st.session_state.selected_lokaliti = None
if "selected_disease" not in st.session_state:
    st.session_state.selected_disease = "SEMUA PENYAKIT"
if "active_workspace_view" not in st.session_state:
    st.session_state.active_workspace_view = VIEW_DAILY
if "scroll_to_view_top" not in st.session_state:
    st.session_state.scroll_to_view_top = False
if "ai_custom_question" not in st.session_state:
    st.session_state.ai_custom_question = (
        "Jana pelan tindakan taktikal CDC & Survelan berdasarkan pematuhan POA 2026 dan risiko wabak semasa."
    )


def set_workspace_view(view_name):
    st.session_state.active_workspace_view = view_name


def jump_to_lokaliti_and_disease(lokaliti, penyakit="SEMUA PENYAKIT"):
    st.session_state.selected_lokaliti = lokaliti
    if penyakit and penyakit != "-":
        st.session_state.selected_disease = penyakit
    st.session_state.active_workspace_view = VIEW_LOCALITY
    st.session_state.scroll_to_view_top = True


def set_lokaliti_only(lokaliti):
    st.session_state.selected_lokaliti = lokaliti
    st.session_state.active_workspace_view = VIEW_LOCALITY
    st.session_state.scroll_to_view_top = True


def on_quick_search_select():
    chosen = st.session_state.get("main_quick_search_lokaliti")
    if chosen and chosen != "-- Taip atau Pilih Lokaliti / Institusi untuk Analisis --":
        st.session_state.selected_lokaliti = chosen
        st.session_state.active_workspace_view = VIEW_LOCALITY
        st.session_state.scroll_to_view_top = True


def set_chart_year_range(state_key, start_yr, end_yr):
    st.session_state[state_key] = (start_yr, end_yr)


def set_ai_prompt(prompt_text):
    st.session_state.ai_custom_question = prompt_text


today_my = get_today_malaysia()
base_enotis, base_local, base_names = load_repo_baseline_files()

if not base_names:
    st.markdown(
        f"""
        <div class="lg-landing-stage">
            <div class="lg-eyebrow"><span class="lg-live-dot"></span> PEJABAT KESIHATAN CHERAS • UNIT SURVELAN & CDC • {fmt_date_short(today_my)}</div>
            <h1 class="lg-hero-title">🛡️ SurveillanceWatch Executive Intelligence</h1>
            <p class="lg-hero-sub">Platform Pemantauan Harian e-Notifikasi & Pangkalan Data In-House CDC/Survelan, SLA 72 Jam, Wabak Institusi & POA 2026.</p>
            <div class="lg-pill-row">
                <span class="lg-feature-pill">📥 Gabungan Automatik Fail ENOTIS + Buku Kerja In-House CDC/Survelan</span>
                <span class="lg-feature-pill">🔴 Amaran Hari Tindakan >72 Jam & Senarai Nama Kes Boleh Klik/Skrol</span>
                <span class="lg-feature-pill">🧠 Ramalan 95% CI, Purata Bergerak 5-Minggu & Audit Akta 342</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    st.markdown(
        f"""
        <div class="lg-banner">
            <div class="lg-eyebrow"><span class="lg-live-dot"></span> PANGKALAN DATA SEJARAH AKTIF • {", ".join(html.escape(n) for n in base_names)}</div>
            <h1 class="lg-hero-title">🛡️ SurveillanceWatch Executive Intelligence</h1>
            <p class="lg-hero-sub">Seret & lepas fail harian ENOTIS dan buku kerja tempatan CDC & Survelan di bawah untuk penyatuan langsung.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

uploaded_files = st.file_uploader(
    "Seret & Lepas (Drag & Drop) Kedua-dua Fail: (1) ENOTIS (.xls/.xlsx/.csv) DAN (2) Data Local CDC & Survelan (.xlsx)",
    type=["xlsx", "xls", "csv"],
    accept_multiple_files=True,
)

if uploaded_files or base_enotis or base_local:
    try:
        enotis_all = list(base_enotis)
        local_all = list(base_local)
        up_enotis_names, up_local_names = [], []

        for uf in (uploaded_files or []):
            parsed = read_any_surveillance_bytes(uf.getvalue(), uf.name)
            if parsed["kind"] == "enotis":
                enotis_all.append(parsed["df"])
                up_enotis_names.append(uf.name)
            else:
                local_all.append(parsed["bundle"])
                up_local_names.append(uf.name)

        df_all_cases, df_all_outbreaks, df_closures_342, df_enf_342, data_ref_date = (
            build_unified_surveillance_dataset(enotis_all, local_all, today_my)
        )

        if uploaded_files:
            src_tags = []
            if up_enotis_names:
                src_tags.append(f"ENOTIS: `{', '.join(up_enotis_names)}`")
            if up_local_names:
                src_tags.append(f"In-House CDC/Survelan: `{', '.join(up_local_names)}`")
            st.success(
                f"✅ **Data Disatukan Tanpa Duplikasi:** {' + '.join(src_tags)} — **{len(df_all_cases):,} rekod kes** & **{len(df_all_outbreaks):,} rekod wabak** sedia dianalisis."
            )

        # --- BAR KAWALAN SKOP UNIT, MOD PRIVASI NAMA/KP & CETAK PDF ---
        ctrl_c1, ctrl_c2, ctrl_c3, ctrl_c4 = st.columns([1.65, 1.15, 0.95, 0.85])
        with ctrl_c1:
            unit_scope_label = st.selectbox(
                "🛡️ Skop Pemantauan Unit:",
                options=[
                    "Unit CDC & Survelan Sahaja (VPD, FWBD, Zoonosis & Survelan)",
                    "Semua Unit PK Cheras (Mod Buletin Penuh: +Vektor, Tibi & HIV/STI)",
                ],
                index=0,
                key="tdpb_unit_scope_box",
            )
        only_cdc_scope = "Unit CDC & Survelan Sahaja" in unit_scope_label

        if only_cdc_scope and not df_all_cases.empty:
            df = df_all_cases[df_all_cases["Sub_Unit"].isin(CDC_CORE_SUBUNITS)].copy()
        else:
            df = df_all_cases.copy()

        if only_cdc_scope and not df_all_outbreaks.empty:
            df_ob = df_all_outbreaks[df_all_outbreaks["Sub_Unit"].isin(CDC_CORE_SUBUNITS)].copy()
        else:
            df_ob = df_all_outbreaks.copy()

        with ctrl_c2:
            sub_opts = ["SEMUA SUB-UNIT"] + sorted(df["Sub_Unit"].dropna().unique().tolist()) if not df.empty else ["SEMUA SUB-UNIT"]
            sel_subunit = st.selectbox("📂 Tapis Sub-Unit:", options=sub_opts, index=0, key="tdpb_subunit_filter")
            if sel_subunit != "SEMUA SUB-UNIT" and not df.empty:
                df = df[df["Sub_Unit"] == sel_subunit].copy()
                if not df_ob.empty:
                    df_ob = df_ob[df_ob["Sub_Unit"] == sel_subunit].copy()

        with ctrl_c3:
            st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
            privacy_on = st.toggle(
                "🔒 Lindungi Nama/KP",
                value=True,
                help="Aktif (Lalai): Nama & No. KP disamarkan untuk keselamatan skrin awam. Matikan untuk paparan penuh PPKP semasa Epid Review.",
                key="tdpb_privacy_toggle",
            )

        with ctrl_c4:
            st.markdown("<div style='height:24px;'></div>", unsafe_allow_html=True)
            if st.button("🖨️ Cetak / PDF", key="tdpb_print_btn", use_container_width=True):
                components.html("<script>window.parent.print();</script>", height=0)

        embedded_gemini_key = get_embedded_gemini_key()

        # =========================================================
        # 5 KAD KPI EKSEKUTIF LIQUID-GLASS (BOLEH HOVER & KLIK PIN SENARAI NAMA)
        # =========================================================
        curr_yr = int(data_ref_date.year)
        df_yr = df[df["Epid_Tahun"] == curr_yr].copy() if not df.empty else pd.DataFrame()
        if df_yr.empty and not df.empty:
            df_yr = df.copy()
            yr_disp = "Keseluruhan"
        else:
            yr_disp = str(curr_yr)

        df_today = df_yr[df_yr["Tkh_Input"].dt.normalize() == data_ref_date].copy() if (not df_yr.empty and df_yr["Tkh_Input"].notna().any()) else pd.DataFrame()
        max_me_yr = int(df_yr["Epid_Minggu"].dropna().max()) if (not df_yr.empty and df_yr["Epid_Minggu"].notna().any()) else 1
        df_curr_me = df_yr[df_yr["Epid_Minggu"] == max_me_yr].copy() if not df_yr.empty else pd.DataFrame()

        tot_notif_yr = len(df_yr)
        tot_notif_day = len(df_today)
        tot_notif_me = len(df_curr_me)

        df_dk_yr = df_yr[df_yr["Status_Kes"] == "DAFTAR KES"] if not df_yr.empty else pd.DataFrame()
        df_ab_yr = df_yr[df_yr["Status_Kes"] == "ABAI"] if not df_yr.empty else pd.DataFrame()
        df_pi_yr = df_yr[df_yr["Status_Kes"] == "PINDAH"] if not df_yr.empty else pd.DataFrame()
        df_pend_yr = df_yr[df_yr["Status_Kes"].isin(["BELUM AMBIL TINDAKAN", "DAFTAR NOTIFIKASI"])] if not df_yr.empty else pd.DataFrame()
        df_gt72_yr = df_yr[df_yr["Lewat_72Jam"]] if not df_yr.empty else pd.DataFrame()

        n_ob_yr = len(df_ob[df_ob["Epid_Tahun"] == curr_yr]) if not df_ob.empty else 0
        n_ob_act = int((df_ob["Status_Wabak"] == "AKTIF").sum()) if not df_ob.empty else 0
        n_ob_belum_lap = int((df_ob["Status_Laporan"] == "BELUM").sum()) if not df_ob.empty else 0
        n_hp_yr = int(df_yr[df_yr["High_Priority"] & (df_yr["Status_Kes"] != "ABAI")].shape[0]) if not df_yr.empty else 0

        top_poa_df, top_poa_meta = compute_poa_cdc_summary(df_yr, df_ob)
        sla72_pct = top_poa_meta["sla_72j_pct"]

        ek1, ek2, ek3, ek4, ek5 = st.columns(5)
        with ek1:
            su_brk = " • ".join(f"{k}: <b>{v:,}</b>" for k, v in df_yr["Sub_Unit"].value_counts().head(4).items()) if not df_yr.empty else "-"
            st.markdown(
                build_glass_kpi_html(
                    label=f"Jumlah Notifikasi ({yr_disp})",
                    value_str=f"{tot_notif_yr:,}",
                    sub_str=f"Harian ({fmt_date_short(data_ref_date)}): <b>{tot_notif_day}</b> • ME{max_me_yr:02d}: <b>{tot_notif_me}</b>",
                    tooltip_title=f"📥 Jumlah Notifikasi Penyakit Berjangkit ({yr_disp})",
                    relevance_html="Memantau beban kemasukan semua kes penyakit berjangkit harian dan mingguan merentas e-Notifikasi serta laporan In-House (Email/WhatsApp/Sentinel).",
                    formula_html="Jumlah Notifikasi = BAT + Daftar Notifikasi + Daftar Kes + Abai + Pindah",
                    current_calc_html=f"<b>Pecahan Sub-Unit ({yr_disp}):</b><br>{su_brk}",
                    extra_linelist_html=build_scrollable_case_linelist_html(
                        df_today if not df_today.empty else df_curr_me.head(40),
                        privacy_on,
                        f"Notifikasi Terkini ({'Tarikh ' + fmt_date_short(data_ref_date) if not df_today.empty else f'ME{max_me_yr:02d}'})",
                    ),
                ),
                unsafe_allow_html=True,
            )
        with ek2:
            st.markdown(
                build_glass_kpi_html(
                    label=f"Daftar Kes vs Abai ({yr_disp})",
                    value_str=f"{len(df_dk_yr):,}",
                    sub_str=f"Abai: <b>{len(df_ab_yr):,}</b> • Pindah: <b>{len(df_pi_yr):,}</b>",
                    tooltip_title="✅ Kes Disahkan (Daftar Kes) vs Kes Abai / Pindah",
                    relevance_html="Membezakan beban kes penyakit berjangkit sebenar yang memenuhi definisi kes (Daftar Kes) daripada kes disaring keluar (Abai) atau dipindahkan ke PKD lain.",
                    formula_html="Kadar Daftar Kes = (Bil. Daftar Kes ÷ Jumlah Notifikasi) × 100",
                    current_calc_html=f"<b>Semasa ({yr_disp}):</b> <b>{len(df_dk_yr):,} Daftar Kes</b> ({(len(df_dk_yr)/max(tot_notif_yr,1))*100:.1f}%), <b>{len(df_ab_yr):,} Abai</b>, <b>{len(df_pi_yr):,} Pindah</b>.",
                    accent_color="#0369a1",
                    extra_linelist_html=build_scrollable_case_linelist_html(
                        df_dk_yr.sort_values("Tkh_Input", ascending=False).head(40),
                        privacy_on,
                        "40 Kes Daftar Terkini",
                    ),
                ),
                unsafe_allow_html=True,
            )
        with ek3:
            n_pend_tot = len(df_pend_yr)
            n_gt72_tot = len(df_gt72_yr)
            st.markdown(
                build_glass_kpi_html(
                    label="Daftar Kes >72 Jam",
                    value_str=f"{n_gt72_tot:,}",
                    sub_str=f"Dalam Siasatan (BAT/Daftar Notif): <b>{n_pend_tot:,}</b>",
                    tooltip_title="🔴 Analisa Kes Daftar Melebihi 72 Jam (>3 Hari)",
                    relevance_html="Mengesan kes berstatus <b>DAFTAR KES</b> yang didaftarkan melebihi 72 jam (>3 hari) daripada Tarikh Input Notifikasi (tidak termasuk kes Daftar Notifikasi atau Abai).",
                    formula_html="Hari Daftar = Tkh Daftar Kes − Tkh Input Notifikasi > 3 Hari (Khusus DAFTAR KES)",
                    current_calc_html=f"<b>Status Semasa:</b> <b>{n_gt72_tot:,} Daftar Kes >72 jam</b> daripada <b>{len(df_dk_yr):,} jumlah Daftar Kes</b> | Dalam Siasatan (BAT + Daftar Notif): <b>{n_pend_tot:,} kes</b>.",
                    accent_color="#dc2626" if n_gt72_tot > 0 else "#059669",
                    extra_linelist_html=build_scrollable_case_linelist_html(
                        df_gt72_yr,
                        privacy_on,
                        "Senarai Daftar Kes Melebihi 72 Jam (>3 Hari)",
                    ),
                ),
                unsafe_allow_html=True,
            )
        _, _, top_lap_meta = compute_final_report_delay_audit(df_ob[df_ob["Epid_Tahun"] == curr_yr] if not df_ob.empty else df_ob, data_ref_date)
        pct_30d_top = top_lap_meta["pct_30d"]
        n_lap_lewat_30 = top_lap_meta["belum_lewat_30d"]
        with ek4:
            st.markdown(
                build_glass_kpi_html(
                    label=f"Wabak & POA Laporan ({yr_disp})",
                    value_str=f"{n_ob_yr:,}",
                    sub_str=f"Aktif: <b>{n_ob_act}</b> • Laporan ≤30h: <b>{pct_30d_top:.1f}%</b> (PKD 95%)",
                    tooltip_title="🚨 Kejadian Wabak & Prestasi Laporan Akhir POA Survelan 2026 (≤30 Hari dari Tamat)",
                    relevance_html="Memantau jumlah wabak tahunan, wabak aktif semasa, serta pencapaian penghantaran Laporan Akhir Wabak ke CPRC KKM dalam tempoh ≤30 hari daripada Tarikh Tamat Wabak (Sasaran PKD/JKN: 95%, Sasaran KKM: 85%).",
                    formula_html="(Bil. Laporan Akhir Diterima ≤30 Hari dari Tarikh Tamat ÷ Jumlah Wabak Tamat) × 100%",
                    current_calc_html=(
                        f"<b>Rekod {yr_disp}:</b> <b>{n_ob_yr} wabak</b> ({n_ob_act} Aktif, {top_lap_meta['tamat_den']} Tamat) | "
                        f"Pencapaian ≤30h: <b>{top_lap_meta['patuh_30d_num']}/{top_lap_meta['tamat_den']} ({pct_30d_top:.1f}%)</b> — "
                        f"Sasaran PKD 95%: <b>{top_lap_meta['status_pkd_95']} ({top_lap_meta['gap_pkd_95']:+d})</b> | "
                        f"Sasaran KKM 85%: <b>{top_lap_meta['status_kkm_85']} ({top_lap_meta['gap_kkm_85']:+d})</b>."
                    ),
                    accent_color="#e11d48" if (n_ob_act > 0 or n_lap_lewat_30 > 0 or pct_30d_top < 95.0) else "#059669",
                ),
                unsafe_allow_html=True,
            )
        with ek5:
            st.markdown(
                build_glass_kpi_html(
                    label="Pematuhan SLA ≤72j & POA",
                    value_str=f"{sla72_pct:.1f}%",
                    sub_str=f"POA Tercapai: <b>{top_poa_meta['n_achieved']}/{top_poa_meta['n_total_ind']} indikator</b>",
                    tooltip_title="⏱️ Pematuhan Tindakan ≤72 Jam & Pelan Tindakan CDC 2026",
                    relevance_html="Mengukur peratus keseluruhan notifikasi penyakit berjangkit yang diselesaikan dalam tempoh ≤72 jam (≤3 hari) serta bilangan indikator rasmi POA CDC 2026 yang mencapai sasaran KKM/JKN.",
                    formula_html="(Bil. Kes Tindakan ≤3 Hari ÷ Jumlah Notifikasi) × 100",
                    current_calc_html=f"<b>Pencapaian Semasa:</b> <b>{top_poa_meta['sla_72j_num']:,}/{top_poa_meta['sla_72j_den']:,} kes ({sla72_pct:.1f}%)</b> patuh ≤72 jam | <b>{top_poa_meta['n_achieved']} daripada {top_poa_meta['n_total_ind']}</b> indikator POA tercapai.",
                    accent_color="#059669" if sla72_pct >= 90.0 else "#d97706",
                ),
                unsafe_allow_html=True,
            )

        # --- BAR CARIAN PANTAS LOKALITI / INSTITUSI & TAPIS PENYAKIT ---
        srch_c1, srch_c2 = st.columns([1.25, 2.55])
        with srch_c1:
            avail_diseases = ["SEMUA PENYAKIT"] + sorted(df["Penyakit"].dropna().unique().tolist()) if not df.empty else ["SEMUA PENYAKIT"]
            if st.session_state.selected_disease not in avail_diseases:
                st.session_state.selected_disease = "SEMUA PENYAKIT"
            sel_dis_global = st.selectbox(
                "🦠 Fokus Penyakit (Untuk Trend & Analisis):",
                options=avail_diseases,
                index=avail_diseases.index(st.session_state.selected_disease),
                key="tdpb_global_disease_box",
            )
            st.session_state.selected_disease = sel_dis_global

        lok_from_cases = set(df["Lokaliti"].dropna().unique()) if not df.empty else set()
        lok_from_ob = set(df_ob["Lokaliti"].dropna().unique()) if not df_ob.empty else set()
        all_lok_list = sorted([lk for lk in lok_from_cases.union(lok_from_ob) if lk and lk != "TIADA LOKALITI"])

        with srch_c2:
            st.selectbox(
                "🔍 Carian Pantas Lokaliti / Sekolah / Taska / Premis:",
                options=["-- Taip atau Pilih Lokaliti / Institusi untuk Analisis --"] + all_lok_list,
                index=0,
                key="main_quick_search_lokaliti",
                on_change=on_quick_search_select,
            )

        if all_lok_list and st.session_state.selected_lokaliti not in all_lok_list:
            st.session_state.selected_lokaliti = all_lok_list[0]
        pilihan_lokaliti = st.session_state.selected_lokaliti
        df_lok = df[df["Lokaliti"] == pilihan_lokaliti].copy() if (pilihan_lokaliti and not df.empty) else pd.DataFrame()

        # =========================================================
        # NAVIGASI 3 RUANG KERJA LIQUID-GLASS (STATE-DRIVEN)
        # =========================================================
        st.markdown('<div id="dw-workspace-top-anchor"></div>', unsafe_allow_html=True)
        if st.session_state.scroll_to_view_top:
            st.session_state.scroll_to_view_top = False
            components.html(
                """
                <script>
                setTimeout(function() {
                    const el = window.parent.document.getElementById('dw-workspace-top-anchor');
                    if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }, 100);
                </script>
                """,
                height=0,
            )

        nav_c1, nav_c2, nav_c3 = st.columns(3)
        with nav_c1:
            st.button(
                VIEW_DAILY,
                key="nav_btn_daily",
                type="primary" if st.session_state.active_workspace_view == VIEW_DAILY else "secondary",
                on_click=set_workspace_view,
                args=(VIEW_DAILY,),
                use_container_width=True,
            )
        with nav_c2:
            st.button(
                VIEW_LOCALITY,
                key="nav_btn_locality",
                type="primary" if st.session_state.active_workspace_view == VIEW_LOCALITY else "secondary",
                on_click=set_workspace_view,
                args=(VIEW_LOCALITY,),
                use_container_width=True,
            )
        with nav_c3:
            st.button(
                VIEW_AI,
                key="nav_btn_ai",
                type="primary" if st.session_state.active_workspace_view == VIEW_AI else "secondary",
                on_click=set_workspace_view,
                args=(VIEW_AI,),
                use_container_width=True,
            )

        st.markdown("---")

        # =========================================================
        # WORKSPACE 1: STATUS HARIAN, PIPELINE SUB-UNIT, WABAK WHATSAPP & PETA GPS
        # =========================================================
        if st.session_state.active_workspace_view == VIEW_DAILY:
            bar_c1, bar_c2, bar_c3, bar_c4 = st.columns([1.55, 1.55, 1.35, 1.15])
            with bar_c4:
                sel_rep_date = st.date_input(
                    "📅 Tarikh Rujukan Harian:",
                    value=data_ref_date.date(),
                    key=f"tdpb_rep_dt_{data_ref_date.strftime('%Y%m%d')}",
                )
            active_rep_ts = pd.Timestamp(sel_rep_date).normalize()

            with bar_c3:
                pipe_scope = st.selectbox(
                    "🗂️ Skop Jadual Pipeline Kes:",
                    options=[
                        f"Kumulatif Tahun {curr_yr}",
                        f"Minggu Epid Terkini (ME{max_me_yr:02d})",
                        f"Harian ({fmt_date_short(active_rep_ts)})",
                    ],
                    index=0,
                    key="tdpb_pipe_scope_mode",
                )

            df_sw_akt, df_sw_tmt, df_sw_blm = build_survelan_wabak_tables(df_ob, df, active_rep_ts)
            sw_png_bytes = render_survelan_wabak_png(df_sw_akt, df_sw_tmt, df_sw_blm, active_rep_ts)
            sw_html, sw_click_rows = render_survelan_wabak_html(df_sw_akt, df_sw_tmt, df_sw_blm, active_rep_ts)

            with bar_c1:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                st.download_button(
                    label="📸 Muat Turun PNG Status Wabak (WhatsApp)",
                    data=sw_png_bytes,
                    file_name=f"SurveillanceWatch_Status_Wabak_PKC_{active_rep_ts.strftime('%d-%m-%Y')}.png",
                    mime="image/png",
                    use_container_width=True,
                )
            with bar_c2:
                st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
                with st.popover("🖼️ Paparan Screenshot Penuh (WhatsApp)", use_container_width=True):
                    st.caption("Klik kanan gambar di bawah dan pilih **Copy Image** untuk terus tampal ke WhatsApp kumpulan operasi PKC.")
                    st.image(sw_png_bytes, use_container_width=True)

            # 1. Radar Risiko Wabak & Keutamaan (4-Lajur Shimmer Grid)
            radar_html, rk_click_items = render_front_risk_radar_html(df, df_ob, active_rep_ts)
            if radar_html:
                st.markdown(radar_html, unsafe_allow_html=True)

            # 2. Jadual Pipeline Harian / ME / Kumulatif Mengikut Sub-Unit (Klik Angka -> Senarai Nama & >72j Merah)
            if "Harian" in pipe_scope:
                df_pipe_in = df[df["Tkh_Input"].dt.normalize() == active_rep_ts].copy()
            elif "Minggu Epid" in pipe_scope:
                df_pipe_in = df[(df["Epid_Tahun"] == curr_yr) & (df["Epid_Minggu"] == max_me_yr)].copy()
            else:
                df_pipe_in = df_yr.copy()

            if sel_dis_global != "SEMUA PENYAKIT" and not df_pipe_in.empty:
                df_pipe_in = df_pipe_in[df_pipe_in["Penyakit"] == sel_dis_global].copy()

            st.markdown(render_subunit_pipeline_html(df_pipe_in, privacy_on, pipe_scope), unsafe_allow_html=True)

            # 3. Jadual Status Wabak, Tamat & Laporan Akhir Belum Hantar
            st.markdown(sw_html, unsafe_allow_html=True)

            for idx_rk, (lok_r, peny_r) in enumerate(rk_click_items):
                st.button(
                    f"RK_JUMP_{idx_rk}",
                    key=f"rk_jump_trigger_{idx_rk}",
                    on_click=jump_to_lokaliti_and_disease,
                    args=(lok_r, peny_r),
                )
            for idx_sw, (lok_s, peny_s) in enumerate(sw_click_rows):
                st.button(
                    f"SW_JUMP_{idx_sw}",
                    key=f"sw_jump_trigger_{idx_sw}",
                    on_click=jump_to_lokaliti_and_disease,
                    args=(lok_s, peny_s),
                )

            if rk_click_items or sw_click_rows:
                components.html(
                    """
                    <script>
                    (function() {
                        const doc = window.parent.document;
                        function bindClicks() {
                            const btns = doc.querySelectorAll('button');
                            btns.forEach(b => {
                                const t = (b.textContent || '').trim();
                                if (t.startsWith('SW_JUMP_') || t.startsWith('RK_JUMP_')) {
                                    const c = b.closest('[data-testid="stElementContainer"], .element-container') || b.parentElement;
                                    if (c) c.style.cssText = 'position:absolute;left:-9999px;top:0;width:1px;height:1px;overflow:hidden;opacity:0.01;margin:0;padding:0;';
                                }
                            });
                            doc.querySelectorAll('.sw-lok-link[data-sw-idx]').forEach(cell => {
                                if (cell.dataset.swBound === '1') return;
                                cell.dataset.swBound = '1';
                                cell.addEventListener('click', function() {
                                    const target = 'SW_JUMP_' + this.getAttribute('data-sw-idx');
                                    for (const b of doc.querySelectorAll('button')) {
                                        if ((b.textContent || '').trim() === target) { b.click(); break; }
                                    }
                                });
                            });
                            doc.querySelectorAll('.risk-exec-card[data-rk-idx]').forEach(card => {
                                if (card.dataset.rkBound === '1') return;
                                card.dataset.rkBound = '1';
                                card.addEventListener('click', function() {
                                    const target = 'RK_JUMP_' + this.getAttribute('data-rk-idx');
                                    for (const b of doc.querySelectorAll('button')) {
                                        if ((b.textContent || '').trim() === target) { b.click(); break; }
                                    }
                                });
                            });
                        }
                        bindClicks();
                        const tm = setInterval(bindClicks, 250);
                        setTimeout(() => clearInterval(tm), 5000);
                    })();
                    </script>
                    """,
                    height=0,
                )

            # 4. Peta Interaktif Spatial GPS Kes & Kluster PK Cheras / WPKL
            st.markdown("---")
            st.subheader("🗺️ Peta Interaktif Taburan Spatial GPS Kes & Kluster (PK Cheras)")

            df_gps_base = df[
                df["Lat"].notna()
                & df["Lng"].notna()
                & (df["Lat"] > 1.0)
                & (df["Lat"] < 8.0)
                & (df["Lng"] > 99.0)
                & (df["Lng"] < 120.0)
            ].copy() if not df.empty else pd.DataFrame()

            # Kemas kini peta secara langsung apabila Fokus Penyakit pada bar atas dipilih
            if sel_dis_global != "SEMUA PENYAKIT" and not df_gps_base.empty:
                df_gps_base = df_gps_base[df_gps_base["Penyakit"] == sel_dis_global].copy()

            if not df_gps_base.empty:
                mc1, mc2, mc3 = st.columns([1.45, 1.55, 0.95])
                with mc1:
                    m_mode = st.radio(
                        "Lapisan Status Kes:",
                        ["Daftar Kes & Pending Sahaja", "Semua Notifikasi (Termasuk Abai)"],
                        horizontal=True,
                        key="tdpb_gps_layer",
                    )
                if "Daftar Kes" in m_mode:
                    df_gps_status = df_gps_base[
                        df_gps_base["Status_Kes"].isin(["DAFTAR KES", "DAFTAR NOTIFIKASI", "BELUM AMBIL TINDAKAN"])
                    ].copy()
                else:
                    df_gps_status = df_gps_base.copy()

                map_lok_opts = ["SEMUA LOKALITI (PK CHERAS)"] + sorted(
                    [lk for lk in df_gps_status["Lokaliti"].dropna().unique() if lk and lk != "TIADA LOKALITI"]
                )
                with mc2:
                    sel_map_lok = st.selectbox(
                        "📍 Fokus Lokaliti / Premis pada Peta (Auto-Zoom):",
                        options=map_lok_opts,
                        index=0,
                        key=f"tdpb_map_lok_{sel_subunit}_{sel_dis_global}_{m_mode}",
                    )
                with mc3:
                    m_style = st.selectbox(
                        "Gaya Peta:",
                        ["carto-positron", "open-street-map"],
                        index=0,
                        key="tdpb_gps_style",
                    )

                if sel_map_lok != "SEMUA LOKALITI (PK CHERAS)":
                    df_gps_plot = df_gps_status[df_gps_status["Lokaliti"] == sel_map_lok].copy()
                    map_zoom_lvl = 15.2
                else:
                    df_gps_plot = df_gps_status.copy()
                    map_zoom_lvl = 11.9

                if not df_gps_plot.empty:
                    if "Sumber_GPS" not in df_gps_plot.columns:
                        df_gps_plot["Sumber_GPS"] = "GPS / Lokaliti"
                    lok_agg = df_gps_plot.groupby(["Lokaliti", "Penyakit", "Sub_Unit"], as_index=False).agg(
                        Lat=("Lat", "median"),
                        Lng=("Lng", "median"),
                        Jumlah_Kes=("Record_ID", "count"),
                        Sumber_Koordinat=("Sumber_GPS", lambda s: s.iloc[0] if len(s) > 0 else "-"),
                    )
                    c_lat = float(lok_agg["Lat"].median())
                    c_lng = float(lok_agg["Lng"].median())

                    if hasattr(px, "scatter_map"):
                        fig_m = px.scatter_map(
                            lok_agg,
                            lat="Lat",
                            lon="Lng",
                            color="Penyakit",
                            size="Jumlah_Kes",
                            size_max=28,
                            center={"lat": c_lat, "lon": c_lng},
                            zoom=map_zoom_lvl,
                            map_style=m_style,
                            hover_name="Lokaliti",
                            hover_data={
                                "Penyakit": True,
                                "Sub_Unit": True,
                                "Jumlah_Kes": True,
                                "Sumber_Koordinat": True,
                                "Lat": ":.5f",
                                "Lng": ":.5f",
                            },
                        )
                        fig_m.update_layout(
                            map=dict(
                                center=dict(lat=c_lat, lon=c_lng),
                                zoom=map_zoom_lvl,
                                style=m_style,
                            )
                        )
                    else:
                        fig_m = px.scatter_mapbox(
                            lok_agg,
                            lat="Lat",
                            lon="Lng",
                            color="Penyakit",
                            size="Jumlah_Kes",
                            size_max=28,
                            center={"lat": c_lat, "lon": c_lng},
                            zoom=map_zoom_lvl,
                            mapbox_style=m_style,
                            hover_name="Lokaliti",
                            hover_data={
                                "Penyakit": True,
                                "Sub_Unit": True,
                                "Jumlah_Kes": True,
                                "Sumber_Koordinat": True,
                                "Lat": ":.5f",
                                "Lng": ":.5f",
                            },
                        )
                        fig_m.update_layout(
                            mapbox=dict(
                                center=dict(lat=c_lat, lon=c_lng),
                                zoom=map_zoom_lvl,
                                style=m_style,
                            )
                        )

                    fig_m.update_layout(
                        height=450,
                        margin=dict(l=0, r=0, t=10, b=0),
                        legend=dict(
                            title="Penyakit",
                            orientation="h",
                            yanchor="bottom",
                            y=1.01,
                            x=0,
                        ),
                    )
                    map_dyn_key = f"tdpb_gps_{only_cdc_scope}_{sel_subunit}_{sel_dis_global}_{sel_map_lok}_{m_mode}_{m_style}"
                    st.plotly_chart(fig_m, use_container_width=True, key=map_dyn_key)
                    st.caption(
                        f"📌 Memaparkan **{int(lok_agg['Jumlah_Kes'].sum()):,} kes** merentas **{lok_agg['Lokaliti'].nunique():,} lokaliti/premis** "
                        f"(Penyakit: **{sel_dis_global}** • Fokus Lokaliti: **{sel_map_lok}**)."
                    )
                    if sel_map_lok != "SEMUA LOKALITI (PK CHERAS)":
                        st.button(
                            f"🔎 Buka Analisis Penuh Lokaliti / Premis: {sel_map_lok}",
                            key=f"btn_map_open_lok_{sel_map_lok}",
                            on_click=jump_to_lokaliti_and_disease,
                            args=(sel_map_lok, sel_dis_global),
                            use_container_width=True,
                        )
                else:
                    st.info("Tiada kes aktif dengan koordinat lokasi bagi pilihan tapisan ini.")
            else:
                st.info(f"Tiada koordinat lokasi ditemui bagi tapisan penyakit '{sel_dis_global}'.")

            # 5. Highlight Lokaliti / Institusi Beban Kes Tertinggi & Penutupan Premis Akta 342
            st.markdown("---")
            hl_c1, hl_c2 = st.columns([1.35, 1.0])
            with hl_c1:
                st.subheader("🏫 Lokaliti & Institusi Beban Kes Tertinggi (Klik untuk Analisis)")
                df_valid_lok = df_yr[(df_yr["Status_Kes"] == "DAFTAR KES") & (df_yr["Lokaliti"] != "TIADA LOKALITI")] if not df_yr.empty else pd.DataFrame()
                if not df_valid_lok.empty:
                    top_loks = df_valid_lok.groupby(["Lokaliti", "Penyakit"]).size().reset_index(name="Kes").sort_values("Kes", ascending=False).head(8)
                    l_cols = st.columns(2)
                    for idx_l, (_, rl) in enumerate(top_loks.iterrows()):
                        with l_cols[idx_l % 2]:
                            st.button(
                                f"{int(rl['Kes'])} Kes [{rl['Penyakit']}] — {rl['Lokaliti'][:36]}",
                                key=f"top_lok_btn_{idx_l}",
                                on_click=jump_to_lokaliti_and_disease,
                                args=(rl["Lokaliti"], rl["Penyakit"]),
                                use_container_width=True,
                            )
                else:
                    st.caption("Tiada lokaliti berdaftar untuk dipaparkan.")

            with hl_c2:
                st.subheader("🔒 Rekod Penutupan Premis Akta 342")
                if df_closures_342 is not None and not df_closures_342.empty:
                    disp_cols = [c for c in ["MINGGU EPID", "TARIKH KEJADIAN", "JENIS PREMIS", "ALAMAT PREMIS", "NO RUJUKAN WABAK"] if c in df_closures_342.columns]
                    st.dataframe(df_closures_342[disp_cols], use_container_width=True, hide_index=True, height=250)
                else:
                    st.info("Muat naik buku kerja tempatan CDC untuk melihat rekod Penutupan Premis Akta 342.")


                    # =========================================================
        # WORKSPACE 2: ANALISIS LOKALITI, INSTITUSI, TREND 5-MINGGU MA & SPATIAL
        # =========================================================
        elif st.session_state.active_workspace_view == VIEW_LOCALITY:
            top_l1, top_l2, top_l3 = st.columns([1.15, 1.85, 1.2])
            with top_l1:
                st.markdown("<div style='height:26px;'></div>", unsafe_allow_html=True)
                st.button(
                    "⬅️ Kembali ke Status Harian",
                    key="btn_back_daily_tdpb",
                    on_click=set_workspace_view,
                    args=(VIEW_DAILY,),
                    use_container_width=True,
                )
            with top_l2:
                if all_lok_list:
                    cur_lok_idx = all_lok_list.index(pilihan_lokaliti) if pilihan_lokaliti in all_lok_list else 0
                    chosen_lok_w2 = st.selectbox(
                        "🏫 Pilih Lokaliti / Sekolah / Taska / Premis:",
                        options=all_lok_list,
                        index=cur_lok_idx,
                        key="w2_lok_selector",
                    )
                    if chosen_lok_w2 != pilihan_lokaliti:
                        st.session_state.selected_lokaliti = chosen_lok_w2
                        st.rerun()
            with top_l3:
                lok_dis_opts = ["SEMUA PENYAKIT"] + (
                    sorted(df_lok["Penyakit"].dropna().unique().tolist()) if not df_lok.empty else []
                )
                default_d_idx = lok_dis_opts.index(sel_dis_global) if sel_dis_global in lok_dis_opts else 0
                sel_lok_dis = st.selectbox(
                    "🦠 Tapis Penyakit di Lokaliti:",
                    options=lok_dis_opts,
                    index=default_d_idx,
                    key="w2_dis_selector",
                )

            # --- GRAF TREND DAERAH MULTI-TAHUN (5-WEEK MOVING AVERAGE + PARAS ALERT & ACTION) ---
            trend_target_dis = (
                sel_lok_dis
                if sel_lok_dis != "SEMUA PENYAKIT"
                else (
                    sel_dis_global
                    if sel_dis_global != "SEMUA PENYAKIT"
                    else (str(df_lok["Penyakit"].mode().iloc[0]) if not df_lok.empty else "HFMD")
                )
            )
            st.subheader(f"📈 Tren Mingguan Daerah, Purata Bergerak 5-Minggu & Paras Amaran: {trend_target_dis}")

            df_dis_all = df[
                (df["Penyakit"] == trend_target_dis)
                & (df["Status_Kes"].isin(["DAFTAR KES", "DAFTAR NOTIFIKASI"]))
                & df["Epid_Tahun"].notna()
                & df["Epid_Minggu"].notna()
            ].copy() if not df.empty else pd.DataFrame()

            if not df_dis_all.empty:
                df_dis_all["_yr"] = df_dis_all["Epid_Tahun"].astype(int)
                df_dis_all["_me"] = df_dis_all["Epid_Minggu"].astype(int).clip(1, 53)
                yrs_avail = sorted(df_dis_all["_yr"].unique().tolist())
                latest_yr = yrs_avail[-1]

                me_axis = list(range(1, 54))
                fig_tr = go.Figure()

                # Plot tahun-tahun sejarah jika tersedia (2022–2025+)
                hist_yrs = [y for y in yrs_avail if y != latest_yr]
                palette_h = ["#94a3b8", "#38bdf8", "#818cf8", "#34d399"]
                for idx_hy, hy in enumerate(hist_yrs[-4:]):
                    s_hy = df_dis_all[df_dis_all["_yr"] == hy].groupby("_me").size()
                    y_vals_h = [int(s_hy.get(m, 0)) for m in me_axis]
                    fig_tr.add_trace(go.Scatter(
                        x=me_axis,
                        y=y_vals_h,
                        mode="lines+markers",
                        name=f"Kes {hy}",
                        line=dict(color=palette_h[idx_hy % len(palette_h)], width=2),
                        marker=dict(size=5),
                    ))

                # Plot tahun semasa & 5-Week Moving Average
                s_cur = df_dis_all[df_dis_all["_yr"] == latest_yr].groupby("_me").size()
                max_me_plot = int(s_cur.index.max()) if not s_cur.empty else 52
                me_cur_axis = list(range(1, max_me_plot + 1))
                y_cur = [int(s_cur.get(m, 0)) for m in me_cur_axis]
                ma5_cur = pd.Series(y_cur).rolling(window=5, min_periods=1).mean().round(2).tolist()

                fig_tr.add_trace(go.Scatter(
                    x=me_cur_axis,
                    y=y_cur,
                    mode="lines+markers",
                    name=f"Kes {latest_yr}",
                    line=dict(color="#dc2626", width=3),
                    marker=dict(size=7),
                ))
                fig_tr.add_trace(go.Scatter(
                    x=me_cur_axis,
                    y=ma5_cur,
                    mode="lines",
                    name="5-Week Moving Average",
                    line=dict(color="#f59e0b", width=2.6, dash="solid"),
                ))

                # Paras Alert & Action (Preset PKC 2026 atau Mean + 1SD / +2SD dinamik)
                meta_d = DISEASE_META.get(trend_target_dis, (None, 72, 14, False, None, None))
                preset_alert, preset_action = meta_d[4], meta_d[5]
                if preset_alert is not None and preset_action is not None:
                    alert_v, action_v = float(preset_alert), float(preset_action)
                    thr_src = "Paras Tetap Buletin PKC"
                elif len(y_cur) >= 6:
                    arr_ref = np.array(y_cur, dtype=float)
                    alert_v = round(float(np.mean(arr_ref) + 1.0 * np.std(arr_ref)), 1)
                    action_v = round(float(np.mean(arr_ref) + 2.0 * np.std(arr_ref)), 1)
                    thr_src = "Dinamik (Mean + 1SD / +2SD)"
                else:
                    alert_v, action_v, thr_src = None, None, ""

                if alert_v is not None and alert_v > 0:
                    fig_tr.add_hline(
                        y=alert_v,
                        line_dash="dash",
                        line_color="#10b981",
                        line_width=1.8,
                        annotation_text=f"Alert Line ({alert_v})",
                        annotation_position="top left",
                    )
                if action_v is not None and action_v > 0:
                    fig_tr.add_hline(
                        y=action_v,
                        line_dash="dot",
                        line_color="#7f1d1d",
                        line_width=2.0,
                        annotation_text=f"Action / Epid Line ({action_v})",
                        annotation_position="top right",
                    )

                fig_tr.update_layout(
                    height=350,
                    xaxis_title="Minggu Epidemiologi (ME 1 – ME 53)",
                    yaxis_title="Bilangan Kes",
                    margin=dict(t=18, b=10, l=10, r=10),
                    paper_bgcolor="rgba(255,255,255,0.75)",
                    plot_bgcolor="rgba(255,255,255,0.55)",
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                )
                st.plotly_chart(fig_tr, use_container_width=True, key=f"w2_dist_trend_{trend_target_dis}")

                last_kes_v = y_cur[-1] if y_cur else 0
                last_ma5_v = ma5_cur[-1] if ma5_cur else 0.0
                st_alert_txt = (
                    "MELEBIHI PARAS ACTION/EPID"
                    if (action_v and last_kes_v >= action_v)
                    else ("MELEBIHI ALERT LINE" if (alert_v and last_kes_v >= alert_v) else "DI BAWAH PARAS AMARAN")
                )
                st.markdown(
                    render_ai_conclusion_box(
                        f"Status Semasa Tren {trend_target_dis} (ME{max_me_plot:02d}/{latest_yr})",
                        f"Minggu terkini merekodkan <b>{last_kes_v} kes</b> berbanding Purata Bergerak 5-Minggu (<b>{last_ma5_v:.1f} kes</b>) — "
                        f"status semasa: <b>{st_alert_txt}</b> {f'({thr_src})' if thr_src else ''}.",
                    ),
                    unsafe_allow_html=True,
                )

            st.markdown("---")

            # --- ANALISIS MENDALAM LOKALITI / INSTITUSI DIPILIH ---
            df_lok_f = (
                df_lok[df_lok["Penyakit"] == sel_lok_dis].copy()
                if (not df_lok.empty and sel_lok_dis != "SEMUA PENYAKIT")
                else df_lok.copy()
            )
            ob_lok = (
                df_ob[df_ob["Lokaliti"] == pilihan_lokaliti].copy()
                if (not df_ob.empty and pilihan_lokaliti)
                else pd.DataFrame()
            )
            if sel_lok_dis != "SEMUA PENYAKIT" and not ob_lok.empty:
                ob_lok = ob_lok[ob_lok["Penyakit"] == sel_lok_dis].copy()

            st.header(f"📍 Analisis Lokaliti & Institusi: {pilihan_lokaliti or 'Tiada Pilihan'}")

            if not ob_lok.empty:
                ob_latest = ob_lok.iloc[-1]
                st.markdown(
                    f'<div class="ep-active-banner">'
                    f'<span>🚨 <b>Rekod Wabak Rasmi ({html.escape(str(ob_latest["No_Rujukan"]))}):</b> '
                    f'<span style="color:#0369a1;font-weight:800;">{html.escape(str(ob_latest["Penyakit"]))}</span> • '
                    f'Premis: <b>{html.escape(str(ob_latest["Jenis_Premis"]))}</b></span>'
                    f'<span>Status: <b>{html.escape(str(ob_latest["Status_Wabak"]))}</b> • '
                    f'Kes: <b>{int(ob_latest["Bil_Kes"])}</b> / Terdedah: <b>{ob_latest["Terdedah"] if pd.notna(ob_latest["Terdedah"]) else "-"}</b> '
                    f'(AR: <b>{ob_latest["Attack_Rate_Pct"] if pd.notna(ob_latest["Attack_Rate_Pct"]) else 0}%</b>) • '
                    f'Laporan Akhir: <b>{html.escape(str(ob_latest["Status_Laporan"]))}</b></span>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

            if not df_lok_f.empty:
                n_tot_l = len(df_lok_f)
                n_dk_l = int((df_lok_f["Status_Kes"] == "DAFTAR KES").sum())
                n_gt72_l = int(df_lok_f["Lewat_72Jam"].sum())
                c7_l = int((df_lok_f["Tkh_Input"] >= (data_ref_date - pd.Timedelta(days=6))).sum())
                p7_l = int(
                    (
                        (df_lok_f["Tkh_Input"] >= (data_ref_date - pd.Timedelta(days=13)))
                        & (df_lok_f["Tkh_Input"] <= (data_ref_date - pd.Timedelta(days=7)))
                    ).sum()
                )
                mom_l = ((c7_l - p7_l) / max(p7_l, 1)) * 100.0
                mom_l_str = f"+{c7_l} baharu" if (p7_l == 0 and c7_l > 0) else f"{mom_l:+.1f}%"

                lk1, lk2, lk3, lk4 = st.columns(4)
                with lk1:
                    st.markdown(
                        build_glass_kpi_html(
                            "Jumlah Notifikasi Lokaliti",
                            f"{n_tot_l:,}",
                            f"Daftar Kes: <b>{n_dk_l:,}</b> • Abai: <b>{int((df_lok_f['Status_Kes']=='ABAI').sum())}</b>",
                            "📋 Beban Kes di Lokaliti / Premis",
                            "Jumlah kumulatif kes yang dilaporkan di lokaliti atau institusi ini.",
                            "Count(Kes di Lokaliti)",
                            f"<b>{n_tot_l} notifikasi</b> ({n_dk_l} Daftar Kes).",
                            extra_linelist_html=build_scrollable_case_linelist_html(df_lok_f, privacy_on, f"Semua Kes di {pilihan_lokaliti}"),
                        ),
                        unsafe_allow_html=True,
                    )
                with lk2:
                    n_ob_l = len(ob_lok)
                    ar_txt = f"{ob_lok['Attack_Rate_Pct'].max():.1f}%" if (not ob_lok.empty and ob_lok["Attack_Rate_Pct"].notna().any()) else "-"
                    st.markdown(
                        build_glass_kpi_html(
                            "Episod Wabak Premis",
                            str(n_ob_l),
                            f"Attack Rate Maks: <b>{ar_txt}</b>",
                            "🏫 Rekod Wabak Institusi / Lokaliti",
                            "Bilangan wabak rasmi yang didaftarkan di premis/lokaliti ini dalam buku kerja Wabak PKC.",
                            "Attack Rate (%) = (Bil. Kes ÷ Jumlah Terdedah) × 100",
                            f"<b>{n_ob_l} episod wabak</b> direkodkan (Attack Rate tertinggi: <b>{ar_txt}</b>).",
                        ),
                        unsafe_allow_html=True,
                    )
                with lk3:
                    pct_ok_l = ((n_dk_l - n_gt72_l) / max(n_dk_l, 1)) * 100.0 if n_dk_l > 0 else 100.0
                    st.markdown(
                        build_glass_kpi_html(
                            "Daftar Kes >72 Jam (Merah)",
                            str(n_gt72_l),
                            f"Daftar Kes ≤72j: <b>{pct_ok_l:.1f}%</b> ({n_dk_l - n_gt72_l}/{n_dk_l})",
                            "⏱️ Analisa Daftar Kes ≤72 Jam di Lokaliti",
                            "Bilangan kes berstatus DAFTAR KES di lokaliti ini yang didaftarkan melebihi 72 jam (>3 hari) selepas Tarikh Input Notifikasi.",
                            "Hari Daftar = Tkh Daftar Kes − Tkh Input > 3 Hari (Khusus DAFTAR KES)",
                            f"<b>{n_gt72_l} daripada {n_dk_l} Daftar Kes</b> melebihi 72 jam ({pct_ok_l:.1f}% patuh ≤72j).",
                            accent_color="#dc2626" if n_gt72_l > 0 else "#059669",
                        ),
                        unsafe_allow_html=True,
                    )
                with lk4:
                    st.markdown(
                        build_glass_kpi_html(
                            "Momentum 7-Hari",
                            mom_l_str,
                            f"7H Kini: <b>{c7_l}</b> vs 7H Lalu: <b>{p7_l}</b>",
                            "📈 Momentum Penularan 7-Hari",
                            "Perubahan kemasukan kes baharu dalam 7 hari terakhir di lokaliti ini.",
                            "((Kes_7H − Kes_7H_Lalu) ÷ max(Kes_7H_Lalu, 1)) × 100",
                            f"7H Kini = <b>{c7_l} kes</b> vs 7H Lalu = <b>{p7_l} kes</b>.",
                            accent_color="#e11d48" if c7_l > p7_l else "#059669",
                        ),
                        unsafe_allow_html=True,
                    )

                # --- KELUK EPIDEMIK DWI-SIRI (MINGGU ONSET VS MINGGU INPUT/DAFTAR) ---
                st.subheader("📊 Keluk Epidemik Dwi-Siri: Minggu Onset vs Minggu Notifikasi/Daftar")
                kes_m_in = df_lok_f["Epid_Minggu"].dropna().astype(int).value_counts().sort_index()
                kes_m_on = df_lok_f["Epid_Minggu_Onset"].dropna().astype(int).value_counts().sort_index()
                all_m_wks = sorted(list(set(kes_m_in.index.tolist()).union(set(kes_m_on.index.tolist()))))

                if all_m_wks:
                    fig_ep_l = go.Figure()
                    fig_ep_l.add_trace(go.Bar(
                        x=[f"ME{w:02d}" for w in all_m_wks],
                        y=[int(kes_m_in.get(w, 0)) for w in all_m_wks],
                        name="Minggu Notifikasi / Daftar",
                        marker_color="rgba(244, 63, 94, 0.80)",
                        text=[int(kes_m_in.get(w, 0)) for w in all_m_wks],
                        textposition="outside",
                    ))
                    fig_ep_l.add_trace(go.Scatter(
                        x=[f"ME{w:02d}" for w in all_m_wks],
                        y=[int(kes_m_on.get(w, 0)) for w in all_m_wks],
                        name="Minggu Onset Gejala",
                        mode="lines+markers",
                        line=dict(color="#0284c7", width=3),
                        marker=dict(size=8),
                    ))
                    fig_ep_l.update_xaxes(type="category")
                    fig_ep_l.update_layout(
                        height=330,
                        margin=dict(t=16, b=10, l=10, r=10),
                        paper_bgcolor="rgba(255,255,255,0.75)",
                        plot_bgcolor="rgba(255,255,255,0.55)",
                        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                    )
                    st.plotly_chart(fig_ep_l, use_container_width=True, key="w2_dual_epicurve")

                st.markdown("---")

                # --- KEUPAYAAN SPATIAL ADAPTIF: HIGH-RISE (BLOK x TINGKAT) ATAU PREMIS / JALAN (LEAFLET) ---
                st.subheader("🏢 Analisis Mikro-Spatial: Struktur Bertingkat / Peta Jalan & Premis")
                df_lok_f[["Blok", "Tingkat"]] = df_lok_f["Alamat"].apply(parse_address)
                valid_hr = df_lok_f[(df_lok_f["Blok"] != "TIDAK PASTI") & (df_lok_f["Tingkat"] != "TIDAK PASTI")]
                is_highrise = len(valid_hr) >= 2

                if is_highrise:
                    ct_bt = pd.crosstab(valid_hr["Tingkat"], valid_hr["Blok"], margins=True, margins_name="JUMLAH")

                    def pad_s(s):
                        return re.sub(r"\d+", lambda m: m.group(0).zfill(5), str(s))

                    t_sorted = sorted(list(ct_bt.index[:-1]), key=pad_s, reverse=True)
                    b_sorted = sorted(list(ct_bt.columns[:-1]), key=pad_s)
                    ct_bt = ct_bt.loc[t_sorted + ["JUMLAH"], b_sorted + ["JUMLAH"]]
                    g_max = max(int(ct_bt.iloc[:-1, :-1].values.max()), 1)

                    def heat_col(v, mx):
                        if v <= 0:
                            return "#ffffff", "#94a3b8"
                        r = v / mx
                        if r >= 0.75:
                            return "#991b1b", "#ffffff"
                        if r >= 0.45:
                            return "#ef4444", "#ffffff"
                        return "#fecaca", "#0f172a"

                    hdr_bt = "".join(f'<th style="background:#f1f5f9;padding:6px 9px;border:1px solid #cbd5e1;">{html.escape(str(c))}</th>' for c in ct_bt.columns)
                    rows_bt = []
                    for t_l in ct_bt.index:
                        is_tot = t_l == "JUMLAH"
                        tds = [f'<td style="background:#f8fafc;font-weight:700;text-align:left;padding:6px 9px;border:1px solid #e2e8f0;">{html.escape(str(t_l))}</td>']
                        for b_l in ct_bt.columns:
                            v_c = int(ct_bt.loc[t_l, b_l])
                            if is_tot or b_l == "JUMLAH":
                                tds.append(f'<td style="background:#f8fafc;font-weight:700;padding:6px 9px;border:1px solid #e2e8f0;">{v_c}</td>')
                            elif v_c > 0:
                                bg_c, fg_c = heat_col(v_c, g_max)
                                sub_cell = valid_hr[(valid_hr["Blok"] == b_l) & (valid_hr["Tingkat"] == t_l)]
                                bbl = build_scrollable_case_linelist_html(sub_cell, privacy_on, f"Blok {b_l}, Tingkat {t_l}")
                                tds.append(
                                    f'<td class="sw-cnt-link" style="background:{bg_c} !important;color:{fg_c} !important;font-weight:800;padding:6px 9px;border:1px solid #e2e8f0;">'
                                    f'{v_c}<div class="ai-tooltip-bubble"><div class="tooltip-title">🏢 Blok {html.escape(str(b_l))}, Tingkat {html.escape(str(t_l))}</div>'
                                    f'<div class="tooltip-section">{bbl}</div></div></td>'
                                )
                            else:
                                tds.append('<td style="background:#ffffff;color:#cbd5e1;padding:6px 9px;border:1px solid #e2e8f0;">0</td>')
                        rows_bt.append(f"<tr>{''.join(tds)}</tr>")

                    st.markdown(
                        '<div class="sw-wrapper">'
                        '<div style="font-size:0.78rem;color:#475569;margin-bottom:6px;">💡 <i>Klik atau arahkan kursor pada sel berwarna (>0) untuk melihat senarai penuh pesakit & status Hari Tindakan.</i></div>'
                        f'<table><thead><tr><th style="background:#f1f5f9;text-align:left;padding:6px 9px;border:1px solid #cbd5e1;">Tingkat \\ Blok</th>{hdr_bt}</tr></thead>'
                        f'<tbody>{"".join(rows_bt)}</tbody></table></div>',
                        unsafe_allow_html=True,
                    )
                else:
                    col_lf, col_ad = st.columns([1.25, 1.0])
                    gps_l = df_lok_f[
                        df_lok_f["Lat"].notna()
                        & df_lok_f["Lng"].notna()
                        & (df_lok_f["Lat"] > 1.0)
                        & (df_lok_f["Lng"] > 99.0)
                    ]
                    with col_lf:
                        if not gps_l.empty:
                            clat, clng = float(gps_l["Lat"].median()), float(gps_l["Lng"].median())
                            pts_js = []
                            for _, rg in gps_l.iterrows():
                                nm_m = html.escape(mask_patient_name(rg["Nama_Pesakit"], privacy_on))
                                p_col = "#dc2626" if bool(rg["Lewat_72Jam"]) else "#0284c7"
                                pop = f"<b>{nm_m}</b><br>{html.escape(str(rg['Penyakit']))} ({html.escape(str(rg['Status_Kes']))})<br>Input: {fmt_date_short(rg['Tkh_Input'])} • {int(rg['Hari_Tindakan'])} hari"
                                pts_js.append({"lat": float(rg["Lat"]), "lng": float(rg["Lng"]), "color": p_col, "popup": pop})
                            leaflet_doc = f"""
                            <!DOCTYPE html><html><head><meta charset="utf-8"/>
                            <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"/>
                            <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
                            <style>html,body,#m{{margin:0;padding:0;width:100%;height:360px;border-radius:14px;}}</style></head>
                            <body><div id="m"></div><script>
                            const map = L.map('m').setView([{clat}, {clng}], 17);
                            const osm = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{maxZoom:19}}).addTo(map);
                            const sat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{maxZoom:19}});
                            L.control.layers({{"🗺️ Jalan (OSM)": osm, "🛰️ Satelit (Esri)": sat}}).addTo(map);
                            L.circle([{clat}, {clng}], {{radius:200, color:'#dc2626', weight:1.6, dashArray:'6,6', fillOpacity:0.06}}).addTo(map);
                            const pts = {json.dumps(pts_js)};
                            pts.forEach(p => L.circleMarker([p.lat, p.lng], {{radius:8, fillColor:p.color, color:'#fff', weight:2, fillOpacity:0.9}}).addTo(map).bindPopup(p.popup));
                            </script></body></html>
                            """
                            components.html(leaflet_doc, height=370)
                            st.link_button(
                                "📍 Buka Lokasi di Google Maps (Navigasi Siasatan Lapangan)",
                                url=f"https://www.google.com/maps?q={clat:.6f},{clng:.6f}",
                                use_container_width=True,
                            )
                        else:
                            st.info("Tiada koordinat GPS individu bagi premis ini; rujuk jadual alamat & senarai kes di sebelah kanan.")

                    with col_ad:
                        addr_grp = df_lok_f.groupby("Alamat").size().reset_index(name="Bil. Kes").sort_values("Bil. Kes", ascending=False).head(12)
                        st.markdown(
                            build_ai_hover_card_html(
                                "w2_addr_card",
                                "🛣️ Pecahan Alamat / Kelas / Unit Terlibat",
                                df_to_styled_html_table(addr_grp),
                                "🏫 Senarai Kes Mengikut Alamat / Premis",
                                "Menunjukkan tumpuan kes mengikut alamat atau sub-unit premis.",
                                "Count(Kes) mengikut Alamat",
                                build_scrollable_case_linelist_html(df_lok_f, privacy_on, f"Senarai Kes {pilihan_lokaliti}"),
                            ),
                            unsafe_allow_html=True,
                        )

                # --- SEMAKAN PERTINDIHAN 5 KES TERKINI (INPUT/DAFTAR VS ONSET) ---
                st.markdown("---")
                st.subheader("🔎 Semakan 5 Kes Terkini (Pertindihan Input Terkini vs Onset Gejala Terbaharu)")
                t5_in = df_lok_f.sort_values("Tkh_Input", ascending=False).head(5).copy()
                t5_on = df_lok_f.sort_values("Tkh_Onset", ascending=False).head(5).copy()
                overlap_ids = set(t5_in["Record_ID"]).intersection(set(t5_on["Record_ID"]))

                for d_tmp in (t5_in, t5_on):
                    d_tmp["Nama"] = [mask_patient_name(n, privacy_on) for n in d_tmp["Nama_Pesakit"]]
                    d_tmp["Input"] = [fmt_date_short(d) for d in d_tmp["Tkh_Input"]]
                    d_tmp["Onset"] = [fmt_date_short(d) for d in d_tmp["Tkh_Onset"]]

                c_t5a, c_t5b = st.columns(2)
                with c_t5a:
                    st.markdown("**5 Kes Input / Daftar Terkini**")
                    st.dataframe(t5_in[["Nama", "Penyakit", "Input", "Status_Kes", "Hari_Tindakan"]], use_container_width=True, hide_index=True)
                with c_t5b:
                    st.markdown("**5 Kes Onset Gejala Terbaharu**")
                    st.dataframe(t5_on[["Nama", "Penyakit", "Onset", "Status_Kes", "Hari_Tindakan"]], use_container_width=True, hide_index=True)

                if overlap_ids:
                    st.warning(f"⚡ **{len(overlap_ids)} kes bertindih** antara Input Terkini dan Onset Terbaharu — menandakan transmisi aktif sedang berlaku di lokaliti/institusi ini.")
            else:
                st.info("Pilih lokaliti atau penyakit lain untuk melihat butiran kes individu.")

        # =========================================================
        # WORKSPACE 3: PUSAT ANALISIS AI, KPI POA CDC 2026 & AUDIT AKTA 342 / >72 JAM
        # =========================================================
        elif st.session_state.active_workspace_view == VIEW_AI:
            st.header("🧠 Pusat Analisis AI, Pematuhan POA CDC 2026 & Audit Kelewatan")
            st.caption("Arahkan kursor atau klik pada mana-mana kad/graf untuk membuka gelembung audit formula & senarai kes di sebelah sisi tanpa menghalang visualisasi.")

            poa_periods = {
                "Keseluruhan Tahun Semasa": "ALL",
                "Suku Pertama / Q1 (ME01 – ME13)": "Q1",
                "Suku Kedua / Q2 (ME14 – ME26)": "Q2",
                "Suku Ketiga / Q3 (ME27 – ME39)": "Q3",
                "Suku Keempat / Q4 (ME40 – ME53)": "Q4",
                "Kumulatif Q1–Q3 (ME01 – ME39)": "Q1_Q3",
            }
            ai_c1, ai_c2 = st.columns([1.4, 1.4])
            with ai_c1:
                sel_poa_lbl = st.selectbox("📅 Tempoh Penilaian KPI POA CDC 2026:", options=list(poa_periods.keys()), index=0, key="ai_poa_per_box")
            with ai_c2:
                fc_dis_opts = ["SEMUA PENYAKIT"] + (sorted(df["Penyakit"].dropna().unique().tolist()) if not df.empty else [])
                fc_idx = fc_dis_opts.index(sel_dis_global) if sel_dis_global in fc_dis_opts else 0
                sel_fc_dis = st.selectbox("🦠 Sasaran Penyakit untuk Ramalan 4 Minggu (95% CI):", options=fc_dis_opts, index=fc_idx, key="ai_fc_dis_box")

            ai_analytics = compute_ai_surveillance_analytics(
                df,
                df_ob,
                df_lok,
                pilihan_lokaliti,
                data_ref_date,
                poa_period_code=poa_periods[sel_poa_lbl],
                focus_disease=sel_fc_dis,
                privacy_on=privacy_on,
            )

            ai_t1, ai_t2, ai_t3 = st.tabs([
                "📈 Ramalan 4 Minggu (95% CI) & Matriks Risiko",
                "📋 Pencapaian POA CDC 2026 & Audit Lewat (>24j / >72j)",
                "🎯 Soal Jawab AI & Pelan Tindakan",
            ])

            with ai_t1:
                cf1, cf2 = st.columns([1.4, 1.0])
                with cf1:
                    w_df = ai_analytics["weekly_df"]
                    fc_df = ai_analytics["df_forecast"]
                    slp = ai_analytics["slope_per_week"]
                    serr = ai_analytics["s_err"]
                    rsq = ai_analytics["r_squared"]
                    nfit = ai_analytics["n_fit_weeks"]

                    if not w_df.empty and not fc_df.empty:
                        h_tail = w_df.tail(16)
                        st.markdown(
                            build_graph_info_strip_html(
                                f"📈 Unjuran 4 Minggu ({sel_fc_dis}) + 5-Week MA & 95% CI",
                                "📈 Regresi Linear OLS, Purata Bergerak 5-Minggu & 95% CI",
                                "Mengunjurkan beban kes mingguan bagi 4 minggu epid hadapan menggunakan regresi OLS dan taburan-t pada tahap keyakinan 95%.",
                                "ŷ_{t+k} = a + b(x_n + k)  |  95% CI = ŷ ± t_{α/2, n−2} · s_e√(1 + 1/n + (x−x̄)²/Sxx)",
                                f"Kecerunan (b) = <b>{slp:+.2f} kes/minggu</b> | s_e = <b>{serr:.2f}</b> | R² = <b>{rsq:.3f}</b> ({nfit} minggu)",
                            ),
                            unsafe_allow_html=True,
                        )
                        fig_fc = go.Figure()
                        fig_fc.add_trace(go.Scatter(x=h_tail["Minggu"], y=h_tail["Kes"], mode="lines+markers", name="Kes Sebenar", line=dict(color="#2563eb", width=2.5)))
                        fig_fc.add_trace(go.Scatter(x=h_tail["Minggu"], y=h_tail["MA_5W"], mode="lines", name="5-Week Moving Avg", line=dict(color="#f59e0b", width=2)))
                        cx = [h_tail["Minggu"].iloc[-1]] + fc_df["Minggu"].tolist()
                        cy = [float(h_tail["Kes"].iloc[-1])] + fc_df["Unjuran Kes"].tolist()
                        chi = [float(h_tail["Kes"].iloc[-1])] + fc_df["95% CI Atas"].tolist()
                        clo = [float(h_tail["Kes"].iloc[-1])] + fc_df["95% CI Bawah"].tolist()
                        fig_fc.add_trace(go.Scatter(x=cx + cx[::-1], y=chi + clo[::-1], fill="toself", fillcolor="rgba(239,68,68,0.16)", line=dict(color="rgba(255,255,255,0)"), hoverinfo="skip", name="95% CI"))
                        fig_fc.add_trace(go.Scatter(x=cx, y=cy, mode="lines+markers", name="Unjuran 4 Minggu", line=dict(color="#dc2626", width=2.6, dash="dash"), marker=dict(size=8, symbol="diamond")))
                        fig_fc.update_layout(height=350, margin=dict(t=16, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
                        st.plotly_chart(fig_fc, use_container_width=True, key="ai_main_fc_plot")

                        tot_4w = round(float(fc_df["Unjuran Kes"].sum()), 1)
                        st.markdown(
                            build_ai_hover_card_html(
                                "ai_fc_card",
                                f"📅 Jadual Ramalan 4 Minggu Hadapan ({sel_fc_dis})",
                                df_to_styled_html_table(fc_df),
                                "📅 Butiran Unjuran Mingguan (95% CI)",
                                "Menunjukkan anggaran titik serta batas bawah dan atas 95% CI bagi setiap minggu epid hadapan.",
                                "Jumlah 4 Minggu = Σ ŷ_{t+k}",
                                f"Kumulatif 4 minggu hadapan diunjurkan sebanyak <b>{tot_4w} kes</b>.",
                                f"<b>📌 Kesimpulan:</b> Trend semasa bergerak pada kadar <b>{slp:+.2f} kes/minggu</b> dengan jangkaan <b>{tot_4w} kes</b> dalam 4 minggu akan datang.",
                            ),
                            unsafe_allow_html=True,
                        )
                    else:
                        st.info("Data mingguan tidak mencukupi bagi penyakit ini untuk menjana regresi 4 minggu.")

                with cf2:
                    df_ar = ai_analytics["df_active_risk"]
                    if not df_ar.empty:
                        top_r = df_ar.iloc[0]
                        st.markdown(
                            build_graph_info_strip_html(
                                "🎯 Matriks Triaj Wabak & Kluster Aktif (0–100)",
                                "🎯 Indeks Triaj CDC (0–100) & Unjuran Poisson +14 Hari",
                                "Menggabungkan halaju/Attack Rate (35m), saiz & lonjakan kes (30m), risiko premis institusi (20m), dan keutamaan penyakit (15m).",
                                "Skor = min(100, P_vel + P_kes + P_institusi + Bonus)  |  +14h = 14λ ± 1.96√(14λ)",
                                f"Keutamaan #1: <b>{html.escape(top_r['Lokaliti'])} ({top_r['Penyakit']})</b> — Skor <b>{top_r['Skor Risiko']}/100</b>",
                            ),
                            unsafe_allow_html=True,
                        )
                        fig_sc = px.scatter(
                            df_ar,
                            x="Tempoh (Hari)",
                            y="Velocity (Kes/Hari)",
                            size=df_ar["Unjuran +14 Hari"].clip(lower=1.0),
                            color="Tahap Risiko",
                            hover_name="Lokaliti",
                            hover_data={"Penyakit": True, "Jumlah Kes": True, "Skor Risiko": True, "95% CI (+14 Hari)": True},
                            color_discrete_map={"KRITIKAL": "#dc2626", "TINGGI": "#f59e0b", "SEDERHANA": "#0284c7"},
                        )
                        fig_sc.update_layout(height=350, margin=dict(t=16, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
                        st.plotly_chart(fig_sc, use_container_width=True, key="ai_risk_matrix_plot")

                        rk_b = {"Tahap Risiko": {"KRITIKAL": ("#fee2e2", "#991b1b"), "TINGGI": ("#fef3c7", "#92400e"), "SEDERHANA": ("#e0f2fe", "#075985")}}
                        st.markdown(
                            build_ai_hover_card_html(
                                "ai_rk_tbl",
                                "🚨 Senarai Keutamaan Triaj Wabak & Kluster",
                                df_to_styled_html_table(df_ar[["Penyakit", "Lokaliti", "Tahap Risiko", "Skor Risiko", "95% CI (+14 Hari)"]], badge_cols=rk_b),
                                "🚨 Skor Risiko & Unjuran +14 Hari",
                                "Panduan pengagihan segera pasukan PPKP ke premis/lokaliti paling kritikal.",
                                "KRITIKAL ≥70 | TINGGI 45–69 | SEDERHANA <45",
                                f"Terdapat <b>{int((df_ar['Tahap Risiko']=='KRITIKAL').sum())} item Kritikal</b> dan <b>{int((df_ar['Tahap Risiko']=='TINGGI').sum())} Tinggi</b>.",
                            ),
                            unsafe_allow_html=True,
                        )
                    else:
                        st.success("Tiada kluster atau wabak berisiko aktif dikesan pada masa ini.")

            with ai_t2:
                ai_t2_sec = render_ai_t2_module_navigator(locals().get("ai_analytics"), df_ob, curr_yr, data_ref_date, today_my)
                cp1, cp2 = st.columns([1.2, 1.0])
                df_poa_k = ai_analytics["df_poa_kpis"]
                poa_m = ai_analytics["poa_meta"]

                with cp1:
                    if not df_poa_k.empty:
                        st.markdown(
                            build_graph_info_strip_html(
                                f"📋 Pencapaian KPI POA CDC 2026 vs Sasaran ({sel_poa_lbl})",
                                "📋 Metodologi Rasmi Pelan Tindakan CDC 2026 (JKWPKL&P / PKC)",
                                "Menilai pematuhan SLA KRM & Tifoid ≤24j (≥95%), HFMD Daftar ≤72j (≥90%) & Notif ≤24j (≥97%), COVID-19 Notif ≤24j (≥70%), Leptospirosis Daftar ≤7h (≥95%), Measles ≤48j (≥85%), dan Laporan Akhir Wabak (100%).",
                                "Varians = Bil. Kes Patuh − ⌈(Sasaran% ÷ 100) × Jumlah Kes Layak⌉",
                                f"Tindakan Global ≤72 Jam: <b>{poa_m['sla_72j_pct']}%</b> ({poa_m['sla_72j_num']:,}/{poa_m['sla_72j_den']:,})",
                            ),
                            unsafe_allow_html=True,
                        )
                        fig_poa = go.Figure()
                        fig_poa.add_trace(go.Bar(
                            x=df_poa_k["Kod"],
                            y=df_poa_k["Pencapaian (%)"],
                            name="Pencapaian (%)",
                            marker_color=["#ef4444" if s == "TIDAK TERCAPAI" else "#10b981" for s in df_poa_k["Status POA"]],
                            text=df_poa_k["Pencapaian (%)"].apply(lambda v: f"{v:.1f}%"),
                            textposition="outside",
                        ))
                        fig_poa.add_trace(go.Scatter(
                            x=df_poa_k["Kod"],
                            y=df_poa_k["Sasaran (%)"],
                            name="Sasaran POA (%)",
                            mode="lines+markers",
                            line=dict(color="#0f172a", width=2.2, dash="dash"),
                        ))
                        fig_poa.update_yaxes(range=[0, 115])
                        fig_poa.update_layout(height=330, margin=dict(t=16, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
                        st.plotly_chart(fig_poa, use_container_width=True, key="ai_poa_cdc_bar")

                        render_poa_interactive_table_and_drilldown(
                            df_poa_k, poa_m, sel_poa_lbl, key_prefix="main_tab2"
                        )

                with cp2:
                    df_su_c = ai_analytics["df_subunit_corr"]
                    df_prs = ai_analytics["df_pearson"]
                    if not df_su_c.empty:
                        fig_su = px.bar(
                            df_su_c,
                            x="Sub-Unit",
                            y=["Pematuhan ≤72j (%)", "Lengah Onset→Notif (Hari)"],
                            barmode="group",
                            text_auto=True,
                            color_discrete_sequence=["#0284c7", "#f59e0b"],
                        )
                        fig_su.update_layout(height=330, margin=dict(t=16, b=10, l=10, r=10), paper_bgcolor="rgba(255,255,255,0.75)", plot_bgcolor="rgba(255,255,255,0.55)", legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0))
                        st.plotly_chart(fig_su, use_container_width=True, key="ai_su_comp_bar")

                        p_blk = (
                            "<div style='margin-top:8px;font-weight:700;'>Pekali Korelasi Pearson Wabak (r):</div>" + df_to_styled_html_table(df_prs)
                            if not df_prs.empty
                            else ""
                        )
                        st.markdown(
                            build_ai_hover_card_html(
                                "ai_su_tbl_card",
                                "📊 Prestasi Mengikut Sub-Unit & Korelasi Wabak (r)",
                                df_to_styled_html_table(df_su_c) + p_blk,
                                "📊 Perbandingan Sub-Unit & Korelasi Wabak",
                                "Membandingkan kepantasan penyelesaian ≤72 jam dan lengah pesakit mendapatkan rawatan merentas sub-unit.",
                                "r = Cov(X,Y) ÷ (σ_X · σ_Y)",
                                f"Sub-unit dianalisis: <b>{len(df_su_c)} sub-unit</b>.",
                            ),
                            unsafe_allow_html=True,
                        )

                # --- AUDIT FASILITI LEWAT NOTIFIKASI (>24 JAM / AKTA 342) & AUDIT DALAMAN >72 JAM ---
                st.markdown("---")
                st.subheader(f"🚨 Audit Pematuhan Seksyen 10(2) Akta 342 (>24 Jam) & Audit Dalaman Tindakan >72 Jam ({sel_poa_lbl})")

                df_off_s = ai_analytics["df_offenders_sum"]
                df_off_d = ai_analytics["df_offenders_det"]
                df_sla_i = ai_analytics["df_sla_internal"]
                off_m = ai_analytics["offenders_meta"]

                ak1, ak2, ak3, ak4 = st.columns(4)
                with ak1:
                    st.markdown(build_glass_kpi_html("Notifikasi Lewat Fasiliti (>24j)", str(off_m["total_late"]), f"Melibatkan <b>{off_m['total_facilities']} fasiliti</b>", "🚨 Kelewatan Notifikasi >24 Jam (Akta 342)", "Kes penyakit wajib notifikasi 24 jam yang dilaporkan lewat melebihi 1 hari daripada Tarikh Diagnosis.", "Tkh Notifikasi − Tkh Diagnosis > 1 Hari", f"<b>{off_m['total_late']} kes lewat</b> dikesan.", accent_color="#dc2626" if off_m["total_late"] > 0 else "#059669"), unsafe_allow_html=True)
                with ak2:
                    st.markdown(build_glass_kpi_html("Sektor Fasiliti (Awam / Swasta)", f"{off_m['n_public']} / {off_m['n_private']}", f"Awam: <b>{off_m['n_public']}</b> • Swasta: <b>{off_m['n_private']}</b>", "🏥 Pecahan Sektor Pemberitahu Lewat", "Memudahkan sasaran pemeriksaan penguatkuasaan klinik swasta vs surat teguran fasiliti awam.", "Pengelasan Sektor Kemudahan Kesihatan", f"Awam: <b>{off_m['n_public']}</b> | Swasta: <b>{off_m['n_private']}</b>."), unsafe_allow_html=True)
                with ak3:
                    st.markdown(build_glass_kpi_html("Pesalah Berulang (≥2 Kali)", str(off_m["n_repeated_period"]), f"Berulang Sejarah: <b>{off_m['n_repeated_hist']}</b>", "🔁 Klinik / Hospital Pesalah Berulang", "Fasiliti yang lewat ≥2 kali dalam tempoh semasa disyorkan untuk siasatan Seksyen 10(2) Akta 342 / kompaun.", "Count(Lewat Tempoh Semasa) ≥ 2", f"<b>{off_m['n_repeated_period']} fasiliti</b> berstatus Pesalah Berulang.", accent_color="#dc2626" if off_m["n_repeated_period"] > 0 else "#059669"), unsafe_allow_html=True)
                with ak4:
                    st.markdown(build_glass_kpi_html("Tindakan Dalaman >72 Jam", str(off_m["internal_gt72"]), "Daftar Notif → Daftar Kes/Abai >3h", "🔴 Audit Dalaman Hari Tindakan >72 Jam", "Kes yang mengambil masa melebihi 72 jam (>3 hari) untuk diselesaikan oleh pegawai penyiasat.", "Hari Tindakan > 3 Hari", f"<b>{off_m['internal_gt72']} kes</b> melebihi 72 jam.", accent_color="#dc2626" if off_m["internal_gt72"] > 0 else "#059669"), unsafe_allow_html=True)

                aud_c1, aud_c2 = st.columns(2)
                with aud_c1:
                    off_b = {
                        "Status Pesalah": {"PESALAH BERULANG": ("#fee2e2", "#991b1b"), "BERULANG (SEJARAH)": ("#fef3c7", "#92400e"), "KESALAHAN PERTAMA": ("#e0f2fe", "#075985")},
                        "Sektor": {"AWAM": ("#dbeafe", "#1e40af"), "SWASTA": ("#fce7f3", "#9d174d")},
                    }
                    st.markdown(
                        build_ai_hover_card_html(
                            "aud_fac_card",
                            "🏥 Senarai Fasiliti Lewat Notifikasi (>24 Jam) & Cadangan Akta 342",
                            df_to_styled_html_table(df_off_s.head(20), badge_cols=off_b),
                            "🏥 Audit Pematuhan Fasiliti Pemberitahu",
                            "Menyenaraikan hospital dan klinik yang lewat menotifikasi kes wajib 24 jam.",
                            "Tkh Notifikasi − Tkh Diagnosis > 1 Hari",
                            f"Jumlah fasiliti terlibat: <b>{len(df_off_s)}</b>.",
                        ),
                        unsafe_allow_html=True,
                    )
                    if not df_off_d.empty:
                        st.download_button(
                            "📥 Muat Turun Log Fasiliti Lewat Notifikasi (.CSV untuk Surat Teguran / Akta 342)",
                            data=df_to_excel_safe_csv_bytes(df_off_d),
                            file_name=f"Audit_Fasiliti_Lewat_Akta342_{curr_yr}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )

                with aud_c2:
                    st.markdown(
                        build_ai_hover_card_html(
                            "aud_int_card",
                            "🔴 Senarai Kes Tindakan Dalaman >72 Jam (>3 Hari — Merah)",
                            df_to_styled_html_table(df_sla_i.head(20), red_if_gt3_col="Hari Tindakan"),
                            "🔴 Audit Dalaman SLA >72 Jam Mengikut Sub-Unit & IO",
                            "Memaparkan kes yang melebihi tempoh 72 jam dari Tarikh Input Notifikasi hingga selesai Daftar Kes / Abai.",
                            "Hari Tindakan = Tkh Tindakan Akhir − Tkh Input > 3 Hari",
                            f"Jumlah kes >72 jam: <b>{len(df_sla_i)} kes</b>.",
                        ),
                        unsafe_allow_html=True,
                    )
                    if not df_sla_i.empty:
                        st.download_button(
                            "📥 Muat Turun Senarai Kes Tindakan >72 Jam (.CSV Semakan PPKP)",
                            data=df_to_excel_safe_csv_bytes(df_sla_i),
                            file_name=f"Audit_Tindakan_Melebihi_72Jam_{curr_yr}.csv",
                            mime="text/csv",
                            use_container_width=True,
                        )

                if df_enf_342 is not None and not df_enf_342.empty:
                    with st.expander(f"⚖️ Rekod Penguatkuasaan Klinik Seksyen 10(2) Akta 342 Sedia Ada ({len(df_enf_342)} Pemeriksaan)"):
                        st.dataframe(df_enf_342, use_container_width=True, hide_index=True)

               # --- PENANDA AKHIR MODUL 1 & PENGAWAL PAPARAN MODUL 2, 3 & 4 ---
                st.markdown('<div id="sw-mod1-end"></div>', unsafe_allow_html=True)

                _def_lap_dt = today_my.date() if today_my >= data_ref_date else data_ref_date.date()
                lap_eval_dt = st.session_state.get("ai_lap_akhir_eval_dt", _def_lap_dt)
                df_ob_eval = df_ob[df_ob["Epid_Tahun"] == curr_yr].copy() if not df_ob.empty else pd.DataFrame()
                df_lap_audit, df_lap_io, lap_meta = compute_final_report_delay_audit(df_ob_eval, pd.Timestamp(lap_eval_dt))

                if ai_t2_sec in (AI_T2_MOD_LAP, AI_T2_MOD_ALL):
                    if ai_t2_sec == AI_T2_MOD_ALL:
                        st.markdown("---")
                    st.subheader("📑 POA Survelan 2026 (Bidang 2): Prestasi Laporan Akhir Wabak ≤ 30 Hari dari Tarikh Tamat Wabak")

                    lap_ref_col1, lap_ref_col2 = st.columns([1.3, 1.7])
                    with lap_ref_col1:
                        lap_eval_dt = st.date_input(
                            "📅 Tarikh Penilaian Semasa:",
                            value=_def_lap_dt,
                            key="ai_lap_akhir_eval_dt",
                        )
                    with lap_ref_col2:
                        lap_filter_mode = st.selectbox(
                            "🗂️ Tapis Senarai Laporan Akhir Wabak:",
                            options=[
                                "Belum Dihantar Sahaja (Tindakan Segera IO)",
                                "Semua Tidak Capai ≤30 Hari (Belum Hantar + Selesai >30 Hari dari Tamat)",
                                "Semua Rekod Wabak Tahun Semasa (Keseluruhan)",
                            ],
                            index=0,
                            key="ai_lap_akhir_filter_mode",
                        )

                    df_lap_audit, df_lap_io, lap_meta = compute_final_report_delay_audit(df_ob_eval, pd.Timestamp(lap_eval_dt))

                    lk_a1, lk_a2, lk_a3, lk_a4 = st.columns(4)
                    with lk_a1:
                        st.markdown(
                            build_glass_kpi_html(
                                "Pencapaian ≤30h (vs PKD 95%)",
                                f"{lap_meta['pct_30d']:.1f}%",
                                f"PKD 95%: <b>{lap_meta['status_pkd_95']}</b> ({lap_meta['patuh_30d_num']}/{lap_meta['tamat_den']} • Varians {lap_meta['gap_pkd_95']:+d})",
                                "🎯 Sasaran PKD / JKN (≥95%) — Laporan Akhir ≤30 Hari dari Tamat",
                                "Mengukur peratus laporan akhir wabak tahun semasa yang diterima dalam tempoh ≤30 hari daripada Tarikh Tamat Wabak berbanding sasaran PKD/JKN (95%). Wabak masih AKTIF dikecualikan daripada penyebut.",
                                "(Bil. Laporan Akhir Diterima ≤30 Hari dari Tarikh Tamat ÷ Jumlah Wabak Tamat) × 100%",
                                f"<b>Pengangka:</b> {lap_meta['patuh_30d_num']} laporan patuh ≤30h ÷ <b>Penyebut:</b> {lap_meta['tamat_den']} wabak tamat ({lap_meta['aktif_excl']} aktif dikecualikan) = <b>{lap_meta['pct_30d']:.2f}%</b> (Perlu ≥{lap_meta['req_pkd_95']} laporan untuk 95%).",
                                accent_color="#059669" if lap_meta["pct_30d"] >= 95.0 else "#dc2626",
                            ),
                            unsafe_allow_html=True,
                        )
                    with lk_a2:
                        st.markdown(
                            build_glass_kpi_html(
                                "Penanda Aras CPRC KKM (85%)",
                                lap_meta["status_kkm_85"],
                                f"Min KKM (85%): <b>{lap_meta['req_kkm_85']} laporan</b> (Varians <b>{lap_meta['gap_kkm_85']:+d}</b>)",
                                "🏛️ Sasaran CPRC KKM (≥85%) — Laporan Akhir ≤30 Hari dari Tamat",
                                "Menilai prestasi semasa PKD berbanding sasaran kebangsaan CPRC KKM iaitu sekurang-kurangnya 85% laporan akhir wabak dihantar dalam tempoh 30 hari dari tarikh tamat wabak.",
                                "Varians KKM = Bil. Patuh ≤30h − ⌈0.85 × Jumlah Wabak Tamat⌉",
                                f"Pencapaian <b>{lap_meta['pct_30d']:.2f}%</b> ({lap_meta['patuh_30d_num']}/{lap_meta['tamat_den']}) berbanding minimum KKM <b>{lap_meta['req_kkm_85']} laporan</b> = <b>{lap_meta['status_kkm_85']} ({lap_meta['gap_kkm_85']:+d})</b>.",
                                accent_color="#059669" if lap_meta["pct_30d"] >= 85.0 else "#dc2626",
                            ),
                            unsafe_allow_html=True,
                        )
                    with lk_a3:
                        st.markdown(
                            build_glass_kpi_html(
                                "Wabak Tamat Belum Hantar",
                                str(lap_meta["belum_tamat_total"]),
                                f"Lewat >30h: <b style='color:#dc2626;'>{lap_meta['belum_lewat_30d']}</b> • Zon JKN (26–30h): <b>{lap_meta['belum_zon_jkn_25d']}</b>",
                                "⏳ Laporan Akhir Wabak Tamat Yang Belum Dihantar",
                                "Memecahkan laporan wabak tamat yang belum dihantar kepada yang telah melepasi 30 hari KKM, yang berada dalam zon amaran 26–30 hari (melepasi buffer +25 hari JKN), dan yang masih ≤25 hari.",
                                "Due JKN = Tarikh Tamat + 25 Hari  |  Last Hantar KKM = Tarikh Tamat + 29 Hari (30h Inklusif)",
                                f"Lewat >30h KKM: <b>{lap_meta['belum_lewat_30d']}</b> | Zon Amaran JKN (26–30h): <b>{lap_meta['belum_zon_jkn_25d']}</b> | Dalam Tempoh (≤25h): <b>{lap_meta['belum_dalam_tempoh']}</b>.",
                                accent_color="#dc2626" if lap_meta["belum_lewat_30d"] > 0 else ("#d97706" if lap_meta["belum_tamat_total"] > 0 else "#059669"),
                            ),
                            unsafe_allow_html=True,
                        )
                    with lk_a4:
                        st.markdown(
                            build_glass_kpi_html(
                                "Selesai Tetapi >30 Hari",
                                str(lap_meta["selesai_lewat_30d"]),
                                f"Maks lewat direkodkan: <b>{lap_meta['max_hari_lewat']} hari</b>",
                                "🟠 Laporan Selesai Tetapi Melebihi Had 30 Hari dari Tamat",
                                "Laporan akhir yang telah selesai dimuat naik tetapi tarikh penghantarannya melebihi 30 hari daripada Tarikh Tamat Wabak (tidak dikira dalam pengangka POA).",
                                "Tempoh Hantar = Tarikh Upload Laporan − Tarikh Tamat Wabak > 30 Hari",
                                f"<b>{lap_meta['selesai_lewat_30d']} laporan selesai</b> dihantar melebihi 30 hari selepas tarikh wabak tamat.",
                                accent_color="#d97706" if lap_meta["selesai_lewat_30d"] > 0 else "#059669",
                            ),
                            unsafe_allow_html=True,
                        )

                    if not df_lap_audit.empty:
                        if "Belum Dihantar Sahaja" in lap_filter_mode:
                            df_lap_view = df_lap_audit[df_lap_audit["Status Laporan"] == "BELUM DIHANTAR"].copy()
                        elif "Semua Tidak Capai" in lap_filter_mode:
                            df_lap_view = df_lap_audit[
                                (df_lap_audit["Status Wabak"] == "TAMAT")
                                & (df_lap_audit["Kategori POA"] != "PATUH POA (≤30H DARI TAMAT)")
                            ].copy()
                        else:
                            df_lap_view = df_lap_audit.copy()

                        lc_1, lc_2 = st.columns([0.95, 1.35])
                        with lc_1:
                            if not df_lap_io.empty:
                                plot_io = df_lap_io.sort_values(
                                    by=["Belum Hantar (Lewat >30h)", "Selesai (>30h)", "Patuh (≤30h)"],
                                    ascending=[True, True, True],
                                )
                                fig_lap_io = go.Figure()
                                fig_lap_io.add_trace(go.Bar(
                                    y=plot_io["Pegawai Penyiasat (IO)"],
                                    x=plot_io["Belum Hantar (Lewat >30h)"],
                                    orientation="h",
                                    name="Belum Hantar (>30h KKM)",
                                    marker_color="#dc2626",
                                ))
                                fig_lap_io.add_trace(go.Bar(
                                    y=plot_io["Pegawai Penyiasat (IO)"],
                                    x=plot_io["Belum Hantar (≤30h)"],
                                    orientation="h",
                                    name="Belum Hantar (≤30h)",
                                    marker_color="#38bdf8",
                                ))
                                fig_lap_io.add_trace(go.Bar(
                                    y=plot_io["Pegawai Penyiasat (IO)"],
                                    x=plot_io["Selesai (>30h)"],
                                    orientation="h",
                                    name="Selesai (Lewat >30h)",
                                    marker_color="#f59e0b",
                                ))
                                fig_lap_io.add_trace(go.Bar(
                                    y=plot_io["Pegawai Penyiasat (IO)"],
                                    x=plot_io["Patuh (≤30h)"],
                                    orientation="h",
                                    name="Patuh POA (≤30h)",
                                    marker_color="#10b981",
                                ))
                                fig_lap_io.update_layout(
                                    barmode="stack",
                                    height=340,
                                    xaxis_title="Bilangan Wabak Tamat",
                                    yaxis_title="",
                                    margin=dict(t=16, b=10, l=10, r=14),
                                    paper_bgcolor="rgba(255,255,255,0.75)",
                                    plot_bgcolor="rgba(255,255,255,0.55)",
                                    legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
                                )
                                st.plotly_chart(fig_lap_io, use_container_width=True, key="ai_lap_akhir_io_bar")

                        with lc_2:
                            disp_cols_lap = [
                                "No. Rujukan", "ME", "Penyakit", "Lokaliti / Premis",
                                "Pegawai Penyiasat (IO)", "Tarikh Tamat", "Due JKN (+25h)",
                                "Due KKM (+30h)", "Tkh Hantar", "Kategori POA", "Ringkasan Masa",
                            ]
                            lap_badges = {
                                "Kategori POA": {
                                    "BELUM HANTAR (LEWAT >30H KKM)": ("#fee2e2", "#991b1b"),
                                    "AMARAN JKN (>25H • BAKI ≤5H KE KKM)": ("#fef3c7", "#92400e"),
                                    "DALAM TEMPOH (≤25H)": ("#e0f2fe", "#075985"),
                                    "SELESAI (LEWAT >30H DARI TAMAT)": ("#ffedd5", "#9a3412"),
                                    "PATUH POA (≤30H DARI TAMAT)": ("#dcfce7", "#166534"),
                                    "WABAK MASIH AKTIF (DIKECUALIKAN)": ("#f1f5f9", "#475569"),
                                }
                            }
                            st.markdown(
                                build_ai_hover_card_html(
                                    "aud_lap_akhir_card",
                                    f"📋 Jadual Prestasi Laporan Akhir Wabak ≤30 Hari dari Tamat ({len(df_lap_view)} Rekod)",
                                    df_to_styled_html_table(df_lap_view[disp_cols_lap].head(35), badge_cols=lap_badges),
                                    "📑 POA Cawangan Survelan 2026 (Bidang 2, Isu 2)",
                                    "Menunjukkan Tarikh Tamat Wabak, tarikh buffer JKN (+25 hari), tarikh akhir rasmi CPRC KKM (+30 hari inklusif), serta bilangan hari lewat/baki bagi setiap wabak.",
                                    "Pencapaian (%) = (Bil. Laporan Diterima ≤30 Hari dari Tarikh Tamat ÷ Jumlah Wabak Tamat) × 100% [Sasaran PKD: 95% | KKM: 85%]",
                                    f"Pencapaian semasa: <b>{lap_meta['pct_30d']:.2f}% ({lap_meta['patuh_30d_num']}/{lap_meta['tamat_den']})</b>.",
                                ),
                                unsafe_allow_html=True,
                            )
                            csv_lap_cols = [
                                "No. Rujukan", "ME", "Sub-Unit", "Penyakit", "Lokaliti / Premis",
                                "Pegawai Penyiasat (IO)", "Status Wabak", "Onset Terakhir", "Tarikh Tamat",
                                "Due JKN (+25h)", "Due KKM (+30h)", "Tkh Hantar", "Status Laporan",
                                "Kategori POA", "Hari Dari Tamat", "Lewat >30h (Hari)", "Ringkasan Masa",
                            ]
                            st.download_button(
                                "📥 Muat Turun Audit Laporan Akhir Wabak ≤30 Hari dari Tamat (.CSV)",
                                data=df_to_excel_safe_csv_bytes(df_lap_view[csv_lap_cols]),
                                file_name=f"Audit_POA_Laporan_Akhir_30Hari_Tamat_{curr_yr}.csv",
                                mime="text/csv",
                                use_container_width=True,
                            )
                    else:
                        st.info("Muat naik buku kerja tempatan CDC & Survelan (helaian LAPORAN WABAK) untuk memantau prestasi laporan akhir.")

                if ai_t2_sec in (AI_T2_MOD_SENT, AI_T2_MOD_SURV, AI_T2_MOD_ALL):
                    _sec_mode = (
                        "SENTINEL"
                        if ai_t2_sec == AI_T2_MOD_SENT
                        else ("POA_SURVELAN" if ai_t2_sec == AI_T2_MOD_SURV else "ALL")
                    )
                    render_poa_cawangan_survelan_2026_scorecard(
                        df_all_cases=df_all_cases,
                        df_ob_eval=df_ob_eval,
                        lap_meta=lap_meta,
                        curr_yr=curr_yr,
                        max_me_yr=max_me_yr,
                        eval_date=pd.Timestamp(lap_eval_dt),
                        privacy_on=privacy_on,
                        view_section=_sec_mode,
                    )

            with ai_t3:
                qb1, qb2, qb3 = st.columns(3)
                with qb1:
                    st.button(
                        "📈 Ramalan 4 Minggu & 95% CI",
                        key="btn_tdpb_q1",
                        on_click=set_ai_prompt,
                        args=(f"Berikan ramalan kes 4 minggu hadapan berserta 95% CI bagi {sel_fc_dis} dan senarai kluster aktif paling berisiko.",),
                        use_container_width=True,
                    )
                with qb2:
                    st.button(
                        "📋 Prestasi POA CDC 2026 & Akta 342",
                        key="btn_tdpb_q2",
                        on_click=set_ai_prompt,
                        args=("Analisis pencapaian KPI POA CDC 2026, pematuhan tindakan ≤72 jam, serta fasiliti pesalah berulang lewat notifikasi Akta 342.",),
                        use_container_width=True,
                    )
                with qb3:
                    st.button(
                        "🎯 Pelan Tindakan Lokaliti / Institusi",
                        key="btn_tdpb_q3",
                        on_click=set_ai_prompt,
                        args=(f"Jana pelan tindakan operasi PPKP bagi lokaliti/institusi {pilihan_lokaliti} mengikut garis panduan CDC.",),
                        use_container_width=True,
                    )

                user_q = st.text_input(
                    "Tanya AI tentang trend penyakit, pematuhan SLA 72 jam, POA CDC 2026, pesalah Akta 342 atau pelan tindakan:",
                    key="ai_custom_question",
                )
                if user_q:
                    render_ai_qa_visuals_and_response(user_q, ai_analytics, data_ref_date, embedded_gemini_key)

    except Exception as e:
        st.error(f"Ralat sistem semasa memproses data: {e}")
