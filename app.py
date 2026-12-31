import html
from datetime import datetime, timezone

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

st.set_page_config(
    page_title="Time-Windowed Earthquake Analytics Platform",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --bg-page: #F7F8F9;
        --bg-surface: #FFFFFF;
        --bg-subtle: #EFF1F4;
        --border-default: #DCE0E6;
        --border-strong: #C5CBD4;
        --text-primary: #171A1F;
        --text-secondary: #4B5360;
        --accent: #C84B31;
        --accent-hover: #AE3D26;
        --shadow-tinted: 0 1px 2px rgba(23, 26, 31, 0.05), 0 4px 12px rgba(23, 26, 31, 0.04);
    }

    html, body, .stApp {
        font-family: 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
        background-color: var(--bg-page);
        overflow-x: hidden;
    }

    .block-container {
        padding-top: 24px;
        padding-bottom: 32px;
        max-width: 1280px;
    }

    h1, h2, h3, .page-title, .section-title {
        font-family: 'IBM Plex Sans', sans-serif;
        color: var(--text-primary);
        text-align: left;
    }

    .page-title {
        font-size: 28px;
        font-weight: 700;
        line-height: 1.2;
        letter-spacing: -0.025em;
        margin: 0 0 4px 0;
    }

    .page-preview {
        font-size: 14px;
        font-weight: 400;
        line-height: 1.5;
        color: var(--text-secondary);
        margin: 0 0 16px 0;
    }

    .section-title {
        font-size: 18px;
        font-weight: 600;
        line-height: 1.3;
        letter-spacing: -0.015em;
        margin: 16px 0 4px 0;
    }

    .section-desc {
        font-size: 14px;
        color: var(--text-secondary);
        margin: 0 0 12px 0;
        line-height: 1.5;
    }

    .mono-num {
        font-family: 'JetBrains Mono', monospace;
        font-variant-numeric: slashed-zero tabular-nums;
        font-feature-settings: "zero" 1, "tnum" 1;
    }

    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 16px;
        margin: 16px 0 24px 0;
    }

    @media (max-width: 960px) {
        .kpi-grid {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    .kpi-card {
        background: var(--bg-surface);
        border: 1px solid var(--border-default);
        border-radius: 6px;
        padding: 16px;
        box-shadow: var(--shadow-tinted);
        transition: border-color 180ms ease;
    }

    .kpi-card:hover {
        border-color: var(--border-strong);
    }

    .kpi-label {
        font-size: 13px;
        font-weight: 500;
        color: var(--text-secondary);
        margin: 0 0 8px 0;
        line-height: 1.3;
        text-transform: none;
    }

    .kpi-value {
        font-family: 'JetBrains Mono', monospace;
        font-variant-numeric: slashed-zero tabular-nums;
        font-feature-settings: "zero" 1, "tnum" 1;
        font-size: 26px;
        font-weight: 600;
        color: var(--text-primary);
        line-height: 1.15;
        margin: 0 0 8px 0;
    }

    .kpi-sub {
        font-size: 13px;
        font-weight: 400;
        color: var(--text-secondary);
        margin: 0;
        line-height: 1.4;
    }

    .status-note {
        background: var(--bg-surface);
        border: 1px solid var(--border-default);
        border-left: 3px solid var(--accent);
        border-radius: 6px;
        padding: 12px 16px;
        margin: 8px 0 16px 0;
        font-size: 14px;
        color: var(--text-primary);
        line-height: 1.5;
    }

    .stButton > button,
    .stDownloadButton > button {
        white-space: nowrap;
        border-radius: 6px;
        font-family: 'IBM Plex Sans', sans-serif;
        font-size: 14px;
        font-weight: 500;
        padding: 8px 16px;
        transition: background-color 180ms ease, border-color 180ms ease, color 180ms ease;
    }

    .stButton > button[kind="primary"] {
        background-color: var(--accent);
        border-color: var(--accent);
        color: #FFFFFF;
    }

    .stButton > button[kind="primary"]:hover {
        background-color: var(--accent-hover);
        border-color: var(--accent-hover);
    }

    span[data-baseweb="tag"] {
        border-radius: 4px !important;
        background-color: var(--bg-subtle) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-default) !important;
    }

    button:focus-visible,
    input:focus-visible,
    textarea:focus-visible,
    [tabindex]:focus-visible {
        outline: 2px solid var(--accent) !important;
        outline-offset: 2px !important;
    }

    button[data-baseweb="tab"] {
        font-family: 'IBM Plex Sans', sans-serif;
        font-size: 14px;
        font-weight: 500;
        color: var(--text-secondary);
        padding: 8px 16px;
        transition: color 180ms ease, border-color 180ms ease;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: var(--text-primary);
        font-weight: 600;
    }

    section[data-testid="stSidebar"] {
        background-color: var(--bg-surface);
        border-right: 1px solid var(--border-default);
    }

    section[data-testid="stSidebar"] label {
        font-size: 13px !important;
        font-weight: 500 !important;
        color: var(--text-primary) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

COLOR_ACCENT = "#C84B31"
COLOR_TEXT = "#171A1F"
COLOR_MUTED = "#4B5360"
COLOR_GRID = "#E6E9EE"
GRAY_SERIES = ["#3B4350", "#646E7D", "#949DA9", "#C84B31"]
DEPTH_COLOR_MAP = {
    "Shallow": "#C84B31",
    "Intermediate": "#525B69",
    "Deep": "#9AA3B0",
}
MAG_ORDER = ["Minor", "Light", "Moderate", "Strong"]
DEPTH_ORDER = ["Shallow", "Intermediate", "Deep"]


def apply_chart_style(fig, height=360, show_legend=False):
    fig.update_layout(
        font=dict(family="IBM Plex Sans, sans-serif", size=13, color=COLOR_TEXT),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        height=height,
        margin=dict(l=16, r=16, t=16, b=16),
        showlegend=show_legend,
        hoverlabel=dict(
            bgcolor="#171A1F",
            font_size=13,
            font_family="JetBrains Mono, monospace",
            font_color="#FFFFFF",
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#DCE0E6",
        tickfont=dict(color=COLOR_MUTED, size=12),
        title_font=dict(color=COLOR_MUTED, size=13),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=COLOR_GRID,
        zeroline=False,
        tickfont=dict(color=COLOR_MUTED, size=12),
        title_font=dict(color=COLOR_MUTED, size=13),
    )
    return fig


@st.cache_resource
def get_engine():
    cfg = st.secrets["database"]
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=cfg["user"],
        password=cfg["password"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg["dbname"],
        query={"sslmode": "require"},
    )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=120)
def load_warehouse():
    engine = get_engine()
    with engine.connect() as conn:
        df_clean = pd.read_sql(
            text("SELECT * FROM public.fp_earthquakes_clean ORDER BY event_time_utc DESC"),
            conn,
        )
        df_audit = pd.read_sql(
            text(
                """
                SELECT
                    run_id, window_start_utc, window_end_utc,
                    raw_count, clean_count, rejected_count,
                    execution_duration_sec, status, executed_at
                FROM public.fp_pipeline_run_audit
                ORDER BY executed_at DESC
                """
            ),
            conn,
        )
        df_quarantine = pd.read_sql(
            text(
                """
                SELECT rejection_reason, COUNT(*) AS rejected_rows
                FROM public.fp_earthquakes_quarantine
                GROUP BY rejection_reason
                ORDER BY rejected_rows DESC
                """
            ),
            conn,
        )
    if len(df_clean) > 0:
        df_clean["event_time_utc"] = pd.to_datetime(df_clean["event_time_utc"], utc=True)
        df_clean["event_date_utc"] = pd.to_datetime(df_clean["event_date_utc"]).dt.date
        df_clean["alert"] = df_clean["alert"].fillna("none")
        df_clean["event_type"] = df_clean["event_type"].fillna("unknown")
        df_clean["tsunami"] = df_clean["tsunami"].fillna(0).astype(int)
        df_clean["significance"] = df_clean["significance"].fillna(0).astype(int)
    return df_clean, df_audit, df_quarantine


# ==================== HEADER ====================
hdr_left, hdr_right = st.columns([4, 1], vertical_alignment="center")
with hdr_left:
    st.markdown(
        '<h1 class="page-title">Pemantauan Aktivitas Gempa Global (UTC)</h1>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p class="page-preview">Platform analitik time-windowed berbasis USGS API, PySpark Quality Gate, dan Supabase PostgreSQL.</p>',
        unsafe_allow_html=True,
    )
with hdr_right:
    if st.button("Muat ulang data", type="primary"):
        st.cache_data.clear()
        st.session_state["last_refresh_utc"] = datetime.now(timezone.utc).strftime(
            "%Y-%m-%d %H:%M:%S UTC"
        )

if st.session_state.get("last_refresh_utc"):
    ts_ref = html.escape(st.session_state["last_refresh_utc"])
    st.markdown(
        f'<div class="status-note">Cache dibersihkan dan data terbaru telah dimuat ulang dari Supabase pada <span class="mono-num">{ts_ref}</span>.</div>',
        unsafe_allow_html=True,
    )

try:
    df_clean, df_audit, df_quarantine = load_warehouse()
except Exception as exc:
    st.error(
        "Koneksi ke Supabase PostgreSQL gagal. Periksa konfigurasi `[database]` pada Streamlit Secrets "
        f"(pastikan host dan user menggunakan Session Pooler IPv4 pada port 5432). Detail teknis: {exc}"
    )
    st.stop()

if len(df_clean) == 0:
    st.warning(
        "Tabel `public.fp_earthquakes_clean` belum memiliki data. "
        "Jalankan Cell 1 sampai Cell 5 pada notebook Google Colab terlebih dahulu, lalu tekan tombol Muat ulang data."
    )
    st.stop()

total_db_events = len(df_clean)
min_date = df_clean["event_date_utc"].min()
max_date = df_clean["event_date_utc"].max()

# ==================== SIDEBAR FILTERS ====================
st.sidebar.markdown("### Filter Analitik")
st.sidebar.caption(
    f"Rentang tersedia: {min_date.strftime('%Y-%m-%d')} s.d. {max_date.strftime('%Y-%m-%d')} (UTC)"
)

# 1. Rentang Tanggal & Jam UTC
date_range = st.sidebar.date_input(
    "Rentang tanggal (UTC)",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_d, end_d = date_range
elif isinstance(date_range, tuple) and len(date_range) == 1:
    start_d = end_d = date_range[0]
else:
    start_d = end_d = date_range

hour_range = st.sidebar.slider("Rentang jam (UTC)", 0, 23, (0, 23))

# 2. Negara / Wilayah
all_regions = sorted(df_clean["region_country"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect(
    "Negara atau wilayah",
    options=all_regions,
    default=[],
    placeholder="Semua wilayah",
)

# 3. Magnitudo (Numerik + Kategorikal)
mag_min_val = float(df_clean["magnitude"].min())
mag_max_val = float(df_clean["magnitude"].max())
if mag_min_val >= mag_max_val:
    mag_max_val = mag_min_val + 0.1

mag_range = st.sidebar.slider(
    "Rentang magnitudo",
    min_value=round(mag_min_val, 1),
    max_value=round(mag_max_val, 1),
    value=(round(mag_min_val, 1), round(mag_max_val, 1)),
    step=0.1,
)
selected_mag_cats = st.sidebar.multiselect(
    "Kategori magnitudo",
    options=MAG_ORDER,
    default=MAG_ORDER,
)

# 4. Kedalaman (Numerik + Kategorikal)
depth_min_val = float(df_clean["depth_km"].min())
depth_max_val = float(df_clean["depth_km"].max())
if depth_min_val >= depth_max_val:
    depth_max_val = depth_min_val + 1.0

depth_range = st.sidebar.slider(
    "Rentang kedalaman (km)",
    min_value=round(depth_min_val, 1),
    max_value=round(depth_max_val, 1),
    value=(round(depth_min_val, 1), round(depth_max_val, 1)),
    step=1.0,
)
selected_depth_cats = st.sidebar.multiselect(
    "Kategori kedalaman",
    options=DEPTH_ORDER,
    default=DEPTH_ORDER,
)

# 5. Risiko Domain 
with st.sidebar.expander("Filter risiko domain", expanded=False):
    tsunami_filter = st.selectbox(
        "Flag tsunami",
        options=["Semua", "Hanya tsunami alert (1)", "Non-tsunami (0)"],
    )
    alert_options = sorted(df_clean["alert"].unique().tolist())
    selected_alerts = st.multiselect("Level alert", options=alert_options, default=alert_options)

    event_type_options = sorted(df_clean["event_type"].unique().tolist())
    selected_event_types = st.multiselect(
        "Tipe event", options=event_type_options, default=event_type_options
    )

# Terapkan seluruh filter
filtered = df_clean[
    (df_clean["event_date_utc"] >= start_d)
    & (df_clean["event_date_utc"] <= end_d)
    & (df_clean["event_hour_utc"].between(hour_range[0], hour_range[1]))
    & (df_clean["magnitude"].between(mag_range[0], mag_range[1]))
    & (df_clean["magnitude_category"].isin(selected_mag_cats))
    & (df_clean["depth_km"].between(depth_range[0], depth_range[1]))
    & (df_clean["depth_category"].isin(selected_depth_cats))
    & (df_clean["alert"].isin(selected_alerts))
    & (df_clean["event_type"].isin(selected_event_types))
].copy()

if selected_regions:
    filtered = filtered[filtered["region_country"].isin(selected_regions)]

if tsunami_filter == "Hanya tsunami alert (1)":
    filtered = filtered[filtered["tsunami"] == 1]
elif tsunami_filter == "Non-tsunami (0)":
    filtered = filtered[filtered["tsunami"] == 0]

# ==================== KPI CARDS ====================
filtered_count = len(filtered)
share_pct = (filtered_count / total_db_events * 100.0) if total_db_events else 0.0

if filtered_count > 0:
    avg_mag_str = f"{filtered['magnitude'].mean():.2f}"
    max_row = filtered.loc[filtered["magnitude"].idxmax()]
    max_mag_str = f"{max_row['magnitude']:.2f}"
    max_region = html.escape(str(max_row["region_country"]))
    avg_depth_val = filtered["depth_km"].mean()
    avg_depth_str = f"{avg_depth_val:.1f} km"
    shallow_pct = (filtered["depth_category"] == "Shallow").mean() * 100.0
    depth_sub = f"{shallow_pct:.0f}% termasuk gempa dangkal (<70 km)"
    tsunami_total = int(filtered["tsunami"].sum())
    alert_non_none = int((filtered["alert"] != "none").sum())
    risk_sub = f"{alert_non_none:,} event memiliki level alert USGS"
    mag_sub = f"Rata-rata magnitudo {avg_mag_str}"
else:
    max_mag_str = "0.00"
    max_region = "Tidak ada event aktif"
    avg_depth_str = "0.0 km"
    depth_sub = "Perluas filter untuk melihat kedalaman"
    tsunami_total = 0
    risk_sub = "Tidak ada event yang cocok"
    mag_sub = "Rata-rata magnitudo 0.00"

st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <p class="kpi-label">Event terfilter</p>
            <p class="kpi-value">{filtered_count:,}</p>
            <p class="kpi-sub">Dari <span class="mono-num">{total_db_events:,}</span> total di database (<span class="mono-num">{share_pct:.1f}%</span>)</p>
        </div>
        <div class="kpi-card">
            <p class="kpi-label">Magnitudo maksimum</p>
            <p class="kpi-value">{max_mag_str}</p>
            <p class="kpi-sub">{max_region} &middot; {mag_sub}</p>
        </div>
        <div class="kpi-card">
            <p class="kpi-label">Rata-rata kedalaman</p>
            <p class="kpi-value">{avg_depth_str}</p>
            <p class="kpi-sub">{depth_sub}</p>
        </div>
        <div class="kpi-card">
            <p class="kpi-label">Peringatan tsunami</p>
            <p class="kpi-value">{tsunami_total:,}</p>
            <p class="kpi-sub">{risk_sub}</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

empty_filter_msg = (
    f"Tidak ditemukan event gempa untuk kombinasi filter aktif "
    f"(tanggal {start_d} s.d. {end_d} UTC, magnitudo {mag_range[0]}–{mag_range[1]}, "
    f"kedalaman {depth_range[0]}–{depth_range[1]} km). "
    "Longgarkan rentang slider atau kosongkan pilihan wilayah di sidebar untuk menampilkan data kembali."
)

# ==================== MULTI-VIEW TABS ====================
tab_trend, tab_geo, tab_explorer, tab_audit = st.tabs(
    [
        "Tren & Distribusi",
        "Peta & Wilayah",
        "Eksplorasi Data",
        "Audit & Kualitas Data",
    ]
)

# TAB 1: Fokus utama adalah tren harian UTC
with tab_trend:
    if filtered_count == 0:
        st.warning(empty_filter_msg)
    else:
        st.markdown('<h2 class="section-title">Tren Harian Event Gempa (UTC)</h2>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-desc">Jumlah kejadian gempa per hari kalender UTC pada rentang filter yang dipilih.</p>',
            unsafe_allow_html=True,
        )
        daily_trend = (
            filtered.groupby("event_date_utc", as_index=False)
            .agg(total_events=("id", "count"), avg_magnitude=("magnitude", "mean"))
            .sort_values("event_date_utc")
        )
        fig_trend = px.line(
            daily_trend,
            x="event_date_utc",
            y="total_events",
            markers=True,
            hover_data={"avg_magnitude": ":.2f"},
            labels={"event_date_utc": "Tanggal (UTC)", "total_events": "Jumlah Event"},
        )
        fig_trend.update_traces(line=dict(color=COLOR_ACCENT, width=2.5), marker=dict(size=7, color=COLOR_ACCENT))
        st.plotly_chart(apply_chart_style(fig_trend, height=340), use_container_width=True)

        col_mag, col_depth = st.columns(2, gap="medium")
        with col_mag:
            st.markdown('<h3 class="section-title">Distribusi Kategori Magnitudo</h3>', unsafe_allow_html=True)
            mag_dist = (
                filtered.groupby("magnitude_category", as_index=False)
                .agg(total_events=("id", "count"), avg_mag=("magnitude", "mean"))
            )
            fig_mag = px.bar(
                mag_dist,
                x="magnitude_category",
                y="total_events",
                text="total_events",
                color="magnitude_category",
                color_discrete_sequence=GRAY_SERIES,
                category_orders={"magnitude_category": MAG_ORDER},
                hover_data={"avg_mag": ":.2f"},
                labels={"magnitude_category": "Kategori", "total_events": "Jumlah Event"},
            )
            fig_mag.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(apply_chart_style(fig_mag, height=300), use_container_width=True)

        with col_depth:
            st.markdown('<h3 class="section-title">Distribusi Zona Kedalaman</h3>', unsafe_allow_html=True)
            depth_dist = (
                filtered.groupby("depth_category", as_index=False)
                .agg(
                    total_events=("id", "count"),
                    avg_mag=("magnitude", "mean"),
                    avg_depth=("depth_km", "mean"),
                )
            )
            fig_depth = px.bar(
                depth_dist,
                x="depth_category",
                y="total_events",
                text="total_events",
                color="depth_category",
                color_discrete_map=DEPTH_COLOR_MAP,
                category_orders={"depth_category": DEPTH_ORDER},
                hover_data={"avg_mag": ":.2f", "avg_depth": ":.1f"},
                labels={"depth_category": "Zona Kedalaman", "total_events": "Jumlah Event"},
            )
            fig_depth.update_traces(textposition="outside", cliponaxis=False)
            st.plotly_chart(apply_chart_style(fig_depth, height=300), use_container_width=True)

        st.markdown('<h3 class="section-title">Distribusi Aktivitas per Jam (00–23 UTC)</h3>', unsafe_allow_html=True)
        hourly_dist = (
            filtered.groupby("event_hour_utc", as_index=False)
            .agg(total_events=("id", "count"))
            .sort_values("event_hour_utc")
        )
        fig_hour = px.bar(
            hourly_dist,
            x="event_hour_utc",
            y="total_events",
            labels={"event_hour_utc": "Jam (UTC)", "total_events": "Jumlah Event"},
        )
        fig_hour.update_traces(marker_color="#4B5360")
        fig_hour.update_xaxes(dtick=1)
        st.plotly_chart(apply_chart_style(fig_hour, height=260), use_container_width=True)

# TAB 2: Fokus utama adalah peta episentrum interaktif
with tab_geo:
    if filtered_count == 0:
        st.warning(empty_filter_msg)
    else:
        st.markdown('<h2 class="section-title">Peta Episentrum Gempa</h2>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-desc">Ukuran titik mewakili magnitudo, sedangkan warna membedakan zona kedalaman episentrum.</p>',
            unsafe_allow_html=True,
        )
        map_df = filtered.copy()
        map_df["marker_size"] = map_df["magnitude"].clip(lower=0.5) * 3.0
        fig_map = px.scatter_geo(
            map_df,
            lat="latitude",
            lon="longitude",
            color="depth_category",
            color_discrete_map=DEPTH_COLOR_MAP,
            size="marker_size",
            hover_name="place",
            hover_data={
                "magnitude": ":.2f",
                "depth_km": ":.1f",
                "event_time_utc": True,
                "tsunami": True,
                "alert": True,
                "marker_size": False,
            },
            projection="natural earth",
            category_orders={"depth_category": DEPTH_ORDER},
            labels={"depth_category": "Kedalaman"},
        )
        fig_map.update_geos(
            showland=True,
            landcolor="#EBEEF2",
            showocean=True,
            oceancolor="#F7F8F9",
            showcountries=True,
            countrycolor="#CFD5DE",
            showcoastlines=True,
            coastlinecolor="#B8C0CC",
            framecolor="#DCE0E6",
        )
        fig_map.update_layout(
            font=dict(family="IBM Plex Sans, sans-serif", size=13, color=COLOR_TEXT),
            paper_bgcolor="#FFFFFF",
            margin=dict(l=0, r=0, t=8, b=8),
            height=480,
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0),
        )
        st.plotly_chart(fig_map, use_container_width=True)

        st.markdown('<h3 class="section-title">15 Negara / Wilayah dengan Aktivitas Tertinggi</h3>', unsafe_allow_html=True)
        top_regions = (
            filtered.groupby("region_country", as_index=False)
            .agg(
                total_events=("id", "count"),
                avg_magnitude=("magnitude", "mean"),
                max_magnitude=("magnitude", "max"),
                tsunami_alerts=("tsunami", "sum"),
            )
            .sort_values("total_events", ascending=False)
            .head(15)
        )
        fig_reg = px.bar(
            top_regions.sort_values("total_events", ascending=True),
            x="total_events",
            y="region_country",
            orientation="h",
            text="total_events",
            hover_data={"avg_magnitude": ":.2f", "max_magnitude": ":.2f", "tsunami_alerts": True},
            labels={"total_events": "Jumlah Event", "region_country": "Negara / Wilayah"},
        )
        fig_reg.update_traces(marker_color="#3B4350", textposition="outside", cliponaxis=False)
        st.plotly_chart(apply_chart_style(fig_reg, height=420), use_container_width=True)

# TAB 3: Fokus utama adalah tabel eksplorasi data yang bisa dicari
with tab_explorer:
    st.markdown('<h2 class="section-title">Eksplorasi Record Gempa</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-desc">Cari berdasarkan deskripsi lokasi, wilayah, atau ID event USGS untuk memeriksa detail baris per baris.</p>',
        unsafe_allow_html=True,
    )
    search_text = st.text_input(
        "Kata kunci pencarian",
        placeholder="Contoh: Alaska, Japan, Indonesia, atau ID event",
    )

    explorer_df = filtered
    if search_text.strip():
        q = search_text.strip()
        mask = (
            explorer_df["place"].str.contains(q, case=False, na=False)
            | explorer_df["region_country"].str.contains(q, case=False, na=False)
            | explorer_df["id"].str.contains(q, case=False, na=False)
        )
        explorer_df = explorer_df[mask]

    if len(explorer_df) == 0:
        st.warning(
            f"Pencarian `{search_text}` tidak cocok dengan event mana pun pada filter saat ini. "
            "Periksa ejaan kata kunci atau longgarkan filter di sidebar."
        )
    else:
        display_cols = [
            "id",
            "event_time_utc",
            "magnitude",
            "magnitude_category",
            "depth_km",
            "depth_category",
            "region_country",
            "place",
            "tsunami",
            "alert",
            "significance",
            "event_type",
        ]
        st.dataframe(explorer_df[display_cols], use_container_width=True, height=440, hide_index=True)
        st.download_button(
            "Unduh hasil filter (CSV)",
            data=explorer_df[display_cols].to_csv(index=False).encode("utf-8"),
            file_name="filtered_earthquakes_utc.csv",
            mime="text/csv",
        )

# TAB 4: Fokus utama adalah audit eksekusi & ringkasan karantina PySpark
with tab_audit:
    st.markdown('<h2 class="section-title">Riwayat Eksekusi Pipeline (Run Audit)</h2>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-desc">Log persisten setiap run ETL yang mencatat batas jendela UTC, jumlah record mentah/bersih/ditolak, durasi, dan status.</p>',
        unsafe_allow_html=True,
    )
    if len(df_audit) > 0:
        st.dataframe(df_audit, use_container_width=True, height=260, hide_index=True)
    else:
        st.info("Belum ada catatan eksekusi di tabel `fp_pipeline_run_audit`.")

    st.markdown('<h3 class="section-title">Ringkasan Record Ditolak (PySpark Quarantine)</h3>', unsafe_allow_html=True)
    if len(df_quarantine) > 0:
        fig_q = px.bar(
            df_quarantine,
            x="rejection_reason",
            y="rejected_rows",
            text="rejected_rows",
            labels={"rejection_reason": "Alasan Penolakan", "rejected_rows": "Jumlah Record"},
        )
        fig_q.update_traces(marker_color=COLOR_ACCENT, textposition="outside", cliponaxis=False)
        st.plotly_chart(apply_chart_style(fig_q, height=300), use_container_width=True)
        st.dataframe(df_quarantine, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada record yang masuk karantina pada seluruh run sejauh ini.")
