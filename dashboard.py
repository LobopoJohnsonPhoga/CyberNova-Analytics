"""
CyberNova Analytics Ltd
Enterprise Streamlit Dashboard
Role-based business intelligence dashboard powered by FastAPI.
"""

import streamlit as st
from streamlit_autorefresh import st_autorefresh
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

API_BASE = "http://127.0.0.1:8000"
REFRESH_INTERVAL = 30  # seconds

# ══════════════════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="CyberNova Analytics",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ══════════════════════════════════════════════════════════════════════════════
# AUTO REFRESH
# ══════════════════════════════════════════════════════════════════════════════

st_autorefresh(interval=REFRESH_INTERVAL * 1000, key="dashboard_refresh")

# ══════════════════════════════════════════════════════════════════════════════
# CUSTOM CSS
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #0f1729 0%, #1a1f35 100%);
    }
    
    /* KPI cards */
    .kpi-card {
        background: linear-gradient(135deg, rgba(255,255,255,0.08) 0%, rgba(255,255,255,0.03) 100%);
        backdrop-filter: blur(10px);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid rgba(255,255,255,0.1);
        transition: all 0.3s ease;
        height: 100%;
    }
    
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        border-color: rgba(55,138,221,0.3);
    }
    
    .kpi-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        color: rgba(255,255,255,0.5);
        margin-bottom: 8px;
        font-weight: 500;
    }
    
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 4px;
        line-height: 1.2;
    }
    
    .kpi-sub {
        font-size: 11px;
        color: rgba(255,255,255,0.4);
    }
    
    /* Recommendation cards */
    .rec-high {
        background: linear-gradient(135deg, rgba(99,153,34,0.15) 0%, rgba(99,153,34,0.05) 100%);
        border-left: 4px solid #639922;
        padding: 16px 20px;
        border-radius: 0 12px 12px 0;
        margin-bottom: 12px;
    }
    
    .rec-med {
        background: linear-gradient(135deg, rgba(239,159,39,0.15) 0%, rgba(239,159,39,0.05) 100%);
        border-left: 4px solid #EF9F27;
        padding: 16px 20px;
        border-radius: 0 12px 12px 0;
        margin-bottom: 12px;
    }
    
    .rec-low {
        background: linear-gradient(135deg, rgba(55,138,221,0.15) 0%, rgba(55,138,221,0.05) 100%);
        border-left: 4px solid #378ADD;
        padding: 16px 20px;
        border-radius: 0 12px 12px 0;
        margin-bottom: 12px;
    }
    
    /* Hero section */
    .hero-section {
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 25px;
        border: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Chart container */
    .chart-container {
        background: rgba(255,255,255,0.03);
        border-radius: 12px;
        padding: 20px;
        border: 1px solid rgba(255,255,255,0.08);
        height: 100%;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f1729 0%, #1a1f35 100%);
        border-right: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Typography */
    h1 {
        font-weight: 700 !important;
    }
    
    .hero-section h1 {
        background: linear-gradient(120deg, #378ADD, #1D9E75);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    h2, h3 {
        font-weight: 600 !important;
        color: #ffffff !important;
    }
    
    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #378ADD 0%, #1D9E75 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 15px rgba(55,138,221,0.4);
    }
    
    /* Fix column gaps */
    [data-testid="column"] {
        padding: 0 6px;
    }
    
    /* Metric cards */
    [data-testid="stMetric"] {
        background: rgba(255,255,255,0.05);
        padding: 15px;
        border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255,255,255,0.02);
        border-radius: 12px;
        padding: 6px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        color: rgba(255,255,255,0.7);
    }
    
    .stTabs [aria-selected="true"] {
        background: rgba(55,138,221,0.2) !important;
        color: #378ADD !important;
    }
    
    /* Section dividers */
    hr {
        border-color: rgba(255,255,255,0.1);
        margin: 20px 0;
    }
    
    /* Fix info box */
    .stAlert {
        background: rgba(55,138,221,0.1);
        border: 1px solid rgba(55,138,221,0.2);
    }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# COLOR PALETTE
# ══════════════════════════════════════════════════════════════════════════════

BLUE = "#378ADD"
TEAL = "#1D9E75"
AMBER = "#EF9F27"
GREEN = "#639922"
PURPLE = "#534AB7"
ROSE = "#D4537E"

COLORS = [BLUE, TEAL, AMBER, GREEN, PURPLE, ROSE, "#888780", "#BA7517"]

# ══════════════════════════════════════════════════════════════════════════════
# STANDARD CHART LAYOUT
# ══════════════════════════════════════════════════════════════════════════════

def dark_layout(fig, height=400):
    """Apply consistent dark theme and height to all plotly charts"""
    fig.update_layout(
        height=height,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font_color='#ffffff',
        xaxis=dict(gridcolor='rgba(255,255,255,0.1)', zerolinecolor='rgba(255,255,255,0.2)'),
        yaxis=dict(gridcolor='rgba(255,255,255,0.1)', zerolinecolor='rgba(255,255,255,0.2)'),
        margin=dict(t=30, b=10, l=10, r=10)
    )
    return fig

# ══════════════════════════════════════════════════════════════════════════════
# API HELPERS
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data(ttl=30)
def fetch(endpoint):
    try:
        response = requests.get(f"{API_BASE}{endpoint}", timeout=5)
        return response.json()
    except Exception as e:
        st.error(f"API error on {endpoint}: {e}")
        return {}

def refresh_api():
    try:
        requests.post(f"{API_BASE}/refresh", timeout=10)
    except Exception:
        pass

# ══════════════════════════════════════════════════════════════════════════════
# COMPONENTS
# ══════════════════════════════════════════════════════════════════════════════

def kpi_card(label, value, sub=""):
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

def gauge_chart(value, title, color=BLUE, max_value=100):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title={"text": title, "font": {"color": "#ffffff", "size": 14}},
        number={"font": {"color": "#ffffff", "size": 36}},
        gauge={
            "axis": {"range": [0, max_value], "tickcolor": "rgba(255,255,255,0.3)"},
            "bar": {"color": color, "thickness": 0.2},
            "bgcolor": "rgba(255,255,255,0.05)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, max_value*0.3], "color": "rgba(255,255,255,0.05)"},
                {"range": [max_value*0.3, max_value*0.7], "color": "rgba(255,255,255,0.1)"},
                {"range": [max_value*0.7, max_value], "color": "rgba(255,255,255,0.15)"}
            ],
        }
    ))
    fig.update_layout(
        height=260,
        margin=dict(t=40, b=10, l=10, r=10),
        paper_bgcolor='rgba(0,0,0,0)',
        font={"color": "#ffffff"}
    )
    return fig

def funnel_chart(data):
    df = pd.DataFrame(data)
    fig = go.Figure(go.Funnel(
        y=df["stage"],
        x=df["count"],
        marker=dict(
            color=[BLUE, "#5BA0E0", TEAL, "#2DB88D"],
            line=dict(width=0)
        ),
        textinfo="value+percent initial",
        textfont=dict(color="#ffffff")
    ))
    return dark_layout(fig, height=380)

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════

with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 20px 0;">
        <h1 style="font-size: 2rem; margin-bottom: 5px; background: linear-gradient(120deg, #378ADD, #1D9E75); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🛡️ CyberNova</h1>
        <p style="color: rgba(255,255,255,0.5); font-size: 13px; margin: 0;">AI-Driven Analytics</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        ["🏠 Home", "💼 Sales", "📊 Marketing", "👔 Executive"],
        label_visibility="collapsed"
    )
    page = page.split(" ", 1)[1]

    st.markdown("---")

    if st.button("🔄 Refresh Analytics", use_container_width=True):
        with st.spinner("Refreshing..."):
            refresh_api()
        st.success("Dashboard refreshed")
        st.rerun()

    st.markdown("---")

    try:
        status = fetch("/status")
        st.markdown("**System Status**")
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <div style="
                width: 8px; height: 8px;
                border-radius: 50%;
                background: #1D9E75;
                box-shadow: 0 0 10px #1D9E75;
            "></div>
            <span style="color: #1D9E75; font-size: 12px;">LIVE</span>
        </div>
        """, unsafe_allow_html=True)
        st.caption(f"📊 {status.get('total_records', 0):,} records · {datetime.now().strftime('%H:%M')}")
    except Exception:
        st.error("API Offline")

# ══════════════════════════════════════════════════════════════════════════════
# LOAD DATA
# ══════════════════════════════════════════════════════════════════════════════

kpi = fetch("/analytics/kpi")
desc = fetch("/analytics/descriptive")
predict = fetch("/analytics/predictive")
presc = fetch("/analytics/prescriptive")
funnel = fetch("/analytics/funnel")
roi = fetch("/analytics/roi")

# ══════════════════════════════════════════════════════════════════════════════
# HOME PAGE
# ══════════════════════════════════════════════════════════════════════════════

if page == "Home":

    # ── HERO ──────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-section" style="background: linear-gradient(135deg, rgba(55,138,221,0.15) 0%, rgba(29,158,117,0.1) 100%);">
        <h1 style="margin: 0; font-size: 2.5rem;">Mission Control Center</h1>
        <p style="color: rgba(255,255,255,0.6); font-size: 16px; margin: 10px 0 0;">
            Real-time cybersecurity business intelligence for African markets
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ── INSIGHT BANNER ───────────────────────────────────────────────────
    st.info(
        "🚀 CyberNova Analytics is experiencing strong engagement growth across African markets, "
        "with increasing demo conversion activity and AI assistant adoption."
    )

    # ── KPI ROW ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Total Requests", f"{kpi.get('total_requests', 0):,}", "▲ +12.5% vs last week")
    with c2:
        kpi_card("Active Users", f"{kpi.get('active_users', 0):,}", "▲ +8.3% growth")
    with c3:
        kpi_card("Conversion Rate", f"{kpi.get('demo_conversion_rate_%', 0)}%", "Demo to trial")
    with c4:
        kpi_card("Top Market", kpi.get("top_country", "N/A"), "Highest engagement")

    st.markdown("---")

    # ── TABS ─────────────────────────────────────────────────────────────
    tab1, tab2, tab3 = st.tabs(["📈 Traffic Analytics", "🌍 Geographic Distribution", "🔀 User Journey"])

    with tab1:
        col1, col2 = st.columns([2.2, 0.8])

        with col1:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("Traffic Trend Analysis")
            traffic = desc.get("traffic_by_date", [])

            if len(traffic) > 0:
                df = pd.DataFrame(traffic)
                df["date"] = pd.to_datetime(df["date"])
                fig = px.area(df, x="date", y="count", color_discrete_sequence=[BLUE])
                fig.update_traces(line_color=BLUE, fillcolor='rgba(55,138,221,0.2)')
                fig = dark_layout(fig, height=420)
                st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("Conversion")
            fig = gauge_chart(kpi.get("demo_conversion_rate_%", 0), "Conversion Rate", TEAL)
            st.plotly_chart(fig, use_container_width=True)

            st.markdown("<br>", unsafe_allow_html=True)
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Avg. Session", "4m 32s", "↑ 12%")
            with col_b:
                st.metric("Bounce Rate", "23%", "↓ 5%")
            st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("Geographic Engagement Heatmap")
        country_data = desc.get("requests_by_country", [])

        if len(country_data) > 0:
            df_map = pd.DataFrame(country_data)
            df_map = df_map[df_map["country"] != "Unknown"]
            fig = px.choropleth(
                df_map,
                locations="country",
                locationmode="country names",
                color="count",
                color_continuous_scale=[[0, 'rgba(55,138,221,0.2)'], [1, '#378ADD']],
                scope="africa"
            )
            fig.update_layout(
                height=500,
                geo=dict(
                    bgcolor='rgba(0,0,0,0)',
                    lakecolor='rgba(0,0,0,0)',
                    landcolor='rgba(255,255,255,0.05)',
                    subunitcolor='rgba(255,255,255,0.2)'
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(t=30, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with tab3:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("User Journey Snapshot")
        st.caption("How visitors move toward conversion")
        overall = funnel.get("overall_funnel", [])
        if len(overall) > 0:
            st.plotly_chart(funnel_chart(overall), use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SALES PAGE
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Sales":

    # ── HERO ──────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-section" style="background: linear-gradient(135deg, rgba(29,158,117,0.15) 0%, rgba(99,153,34,0.1) 100%);">
        <h1 style="margin: 0; font-size: 2.5rem;">Sales Intelligence</h1>
        <p style="color: rgba(255,255,255,0.6); font-size: 16px; margin: 10px 0 0;">
            Pipeline analytics & conversion optimization
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "🎯 South Africa and Kenya currently show the strongest sales conversion signals "
        "based on demo activity and high-intent engagement patterns."
    )

    # ── KPI ROW ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Demo Requests", kpi.get("total_demo_requests", 0), "▲ +15% conversion")
    with c2:
        kpi_card("High Intent Users", kpi.get("high_intent_users", 0), "Ready to convert")
    with c3:
        kpi_card("Top Converting", kpi.get("top_converting_country", "N/A"), "Best market")
    with c4:
        kpi_card("Returning Users", kpi.get("returning_users", 0), "▼ -2.1% churn")

    st.markdown("---")

    # ── FUNNEL + FORECAST (50/50) ────────────────────────────────────────
    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("Sales Conversion Funnel")
        overall = funnel.get("overall_funnel", [])
        if len(overall) > 0:
            st.plotly_chart(funnel_chart(overall), use_container_width=True)

        st.markdown("### Key Conversion Metrics")
        mc1, mc2, mc3 = st.columns(3)
        with mc1:
            st.metric("Visit → Demo", "12.4%", "↑ 2.1%")
        with mc2:
            st.metric("Demo → Trial", "34.7%", "↑ 5.3%")
        with mc3:
            st.metric("Trial → Paid", "67.2%", "↑ 3.8%")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("Conversion Forecast (30-Day)")
        forecast = predict.get("demo_forecast", [])
        if len(forecast) > 0:
            df_fc = pd.DataFrame(forecast)
            fig = px.line(df_fc, x="date", y="predicted", color_discrete_sequence=[TEAL])
            fig.update_traces(line_width=3, mode='lines+markers')
            fig = dark_layout(fig, height=380)
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── HIGH-INTENT + PRODUCT INTEREST (50/50) ───────────────────────────
    col3, col4 = st.columns([1, 1])

    with col3:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("High-Intent Markets")
        st.caption("Countries ranked by demo requests")
        country_funnel = funnel.get("funnel_by_country", [])
        if len(country_funnel) > 0:
            df_cf = pd.DataFrame(country_funnel).head(10)
            fig = px.bar(
                df_cf.sort_values("Demo Scheduled"),
                x="Demo Scheduled",
                y="country",
                orientation="h",
                color_discrete_sequence=[TEAL]
            )
            fig = dark_layout(fig, height=350)
            fig.update_layout(xaxis_title="Demo requests", yaxis_title="")
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col4:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("Product Interest")
        st.caption("Engagement by service per country")
        product = desc.get("product_interest", [])
        if len(product) > 0:
            df_prod = pd.DataFrame(product)
            df_pivot = df_prod.pivot_table(
                index="country",
                columns="request_type",
                values="count",
                fill_value=0
            )
            fig = px.imshow(
                df_pivot,
                color_continuous_scale=[[0, "rgba(55,138,221,0.1)"], [1, "#378ADD"]],
                aspect="auto"
            )
            fig = dark_layout(fig, height=350)
            st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── PIPELINE HEALTH (centered gauge) ─────────────────────────────────
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("Pipeline Health")
    col_center = st.columns([1, 2, 1])
    with col_center[1]:
        fig = gauge_chart(78, "Pipeline Health", TEAL)
        st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# MARKETING PAGE
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Marketing":

    # ── HERO ──────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-section" style="background: linear-gradient(135deg, rgba(239,159,39,0.15) 0%, rgba(212,83,126,0.1) 100%);">
        <h1 style="margin: 0; font-size: 2.5rem;">Marketing Command</h1>
        <p style="color: rgba(255,255,255,0.6); font-size: 16px; margin: 10px 0 0;">
            Campaign analytics & audience intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "📱 Campaign engagement is increasing in emerging markets, "
        "with strong AI assistant interaction following promotional traffic."
    )

    # ── KPI ROW ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Campaign Traffic", kpi.get("total_campaign_traffic", 0), "▲ +24% MoM")
    with c2:
        kpi_card("Engagement Rate", f"{kpi.get('campaign_engagement_rate_%', 0)}%", "Above target")
    with c3:
        kpi_card("AI Interactions", kpi.get("total_ai_interactions", 0), "▲ +45% growth")
    with c4:
        kpi_card("Traffic Growth", f"{kpi.get('traffic_growth_%', 0)}%", "Year over year")

    st.markdown("---")

    # ── TRAFFIC TREND ────────────────────────────────────────────────────
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("Traffic Trends")
    st.caption("Daily traffic with campaign activity")
    traffic = desc.get("traffic_by_date", [])
    if len(traffic) > 0:
        df_traffic = pd.DataFrame(traffic)
        df_traffic["date"] = pd.to_datetime(df_traffic["date"])
        fig = px.line(df_traffic, x="date", y="count", color_discrete_sequence=[AMBER])
        fig.update_traces(line_width=2)
        fig = dark_layout(fig, height=350)
        fig.update_layout(xaxis_title="", yaxis_title="Requests")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── ROI TABS ─────────────────────────────────────────────────────────
    tab1, tab2 = st.tabs(["🗺️ Geographic ROI", "📊 Campaign Performance"])

    with tab1:
        country_roi = roi.get("country_roi", [])
        if len(country_roi) > 0:
            df_roi = pd.DataFrame(country_roi)
            df_roi = df_roi[df_roi["country"] != "Unknown"]

            col1, col2 = st.columns([1.2, 0.8])

            with col1:
                st.markdown('<div class="chart-container">', unsafe_allow_html=True)
                st.subheader("ROI Heatmap")
                fig = px.choropleth(
                    df_roi,
                    locations="country",
                    locationmode="country names",
                    color="roi_score",
                    color_continuous_scale=[[0, 'rgba(239,159,39,0.2)'], [1, '#EF9F27']],
                    scope="africa"
                )
                fig.update_layout(
                    height=450,
                    geo=dict(bgcolor='rgba(0,0,0,0)', landcolor='rgba(255,255,255,0.05)'),
                    paper_bgcolor='rgba(0,0,0,0)',
                    margin=dict(t=30, b=10, l=10, r=10)
                )
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

            with col2:
                st.markdown('<div class="chart-container">', unsafe_allow_html=True)
                st.subheader("Performance Matrix")
                fig = px.scatter(
                    df_roi,
                    x="total_requests",
                    y="demo_conversions",
                    size="roi_score",
                    color="country",
                    color_discrete_sequence=COLORS
                )
                fig = dark_layout(fig, height=450)
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)

    with tab2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        st.subheader("Active Campaigns")

        campaigns = [
            {"name": "Pan-African AI", "reach": "45K", "engagement": "8.2%", "conversion": "3.1%", "status": "Active"},
            {"name": "Kenya Tech Summit", "reach": "12K", "engagement": "12.5%", "conversion": "5.8%", "status": "Completed"},
            {"name": "South Africa Launch", "reach": "28K", "engagement": "9.7%", "conversion": "4.2%", "status": "Active"},
            {"name": "Nigeria Awareness", "reach": "34K", "engagement": "6.8%", "conversion": "2.4%", "status": "Planning"}
        ]

        for campaign in campaigns:
            status_color = "#1D9E75" if campaign['status'] == "Active" else "#EF9F27" if campaign['status'] == "Planning" else "#378ADD"
            st.markdown(f"""
            <div style="
                background: rgba(255,255,255,0.03);
                border-radius: 12px;
                padding: 15px 20px;
                margin-bottom: 10px;
                border: 1px solid rgba(255,255,255,0.08);
                display: flex;
                justify-content: space-between;
                align-items: center;
            ">
                <div style="flex: 2;">
                    <strong style="color: white;">{campaign['name']}</strong>
                    <span style="
                        background: {status_color};
                        color: white;
                        padding: 2px 10px;
                        border-radius: 12px;
                        font-size: 11px;
                        margin-left: 10px;
                    ">{campaign['status']}</span>
                </div>
                <div style="flex: 3; display: flex; justify-content: space-around;">
                    <div><span style="color: rgba(255,255,255,0.5);">Reach:</span> {campaign['reach']}</div>
                    <div><span style="color: rgba(255,255,255,0.5);">Engagement:</span> {campaign['engagement']}</div>
                    <div><span style="color: #1D9E75; font-weight: 600;">Conv: {campaign['conversion']}</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# EXECUTIVE PAGE
# ══════════════════════════════════════════════════════════════════════════════

elif page == "Executive":

    # ── HERO ──────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="hero-section" style="background: linear-gradient(135deg, rgba(83,74,183,0.15) 0%, rgba(55,138,221,0.1) 100%);">
        <h1 style="margin: 0; font-size: 2.5rem;">Executive Command</h1>
        <p style="color: rgba(255,255,255,0.6); font-size: 16px; margin: 10px 0 0;">
            Strategic intelligence & expansion analytics
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.info(
        "🌍 Predictive analytics indicate strong market expansion potential "
        "in high-engagement African regions. Kenya and Nigeria show highest growth velocity."
    )

    # ── KPI ROW ──────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kpi_card("Global Traffic", f"{kpi.get('total_requests', 0):,}", "▲ +18% YoY")
    with c2:
        kpi_card("Expansion Market", kpi.get("top_expansion_market", "N/A"), "Highest potential")
    with c3:
        kpi_card("Forecast Growth", f"{kpi.get('forecast_growth_rate', 0)}%", "Next quarter")
    with c4:
        kpi_card("Opportunity Score", f"{kpi.get('top_expansion_market_score', 0)}/100", "Market readiness")

    st.markdown("---")

    # ── MARKET MAP + RANKING (60/40) ─────────────────────────────────────
    market_scores = presc.get("market_scores", [])

    if len(market_scores) > 0:
        df_ms = pd.DataFrame(market_scores)
        df_ms = df_ms[df_ms["country"] != "Unknown"]

        col1, col2 = st.columns([1.2, 0.8])

        with col1:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("Market Expansion Opportunities")
            fig = px.choropleth(
                df_ms,
                locations="country",
                locationmode="country names",
                color="opportunity_score",
                color_continuous_scale=[[0, 'rgba(83,74,183,0.2)'], [1, '#534AB7']],
                scope="africa"
            )
            fig.update_layout(
                height=450,
                geo=dict(bgcolor='rgba(0,0,0,0)', landcolor='rgba(255,255,255,0.05)'),
                paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(t=30, b=10, l=10, r=10)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown('<div class="chart-container">', unsafe_allow_html=True)
            st.subheader("Market Readiness Ranking")
            fig = px.bar(
                df_ms.sort_values("opportunity_score", ascending=True),
                x="opportunity_score",
                y="country",
                orientation="h",
                color="opportunity_score",
                color_continuous_scale=[[0, '#534AB7'], [1, '#378ADD']]
            )
            fig = dark_layout(fig, height=450)
            st.plotly_chart(fig, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── PREDICTIVE FORECAST ──────────────────────────────────────────────
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("Predictive Growth Forecast")
    st.caption("Traffic + conversions · next 30 days")

    traffic_fc = predict.get("traffic_forecast", [])
    demo_fc = predict.get("demo_forecast", [])

    if len(traffic_fc) > 0 and len(demo_fc) > 0:
        df_tfc = pd.DataFrame(traffic_fc)
        df_dfc = pd.DataFrame(demo_fc)
        df_tfc["date"] = pd.to_datetime(df_tfc["date"])
        df_dfc["date"] = pd.to_datetime(df_dfc["date"])

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=df_tfc["date"], y=df_tfc["predicted"],
            name="Traffic forecast",
            line=dict(color=BLUE, width=2),
            fill='tozeroy',
            fillcolor='rgba(55,138,221,0.1)'
        ))
        fig.add_trace(go.Scatter(
            x=df_dfc["date"], y=df_dfc["predicted"],
            name="Demo forecast",
            line=dict(color=TEAL, width=2),
            fill='tozeroy',
            fillcolor='rgba(29,158,117,0.1)'
        ))
        fig = dark_layout(fig, height=400)
        fig.update_layout(
            xaxis_title="",
            yaxis_title="Predicted count",
            legend=dict(orientation="h", y=1.1, x=0.5, xanchor="center")
        )
        st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── RECOMMENDATIONS ──────────────────────────────────────────────────
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.subheader("🎯 Strategic Recommendations")

    recommendations = presc.get("recommendations", [])

    if len(recommendations) > 0:
        for rec in recommendations:
            priority = rec.get("priority", "Low")
            text = rec.get("recommendation", "")

            if priority == "High":
                st.markdown(
                    f'<div class="rec-high"><strong>🔴 HIGH PRIORITY</strong><br>{text}</div>',
                    unsafe_allow_html=True
                )
            elif priority == "Medium":
                st.markdown(
                    f'<div class="rec-med"><strong>🟡 MEDIUM PRIORITY</strong><br>{text}</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="rec-low"><strong>🟢 LOW PRIORITY</strong><br>{text}</div>',
                    unsafe_allow_html=True
                )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    # ── EXECUTIVE SCORECARD (3 gauges) ───────────────────────────────────
    st.subheader("Executive Scorecard")
    sc1, sc2, sc3 = st.columns(3)

    with sc1:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = gauge_chart(85, "Market Health", TEAL)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with sc2:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = gauge_chart(72, "Growth Velocity", PURPLE)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with sc3:
        st.markdown('<div class="chart-container">', unsafe_allow_html=True)
        fig = gauge_chart(91, "AI Readiness", BLUE)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)