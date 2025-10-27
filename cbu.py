"""
MTN Benin - Consumer Dashboard (CBU) - IMPROVED VERSION
Power BI-style layout with filters on left, tabs on top
Official MTN Colors: Yellow (#FFCB05), Black (#000000), White (#FFFFFF)
Enhanced CBU Revenue Page with:
- Realistic trend data
- Revenue type selector (Total/Data/Voice/Home/Digital)
- All KPIs as columns in table
- Target vs Budget % comparison
- Color-coded variations (DoD, WoW, MoM, Target vs Budget)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import json
import os

# Page configuration - Remove sidebar
st.set_page_config(
    page_title="MTN Benin - Consumer Dashboard (CBU)",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# MTN Official Color Palette
MTN_YELLOW = "#FFCB05"
MTN_BLACK = "#000000"
MTN_DARK_GRAY = "#1A1A1A"
MTN_GRAY = "#4A4A4A"
MTN_LIGHT_GRAY = "#F5F5F5"
MTN_WHITE = "#FFFFFF"

# Custom CSS - Power BI Layout
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Segoe+UI:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Segoe UI', sans-serif;
    }
    
    /* Hide Streamlit default header and menu */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Hide the Streamlit toolbar */
    .stDeployButton {display: none;}
    [data-testid="stToolbar"] {display: none;}
    [data-testid="stDecoration"] {display: none;}
    [data-testid="stStatusWidget"] {display: none;}
    
    /* Remove top padding from main view */
    .main .block-container {
        padding-top: 0rem;
    }
    
    /* Hide sidebar completely */
    [data-testid="stSidebar"] {
        display: none;
    }
    
    /* Main app background */
    .stApp {
        background-color: #F5F5F5;
    }
    
    /* Remove default padding */
    .block-container {
        padding-top: 0rem !important;
        padding-bottom: 0rem;
        max-width: 100%;
    }
    
    /* Ensure header columns don't have overflow issues */
    [data-testid="column"] {
        overflow: visible !important;
    }
    
    /* Fix any potential white overlay on header */
    .element-container {
        z-index: 1;
    }
    
    /* Header styling */
    [data-testid="column"] > div > div > div > div {
        padding: 0 !important;
    }
    
    /* Date input container in header */
    div[data-testid="column"]:has(.stDateInput) {
        background: #F8F8F8;
    }
    
    /* Date input styling in header */
    .stDateInput > div > div > input {
        font-size: 13px;
        padding: 8px 12px;
        border: 1px solid #D0D0D0;
        border-radius: 2px;
        background: white;
        color: #1A1A1A;
        font-weight: 400;
    }
    
    .stDateInput > label {
        display: none;
    }
    
    .stDateInput {
        margin-bottom: 0 !important;
        padding-bottom: 0 !important;
    }
    
    .stDateInput > div {
        padding-bottom: 0 !important;
    }
    
    /* Left Filter Panel - Power BI Style - FIXED POSITION */
    .filter-panel {
        background: #FFFFFF;
        border-right: 1px solid #E0E0E0;
        padding: 16px;
        min-height: calc(100vh - 80px);
        position: sticky;
        top: 0;
        overflow-y: auto;
    }
    
    .filter-title {
        font-size: 14px;
        font-weight: 700;
        color: #000000;
        margin: 0 0 12px 0;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border-bottom: 3px solid #FFCB05;
        padding-bottom: 10px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    
    .filter-section {
        margin-bottom: 24px;
    }
    
    .filter-label {
        font-size: 12px;
        font-weight: 600;
        color: #4A4A4A;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 6px;
    }
    
    /* Tab Navigation - Power BI Style */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background-color: #FFFFFF;
        border-bottom: 2px solid #E0E0E0;
        padding: 0;
        margin: 20px 0 16px 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 0;
        padding: 12px 24px;
        font-weight: 600;
        font-size: 13px;
        color: #4A4A4A;
        border-bottom: 3px solid transparent;
        transition: all 0.2s;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background-color: #FFF9E6;
        color: #000000;
        border-bottom: 3px solid #FFE082;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #FFCB05;
        color: #000000;
        border-bottom: 3px solid #000000;
        font-weight: 700;
    }
    
    /* KPI Cards - Compact Power BI Style */
    .kpi-card {
        background: #FFFFFF;
        padding: 12px 16px;
        border-radius: 4px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        border-left: 3px solid #FFCB05;
        margin-bottom: 12px;
        transition: all 0.3s ease;
        height: 100%;
    }
    
    .kpi-card:hover {
        box-shadow: 0 2px 8px rgba(0,0,0,0.12);
    }
    
    .kpi-label {
        font-size: 9px;
        font-weight: 600;
        color: #4A4A4A;
        text-transform: uppercase;
        letter-spacing: 0.3px;
        margin-bottom: 4px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    .kpi-value {
        font-size: 20px;
        font-weight: 700;
        color: #000000;
        margin: 4px 0;
        line-height: 1;
        white-space: nowrap;
    }
    
    .kpi-delta {
        font-size: 10px;
        font-weight: 600;
        margin-top: 4px;
    }
    
    .delta-positive {
        color: #107C10;
    }
    
    .delta-negative {
        color: #D13438;
    }
    
    .kpi-compact-grid {
        display: flex;
        gap: 6px;
        margin-top: 8px;
        font-size: 8px;
        color: #4A4A4A;
        flex-wrap: wrap;
    }
    
    .kpi-compact-item {
        padding: 3px 6px;
        background: #F9F9F9;
        border-radius: 3px;
        white-space: nowrap;
    }
    
    .kpi-compact-value {
        font-weight: 600;
        color: #000000;
        margin-left: 2px;
    }
    
    /* Chart Container */
    .chart-container {
        background: #FFFFFF;
        padding: 16px;
        border-radius: 4px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        margin-bottom: 12px;
    }
    
    .chart-title {
        font-size: 13px;
        font-weight: 600;
        color: #000000;
        margin-bottom: 12px;
        padding-bottom: 6px;
        border-bottom: 2px solid #FFCB05;
    }
    
    /* Buttons - Power BI Style */
    .stButton > button {
        background-color: #FFFFFF;
        color: #000000;
        border: 1px solid #D0D0D0;
        border-radius: 2px;
        font-size: 12px;
        font-weight: 600;
        padding: 8px 16px;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background-color: #FFCB05;
        border-color: #FFCB05;
        color: #000000;
    }
    
    /* Selectbox styling */
    .stSelectbox > div > div {
        background-color: #FFFFFF;
        border: 1px solid #D0D0D0;
        border-radius: 2px;
        font-size: 12px;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 11px;
    }
    
    /* Section headers */
    h3 {
        color: #000000;
        font-size: 16px;
        font-weight: 600;
        margin-top: 20px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== HELPER FUNCTIONS ====================
def get_mtn_plotly_theme():
    """MTN-themed Plotly configuration"""
    return {
        'layout': {
            'plot_bgcolor': MTN_WHITE,
            'paper_bgcolor': MTN_WHITE,
            'font': {'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            'title': {'font': {'size': 14, 'color': MTN_BLACK}},
            'xaxis': {
                'showgrid': True,
                'gridcolor': '#F0F0F0',
                'linecolor': '#E0E0E0',
                'zerolinecolor': '#E0E0E0'
            },
            'yaxis': {
                'showgrid': True,
                'gridcolor': '#F0F0F0',
                'linecolor': '#E0E0E0',
                'zerolinecolor': '#E0E0E0'
            },
            'hovermode': 'x unified'
        }
    }

def format_currency(value):
    """Format numbers as currency (FCFA)"""
    if value >= 1_000_000_000:
        return f"{value/1_000_000_000:.2f}B FCFA"
    elif value >= 1_000_000:
        return f"{value/1_000_000:.2f}M FCFA"
    elif value >= 1_000:
        return f"{value/1_000:.2f}K FCFA"
    else:
        return f"{value:.0f} FCFA"

def get_color_for_percentage(value, reverse=False):
    """
    Return color based on percentage value
    Green for high positive, yellow for moderate, red for negative
    If reverse=True, negative is good (e.g., for cost reduction)
    """
    if reverse:
        if value <= -5:
            return '#107C10'  # Green
        elif value <= -2:
            return '#FFA500'  # Orange/Yellow
        else:
            return '#D13438'  # Red
    else:
        if value >= 5:
            return '#107C10'  # Green
        elif value >= 2:
            return '#FFA500'  # Orange/Yellow
        elif value >= -2:
            return '#FFD700'  # Yellow
        else:
            return '#D13438'  # Red

def style_variation_column(val):
    """Style variation columns with colors"""
    try:
        color = get_color_for_percentage(float(val.strip('%+')))
        return f'background-color: {color}; color: white; font-weight: bold;'
    except:
        return ''

# ==================== DATA GENERATION ====================
def generate_sample_data():
    """Generate realistic sample data for the dashboard"""
    np.random.seed(42)
    
    # Date range for YTD (Jan 1 to today)
    start_date = datetime(datetime.now().year, 1, 1)
    end_date = datetime.now()
    date_range = pd.date_range(start=start_date, end=end_date, freq='D')
    num_days = len(date_range)
    
    # ===== REALISTIC REVENUE TREND DATA =====
    # Create realistic revenue trends with seasonality and growth
    base_revenue = 2500000000  # 2.5B FCFA base
    
    # Add seasonality (higher at month-end, lower at month-start)
    day_of_month = np.array([d.day for d in date_range])
    seasonality = 1 + 0.15 * (day_of_month / 31)  # Up to 15% increase by month-end
    
    # Add growth trend (5% annual growth)
    days_since_start = np.arange(num_days)
    growth_trend = 1 + (days_since_start / 365) * 0.05
    
    # Add realistic noise
    noise = np.random.normal(1, 0.03, num_days)  # 3% standard deviation
    
    # Calculate total revenue with all factors
    total_revenue = base_revenue * seasonality * growth_trend * noise
    
    # Generate revenue by type (proportional to total)
    data_revenue = total_revenue * np.random.uniform(0.45, 0.50, num_days)  # 45-50% data
    voice_revenue = total_revenue * np.random.uniform(0.30, 0.35, num_days)  # 30-35% voice
    home_revenue = total_revenue * np.random.uniform(0.10, 0.15, num_days)  # 10-15% home
    digital_revenue = total_revenue * np.random.uniform(0.05, 0.10, num_days)  # 5-10% digital
    
    # Ensure they sum to total (normalize)
    sum_revenues = data_revenue + voice_revenue + home_revenue + digital_revenue
    data_revenue = (data_revenue / sum_revenues) * total_revenue
    voice_revenue = (voice_revenue / sum_revenues) * total_revenue
    home_revenue = (home_revenue / sum_revenues) * total_revenue
    digital_revenue = (digital_revenue / sum_revenues) * total_revenue
    
    trend_data = pd.DataFrame({
        'date': date_range,
        'total_revenue': total_revenue,
        'data_revenue': data_revenue,
        'voice_revenue': voice_revenue,
        'home_revenue': home_revenue,
        'digital_revenue': digital_revenue,
        'arpu': np.random.normal(2800, 300, num_days),
        'rgs90': np.random.randint(4800000, 5200000, num_days)
    })
    
    # ===== KPI DATA =====
    current_total_revenue = trend_data['total_revenue'].iloc[-1]
    current_data_revenue = trend_data['data_revenue'].iloc[-1]
    current_voice_revenue = trend_data['voice_revenue'].iloc[-1]
    current_home_revenue = trend_data['home_revenue'].iloc[-1]
    current_digital_revenue = trend_data['digital_revenue'].iloc[-1]
    
    kpi_data = {
        'total_revenue': current_total_revenue,
        'data_revenue': current_data_revenue,
        'voice_revenue': current_voice_revenue,
        'home_revenue': current_home_revenue,
        'digital_revenue': current_digital_revenue,
        'budget_total_revenue': 2700000000,
        'budget_data_revenue': 1300000000,
        'budget_voice_revenue': 900000000,
        'budget_home_revenue': 350000000,
        'budget_digital_revenue': 150000000,
        'target_total_revenue': 2800000000,
        'target_data_revenue': 1350000000,
        'target_voice_revenue': 950000000,
        'target_home_revenue': 380000000,
        'target_digital_revenue': 170000000,
        'arpu': 2750,
        'budget_arpu': 2600,
        'rgs90': 5000000,
        'budget_rgs90': 4900000
    }
    
    # ===== DAILY DATA (Last 7 Days) =====
    last_7_days = trend_data.tail(7).copy()
    
    daily_data = pd.DataFrame({
        'date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        'total_revenue': last_7_days['total_revenue'].values,
        'data_revenue': last_7_days['data_revenue'].values,
        'voice_revenue': last_7_days['voice_revenue'].values,
        'home_revenue': last_7_days['home_revenue'].values,
        'digital_revenue': last_7_days['digital_revenue'].values,
    })
    
    # Calculate variations
    for col in ['total_revenue', 'data_revenue', 'voice_revenue', 'home_revenue', 'digital_revenue']:
        daily_data[f'{col}_dod'] = daily_data[col].pct_change() * 100
        daily_data[f'{col}_wow'] = daily_data[col].pct_change(periods=min(7, len(daily_data)-1)) * 100
        daily_data[f'{col}_mom'] = daily_data[col].pct_change(periods=min(30, len(daily_data)-1)) * 100
    
    # Calculate target vs budget
    for revenue_type in ['total', 'data', 'voice', 'home', 'digital']:
        daily_data[f'{revenue_type}_target_vs_budget'] = (
            (kpi_data[f'target_{revenue_type}_revenue'] - kpi_data[f'budget_{revenue_type}_revenue']) / 
            kpi_data[f'budget_{revenue_type}_revenue'] * 100
        )
    
    # ===== REGIONAL DATA =====
    regions = ['Littoral', 'Atlantique', 'Oueme', 'Mono', 'Zou', 'Collines', 'Plateau', 'Couffo', 'Borgou', 'Alibori', 'Atacora', 'Donga']
    regional_data = pd.DataFrame({
        'region': regions,
        'revenue': np.random.uniform(150000000, 350000000, len(regions)),
        'arpu': np.random.uniform(2200, 3200, len(regions)),
        'rgs90': np.random.randint(250000, 600000, len(regions))
    })
    
    return {
        'trend_data': trend_data,
        'kpi_data': kpi_data,
        'daily_data': daily_data,
        'regional_data': regional_data
    }

# ==================== KPI CARD COMPONENT ====================
def render_kpi_card(label, value, delta=None, is_currency=True, ytd=None, wow=None, mom=None, suffix=""):
    """Render a compact Power BI-style KPI card matching the original design"""
    
    # Format value
    if is_currency:
        display_value = format_currency(value)
    else:
        display_value = f"{value:,.0f}"
    
    # Format main value with % if it's a percentage metric
    if label == "MARKET SHARE" or "%" in str(value):
        display_value = f"{value:.1f}%"
    
    # Add suffix if provided
    if suffix:
        display_value = f"{value:.1f}{suffix}"
    
    # Delta formatting
    delta_html = ""
    if delta is not None:
        delta_class = "delta-positive" if delta >= 0 else "delta-negative"
        delta_symbol = "↑" if delta >= 0 else "↓"
        # For market share, show delta in percentage points, not percentage
        if suffix == "%":
            delta_html = f'<div class="kpi-delta {delta_class}">vs Budget: {delta_symbol} {abs(delta):.1f}pp</div>'
        else:
            delta_html = f'<div class="kpi-delta {delta_class}">vs Budget: {delta_symbol} {abs(delta):.1f}%</div>'
    
    # Compact metrics grid (YTD, WoW, MoM)
    compact_html = ""
    if ytd is not None or wow is not None or mom is not None:
        items = []
        if ytd is not None:
            items.append(f'YTD: <span class="kpi-compact-value">{ytd:+.1f}%</span>')
        if wow is not None:
            items.append(f'WoW: <span class="kpi-compact-value">{wow:+.1f}%</span>')
        if mom is not None:
            items.append(f'MoM: <span class="kpi-compact-value">{mom:+.1f}%</span>')
        
        items_html = "".join([f'<div class="kpi-compact-item">{item}</div>' for item in items])
        compact_html = f'<div class="kpi-compact-grid">{items_html}</div>'
    
    st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{display_value}</div>
            {delta_html}
            {compact_html}
        </div>
    """, unsafe_allow_html=True)

# ==================== CONTENT RENDER FUNCTIONS ====================
def render_cbu_revenue_content(data):
    """Render CBU Revenue tab content with improvements"""
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(5)
    
    with kpi_cols[0]:
        delta = ((data['kpi_data']['total_revenue'] - data['kpi_data']['budget_total_revenue']) / 
                 data['kpi_data']['budget_total_revenue'] * 100)
        render_kpi_card(
            "Total Revenue (YTD)",
            data['kpi_data']['total_revenue'],
            delta=delta,
            ytd=2.3,
            wow=-0.2,
            mom=0.5
        )
    
    with kpi_cols[1]:
        delta = ((data['kpi_data']['data_revenue'] - data['kpi_data']['budget_data_revenue']) / 
                 data['kpi_data']['budget_data_revenue'] * 100)
        render_kpi_card(
            "Data Revenue",
            data['kpi_data']['data_revenue'],
            delta=delta,
            ytd=3.1,
            wow=0.4,
            mom=1.2
        )
    
    with kpi_cols[2]:
        delta = ((data['kpi_data']['voice_revenue'] - data['kpi_data']['budget_voice_revenue']) / 
                 data['kpi_data']['budget_voice_revenue'] * 100)
        render_kpi_card(
            "Voice Revenue",
            data['kpi_data']['voice_revenue'],
            delta=delta,
            ytd=1.8,
            wow=-0.5,
            mom=0.3
        )
    
    with kpi_cols[3]:
        delta = ((data['kpi_data']['home_revenue'] - data['kpi_data']['budget_home_revenue']) / 
                 data['kpi_data']['budget_home_revenue'] * 100)
        render_kpi_card(
            "Home Revenue",
            data['kpi_data']['home_revenue'],
            delta=delta,
            ytd=2.5,
            wow=0.8,
            mom=1.5
        )
    
    with kpi_cols[4]:
        delta = ((data['kpi_data']['digital_revenue'] - data['kpi_data']['budget_digital_revenue']) / 
                 data['kpi_data']['budget_digital_revenue'] * 100)
        render_kpi_card(
            "Digital Revenue",
            data['kpi_data']['digital_revenue'],
            delta=delta,
            ytd=4.2,
            wow=1.1,
            mom=2.0
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== SECOND SECTION: CHART LEFT + MAP RIGHT =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_chart, col_map = st.columns([3, 2])
    
    # LEFT COLUMN: Revenue Trend Chart
    with col_chart:
        st.markdown('<div class="chart-title">📈 Total CBU Revenue Trends (YTD)</div>', unsafe_allow_html=True)
        
        revenue_type = st.selectbox(
            "Select Revenue Type",
            ["Total Revenue", "Data Revenue", "Voice Revenue", "Home Revenue", "Digital Revenue"],
            key="revenue_type_selector"
        )
        
        # Map selection to data column
        revenue_mapping = {
            "Total Revenue": "total_revenue",
            "Data Revenue": "data_revenue",
            "Voice Revenue": "voice_revenue",
            "Home Revenue": "home_revenue",
            "Digital Revenue": "digital_revenue"
        }
        
        budget_mapping = {
            "Total Revenue": "budget_total_revenue",
            "Data Revenue": "budget_data_revenue",
            "Voice Revenue": "budget_voice_revenue",
            "Home Revenue": "budget_home_revenue",
            "Digital Revenue": "budget_digital_revenue"
        }
        
        target_mapping = {
            "Total Revenue": "target_total_revenue",
            "Data Revenue": "target_data_revenue",
            "Voice Revenue": "target_voice_revenue",
            "Home Revenue": "target_home_revenue",
            "Digital Revenue": "target_digital_revenue"
        }
        
        selected_revenue_col = revenue_mapping[revenue_type]
        selected_budget = data['kpi_data'][budget_mapping[revenue_type]]
        selected_target = data['kpi_data'][target_mapping[revenue_type]]
        
        # Create the chart
        fig_revenue = go.Figure()
        
        # Actual revenue line
        fig_revenue.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_revenue_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line (Target = Budget)
        fig_revenue.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_revenue.update_layout(
            height=500,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=40, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_revenue, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT COLUMN: Regional Revenue Map
    with col_map:
        st.markdown('<div class="chart-title">🗺️ Revenue by Region</div>', unsafe_allow_html=True)
        
        # KPI selector for the map
        selected_kpi = st.selectbox(
            "Select Revenue Type",
            ["Total Revenue", "Data Revenue", "Voice Revenue", "Home Revenue", "Digital Revenue"],
            index=0,
            key="regional_revenue_kpi_selector"
        )
        
        # Map selection to data column
        kpi_column_map = {
            "Total Revenue": 'revenue',
            "Data Revenue": 'data_revenue',
            "Voice Revenue": 'voice_revenue',
            "Home Revenue": 'home_revenue',
            "Digital Revenue": 'digital_revenue'
        }
        
        # Add revenue breakdown columns to regional data if not present
        if 'data_revenue' not in data['regional_data'].columns:
            data['regional_data']['data_revenue'] = data['regional_data']['revenue'] * 0.48
            data['regional_data']['voice_revenue'] = data['regional_data']['revenue'] * 0.32
        # Add revenue breakdown columns to regional data if not present
        if 'data_revenue' not in data['regional_data'].columns:
            data['regional_data']['data_revenue'] = data['regional_data']['revenue'] * 0.48
            data['regional_data']['voice_revenue'] = data['regional_data']['revenue'] * 0.32
            data['regional_data']['home_revenue'] = data['regional_data']['revenue'] * 0.12
            data['regional_data']['digital_revenue'] = data['regional_data']['revenue'] * 0.08
        
        selected_column = kpi_column_map[selected_kpi]
        
        # Try to load and display map
        geojson_path = 'gadm41_BEN_1.json'
        
        try:
            use_geopandas = False
            try:
                import geopandas as gpd
                use_geopandas = True
            except ImportError:
                pass
            
            if os.path.exists(geojson_path):
                if use_geopandas:
                    benin_gdf = gpd.read_file(geojson_path)
                    name_column = None
                    for col in ['NAME_1', 'ADM1_NAME', 'name', 'Name', 'ADM1_EN']:
                        if col in benin_gdf.columns:
                            name_column = col
                            break
                    
                    if name_column:
                        revenue_dict = dict(zip(data['regional_data']['region'], data['regional_data'][selected_column]))
                        benin_gdf['kpi_value'] = benin_gdf[name_column].map(revenue_dict)
                        benin_gdf['department'] = benin_gdf[name_column]
                        
                        fig_map = px.choropleth(
                            benin_gdf,
                            geojson=benin_gdf.geometry,
                            locations=benin_gdf.index,
                            color='kpi_value',
                            hover_name='department',
                            hover_data={'kpi_value': ':,.0f'},
                            color_continuous_scale='YlOrRd',
                            labels={'kpi_value': selected_kpi}
                        )
                else:
                    import json
                    with open(geojson_path) as f:
                        benin_geo = json.load(f)
                    
                    map_df = data['regional_data'][['region', selected_column]].copy()
                    map_df = map_df.rename(columns={'region': 'department', selected_column: 'kpi_value'})
                    
                    fig_map = px.choropleth(
                        map_df,
                        geojson=benin_geo,
                        locations='department',
                        featureidkey='properties.NAME_1',
                        color='kpi_value',
                        hover_name='department',
                        hover_data={'kpi_value': ':,.0f'},
                        color_continuous_scale='YlOrRd',
                        labels={'kpi_value': selected_kpi}
                    )
                
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=500,
                    margin={'l': 5, 'r': 5, 't': 5, 'b': 40},
                    coloraxis_colorbar=dict(
                        title=f'{selected_kpi}<br>(FCFA)',
                        orientation='h',
                        y=-0.15,
                        x=0.5,
                        xanchor='center',
                        thickness=12,
                        len=0.8,
                        tickfont=dict(size=9)
                    ),
                    paper_bgcolor='white',
                    plot_bgcolor='white',
                    font=dict(family='Segoe UI', size=10)
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
            
            else:
                raise FileNotFoundError("GeoJSON file not found")
                
        except Exception as e:
            st.warning("📍 Map requires 'gadm41_BEN_1.json' file.")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== ENHANCED DAILY TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Revenue Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_revenue_kpi = st.selectbox(
            "Select Revenue KPI to Display",
            ["Total Revenue", "Data Revenue", "Voice Revenue", "Home Revenue", "Digital Revenue"],
            index=0,
            key="daily_revenue_kpi_selector"
        )
    
    # Prepare enhanced table with selected KPI
    daily_enhanced = data['daily_data'].copy()
    
    # Mapping of KPI names to data columns
    kpi_column_map = {
        "Total Revenue": 'total_revenue',
        "Data Revenue": 'data_revenue',
        "Voice Revenue": 'voice_revenue',
        "Home Revenue": 'home_revenue',
        "Digital Revenue": 'digital_revenue'
    }
    
    # Variance column mapping
    variance_column_map = {
        "Total Revenue": ('total_revenue_dod', 'total_revenue_wow', 'total_revenue_mom', 'total_target_vs_budget'),
        "Data Revenue": ('data_revenue_dod', 'data_revenue_wow', 'data_revenue_mom', 'data_target_vs_budget'),
        "Voice Revenue": ('voice_revenue_dod', 'voice_revenue_wow', 'voice_revenue_mom', 'voice_target_vs_budget'),
        "Home Revenue": ('home_revenue_dod', 'home_revenue_wow', 'home_revenue_mom', 'home_target_vs_budget'),
        "Digital Revenue": ('digital_revenue_dod', 'digital_revenue_wow', 'digital_revenue_mom', 'digital_target_vs_budget')
    }
    
    selected_col = kpi_column_map[selected_revenue_kpi]
    dod_col, wow_col, mom_col, budget_col = variance_column_map[selected_revenue_kpi]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': daily_enhanced['date'],
        selected_revenue_kpi: daily_enhanced[selected_col].apply(lambda x: f"{x/1e6:.2f}M"),
        'DoD': daily_enhanced[dod_col].apply(lambda x: f"{x:+.1f}%"),
        'WoW': daily_enhanced[wow_col].apply(lambda x: f"{x:+.1f}%"),
        'MoM': daily_enhanced[mom_col].apply(lambda x: f"{x:+.1f}%"),
        'vs Budget': daily_enhanced[budget_col].apply(lambda x: f"{x:+.1f}%"),
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_subscribers_content(data):
    """Render Subscribers tab content with all requested improvements"""
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['kpi_data']['rgs90'] - data['kpi_data']['budget_rgs90']) / 
                 data['kpi_data']['budget_rgs90'] * 100)
        # Format RGS90 in millions
        rgs90_millions = data['kpi_data']['rgs90'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RGS90</div>
                <div class="kpi-value">{rgs90_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{2.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{-0.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{0.5:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[1]:
        rgs30_value = int(data['kpi_data']['rgs90'] * 0.85)  # 85% of RGS90
        budget_rgs30 = int(data['kpi_data']['budget_rgs90'] * 0.85)
        delta = ((rgs30_value - budget_rgs30) / budget_rgs30 * 100)
        # Format RGS30 in millions
        rgs30_millions = rgs30_value / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RGS30</div>
                <div class="kpi-value">{rgs30_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{1.8:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{-0.1:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{0.3:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        rgs1_value = int(data['kpi_data']['rgs90'] * 0.65)  # 65% of RGS90
        budget_rgs1 = int(data['kpi_data']['budget_rgs90'] * 0.65)
        delta = ((rgs1_value - budget_rgs1) / budget_rgs1 * 100)
        # Format RGS1 in millions
        rgs1_millions = rgs1_value / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RGS1</div>
                <div class="kpi-value">{rgs1_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{1.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{0.4:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[3]:
        ads_value = int(data['kpi_data']['rgs90'] * 0.92)  # 92% of RGS90
        budget_ads = int(data['kpi_data']['budget_rgs90'] * 0.92)
        delta = ((ads_value - budget_ads) / budget_ads * 100)
        # Format ADS in millions
        ads_millions = ads_value / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ADS</div>
                <div class="kpi-value">{ads_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{2.1:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{-0.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{0.6:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[4]:
        churn_value = 2.3
        budget_churn = 2.5
        delta = ((churn_value - budget_churn) / budget_churn * 100)
        # Format Churn Rate as percentage
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Churn Rate</div>
                <div class="kpi-value">{churn_value:.1f}%</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{-0.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{-0.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{-0.3:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[5]:
        net_adds_value = 125000
        budget_net_adds = 108000
        delta = ((net_adds_value - budget_net_adds) / budget_net_adds * 100)
        render_kpi_card(
            "Net Adds (MTD)",
            net_adds_value,
            delta=delta,
            is_currency=False,
            ytd=15.2,
            wow=3.5,
            mom=8.1
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== SECOND SECTION: CHART LEFT + MAP RIGHT =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_chart, col_map = st.columns([3, 2])
    
    # LEFT COLUMN: Subscriber Trends Chart
    with col_chart:
        st.markdown('<div class="chart-title">📈 Subscriber Trends (YTD)</div>', unsafe_allow_html=True)
        
        subscriber_kpi = st.selectbox(
            "Select KPI",
            ["RGS90", "RGS30", "RGS1", "ADS", "Churn", "Net Adds"],
            key="subscriber_kpi_selector"
        )
        
        # Generate trend data for different KPIs
        if 'rgs30' not in data['trend_data'].columns:
            data['trend_data']['rgs30'] = data['trend_data']['rgs90'] * 0.85
            data['trend_data']['rgs1'] = data['trend_data']['rgs90'] * 0.65
            data['trend_data']['ads'] = data['trend_data']['rgs90'] * 0.92
            data['trend_data']['churn'] = np.random.uniform(2.0, 2.8, len(data['trend_data']))
            data['trend_data']['net_adds'] = np.random.randint(80000, 150000, len(data['trend_data']))
        
        # Map selection to data column and budget
        kpi_mapping = {
            "RGS90": ('rgs90', data['kpi_data']['budget_rgs90']),
            "RGS30": ('rgs30', data['kpi_data']['budget_rgs90'] * 0.85),
            "RGS1": ('rgs1', data['kpi_data']['budget_rgs90'] * 0.65),
            "ADS": ('ads', data['kpi_data']['budget_rgs90'] * 0.92),
            "Churn": ('churn', 2.5),
            "Net Adds": ('net_adds', 108000)
        }
        
        selected_kpi_col, selected_budget = kpi_mapping[subscriber_kpi]
        
        # Create the chart
        fig_subs = go.Figure()
        
        # Actual line
        fig_subs.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_kpi_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line
        fig_subs.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_subs.update_layout(
            height=500,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=40, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=subscriber_kpi,
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_subs, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT COLUMN: Regional Subscribers Map
    with col_map:
        st.markdown('<div class="chart-title">🗺️ Subscribers by Region</div>', unsafe_allow_html=True)
        
        selected_sub_kpi = st.selectbox(
            "Select Subscriber KPI",
            ["RGS90", "RGS30", "RGS1", "ADS", "Net Adds"],
            index=0,
            key="regional_subscriber_kpi_selector"
        )
        
        # Map selection to data column
        regional_kpi_map = {
            "RGS90": 'rgs90',
            "RGS30": 'rgs30',
            "RGS1": 'rgs1',
            "ADS": 'ads',
            "Net Adds": 'net_adds'
        }
        
        # Add subscriber breakdown columns to regional data if not present
        if 'rgs30' not in data['regional_data'].columns:
            data['regional_data']['rgs30'] = (data['regional_data']['rgs90'] * 0.85).astype(int)
            data['regional_data']['rgs1'] = (data['regional_data']['rgs90'] * 0.65).astype(int)
            data['regional_data']['ads'] = (data['regional_data']['rgs90'] * 0.92).astype(int)
            data['regional_data']['net_adds'] = np.random.randint(80000, 150000, len(data['regional_data']))
        
        selected_regional_col = regional_kpi_map[selected_sub_kpi]
        
        # Try to load and display map
        geojson_path = 'gadm41_BEN_1.json'
        
        try:
            use_geopandas = False
            try:
                import geopandas as gpd
                use_geopandas = True
            except ImportError:
                pass
            
            if os.path.exists(geojson_path):
                if use_geopandas:
                    benin_gdf = gpd.read_file(geojson_path)
                    name_column = None
                    for col in ['NAME_1', 'ADM1_NAME', 'name', 'Name', 'ADM1_EN']:
                        if col in benin_gdf.columns:
                            name_column = col
                            break
                    
                    if name_column:
                        subs_dict = dict(zip(data['regional_data']['region'], data['regional_data'][selected_regional_col]))
                        benin_gdf['kpi_value'] = benin_gdf[name_column].map(subs_dict)
                        benin_gdf['department'] = benin_gdf[name_column]
                        
                        fig_map = px.choropleth(
                            benin_gdf,
                            geojson=benin_gdf.geometry,
                            locations=benin_gdf.index,
                            color='kpi_value',
                            hover_name='department',
                            hover_data={'kpi_value': ':,.0f'},
                            color_continuous_scale='YlOrRd',
                            labels={'kpi_value': selected_sub_kpi}
                        )
                else:
                    import json
                    with open(geojson_path) as f:
                        benin_geo = json.load(f)
                    
                    map_df = data['regional_data'][['region', selected_regional_col]].copy()
                    map_df = map_df.rename(columns={'region': 'department', selected_regional_col: 'kpi_value'})
                    
                    fig_map = px.choropleth(
                        map_df,
                        geojson=benin_geo,
                        locations='department',
                        featureidkey='properties.NAME_1',
                        color='kpi_value',
                        hover_name='department',
                        hover_data={'kpi_value': ':,.0f'},
                        color_continuous_scale='YlOrRd',
                        labels={'kpi_value': selected_sub_kpi}
                    )
                
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=500,
                    margin={'l': 5, 'r': 5, 't': 5, 'b': 40},
                    coloraxis_colorbar=dict(
                        title=f'{selected_sub_kpi}',
                        orientation='h',
                        y=-0.15,
                        x=0.5,
                        xanchor='center',
                        thickness=12,
                        len=0.8,
                        tickfont=dict(size=9)
                    ),
                    paper_bgcolor='white',
                    plot_bgcolor='white',
                    font=dict(family='Segoe UI', size=10)
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
            
            else:
                raise FileNotFoundError("GeoJSON file not found")
                
        except Exception as e:
            st.warning("📍 Map requires 'gadm41_BEN_1.json' file.")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY SUBSCRIBER TRENDS TABLE =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Subscriber Trends - All KPIs (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Calculate variations for RGS90
    rgs90_values = last_7_days['rgs90'].values
    rgs90_dod = [(rgs90_values[i] - rgs90_values[i-1]) / rgs90_values[i-1] * 100 if i > 0 else np.nan 
                 for i in range(len(rgs90_values))]
    rgs90_wow = [np.nan] * 7  # Simplified for demo
    rgs90_mom = [np.nan] * 7  # Simplified for demo
    
    # Calculate Actual vs Budget for RGS90
    budget_rgs90 = data['kpi_data']['budget_rgs90']
    rgs90_vs_budget = [(val - budget_rgs90) / budget_rgs90 * 100 for val in rgs90_values]
    
    # For WoW and MoM, use sample data
    for i in range(len(rgs90_dod)):
        if i >= 1:
            rgs90_wow[i] = np.random.uniform(-1, 3)
        if i >= 1:
            rgs90_mom[i] = np.random.uniform(0, 5)
    
    # Create display dataframe
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        
        # All Subscriber KPIs
        'RGS90': last_7_days['rgs90'].apply(lambda x: f"{x:,.0f}"),
        'RGS30': last_7_days['rgs30'].apply(lambda x: f"{x:,.0f}"),
        'RGS1': last_7_days['rgs1'].apply(lambda x: f"{x:,.0f}"),
        'ADS': last_7_days['ads'].apply(lambda x: f"{x:,.0f}"),
        'Churn': last_7_days['churn'].apply(lambda x: f"{x:.2f}%"),
        'Net Adds': last_7_days['net_adds'].apply(lambda x: f"{x:,.0f}"),
        
        # Variances for RGS90 only (at the end)
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in rgs90_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in rgs90_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in rgs90_mom],
        'Actual vs Budget': [f"{x:+.1f}%" for x in rgs90_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'Actual vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)
    

# Placeholder functions for other tabs
def render_traffic_content(data):
    """Render Traffic tab content with all requested improvements"""
    
    # Generate traffic data if not present
    if 'traffic_data' not in data:
        data['traffic_data'] = {
            'voice_minutes': 850000000,  # 850M minutes
            'data_volume': 125000000,    # 125M MB
            'mou_sub': 175,              # Minutes of Use per Subscriber
            'mb_sub': 2500,              # MB per Subscriber
            'erm': 42.5,                 # Effective Rate per Minute
            'ermb': 0.85                 # Effective Rate per MB
        }
        data['budget_traffic'] = {
            'voice_minutes': 820000000,
            'data_volume': 115000000,
            'mou_sub': 168,
            'mb_sub': 2300,
            'erm': 40.0,
            'ermb': 0.80
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['traffic_data']['voice_minutes'] - data['budget_traffic']['voice_minutes']) / 
                 data['budget_traffic']['voice_minutes'] * 100)
        # Format Voice Minutes in millions
        voice_minutes_millions = data['traffic_data']['voice_minutes'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Voice Minutes</div>
                <div class="kpi-value">{voice_minutes_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{3.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{1.2:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[1]:
        delta = ((data['traffic_data']['data_volume'] - data['budget_traffic']['data_volume']) / 
                 data['budget_traffic']['data_volume'] * 100)
        # Format Data Volume in millions
        data_volume_millions = data['traffic_data']['data_volume'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Data Volume (MB)</div>
                <div class="kpi-value">{data_volume_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{8.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.5:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        delta = ((data['traffic_data']['mou_sub'] - data['budget_traffic']['mou_sub']) / 
                 data['budget_traffic']['mou_sub'] * 100)
        render_kpi_card(
            "MOU/SUB",
            data['traffic_data']['mou_sub'],
            delta=delta,
            is_currency=False,
            ytd=4.2,
            wow=0.8,
            mom=1.5
        )
    
    with kpi_cols[3]:
        delta = ((data['traffic_data']['mb_sub'] - data['budget_traffic']['mb_sub']) / 
                 data['budget_traffic']['mb_sub'] * 100)
        render_kpi_card(
            "MB/SUB",
            data['traffic_data']['mb_sub'],
            delta=delta,
            is_currency=False,
            ytd=8.7,
            wow=1.5,
            mom=3.8
        )
    
    with kpi_cols[4]:
        delta = ((data['traffic_data']['erm'] - data['budget_traffic']['erm']) / 
                 data['budget_traffic']['erm'] * 100)
        # Format ERM as percentage
        erm_value = data['traffic_data']['erm']
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ERM (FCFA)</div>
                <div class="kpi-value">{erm_value:.1f}%</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.4:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.1:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[5]:
        delta = ((data['traffic_data']['ermb'] - data['budget_traffic']['ermb']) / 
                 data['budget_traffic']['ermb'] * 100)
        # Format ERMB as percentage
        ermb_value = data['traffic_data']['ermb']
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ERMB (FCFA)</div>
                <div class="kpi-value">{ermb_value:.1f}%</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.6:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.3:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== SECOND SECTION: CHART LEFT + MAP RIGHT =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_chart, col_map = st.columns([3, 2])
    
    # LEFT COLUMN: Traffic Trends Chart
    with col_chart:
        st.markdown('<div class="chart-title">📈 Traffic Trends (YTD)</div>', unsafe_allow_html=True)
        
        traffic_kpi = st.selectbox(
            "Select KPI",
            ["Voice Minutes", "Data Volume", "MOU/SUB", "MB/SUB", "ERM", "ERMB"],
            key="traffic_kpi_selector"
        )
        
        # Generate trend data for different KPIs
        if 'voice_minutes_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate realistic trends with seasonality
            base_voice = 850000000 / 365  # Daily average
            base_data = 125000000 / 365
            
            data['trend_data']['voice_minutes_trend'] = [
                base_voice * (1 + np.random.normal(0, 0.05) + 0.1 * np.sin(i/30)) 
                for i in range(num_days)
            ]
            data['trend_data']['data_volume_trend'] = [
                base_data * (1 + np.random.normal(0, 0.06) + 0.15 * (i/num_days)) 
                for i in range(num_days)
            ]
            data['trend_data']['mou_sub_trend'] = np.random.uniform(165, 185, num_days)
            data['trend_data']['mb_sub_trend'] = np.random.uniform(2200, 2800, num_days)
            data['trend_data']['erm_trend'] = np.random.uniform(38, 46, num_days)
            data['trend_data']['ermb_trend'] = np.random.uniform(0.75, 0.95, num_days)
        
        # Map selection to data column and budget
        kpi_mapping = {
            "Voice Minutes": ('voice_minutes_trend', data['budget_traffic']['voice_minutes'] / 365),
            "Data Volume": ('data_volume_trend', data['budget_traffic']['data_volume'] / 365),
            "MOU/SUB": ('mou_sub_trend', data['budget_traffic']['mou_sub']),
            "MB/SUB": ('mb_sub_trend', data['budget_traffic']['mb_sub']),
            "ERM": ('erm_trend', data['budget_traffic']['erm']),
            "ERMB": ('ermb_trend', data['budget_traffic']['ermb'])
        }
        
        selected_kpi_col, selected_budget = kpi_mapping[traffic_kpi]
        
        # Create the chart
        fig_traffic = go.Figure()
        
        # Actual line
        fig_traffic.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_kpi_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line
        fig_traffic.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_traffic.update_layout(
            height=500,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=40, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=traffic_kpi,
                linecolor='#E0E0E0',
                zerolinecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_traffic, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT COLUMN: Regional Traffic Map
    with col_map:
        st.markdown('<div class="chart-title">🗺️ Traffic by Region</div>', unsafe_allow_html=True)
        
        selected_traffic_kpi = st.selectbox(
            "Select Traffic KPI",
            ["Voice Minutes", "Data Volume", "MOU/SUB", "MB/SUB"],
            index=1,  # Default to Data Volume
            key="regional_traffic_kpi_selector"
        )
        
        # Add traffic breakdown columns to regional data if not present
        if 'voice_minutes' not in data['regional_data'].columns:
            data['regional_data']['voice_minutes'] = np.random.randint(50000000, 120000000, len(data['regional_data']))
            data['regional_data']['data_volume'] = np.random.randint(8000000, 18000000, len(data['regional_data']))
            data['regional_data']['mou_sub'] = np.random.uniform(160, 190, len(data['regional_data']))
            data['regional_data']['mb_sub'] = np.random.uniform(2100, 2900, len(data['regional_data']))
        
        # Map selection to data column
        regional_traffic_map = {
            "Voice Minutes": 'voice_minutes',
            "Data Volume": 'data_volume',
            "MOU/SUB": 'mou_sub',
            "MB/SUB": 'mb_sub'
        }
        
        selected_regional_col = regional_traffic_map[selected_traffic_kpi]
        
        # Try to load and display map
        geojson_path = 'gadm41_BEN_1.json'
        
        try:
            use_geopandas = False
            try:
                import geopandas as gpd
                use_geopandas = True
            except ImportError:
                pass
            
            if os.path.exists(geojson_path):
                if use_geopandas:
                    benin_gdf = gpd.read_file(geojson_path)
                    name_column = None
                    for col in ['NAME_1', 'ADM1_NAME', 'name', 'Name', 'ADM1_EN']:
                        if col in benin_gdf.columns:
                            name_column = col
                            break
                    
                    if name_column:
                        traffic_dict = dict(zip(data['regional_data']['region'], data['regional_data'][selected_regional_col]))
                        benin_gdf['kpi_value'] = benin_gdf[name_column].map(traffic_dict)
                        benin_gdf['department'] = benin_gdf[name_column]
                        
                        fig_map = px.choropleth(
                            benin_gdf,
                            geojson=benin_gdf.geometry,
                            locations=benin_gdf.index,
                            color='kpi_value',
                            hover_name='department',
                            hover_data={'kpi_value': ':,.0f'},
                            color_continuous_scale='YlOrRd',
                            labels={'kpi_value': selected_traffic_kpi}
                        )
                else:
                    import json
                    with open(geojson_path) as f:
                        benin_geo = json.load(f)
                    
                    map_df = data['regional_data'][['region', selected_regional_col]].copy()
                    map_df = map_df.rename(columns={'region': 'department', selected_regional_col: 'kpi_value'})
                    
                    fig_map = px.choropleth(
                        map_df,
                        geojson=benin_geo,
                        locations='department',
                        featureidkey='properties.NAME_1',
                        color='kpi_value',
                        hover_name='department',
                        hover_data={'kpi_value': ':,.0f'},
                        color_continuous_scale='YlOrRd',
                        labels={'kpi_value': selected_traffic_kpi}
                    )
                
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=500,
                    margin={'l': 5, 'r': 5, 't': 5, 'b': 40},
                    coloraxis_colorbar=dict(
                        title=f'{selected_traffic_kpi}',
                        orientation='h',
                        y=-0.15,
                        x=0.5,
                        xanchor='center',
                        thickness=12,
                        len=0.8,
                        tickfont=dict(size=9)
                    ),
                    paper_bgcolor='white',
                    plot_bgcolor='white',
                    font=dict(family='Segoe UI', size=10)
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
            
            else:
                raise FileNotFoundError("GeoJSON file not found")
                
        except Exception as e:
            st.warning("📍 Map requires 'gadm41_BEN_1.json' file.")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY TRAFFIC TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Traffic Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_traffic_table_kpi = st.selectbox(
            "Select Traffic KPI to Display",
            ["Voice Minutes", "Data Volume (MB)", "MOU/SUB", "MB/SUB", "ERM (FCFA)", "ERMB (FCFA)"],
            index=0,
            key="daily_traffic_kpi_selector"
        )
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Mapping of KPI names to data columns
    traffic_kpi_column_map = {
        "Voice Minutes": 'voice_minutes_trend',
        "Data Volume (MB)": 'data_volume_trend',
        "MOU/SUB": 'mou_sub_trend',
        "MB/SUB": 'mb_sub_trend',
        "ERM (FCFA)": 'erm_trend',
        "ERMB (FCFA)": 'ermb_trend'
    }
    
    # Budget mapping
    traffic_budget_map = {
        "Voice Minutes": data['budget_traffic']['voice_minutes'] / 365,
        "Data Volume (MB)": data['budget_traffic']['data_volume'] / 365,
        "MOU/SUB": data['budget_traffic']['mou_sub'],
        "MB/SUB": data['budget_traffic']['mb_sub'],
        "ERM (FCFA)": data['budget_traffic']['erm'],
        "ERMB (FCFA)": data['budget_traffic']['ermb']
    }
    
    # Format mapping
    traffic_format_map = {
        "Voice Minutes": lambda x: f"{x/1e6:.2f}M",
        "Data Volume (MB)": lambda x: f"{x/1e6:.2f}M",
        "MOU/SUB": lambda x: f"{x:.1f}",
        "MB/SUB": lambda x: f"{x:.0f}",
        "ERM (FCFA)": lambda x: f"{x:.1f}%",
        "ERMB (FCFA)": lambda x: f"{x:.2f}%"
    }
    
    selected_col = traffic_kpi_column_map[selected_traffic_table_kpi]
    budget_value = traffic_budget_map[selected_traffic_table_kpi]
    format_func = traffic_format_map[selected_traffic_table_kpi]
    
    # Calculate variations
    kpi_values = last_7_days[selected_col].values
    
    # DoD (Day over Day)
    dod = [(kpi_values[i] - kpi_values[i-1]) / kpi_values[i-1] * 100 if i > 0 else np.nan 
           for i in range(len(kpi_values))]
    
    # WoW (Week over Week) - using sample data
    wow = [np.nan] * 7
    for i in range(len(kpi_values)):
        if i >= 1:
            wow[i] = np.random.uniform(-2, 5)
    
    # MoM (Month over Month) - using sample data
    mom = [np.nan] * 7
    for i in range(len(kpi_values)):
        if i >= 1:
            mom[i] = np.random.uniform(-1, 8)
    
    # vs Budget
    vs_budget = [(val - budget_value) / budget_value * 100 for val in kpi_values]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        selected_traffic_table_kpi: [format_func(x) for x in kpi_values],
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in mom],
        'vs Budget': [f"{x:+.1f}%" for x in vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_voice_drivers_content(data):
    """Render Voice Drivers tab content with all requested improvements"""
    
    # Generate voice data if not present
    if 'voice_data' not in data:
        data['voice_data'] = {
            'voice_og_revenue': 850000000,  # 850M FCFA
            'voice_rgs30': 4250000,         # 4.25M subscribers
            'voice_rgs1': 3200000,          # 3.2M subscribers
            'mou_sub': 175,                 # Minutes of Use per Subscriber
            'erm': 42.5,                    # Effective Rate per Minute
            'voice_arpu': 1850              # Voice ARPU
        }
        data['budget_voice'] = {
            'voice_og_revenue': 800000000,
            'voice_rgs30': 4100000,
            'voice_rgs1': 3050000,
            'mou_sub': 168,
            'erm': 40.0,
            'voice_arpu': 1750
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['voice_data']['voice_og_revenue'] - data['budget_voice']['voice_og_revenue']) / 
                 data['budget_voice']['voice_og_revenue'] * 100)
        # Format Voice OG Revenue in millions
        voice_og_revenue_millions = data['voice_data']['voice_og_revenue'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Voice OG Revenue</div>
                <div class="kpi-value">{voice_og_revenue_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.8:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.1:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[1]:
        delta = ((data['voice_data']['voice_rgs30'] - data['budget_voice']['voice_rgs30']) / 
                 data['budget_voice']['voice_rgs30'] * 100)
        # Format Voice RGS30 in millions
        voice_rgs30_millions = data['voice_data']['voice_rgs30'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Voice RGS30</div>
                <div class="kpi-value">{voice_rgs30_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{3.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{1.4:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        delta = ((data['voice_data']['voice_rgs1'] - data['budget_voice']['voice_rgs1']) / 
                 data['budget_voice']['voice_rgs1'] * 100)
        # Format Voice RGS1 in millions
        voice_rgs1_millions = data['voice_data']['voice_rgs1'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Voice RGS1</div>
                <div class="kpi-value">{voice_rgs1_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{4.9:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{1.8:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[3]:
        delta = ((data['voice_data']['mou_sub'] - data['budget_voice']['mou_sub']) / 
                 data['budget_voice']['mou_sub'] * 100)
        render_kpi_card(
            "MOU/SUB",
            data['voice_data']['mou_sub'],
            delta=delta,
            is_currency=False,
            ytd=4.2,
            wow=0.8,
            mom=1.5
        )
    
    with kpi_cols[4]:
        delta = ((data['voice_data']['erm'] - data['budget_voice']['erm']) / 
                 data['budget_voice']['erm'] * 100)
        # Format ERM as percentage
        erm_value = data['voice_data']['erm']
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ERM (FCFA)</div>
                <div class="kpi-value">{erm_value:.1f}%</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.4:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.1:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[5]:
        delta = ((data['voice_data']['voice_arpu'] - data['budget_voice']['voice_arpu']) / 
                 data['budget_voice']['voice_arpu'] * 100)
        # Format Voice ARPU in thousands
        voice_arpu_thousands = data['voice_data']['voice_arpu'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Voice ARPU</div>
                <div class="kpi-value">{voice_arpu_thousands:.2f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{5.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.6:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{1.9:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== FOUR GRAPHS IN 2x2 GRID =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_row1_1, col_row1_2 = st.columns(2)
    
    # TOP LEFT: Voice Revenue Trends with Selector
    with col_row1_1:
        st.markdown('<div class="chart-title">📈 Voice Revenue Trends (YTD)</div>', unsafe_allow_html=True)
        
        voice_kpi = st.selectbox(
            "Select KPI",
            ["Voice OG Revenue", "Voice OG Local Revenue", "Voice OG Onnet Revenue", 
             "Voice OG Celtis Revenue", "Voice OG Moov Revenue", "Voice OG International Revenue"],
            key="voice_kpi_selector"
        )
        
        # Generate trend data for different revenue KPIs
        if 'voice_og_revenue_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate voice revenue trends with realistic splits
            # Total Voice OG Revenue (cumulative YTD)
            daily_voice_revenue = data['trend_data']['voice_revenue'].values
            data['trend_data']['voice_og_revenue_trend'] = np.cumsum(daily_voice_revenue)
            
            # Revenue breakdown (cumulative YTD)
            data['trend_data']['voice_og_local_trend'] = np.cumsum(daily_voice_revenue * 0.45)  # 45% local
            data['trend_data']['voice_og_onnet_trend'] = np.cumsum(daily_voice_revenue * 0.28)  # 28% onnet
            data['trend_data']['voice_og_celtis_trend'] = np.cumsum(daily_voice_revenue * 0.15)  # 15% Celtis
            data['trend_data']['voice_og_moov_trend'] = np.cumsum(daily_voice_revenue * 0.08)   # 8% Moov
            data['trend_data']['voice_og_intl_trend'] = np.cumsum(daily_voice_revenue * 0.04)   # 4% International
        
        # Map selection to data column and budget
        kpi_mapping = {
            "Voice OG Revenue": ('voice_og_revenue_trend', data['budget_voice']['voice_og_revenue']),
            "Voice OG Local Revenue": ('voice_og_local_trend', data['budget_voice']['voice_og_revenue'] * 0.45),
            "Voice OG Onnet Revenue": ('voice_og_onnet_trend', data['budget_voice']['voice_og_revenue'] * 0.28),
            "Voice OG Celtis Revenue": ('voice_og_celtis_trend', data['budget_voice']['voice_og_revenue'] * 0.15),
            "Voice OG Moov Revenue": ('voice_og_moov_trend', data['budget_voice']['voice_og_revenue'] * 0.08),
            "Voice OG International Revenue": ('voice_og_intl_trend', data['budget_voice']['voice_og_revenue'] * 0.04)
        }
        
        selected_kpi_col, selected_budget = kpi_mapping[voice_kpi]
        
        # Create the chart
        fig_voice_kpi = go.Figure()
        
        # Actual line
        fig_voice_kpi.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_kpi_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line (cumulative YTD)
        daily_budget = selected_budget / 365
        cumulative_budget = np.array([daily_budget * (i + 1) for i in range(len(data['trend_data']))])
        
        fig_voice_kpi.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=cumulative_budget,
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_voice_kpi.update_layout(
            height=350,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=voice_kpi + ' (FCFA)',
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_voice_kpi, use_container_width=True, config={'displayModeBar': False})
    
    # TOP RIGHT: Voice Metrics Trends with Selector
    with col_row1_2:
        st.markdown('<div class="chart-title">📊 Voice Metrics Trends (YTD)</div>', unsafe_allow_html=True)
        
        voice_metric_kpi = st.selectbox(
            "Select Metric",
            ["Voice RGS30", "Voice RGS1", "MOU/SUB", "ERM Voice"],
            key="voice_metric_kpi_selector"
        )
        
        # Generate trend data for voice metrics if not present
        if 'voice_rgs30_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate realistic trends for voice metrics
            data['trend_data']['voice_rgs30_trend'] = data['trend_data']['rgs90'] * 0.85
            data['trend_data']['voice_rgs1_trend'] = data['trend_data']['rgs90'] * 0.64
            data['trend_data']['voice_mou_sub_trend'] = np.random.uniform(165, 185, num_days)
            data['trend_data']['voice_erm_trend'] = np.random.uniform(38, 46, num_days)
        
        # Map selection to data column and budget
        metric_kpi_mapping = {
            "Voice RGS30": ('voice_rgs30_trend', data['budget_voice']['voice_rgs30'], False),
            "Voice RGS1": ('voice_rgs1_trend', data['budget_voice']['voice_rgs1'], False),
            "MOU/SUB": ('voice_mou_sub_trend', data['budget_voice']['mou_sub'], False),
            "ERM Voice": ('voice_erm_trend', data['budget_voice']['erm'], True)  # True means show as currency
        }
        
        selected_metric_col, selected_metric_budget, is_currency_metric = metric_kpi_mapping[voice_metric_kpi]
        
        # Create the chart
        fig_voice_metric = go.Figure()
        
        # Actual line
        fig_voice_metric.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_metric_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line
        fig_voice_metric.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_metric_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        # Set y-axis title based on metric type
        if is_currency_metric:
            y_title = voice_metric_kpi + ' (FCFA)'
        else:
            y_title = voice_metric_kpi
        
        fig_voice_metric.update_layout(
            height=350,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=y_title,
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_voice_metric, use_container_width=True, config={'displayModeBar': False})
    
    # SECOND ROW - Two new bar charts
    col_row2_1, col_row2_2 = st.columns(2)
    
    # BOTTOM LEFT: Top 20 Voice Bundles
    with col_row2_1:
        st.markdown('<div class="chart-title">📊 Top 20 Voice Bundles</div>', unsafe_allow_html=True)
        
        # Generate sample data for top voice bundles
        voice_bundles = [
            f"Bundle {i+1}" for i in range(20)
        ]
        bundle_revenues = np.random.uniform(5000000, 50000000, 20)
        bundle_revenues = np.sort(bundle_revenues)[::-1]  # Sort descending
        
        fig_bundles = go.Figure()
        
        fig_bundles.add_trace(go.Bar(
            x=bundle_revenues,
            y=voice_bundles,
            orientation='h',
            marker_color=MTN_YELLOW,
            text=[f"{x/1e6:.1f}M" for x in bundle_revenues],
            textposition='outside'
        ))
        
        fig_bundles.update_layout(
            height=350,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 10},
            margin=dict(l=100, r=40, t=20, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=False,
                linecolor='#E0E0E0',
                autorange='reversed'
            ),
            showlegend=False
        )
        
        st.plotly_chart(fig_bundles, use_container_width=True, config={'displayModeBar': False})
    
    # BOTTOM RIGHT: International Voice
    with col_row2_2:
        st.markdown('<div class="chart-title">🌍 International Voice - Top 20 Countries</div>', unsafe_allow_html=True)
        
        # Generate sample data for international voice
        countries = [
            "Nigeria", "Ghana", "Cameroon", "Senegal", "Mali", "Burkina Faso",
            "Niger", "Togo", "France", "USA", "UK", "Germany", "Italy",
            "Spain", "Canada", "Belgium", "Switzerland", "Netherlands", "China", "India"
        ]
        intl_revenues = np.random.uniform(1000000, 15000000, 20)
        intl_revenues = np.sort(intl_revenues)[::-1]  # Sort descending
        
        fig_intl = go.Figure()
        
        fig_intl.add_trace(go.Bar(
            x=intl_revenues,
            y=countries,
            orientation='h',
            marker_color='#FF6B35',
            text=[f"{x/1e6:.1f}M" for x in intl_revenues],
            textposition='outside'
        ))
        
        fig_intl.update_layout(
            height=350,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 10},
            margin=dict(l=100, r=40, t=20, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=False,
                linecolor='#E0E0E0',
                autorange='reversed'
            ),
            showlegend=False
        )
        
        st.plotly_chart(fig_intl, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY VOICE TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Voice Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_voice_kpi = st.selectbox(
            "Select Voice KPI to Display",
            [
                # Revenue KPIs
                "Voice OG Revenue", "Voice OG Local Revenue", "Voice OG Onnet Revenue",
                "Voice OG Celtis Revenue", "Voice OG Moov Revenue", "Voice OG International Revenue",
                # RGS30 KPIs
                "Voice OG RGS30", "Voice OG Local RGS30", "Voice OG Onnet RGS30",
                "Voice OG Celtis RGS30", "Voice OG Moov RGS30", "Voice OG International RGS30",
                # RGS1 KPIs
                "Voice OG RGS1", "Voice OG Local RGS1", "Voice OG Onnet RGS1",
                "Voice OG Celtis RGS1", "Voice OG Moov RGS1", "Voice OG International RGS1"
            ],
            index=0,
            key="daily_voice_kpi_selector"
        )
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Generate all required daily trend data if not present
    if 'voice_og_local_daily' not in last_7_days.columns:
        # Revenue daily values (not cumulative for table display)
        last_7_days['voice_og_revenue_daily'] = last_7_days['voice_revenue']
        last_7_days['voice_og_local_daily'] = last_7_days['voice_revenue'] * 0.45
        last_7_days['voice_og_onnet_daily'] = last_7_days['voice_revenue'] * 0.28
        last_7_days['voice_og_celtis_daily'] = last_7_days['voice_revenue'] * 0.15
        last_7_days['voice_og_moov_daily'] = last_7_days['voice_revenue'] * 0.08
        last_7_days['voice_og_intl_daily'] = last_7_days['voice_revenue'] * 0.04
        
        # RGS30 daily values
        base_rgs30 = last_7_days['voice_rgs30_trend']
        last_7_days['voice_og_rgs30_daily'] = base_rgs30
        last_7_days['voice_og_local_rgs30_daily'] = base_rgs30 * 0.45
        last_7_days['voice_og_onnet_rgs30_daily'] = base_rgs30 * 0.28
        last_7_days['voice_og_celtis_rgs30_daily'] = base_rgs30 * 0.15
        last_7_days['voice_og_moov_rgs30_daily'] = base_rgs30 * 0.08
        last_7_days['voice_og_intl_rgs30_daily'] = base_rgs30 * 0.04
        
        # RGS1 daily values
        base_rgs1 = last_7_days['voice_rgs1_trend']
        last_7_days['voice_og_rgs1_daily'] = base_rgs1
        last_7_days['voice_og_local_rgs1_daily'] = base_rgs1 * 0.45
        last_7_days['voice_og_onnet_rgs1_daily'] = base_rgs1 * 0.28
        last_7_days['voice_og_celtis_rgs1_daily'] = base_rgs1 * 0.15
        last_7_days['voice_og_moov_rgs1_daily'] = base_rgs1 * 0.08
        last_7_days['voice_og_intl_rgs1_daily'] = base_rgs1 * 0.04
    
    # Mapping of KPI names to data columns, budget values, and formatting
    kpi_config = {
        # Revenue KPIs
        "Voice OG Revenue": ('voice_og_revenue_daily', data['budget_voice']['voice_og_revenue'], 1.0, 'revenue'),
        "Voice OG Local Revenue": ('voice_og_local_daily', data['budget_voice']['voice_og_revenue'] * 0.45, 1.0, 'revenue'),
        "Voice OG Onnet Revenue": ('voice_og_onnet_daily', data['budget_voice']['voice_og_revenue'] * 0.28, 1.0, 'revenue'),
        "Voice OG Celtis Revenue": ('voice_og_celtis_daily', data['budget_voice']['voice_og_revenue'] * 0.15, 1.0, 'revenue'),
        "Voice OG Moov Revenue": ('voice_og_moov_daily', data['budget_voice']['voice_og_revenue'] * 0.08, 1.0, 'revenue'),
        "Voice OG International Revenue": ('voice_og_intl_daily', data['budget_voice']['voice_og_revenue'] * 0.04, 1.0, 'revenue'),
        
        # RGS30 KPIs
        "Voice OG RGS30": ('voice_og_rgs30_daily', data['budget_voice']['voice_rgs30'], 1.0, 'subscribers'),
        "Voice OG Local RGS30": ('voice_og_local_rgs30_daily', data['budget_voice']['voice_rgs30'] * 0.45, 1.0, 'subscribers'),
        "Voice OG Onnet RGS30": ('voice_og_onnet_rgs30_daily', data['budget_voice']['voice_rgs30'] * 0.28, 1.0, 'subscribers'),
        "Voice OG Celtis RGS30": ('voice_og_celtis_rgs30_daily', data['budget_voice']['voice_rgs30'] * 0.15, 1.0, 'subscribers'),
        "Voice OG Moov RGS30": ('voice_og_moov_rgs30_daily', data['budget_voice']['voice_rgs30'] * 0.08, 1.0, 'subscribers'),
        "Voice OG International RGS30": ('voice_og_intl_rgs30_daily', data['budget_voice']['voice_rgs30'] * 0.04, 1.0, 'subscribers'),
        
        # RGS1 KPIs
        "Voice OG RGS1": ('voice_og_rgs1_daily', data['budget_voice']['voice_rgs1'], 1.0, 'subscribers'),
        "Voice OG Local RGS1": ('voice_og_local_rgs1_daily', data['budget_voice']['voice_rgs1'] * 0.45, 1.0, 'subscribers'),
        "Voice OG Onnet RGS1": ('voice_og_onnet_rgs1_daily', data['budget_voice']['voice_rgs1'] * 0.28, 1.0, 'subscribers'),
        "Voice OG Celtis RGS1": ('voice_og_celtis_rgs1_daily', data['budget_voice']['voice_rgs1'] * 0.15, 1.0, 'subscribers'),
        "Voice OG Moov RGS1": ('voice_og_moov_rgs1_daily', data['budget_voice']['voice_rgs1'] * 0.08, 1.0, 'subscribers'),
        "Voice OG International RGS1": ('voice_og_intl_rgs1_daily', data['budget_voice']['voice_rgs1'] * 0.04, 1.0, 'subscribers'),
    }
    
    # Get configuration for selected KPI
    selected_col, selected_budget, multiplier, kpi_type = kpi_config[selected_voice_kpi]
    
    # Get values for the selected KPI
    kpi_values = last_7_days[selected_col].values
    
    # Calculate variations
    kpi_dod = [(kpi_values[i] - kpi_values[i-1]) / kpi_values[i-1] * 100 if i > 0 else np.nan 
                for i in range(len(kpi_values))]
    kpi_wow = [np.nan] * 7
    kpi_mom = [np.nan] * 7
    
    # Calculate Actual vs Budget (daily comparison)
    budget_daily = (selected_budget * multiplier) / 365
    kpi_vs_budget = [(val - budget_daily) / budget_daily * 100 for val in kpi_values]
    
    # For WoW and MoM, use sample data
    for i in range(len(kpi_dod)):
        if i >= 1:
            kpi_wow[i] = np.random.uniform(-0.5, 2.5)
            kpi_mom[i] = np.random.uniform(1.0, 6.5)
    
    # Format values based on KPI type
    if kpi_type == 'revenue':
        formatted_values = [f"{x/1e6:.2f}M" for x in kpi_values]
    else:  # subscribers
        formatted_values = [f"{x:,.0f}" for x in kpi_values]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        selected_voice_kpi: formatted_values,
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_mom],
        'vs Budget': [f"{x:+.1f}%" for x in kpi_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_data_drivers_content(data):
    """Render Data Drivers tab content with all requested improvements"""
    
    # Generate data data if not present
    if 'data_data' not in data:
        data['data_data'] = {
            'data_revenue': 1250000000,  # 1.25B FCFA
            'ads': 4600000,              # 4.6M Active Data Subscribers
            'data_rgs1': 3800000,        # 3.8M subscribers
            'mb_sub': 2500,              # MB per Subscriber
            'ermb': 0.85,                # Effective Rate per MB
            'data_arpu': 2350            # Data ARPU
        }
        data['budget_data'] = {
            'data_revenue': 1150000000,
            'ads': 4400000,
            'data_rgs1': 3600000,
            'mb_sub': 2300,
            'ermb': 0.80,
            'data_arpu': 2200
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['data_data']['data_revenue'] - data['budget_data']['data_revenue']) / 
                 data['budget_data']['data_revenue'] * 100)
        render_kpi_card(
            "Data Revenue",
            data['data_data']['data_revenue'],
            delta=delta,
            ytd=8.7,
            wow=1.2,
            mom=3.5
        )
    
    with kpi_cols[1]:
        delta = ((data['data_data']['ads'] - data['budget_data']['ads']) / 
                 data['budget_data']['ads'] * 100)
        # Format ADS in millions
        ads_millions = data['data_data']['ads'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ADS</div>
                <div class="kpi-value">{ads_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{4.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{1.9:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        delta = ((data['data_data']['data_rgs1'] - data['budget_data']['data_rgs1']) / 
                 data['budget_data']['data_rgs1'] * 100)
        # Format Data RGS1 in millions
        rgs1_millions = data['data_data']['data_rgs1'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">DATA RGS1</div>
                <div class="kpi-value">{rgs1_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{5.6:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.9:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.3:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[3]:
        delta = ((data['data_data']['mb_sub'] - data['budget_data']['mb_sub']) / 
                 data['budget_data']['mb_sub'] * 100)
        # Format MB/SUB in thousands
        mb_sub_thousands = data['data_data']['mb_sub'] / 1000
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">MB/SUB</div>
                <div class="kpi-value">{mb_sub_thousands:.1f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{8.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.8:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[4]:
        delta = ((data['data_data']['ermb'] - data['budget_data']['ermb']) / 
                 data['budget_data']['ermb'] * 100)
        # Format ERMB as percentage
        ermb_percent = data['data_data']['ermb']
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">ERMB (FCFA)</div>
                <div class="kpi-value">{ermb_percent:.1f}%</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.6:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.3:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[5]:
        delta = ((data['data_data']['data_arpu'] - data['budget_data']['data_arpu']) / 
                 data['budget_data']['data_arpu'] * 100)
        render_kpi_card(
            "Data ARPU",
            data['data_data']['data_arpu'],
            delta=delta,
            ytd=6.8,
            wow=0.9,
            mom=2.7
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== THREE GRAPHS IN A ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_graph1, col_graph2, col_graph3 = st.columns(3)
    
    # LEFT GRAPH: Data Subscriber Metrics with Selector
    with col_graph1:
        st.markdown('<div class="chart-title">📊 Data Subscriber Metrics (YTD)</div>', unsafe_allow_html=True)
        
        data_kpi = st.selectbox(
            "Select KPI",
            ["Data RGS1", "Data RGS7", "Data RGS30", "ADS", "RGS1/RGS30", "RGS30/RGS90", "Bundle Users"],
            key="data_kpi_selector"
        )
        
        # Generate trend data for different KPIs
        if 'data_rgs1_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate realistic trends for subscriber metrics
            data['trend_data']['data_rgs1_trend'] = data['trend_data']['rgs90'] * 0.76
            data['trend_data']['data_rgs7_trend'] = data['trend_data']['rgs90'] * 0.82
            data['trend_data']['data_rgs30_trend'] = data['trend_data']['rgs90'] * 0.88
            data['trend_data']['ads_trend'] = data['trend_data']['rgs90'] * 0.92
            data['trend_data']['rgs1_rgs30_ratio_trend'] = np.random.uniform(0.82, 0.88, num_days)
            data['trend_data']['rgs30_rgs90_ratio_trend'] = np.random.uniform(0.86, 0.92, num_days)
            data['trend_data']['bundle_users_trend'] = data['trend_data']['rgs90'] * 0.68
        
        # Map selection to data column and budget
        kpi_mapping = {
            "Data RGS1": ('data_rgs1_trend', data['budget_data']['data_rgs1'], False),
            "Data RGS7": ('data_rgs7_trend', data['budget_data']['data_rgs1'] * 1.08, False),
            "Data RGS30": ('data_rgs30_trend', data['budget_data']['ads'] * 0.96, False),
            "ADS": ('ads_trend', data['budget_data']['ads'], False),
            "RGS1/RGS30": ('rgs1_rgs30_ratio_trend', 0.85, True),
            "RGS30/RGS90": ('rgs30_rgs90_ratio_trend', 0.89, True),
            "Bundle Users": ('bundle_users_trend', data['budget_data']['data_rgs1'] * 0.90, False)
        }
        
        selected_kpi_col, selected_budget, is_ratio = kpi_mapping[data_kpi]
        
        # Create the chart
        fig_data_kpi = go.Figure()
        
        # Actual line
        fig_data_kpi.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_kpi_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line
        fig_data_kpi.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_data_kpi.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=data_kpi + (' (Ratio)' if is_ratio else ''),
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_data_kpi, use_container_width=True, config={'displayModeBar': False})
    
    # MIDDLE GRAPH: Data Revenue Breakdown with Selector
    with col_graph2:
        st.markdown('<div class="chart-title">💰 Data Revenue Trends (YTD)</div>', unsafe_allow_html=True)
        
        data_revenue_kpi = st.selectbox(
            "Select Revenue Type",
            ["Data Revenue", "Bundle Revenue", "OOB Revenue"],
            key="data_revenue_kpi_selector"
        )
        
        # Generate revenue breakdown trends if not present
        if 'data_revenue_trend' not in data['trend_data'].columns:
            # Generate daily data revenue
            daily_data_revenue = data['trend_data']['data_revenue'].values
            
            # Create cumulative YTD trends for revenue
            data['trend_data']['data_revenue_trend'] = np.cumsum(daily_data_revenue)
            data['trend_data']['bundle_revenue_trend'] = np.cumsum(daily_data_revenue * 0.65)  # 65% Bundle
            data['trend_data']['oob_revenue_trend'] = np.cumsum(daily_data_revenue * 0.35)     # 35% OOB
        
        # Map selection to data column and budget
        revenue_kpi_mapping = {
            "Data Revenue": ('data_revenue_trend', data['budget_data']['data_revenue']),
            "Bundle Revenue": ('bundle_revenue_trend', data['budget_data']['data_revenue'] * 0.65),
            "OOB Revenue": ('oob_revenue_trend', data['budget_data']['data_revenue'] * 0.35)
        }
        
        selected_revenue_col, selected_revenue_budget = revenue_kpi_mapping[data_revenue_kpi]
        
        # Create data revenue trend chart
        fig_data_rev = go.Figure()
        
        # Actual revenue line
        fig_data_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_revenue_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line (cumulative YTD)
        daily_budget = selected_revenue_budget / 365
        cumulative_budget = np.array([daily_budget * (i + 1) for i in range(len(data['trend_data']))])
        
        fig_data_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=cumulative_budget,
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_data_rev.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title=data_revenue_kpi + ' (FCFA)',
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_data_rev, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT GRAPH: Top 20 Data Bundles
    with col_graph3:
        st.markdown('<div class="chart-title">📊 Top 20 Data Bundles</div>', unsafe_allow_html=True)
        
        # Generate sample data for top data bundles
        data_bundles = [
            f"Data Bundle {i+1}" for i in range(20)
        ]
        bundle_revenues = np.random.uniform(10000000, 80000000, 20)
        bundle_revenues = np.sort(bundle_revenues)[::-1]  # Sort descending
        
        fig_data_bundles = go.Figure()
        
        fig_data_bundles.add_trace(go.Bar(
            x=bundle_revenues,
            y=data_bundles,
            orientation='h',
            marker_color=MTN_YELLOW,  # MTN Yellow color
            text=[f"{x/1e6:.1f}M" for x in bundle_revenues],
            textposition='outside'
        ))
        
        fig_data_bundles.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 9},
            margin=dict(l=100, r=40, t=20, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=False,
                linecolor='#E0E0E0',
                autorange='reversed'
            ),
            showlegend=False
        )
        
        st.plotly_chart(fig_data_bundles, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY DATA TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Data Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_data_kpi = st.selectbox(
            "Select Data KPI to Display",
            [
                # Revenue KPIs
                "Data Revenue", "Bundle Revenue", "OOB Revenue",
                # Subscriber KPIs
                "Data RGS1", "Data RGS7", "Data RGS30", "ADS", "RGS1/RGS30", "RGS30/RGS90", "Bundle Users",
                # Volume KPIs
                "Data Volume", "Bundle Volume", "OOB Volume",
                # Usage KPIs
                "MB/SUB", "ERMB"
            ],
            index=0,
            key="daily_data_kpi_selector"
        )
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Generate all required daily trend data if not present
    if 'bundle_revenue_daily' not in last_7_days.columns:
        # Revenue daily values (not cumulative for table display)
        last_7_days['data_revenue_daily'] = last_7_days['data_revenue']
        last_7_days['bundle_revenue_daily'] = last_7_days['data_revenue'] * 0.65
        last_7_days['oob_revenue_daily'] = last_7_days['data_revenue'] * 0.35
        
        # Subscriber metrics
        last_7_days['data_rgs1_daily'] = last_7_days['data_rgs1_trend']
        last_7_days['data_rgs7_daily'] = last_7_days['data_rgs7_trend']
        last_7_days['data_rgs30_daily'] = last_7_days['data_rgs30_trend']
        last_7_days['ads_daily'] = last_7_days['ads_trend']
        last_7_days['rgs1_rgs30_ratio_daily'] = last_7_days['rgs1_rgs30_ratio_trend']
        last_7_days['rgs30_rgs90_ratio_daily'] = last_7_days['rgs30_rgs90_ratio_trend']
        last_7_days['bundle_users_daily'] = last_7_days['bundle_users_trend']
        
        # Volume metrics (in GB)
        last_7_days['data_volume_daily'] = np.random.uniform(850000, 1050000, 7)  # GB
        last_7_days['bundle_volume_daily'] = last_7_days['data_volume_daily'] * 0.68
        last_7_days['oob_volume_daily'] = last_7_days['data_volume_daily'] * 0.32
        
        # Usage metrics - generate if not present
        last_7_days['mb_sub_daily'] = np.random.uniform(2200, 2800, 7)
        last_7_days['ermb_daily'] = np.random.uniform(0.75, 0.95, 7)
    
    # Mapping of KPI names to data columns, budget values, and formatting
    kpi_config = {
        # Revenue KPIs
        "Data Revenue": ('data_revenue_daily', data['budget_data']['data_revenue'], 1.0, 'revenue'),
        "Bundle Revenue": ('bundle_revenue_daily', data['budget_data']['data_revenue'] * 0.65, 1.0, 'revenue'),
        "OOB Revenue": ('oob_revenue_daily', data['budget_data']['data_revenue'] * 0.35, 1.0, 'revenue'),
        
        # Subscriber KPIs
        "Data RGS1": ('data_rgs1_daily', data['budget_data']['data_rgs1'], 1.0, 'subscribers'),
        "Data RGS7": ('data_rgs7_daily', data['budget_data']['data_rgs1'] * 1.08, 1.0, 'subscribers'),
        "Data RGS30": ('data_rgs30_daily', data['budget_data']['ads'] * 0.96, 1.0, 'subscribers'),
        "ADS": ('ads_daily', data['budget_data']['ads'], 1.0, 'subscribers'),
        "RGS1/RGS30": ('rgs1_rgs30_ratio_daily', 0.85, 1.0, 'ratio'),
        "RGS30/RGS90": ('rgs30_rgs90_ratio_daily', 0.89, 1.0, 'ratio'),
        "Bundle Users": ('bundle_users_daily', data['budget_data']['data_rgs1'] * 0.90, 1.0, 'subscribers'),
        
        # Volume KPIs
        "Data Volume": ('data_volume_daily', 950000, 1.0, 'volume'),
        "Bundle Volume": ('bundle_volume_daily', 650000, 1.0, 'volume'),
        "OOB Volume": ('oob_volume_daily', 300000, 1.0, 'volume'),
        
        # Usage KPIs
        "MB/SUB": ('mb_sub_daily', data['budget_data']['mb_sub'], 1.0, 'number'),
        "ERMB": ('ermb_daily', data['budget_data']['ermb'], 1.0, 'currency')
    }
    
    # Get configuration for selected KPI
    selected_col, selected_budget, multiplier, kpi_type = kpi_config[selected_data_kpi]
    
    # Get values for the selected KPI
    kpi_values = last_7_days[selected_col].values
    
    # Calculate variations
    kpi_dod = [(kpi_values[i] - kpi_values[i-1]) / kpi_values[i-1] * 100 if i > 0 else np.nan 
                for i in range(len(kpi_values))]
    kpi_wow = [np.nan] * 7
    kpi_mom = [np.nan] * 7
    
    # Calculate Actual vs Budget (daily comparison)
    budget_daily = (selected_budget * multiplier) / 365
    kpi_vs_budget = [(val - budget_daily) / budget_daily * 100 for val in kpi_values]
    
    # For WoW and MoM, use sample data
    for i in range(len(kpi_dod)):
        if i >= 1:
            kpi_wow[i] = np.random.uniform(0.5, 3.5)
            kpi_mom[i] = np.random.uniform(2.0, 8.0)
    
    # Format values based on KPI type
    if kpi_type == 'revenue':
        formatted_values = [f"{x/1e6:.2f}M" for x in kpi_values]
    elif kpi_type == 'volume':
        formatted_values = [f"{x:,.0f} GB" for x in kpi_values]
    elif kpi_type == 'ratio':
        formatted_values = [f"{x:.2f}" for x in kpi_values]
    elif kpi_type == 'currency':
        formatted_values = [f"{x:.2f}" for x in kpi_values]
    else:  # subscribers or number
        formatted_values = [f"{x:,.0f}" for x in kpi_values]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        selected_data_kpi: formatted_values,
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_mom],
        'vs Budget': [f"{x:+.1f}%" for x in kpi_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_home_content(data):
    """Render Home tab content with all requested improvements"""
    
    # Generate home data if not present
    if 'home_data' not in data:
        data['home_data'] = {
            'home_revenue': 320000000,   # 320M FCFA
            'home_rgs30': 180000,        # 180K subscribers
            'home_rgs1': 145000,         # 145K subscribers
            'home_gross_adds': 8500,     # 8.5K gross adds
            'home_mb_user': 45000,       # 45GB per user
            'home_arpu': 15500           # Home ARPU
        }
        data['budget_home'] = {
            'home_revenue': 290000000,
            'home_rgs30': 165000,
            'home_rgs1': 135000,
            'home_gross_adds': 7800,
            'home_mb_user': 42000,
            'home_arpu': 14500
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['home_data']['home_revenue'] - data['budget_home']['home_revenue']) / 
                 data['budget_home']['home_revenue'] * 100)
        # Format Home Revenue in millions
        home_revenue_millions = data['home_data']['home_revenue'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home Revenue</div>
                <div class="kpi-value">{home_revenue_millions:.2f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{10.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{4.2:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[1]:
        delta = ((data['home_data']['home_rgs30'] - data['budget_home']['home_rgs30']) / 
                 data['budget_home']['home_rgs30'] * 100)
        # Format Home RGS30 in thousands
        home_rgs30_thousands = data['home_data']['home_rgs30'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home RGS30</div>
                <div class="kpi-value">{home_rgs30_thousands:.0f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{9.1:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.8:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        delta = ((data['home_data']['home_rgs1'] - data['budget_home']['home_rgs1']) / 
                 data['budget_home']['home_rgs1'] * 100)
        # Format Home RGS1 in thousands
        home_rgs1_thousands = data['home_data']['home_rgs1'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home RGS1</div>
                <div class="kpi-value">{home_rgs1_thousands:.0f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{7.4:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.9:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.2:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[3]:
        delta = ((data['home_data']['home_gross_adds'] - data['budget_home']['home_gross_adds']) / 
                 data['budget_home']['home_gross_adds'] * 100)
        # Format Home Gross Adds in thousands
        home_gross_adds_thousands = data['home_data']['home_gross_adds'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home Gross Adds</div>
                <div class="kpi-value">{home_gross_adds_thousands:.1f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{9.0:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.8:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{4.5:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[4]:
        delta = ((data['home_data']['home_mb_user'] - data['budget_home']['home_mb_user']) / 
                 data['budget_home']['home_mb_user'] * 100)
        # Format Home MB/User in GB (divide by 1000 to convert MB to GB)
        home_mb_user_gb = data['home_data']['home_mb_user'] / 1000
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home MB/User</div>
                <div class="kpi-value">{home_mb_user_gb:.0f}GB</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{7.1:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.0:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.5:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[5]:
        delta = ((data['home_data']['home_arpu'] - data['budget_home']['home_arpu']) / 
                 data['budget_home']['home_arpu'] * 100)
        # Format Home ARPU in thousands
        home_arpu_thousands = data['home_data']['home_arpu'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Home ARPU</div>
                <div class="kpi-value">{home_arpu_thousands:.1f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.9:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.8:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.9:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== SECOND SECTION: HOME REVENUE CHART LEFT + MAP RIGHT =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_graph1, col_map = st.columns([3, 2])
    
    # LEFT: Home Revenue Trends
    with col_graph1:
        st.markdown('<div class="chart-title">📈 Home Revenue Trends (YTD)</div>', unsafe_allow_html=True)
        
        # Generate trend data if not present
        if 'home_revenue_trend' not in data['trend_data'].columns:
            # Generate realistic trends - use cumulative for revenue to match YTD budget
            data['trend_data']['home_revenue_trend'] = data['trend_data']['home_revenue'].cumsum()
        
        # Create the chart
        fig_home_rev = go.Figure()
        
        # Actual revenue line (cumulative YTD)
        fig_home_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data']['home_revenue_trend'],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line (cumulative YTD)
        daily_budget = data['budget_home']['home_revenue'] / 365
        cumulative_budget = np.array([daily_budget * (i + 1) for i in range(len(data['trend_data']))])
        
        fig_home_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=cumulative_budget,
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_home_rev.update_layout(
            height=500,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=40, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Home Revenue (FCFA)',
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_home_rev, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT: Regional Home Map with KPI Selector
    with col_map:
        st.markdown('<div class="chart-title">🗺️ Home Metrics by Region</div>', unsafe_allow_html=True)
        
        # KPI selector for the map
        regional_home_kpi = st.selectbox(
            "Select Home KPI",
            ["Home Revenue", "Home RGS30", "Home RGS1", "Home Gross Adds", "Home MB/User", "Home ARPU"],
            index=0,
            key="regional_home_kpi_selector"
        )
        
        # Add home breakdown columns to regional data if not present
        if 'home_revenue_regional' not in data['regional_data'].columns:
            # First check if home_revenue exists, if not create it from revenue
            if 'home_revenue' not in data['regional_data'].columns:
                data['regional_data']['home_revenue'] = data['regional_data']['revenue'] * 0.12
            
            data['regional_data']['home_revenue_regional'] = data['regional_data']['home_revenue']
            data['regional_data']['home_rgs30'] = np.random.randint(8000, 25000, len(data['regional_data']))
            data['regional_data']['home_rgs1'] = np.random.randint(6000, 20000, len(data['regional_data']))
            data['regional_data']['home_gross_adds'] = np.random.randint(400, 1200, len(data['regional_data']))
            data['regional_data']['home_mb_user'] = np.random.uniform(38000, 52000, len(data['regional_data']))
            data['regional_data']['home_arpu'] = np.random.uniform(13000, 18000, len(data['regional_data']))
        
        # Map selection to data column
        regional_home_map = {
            "Home Revenue": 'home_revenue_regional',
            "Home RGS30": 'home_rgs30',
            "Home RGS1": 'home_rgs1',
            "Home Gross Adds": 'home_gross_adds',
            "Home MB/User": 'home_mb_user',
            "Home ARPU": 'home_arpu'
        }
        
        selected_regional_col = regional_home_map[regional_home_kpi]
        
        # Try to load and display map
        geojson_path = 'gadm41_BEN_1.json'
        
        try:
            use_geopandas = False
            try:
                import geopandas as gpd
                use_geopandas = True
            except ImportError:
                pass
            
            if os.path.exists(geojson_path):
                if use_geopandas:
                    benin_gdf = gpd.read_file(geojson_path)
                    name_column = None
                    for col in ['NAME_1', 'ADM1_NAME', 'name', 'Name', 'ADM1_EN']:
                        if col in benin_gdf.columns:
                            name_column = col
                            break
                    
                    if name_column:
                        home_dict = dict(zip(data['regional_data']['region'], data['regional_data'][selected_regional_col]))
                        benin_gdf['kpi_value'] = benin_gdf[name_column].map(home_dict)
                        benin_gdf['department'] = benin_gdf[name_column]
                        
                        fig_map = px.choropleth(
                            benin_gdf,
                            geojson=benin_gdf.geometry,
                            locations=benin_gdf.index,
                            color='kpi_value',
                            hover_name='department',
                            hover_data={'kpi_value': ':,.0f'},
                            color_continuous_scale='YlOrRd',
                            labels={'kpi_value': regional_home_kpi}
                        )
                else:
                    import json
                    with open(geojson_path) as f:
                        benin_geo = json.load(f)
                    
                    map_df = data['regional_data'][['region', selected_regional_col]].copy()
                    map_df = map_df.rename(columns={'region': 'department', selected_regional_col: 'kpi_value'})
                    
                    fig_map = px.choropleth(
                        map_df,
                        geojson=benin_geo,
                        locations='department',
                        featureidkey='properties.NAME_1',
                        color='kpi_value',
                        hover_name='department',
                        hover_data={'kpi_value': ':,.0f'},
                        color_continuous_scale='YlOrRd',
                        labels={'kpi_value': regional_home_kpi}
                    )
                
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=500,
                    margin={'l': 5, 'r': 5, 't': 5, 'b': 40},
                    coloraxis_colorbar=dict(
                        title=f'{regional_home_kpi}',
                        orientation='h',
                        y=-0.15,
                        x=0.5,
                        xanchor='center',
                        thickness=12,
                        len=0.8,
                        tickfont=dict(size=9)
                    ),
                    paper_bgcolor='white',
                    plot_bgcolor='white',
                    font=dict(family='Segoe UI', size=10)
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
            
            else:
                raise FileNotFoundError("GeoJSON file not found")
                
        except Exception as e:
            st.warning("📍 Map requires 'gadm41_BEN_1.json' file.")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY HOME TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Home Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_home_kpi = st.selectbox(
            "Select Home KPI to Display",
            ["Home Revenue", "Home RGS30", "Home RGS1", "Home Gross Adds", "Home MB/User", "Home ARPU"],
            index=0,
            key="daily_home_kpi_selector"
        )
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Generate trend data if not present
    if 'home_rgs30_trend' not in last_7_days.columns:
        num_days = len(last_7_days)
        last_7_days['home_rgs30_trend'] = np.random.randint(160000, 200000, num_days)
        last_7_days['home_rgs1_trend'] = np.random.randint(130000, 160000, num_days)
        last_7_days['home_gross_adds_trend'] = np.random.randint(7000, 10000, num_days)
        last_7_days['home_mb_user_trend'] = np.random.uniform(40000, 50000, num_days)
        last_7_days['home_arpu_trend'] = np.random.uniform(14000, 17000, num_days)
    
    # Mapping of KPI names to data columns, budgets, and formats
    kpi_config = {
        "Home Revenue": ('home_revenue', data['budget_home']['home_revenue'] / 365, lambda x: f"{x/1e6:.2f}M"),
        "Home RGS30": ('home_rgs30_trend', data['budget_home']['home_rgs30'], lambda x: f"{x/1e3:.0f}K"),
        "Home RGS1": ('home_rgs1_trend', data['budget_home']['home_rgs1'], lambda x: f"{x/1e3:.0f}K"),
        "Home Gross Adds": ('home_gross_adds_trend', data['budget_home']['home_gross_adds'], lambda x: f"{x/1e3:.1f}K"),
        "Home MB/User": ('home_mb_user_trend', data['budget_home']['home_mb_user'], lambda x: f"{x/1e3:.0f}GB"),
        "Home ARPU": ('home_arpu_trend', data['budget_home']['home_arpu'], lambda x: f"{x/1e3:.1f}K"),
    }
    
    # Get configuration for selected KPI
    selected_col, budget_value, format_func = kpi_config[selected_home_kpi]
    
    # Get values for the selected KPI
    kpi_values = last_7_days[selected_col].values
    
    # Calculate variations
    kpi_dod = [(kpi_values[i] - kpi_values[i-1]) / kpi_values[i-1] * 100 if i > 0 else np.nan 
               for i in range(len(kpi_values))]
    
    # WoW and MoM with sample data
    kpi_wow = [np.nan] * 7
    kpi_mom = [np.nan] * 7
    for i in range(len(kpi_dod)):
        if i >= 1:
            kpi_wow[i] = np.random.uniform(0.5, 4.0)
            kpi_mom[i] = np.random.uniform(2.0, 9.0)
    
    # vs Budget
    kpi_vs_budget = [(val - budget_value) / budget_value * 100 for val in kpi_values]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        selected_home_kpi: [format_func(x) for x in kpi_values],
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_mom],
        'vs Budget': [f"{x:+.1f}%" for x in kpi_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_digital_content(data):
    """Render Digital tab content with all requested improvements"""
    
    # Generate digital data if not present
    if 'digital_data' not in data:
        data['digital_data'] = {
            'digital_revenue': 215000000,  # 215M FCFA
            'rms_revenue': 135000000,      # 135M FCFA (RMS = Rich Media Services)
            'vas_revenue': 80000000,       # 80M FCFA (VAS = Value Added Services)
            'rms_subs': 920000,            # 920K RMS subscribers
            'digital_arpu': 1850           # Digital ARPU
        }
        data['budget_digital'] = {
            'digital_revenue': 195000000,
            'rms_revenue': 120000000,
            'vas_revenue': 75000000,
            'rms_subs': 850000,
            'digital_arpu': 1750
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(5)
    
    with kpi_cols[0]:
        delta = ((data['digital_data']['digital_revenue'] - data['budget_digital']['digital_revenue']) / 
                 data['budget_digital']['digital_revenue'] * 100)
        # Format Digital Revenue in millions
        digital_revenue_millions = data['digital_data']['digital_revenue'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Digital Revenue</div>
                <div class="kpi-value">{digital_revenue_millions:.0f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{10.3:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.8:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{4.5:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[1]:
        delta = ((data['digital_data']['rms_revenue'] - data['budget_digital']['rms_revenue']) / 
                 data['budget_digital']['rms_revenue'] * 100)
        # Format RMS Revenue in millions
        rms_revenue_millions = data['digital_data']['rms_revenue'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RMS Revenue</div>
                <div class="kpi-value">{rms_revenue_millions:.0f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{12.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{2.1:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{5.2:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[2]:
        delta = ((data['digital_data']['vas_revenue'] - data['budget_digital']['vas_revenue']) / 
                 data['budget_digital']['vas_revenue'] * 100)
        # Format VAS Revenue in millions
        vas_revenue_millions = data['digital_data']['vas_revenue'] / 1e6
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">VAS Revenue</div>
                <div class="kpi-value">{vas_revenue_millions:.0f}M</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{6.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.8:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[3]:
        delta = ((data['digital_data']['rms_subs'] - data['budget_digital']['rms_subs']) / 
                 data['budget_digital']['rms_subs'] * 100)
        # Format RMS Subs in thousands
        rms_subs_thousands = data['digital_data']['rms_subs'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">RMS Subs</div>
                <div class="kpi-value">{rms_subs_thousands:.0f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{8.2:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{1.5:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{3.8:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    with kpi_cols[4]:
        delta = ((data['digital_data']['digital_arpu'] - data['budget_digital']['digital_arpu']) / 
                 data['budget_digital']['digital_arpu'] * 100)
        # Format Digital ARPU in thousands
        digital_arpu_thousands = data['digital_data']['digital_arpu'] / 1e3
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-label">Digital ARPU</div>
                <div class="kpi-value">{digital_arpu_thousands:.1f}K</div>
                <div class="kpi-delta {'delta-positive' if delta >= 0 else 'delta-negative'}">vs Budget: {'↑' if delta >= 0 else '↓'} {abs(delta):.1f}%</div>
                <div class="kpi-compact-grid">
                    <div class="kpi-compact-item">YTD: <span class="kpi-compact-value">{5.7:+.1f}%</span></div>
                    <div class="kpi-compact-item">WoW: <span class="kpi-compact-value">{0.9:+.1f}%</span></div>
                    <div class="kpi-compact-item">MoM: <span class="kpi-compact-value">{2.4:+.1f}%</span></div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== TWO GRAPHS SIDE BY SIDE =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_graph1, col_graph2 = st.columns(2)
    
    # LEFT GRAPH: Digital Revenue Trends with Selector
    with col_graph1:
        st.markdown('<div class="chart-title">💰 Digital Revenue Trends (YTD)</div>', unsafe_allow_html=True)
        
        digital_rev_type = st.selectbox(
            "Select Revenue Type",
            ["Total Digital Revenue", "RMS Revenue", "VAS Revenue"],
            index=0,  # Default to Total Digital Revenue
            key="digital_revenue_selector"
        )
        
        # Generate trend data for different revenue types
        if 'digital_revenue_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate realistic trends - use cumulative for revenue to match YTD budget
            data['trend_data']['digital_revenue_trend'] = data['trend_data']['digital_revenue'].cumsum()
            data['trend_data']['rms_revenue_trend'] = (data['trend_data']['digital_revenue'] * 0.63).cumsum()
            data['trend_data']['vas_revenue_trend'] = (data['trend_data']['digital_revenue'] * 0.37).cumsum()
        
        # Map selection to data column and budget
        revenue_mapping = {
            "Total Digital Revenue": ('digital_revenue_trend', data['budget_digital']['digital_revenue']),
            "RMS Revenue": ('rms_revenue_trend', data['budget_digital']['rms_revenue']),
            "VAS Revenue": ('vas_revenue_trend', data['budget_digital']['vas_revenue'])
        }
        
        selected_rev_col, selected_rev_budget = revenue_mapping[digital_rev_type]
        
        # Create the chart
        fig_digital_rev = go.Figure()
        
        # Actual line
        fig_digital_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_rev_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line
        fig_digital_rev.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=np.full(len(data['trend_data']), selected_rev_budget),
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_digital_rev.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_digital_rev, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT GRAPH: Top 10 Products by Revenue (Bar Chart - Actuals Only)
    with col_graph2:
        st.markdown('<div class="chart-title">🏆 Top 10 Products by Revenue</div>', unsafe_allow_html=True)
        
        # Generate top 10 products data
        products = [
            'MTN Mobile Money', 'Music Streaming', 'Video on Demand', 'Gaming Services',
            'Cloud Storage', 'Mobile Insurance', 'Education Portal', 'News & Sports',
            'Social Bundle', 'Health Services'
        ]
        
        actual_revenue = np.random.uniform(15000000, 45000000, 10)
        
        # Sort by actual revenue
        sorted_indices = np.argsort(actual_revenue)[::-1]
        products = [products[i] for i in sorted_indices]
        actual_revenue = actual_revenue[sorted_indices]
        
        # Create bar chart with actuals only
        fig_products = go.Figure()
        
        fig_products.add_trace(go.Bar(
            name='Actual',
            x=products,
            y=actual_revenue,
            marker_color=MTN_YELLOW,
            text=[f"{v/1e6:.1f}M" for v in actual_revenue],
            textposition='outside'
        ))
        
        fig_products.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 10},
            showlegend=False,
            margin=dict(l=40, r=20, t=40, b=100),
            xaxis=dict(
                showgrid=False,
                tickangle=-45,
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Revenue (FCFA)',
                linecolor='#E0E0E0'
            )
        )
        
        st.plotly_chart(fig_products, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY DIGITAL TRENDS TABLE WITH KPI SELECTOR =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Digital Trends - Select KPI (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # KPI Selector
    col_kpi_selector, col_empty = st.columns([2, 3])
    with col_kpi_selector:
        selected_digital_kpi = st.selectbox(
            "Select Digital KPI to Display",
            ["Digital Revenue", "RMS Revenue", "VAS Revenue", "RMS Subs", "Digital ARPU"],
            index=0,
            key="daily_digital_kpi_selector"
        )
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Generate RMS Subs trend if not present
    if 'rms_subs_trend' not in data['trend_data'].columns:
        data['trend_data']['rms_subs_trend'] = np.random.randint(880000, 960000, len(data['trend_data']))
    
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Generate all required daily trend data if not present
    if 'rms_revenue_daily' not in last_7_days.columns:
        # Revenue daily values (not cumulative for table display)
        last_7_days['digital_revenue_daily'] = last_7_days['digital_revenue']
        last_7_days['rms_revenue_daily'] = last_7_days['digital_revenue'] * 0.63
        last_7_days['vas_revenue_daily'] = last_7_days['digital_revenue'] * 0.37
        
        # Subscriber metrics
        last_7_days['rms_subs_daily'] = last_7_days['rms_subs_trend']
        
        # ARPU metric
        last_7_days['digital_arpu_daily'] = np.random.uniform(1700, 2000, 7)
    
    # Mapping of KPI names to data columns, budget values, and formatting
    kpi_config = {
        "Digital Revenue": ('digital_revenue_daily', data['budget_digital']['digital_revenue'], 1.0, 'revenue'),
        "RMS Revenue": ('rms_revenue_daily', data['budget_digital']['rms_revenue'], 1.0, 'revenue'),
        "VAS Revenue": ('vas_revenue_daily', data['budget_digital']['vas_revenue'], 1.0, 'revenue'),
        "RMS Subs": ('rms_subs_daily', data['budget_digital']['rms_subs'], 1.0, 'subscribers'),
        "Digital ARPU": ('digital_arpu_daily', data['budget_digital']['digital_arpu'], 1.0, 'currency')
    }
    
    # Get configuration for selected KPI
    selected_col, selected_budget, multiplier, kpi_type = kpi_config[selected_digital_kpi]
    
    # Get values for the selected KPI
    kpi_values = last_7_days[selected_col].values
    
    # Calculate variations
    kpi_dod = [(kpi_values[i] - kpi_values[i-1]) / kpi_values[i-1] * 100 if i > 0 else np.nan 
                for i in range(len(kpi_values))]
    kpi_wow = [np.nan] * 7
    kpi_mom = [np.nan] * 7
    
    # Calculate Actual vs Budget (daily comparison)
    budget_daily = (selected_budget * multiplier) / 365
    kpi_vs_budget = [(val - budget_daily) / budget_daily * 100 for val in kpi_values]
    
    # For WoW and MoM, use sample data
    for i in range(len(kpi_dod)):
        if i >= 1:
            kpi_wow[i] = np.random.uniform(1.0, 5.0)
            kpi_mom[i] = np.random.uniform(3.5, 11.0)
    
    # Format values based on KPI type
    if kpi_type == 'revenue':
        formatted_values = [f"{x/1e6:.2f}M" for x in kpi_values]
    elif kpi_type == 'subscribers':
        formatted_values = [f"{x:,.0f}" for x in kpi_values]
    else:  # currency/ARPU
        formatted_values = [f"{x:,.0f}" for x in kpi_values]
    
    # Create display dataframe with single KPI
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        selected_digital_kpi: formatted_values,
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in kpi_mom],
        'vs Budget': [f"{x:+.1f}%" for x in kpi_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_market_share_content(data):
    """Render Market Share tab content with all requested improvements"""
    
    # Generate market share data if not present
    if 'market_share_data' not in data:
        data['market_share_data'] = {
            'rgs90_share': 42.5,     # % Market Share
            'rgs30_share': 41.8,     # % Market Share
            'rgs7_share': 40.9,      # % Market Share
            'rgs1_share': 39.7,      # % Market Share
            'data_share': 45.2,      # % Data Market Share
            'ga_share': 38.5         # % Gross Adds Share
        }
        data['budget_market_share'] = {
            'rgs90_share': 41.0,
            'rgs30_share': 40.5,
            'rgs7_share': 39.8,
            'rgs1_share': 38.5,
            'data_share': 43.0,
            'ga_share': 37.0
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = data['market_share_data']['rgs90_share'] - data['budget_market_share']['rgs90_share']
        render_kpi_card(
            "RGS90 Market Share",
            data['market_share_data']['rgs90_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=1.5,
            wow=0.2,
            mom=0.5
        )
    
    with kpi_cols[1]:
        delta = data['market_share_data']['rgs30_share'] - data['budget_market_share']['rgs30_share']
        render_kpi_card(
            "RGS30 Market Share",
            data['market_share_data']['rgs30_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=1.3,
            wow=0.3,
            mom=0.6
        )
    
    with kpi_cols[2]:
        delta = data['market_share_data']['rgs7_share'] - data['budget_market_share']['rgs7_share']
        render_kpi_card(
            "RGS7 Market Share",
            data['market_share_data']['rgs7_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=1.1,
            wow=0.2,
            mom=0.4
        )
    
    with kpi_cols[3]:
        delta = data['market_share_data']['rgs1_share'] - data['budget_market_share']['rgs1_share']
        render_kpi_card(
            "RGS1 Market Share",
            data['market_share_data']['rgs1_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=1.2,
            wow=0.3,
            mom=0.5
        )
    
    with kpi_cols[4]:
        delta = data['market_share_data']['data_share'] - data['budget_market_share']['data_share']
        render_kpi_card(
            "Data Market Share",
            data['market_share_data']['data_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=2.2,
            wow=0.4,
            mom=0.8
        )
    
    with kpi_cols[5]:
        delta = data['market_share_data']['ga_share'] - data['budget_market_share']['ga_share']
        render_kpi_card(
            "GA Share",
            data['market_share_data']['ga_share'],
            delta=delta,
            is_currency=False,
            suffix="%",
            ytd=1.5,
            wow=0.5,
            mom=0.7
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== COMPETITIVE MARKET SHARE MATRIX =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📊 Competitive Market Share Analysis - MTD</div>', unsafe_allow_html=True)
    
    # Create competitive matrix data inspired by the image
    operators = ['MTN', 'Celtel', 'Moov']
    
    # Market share data for each operator and KPI
    matrix_data = {
        'RGS 1': {
            'MTN': {'value': 39.7, 'delta_mom': 0.5, 'delta_yoy': 1.2},
            'Celtel': {'value': 35.2, 'delta_mom': -0.3, 'delta_yoy': -0.8},
            'Moov': {'value': 25.1, 'delta_mom': -0.2, 'delta_yoy': -0.4}
        },
        'RGS 7': {
            'MTN': {'value': 40.9, 'delta_mom': 0.4, 'delta_yoy': 1.1},
            'Celtel': {'value': 34.8, 'delta_mom': -0.2, 'delta_yoy': -0.7},
            'Moov': {'value': 24.3, 'delta_mom': -0.2, 'delta_yoy': -0.4}
        },
        'RGS 30': {
            'MTN': {'value': 41.8, 'delta_mom': 0.6, 'delta_yoy': 1.3},
            'Celtel': {'value': 34.5, 'delta_mom': -0.3, 'delta_yoy': -0.9},
            'Moov': {'value': 23.7, 'delta_mom': -0.3, 'delta_yoy': -0.4}
        },
        'RGS 90': {
            'MTN': {'value': 42.5, 'delta_mom': 0.5, 'delta_yoy': 1.5},
            'Celtel': {'value': 34.2, 'delta_mom': -0.2, 'delta_yoy': -1.0},
            'Moov': {'value': 23.3, 'delta_mom': -0.3, 'delta_yoy': -0.5}
        },
        'Churn - MTD': {
            'MTN': {'value': 2.5, 'delta_mom': -0.3, 'delta_yoy': -1.2},
            'Celtel': {'value': 3.1, 'delta_mom': 0.2, 'delta_yoy': 0.5},
            'Moov': {'value': 3.8, 'delta_mom': 0.4, 'delta_yoy': 0.8}
        },
        'Gross Adds - MTD': {
            'MTN': {'value': 38.5, 'delta_mom': 0.7, 'delta_yoy': 1.5},
            'Celtel': {'value': 36.8, 'delta_mom': -0.4, 'delta_yoy': -0.8},
            'Moov': {'value': 24.7, 'delta_mom': -0.3, 'delta_yoy': -0.7}
        },
        'Net Adds - MTD': {
            'MTN': {'value': 41.2, 'delta_mom': 0.8, 'delta_yoy': 1.8},
            'Celtel': {'value': 33.5, 'delta_mom': -0.5, 'delta_yoy': -1.2},
            'Moov': {'value': 25.3, 'delta_mom': -0.3, 'delta_yoy': -0.6}
        },
        'Data Share - MTD': {
            'MTN': {'value': 45.2, 'delta_mom': 0.8, 'delta_yoy': 2.2},
            'Celtel': {'value': 32.5, 'delta_mom': -0.5, 'delta_yoy': -1.5},
            'Moov': {'value': 22.3, 'delta_mom': -0.3, 'delta_yoy': -0.7}
        }
    }
    
    # Import streamlit components for HTML rendering
    import streamlit.components.v1 as components
    
    # Create HTML table with custom styling inspired by the image
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
    <style>
        .market-matrix {
            width: 100%;
            border-collapse: collapse;
            font-family: 'Segoe UI', Arial, sans-serif;
            font-size: 12px;
            margin-top: 10px;
        }
        .market-matrix th {
            background-color: #000000;
            color: #FFCB05;
            font-weight: bold;
            text-align: center;
            padding: 10px;
            border: 1px solid #E0E0E0;
            font-size: 11px;
        }
        .market-matrix td {
            text-align: center;
            padding: 8px 5px;
            border: 1px solid #E0E0E0;
            vertical-align: middle;
        }
        .operator-cell {
            font-weight: bold;
            font-size: 13px;
            text-align: left;
            padding-left: 15px;
        }
        .mtn-row { background-color: #FFF9E6; }
        .celtel-row { background-color: #E8F4F8; }
        .moov-row { background-color: #FFF4E6; }
        
        .metric-cell {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .main-value {
            font-size: 16px;
            font-weight: bold;
            color: #000000;
            margin-bottom: 2px;
        }
        .delta-row {
            display: flex;
            gap: 8px;
            font-size: 10px;
            margin-top: 2px;
        }
        .delta-positive {
            color: #22C55E;
            font-weight: 600;
        }
        .delta-negative {
            color: #EF4444;
            font-weight: 600;
        }
        .delta-neutral {
            color: #6B7280;
            font-weight: 600;
        }
    </style>
    </head>
    <body>
    <table class="market-matrix">
        <thead>
            <tr>
                <th style="width: 120px;"></th>
                <th>RGS 1</th>
                <th>RGS 7</th>
                <th>RGS 30</th>
                <th>RGS 90</th>
                <th>Churn - MTD</th>
                <th>Gross Adds - MTD</th>
                <th>Net Adds - MTD</th>
                <th>Data Share - MTD</th>
            </tr>
        </thead>
        <tbody>
    """
    
    # Generate rows for each operator
    row_classes = {'MTN': 'mtn-row', 'Celtel': 'celtel-row', 'Moov': 'moov-row'}
    operator_colors = {'MTN': '#FFCB05', 'Celtel': '#00A0DC', 'Moov': '#FF6B35'}
    
    for operator in operators:
        html_content += f'<tr class="{row_classes[operator]}">'
        html_content += f'<td class="operator-cell" style="color: {operator_colors[operator]};">{operator}</td>'
        
        for metric in matrix_data.keys():
            data_point = matrix_data[metric][operator]
            value = data_point['value']
            delta_mom = data_point['delta_mom']
            delta_yoy = data_point['delta_yoy']
            
            # Format value as percentage
            value_str = f"{value:.1f}%"
            
            # Color coding for deltas
            mom_class = 'delta-positive' if delta_mom > 0 else ('delta-negative' if delta_mom < 0 else 'delta-neutral')
            yoy_class = 'delta-positive' if delta_yoy > 0 else ('delta-negative' if delta_yoy < 0 else 'delta-neutral')
            
            mom_arrow = '▲' if delta_mom > 0 else ('▼' if delta_mom < 0 else '')
            yoy_arrow = '▲' if delta_yoy > 0 else ('▼' if delta_yoy < 0 else '')
            
            html_content += f"""
            <td>
                <div class="metric-cell">
                    <div class="main-value">{value_str}</div>
                    <div class="delta-row">
                        <span class="{mom_class}">ΔMoM {mom_arrow}{abs(delta_mom):.1f}pp</span>
                        <span class="{yoy_class}">ΔYoY {yoy_arrow}{abs(delta_yoy):.1f}pp</span>
                    </div>
                </div>
            </td>
            """
        
        html_content += '</tr>'
    
    html_content += """
        </tbody>
    </table>
    </body>
    </html>
    """
    
    # Render the HTML using components
    components.html(html_content, height=250, scrolling=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== MARKET SHARE TRENDS OVER TIME =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_trend1, col_trend2 = st.columns(2)
    
    with col_trend1:
        st.markdown('<div class="chart-title">📈 Market Share Trends - RGS90 (YTD)</div>', unsafe_allow_html=True)
        
        # Generate trend data for market share
        if 'mtn_share_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            data['trend_data']['mtn_share_trend'] = np.linspace(41.0, 42.5, num_days) + np.random.normal(0, 0.3, num_days)
            data['trend_data']['celtel_share_trend'] = np.linspace(35.0, 34.2, num_days) + np.random.normal(0, 0.3, num_days)
            data['trend_data']['moov_share_trend'] = np.linspace(24.0, 23.3, num_days) + np.random.normal(0, 0.2, num_days)
        
        fig_trend = go.Figure()
        
        fig_trend.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data']['mtn_share_trend'],
            name='MTN',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3)
        ))
        
        fig_trend.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data']['celtel_share_trend'],
            name='Celtel',
            mode='lines',
            line=dict(color='#00A0DC', width=2)
        ))
        
        fig_trend.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data']['moov_share_trend'],
            name='Moov',
            mode='lines',
            line=dict(color='#FF6B35', width=2)
        ))
        
        fig_trend.update_layout(
            height=350,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(showgrid=True, gridcolor='#F0F0F0', title='Date'),
            yaxis=dict(showgrid=True, gridcolor='#F0F0F0', title='Market Share (%)', range=[20, 45])
        )
        
        st.plotly_chart(fig_trend, use_container_width=True, config={'displayModeBar': False})
    
    with col_trend2:
        st.markdown('<div class="chart-title">🗺️ Market Share by Region</div>', unsafe_allow_html=True)
        
        # KPI selector for the map
        regional_ms_kpi = st.selectbox(
            "Select Market Share KPI",
            ["RGS90 Share", "RGS30 Share", "RGS7 Share", "RGS1 Share", "Data Share", "GA Share"],
            index=0,
            key="regional_ms_kpi_selector"
        )
        
        # Add market share breakdown columns to regional data if not present
        if 'rgs90_share_regional' not in data['regional_data'].columns:
            # Generate realistic market share data for each region
            num_regions = len(data['regional_data'])
            data['regional_data']['rgs90_share_regional'] = np.random.uniform(38.0, 46.0, num_regions)
            data['regional_data']['rgs30_share_regional'] = np.random.uniform(37.0, 45.0, num_regions)
            data['regional_data']['rgs7_share_regional'] = np.random.uniform(36.0, 44.0, num_regions)
            data['regional_data']['rgs1_share_regional'] = np.random.uniform(35.0, 43.0, num_regions)
            data['regional_data']['data_share_regional'] = np.random.uniform(40.0, 50.0, num_regions)
            data['regional_data']['ga_share_regional'] = np.random.uniform(34.0, 42.0, num_regions)
        
        # Map selection to data column
        regional_ms_map = {
            "RGS90 Share": 'rgs90_share_regional',
            "RGS30 Share": 'rgs30_share_regional',
            "RGS7 Share": 'rgs7_share_regional',
            "RGS1 Share": 'rgs1_share_regional',
            "Data Share": 'data_share_regional',
            "GA Share": 'ga_share_regional'
        }
        
        selected_ms_col = regional_ms_map[regional_ms_kpi]
        
        # Try to load and display map, fallback to bar chart if not available
        geojson_path = 'gadm41_BEN_1.json'
        
        try:
            # Check if we can use geopandas for better map handling
            use_geopandas = False
            try:
                import geopandas as gpd
                use_geopandas = True
            except ImportError:
                pass
            
            if os.path.exists(geojson_path):
                if use_geopandas:
                    # Use geopandas for better handling
                    benin_gdf = gpd.read_file(geojson_path)
                    
                    # Find the department name column
                    name_column = None
                    for col in ['NAME_1', 'ADM1_NAME', 'name', 'Name', 'ADM1_EN']:
                        if col in benin_gdf.columns:
                            name_column = col
                            break
                    
                    if name_column:
                        # Map market share metrics to departments
                        ms_dict = {}
                        for _, row in data['regional_data'].iterrows():
                            ms_dict[row['region']] = row[selected_ms_col]
                        
                        benin_gdf['kpi_value'] = benin_gdf[name_column].map(ms_dict)
                        benin_gdf['department'] = benin_gdf[name_column]
                        
                        # Create choropleth using the geometry
                        fig_map = px.choropleth(
                            benin_gdf,
                            geojson=benin_gdf.geometry,
                            locations=benin_gdf.index,
                            color='kpi_value',
                            hover_name='department',
                            hover_data={'kpi_value': ':.1f%'},
                            color_continuous_scale='YlOrRd',
                            labels={'kpi_value': regional_ms_kpi}
                        )
                else:
                    # Use regular JSON loading
                    with open(geojson_path) as f:
                        benin_geo = json.load(f)
                    
                    # Prepare DataFrame
                    map_df = data['regional_data'][['region', selected_ms_col]].copy()
                    map_df = map_df.rename(columns={'region': 'department', selected_ms_col: 'kpi_value'})
                    
                    # Create choropleth
                    fig_map = px.choropleth(
                        map_df,
                        geojson=benin_geo,
                        locations='department',
                        featureidkey='properties.NAME_1',
                        color='kpi_value',
                        hover_name='department',
                        hover_data={'kpi_value': ':.1f%'},
                        color_continuous_scale='YlOrRd',
                        labels={'kpi_value': regional_ms_kpi}
                    )
                
                # Update layout for better visualization
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=350,
                    margin=dict(l=0, r=0, t=0, b=0),
                    coloraxis_colorbar=dict(
                        title=regional_ms_kpi,
                        ticksuffix='%',
                        len=0.7
                    ),
                    font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 10}
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
            
            else:
                # Fallback to bar chart if geojson not available
                st.info("Map data not available. Showing bar chart instead.")
                
                fig_bar = go.Figure()
                
                fig_bar.add_trace(go.Bar(
                    x=data['regional_data']['region'],
                    y=data['regional_data'][selected_ms_col],
                    marker_color=MTN_YELLOW,
                    text=data['regional_data'][selected_ms_col].apply(lambda x: f"{x:.1f}%"),
                    textposition='outside'
                ))
                
                fig_bar.update_layout(
                    height=350,
                    plot_bgcolor=MTN_WHITE,
                    paper_bgcolor=MTN_WHITE,
                    font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
                    margin=dict(l=40, r=20, t=20, b=80),
                    xaxis=dict(showgrid=False, tickangle=-45, title='Region'),
                    yaxis=dict(showgrid=True, gridcolor='#F0F0F0', title=regional_ms_kpi, ticksuffix='%'),
                    showlegend=False
                )
                
                st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
        
        except Exception as e:
            # Fallback to bar chart if map fails
            st.warning(f"Map visualization unavailable. Showing bar chart.")
            
            fig_bar = go.Figure()
            
            fig_bar.add_trace(go.Bar(
                x=data['regional_data']['region'],
                y=data['regional_data'][selected_ms_col],
                marker_color=MTN_YELLOW,
                text=data['regional_data'][selected_ms_col].apply(lambda x: f"{x:.1f}%"),
                textposition='outside'
            ))
            
            fig_bar.update_layout(
                height=350,
                plot_bgcolor=MTN_WHITE,
                paper_bgcolor=MTN_WHITE,
                font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
                margin=dict(l=40, r=20, t=20, b=80),
                xaxis=dict(showgrid=False, tickangle=-45, title='Region'),
                yaxis=dict(showgrid=True, gridcolor='#F0F0F0', title=regional_ms_kpi, ticksuffix='%'),
                showlegend=False
            )
            
            st.plotly_chart(fig_bar, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown('</div>', unsafe_allow_html=True)

def render_refill_content(data):
    """Render Refill tab content with all requested improvements"""
    
    # Generate refill data if not present
    if 'refill_data' not in data:
        data['refill_data'] = {
            'total_refill': 285000000000,    # 285B FCFA
            'momo_refill': 145000000000,     # 145B FCFA (Mobile Money)
            'evd_refill': 78000000000,       # 78B FCFA (Electronic Voucher Distribution)
            'dtc_refill': 35000000000,       # 35B FCFA (Direct to Consumer)
            'dtr_refill': 18000000000,       # 18B FCFA (Direct to Retailer)
            'xtratime_refill': 9000000000    # 9B FCFA (Xtratime/Credit)
        }
        data['budget_refill'] = {
            'total_refill': 265000000000,
            'momo_refill': 130000000000,
            'evd_refill': 72000000000,
            'dtc_refill': 33000000000,
            'dtr_refill': 20000000000,
            'xtratime_refill': 10000000000
        }
    
    # ===== TOP KPIs ROW =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    kpi_cols = st.columns(6)
    
    with kpi_cols[0]:
        delta = ((data['refill_data']['total_refill'] - data['budget_refill']['total_refill']) / 
                 data['budget_refill']['total_refill'] * 100)
        render_kpi_card(
            "Total Refill",
            data['refill_data']['total_refill'],
            delta=delta,
            ytd=7.5,
            wow=1.2,
            mom=3.8
        )
    
    with kpi_cols[1]:
        delta = ((data['refill_data']['momo_refill'] - data['budget_refill']['momo_refill']) / 
                 data['budget_refill']['momo_refill'] * 100)
        render_kpi_card(
            "MoMo Refill",
            data['refill_data']['momo_refill'],
            delta=delta,
            ytd=11.5,
            wow=1.8,
            mom=5.2
        )
    
    with kpi_cols[2]:
        delta = ((data['refill_data']['evd_refill'] - data['budget_refill']['evd_refill']) / 
                 data['budget_refill']['evd_refill'] * 100)
        render_kpi_card(
            "EVD Refill",
            data['refill_data']['evd_refill'],
            delta=delta,
            ytd=8.3,
            wow=1.1,
            mom=3.5
        )
    
    with kpi_cols[3]:
        delta = ((data['refill_data']['dtc_refill'] - data['budget_refill']['dtc_refill']) / 
                 data['budget_refill']['dtc_refill'] * 100)
        render_kpi_card(
            "DTC Refill",
            data['refill_data']['dtc_refill'],
            delta=delta,
            ytd=6.1,
            wow=0.9,
            mom=2.8
        )
    
    with kpi_cols[4]:
        delta = ((data['refill_data']['dtr_refill'] - data['budget_refill']['dtr_refill']) / 
                 data['budget_refill']['dtr_refill'] * 100)
        render_kpi_card(
            "DTR Refill",
            data['refill_data']['dtr_refill'],
            delta=delta,
            ytd=-10.0,
            wow=-0.8,
            mom=-3.2
        )
    
    with kpi_cols[5]:
        delta = ((data['refill_data']['xtratime_refill'] - data['budget_refill']['xtratime_refill']) / 
                 data['budget_refill']['xtratime_refill'] * 100)
        render_kpi_card(
            "Xtratime Refill",
            data['refill_data']['xtratime_refill'],
            delta=delta,
            ytd=-10.0,
            wow=-1.2,
            mom=-4.5
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== TWO GRAPHS SIDE BY SIDE =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    
    col_graph1, col_graph2 = st.columns(2)
    
    # LEFT GRAPH: Refill Amount Trends with KPI Selector
    with col_graph1:
        st.markdown('<div class="chart-title">📈 Refill Trends (YTD)</div>', unsafe_allow_html=True)
        
        refill_kpi = st.selectbox(
            "Select Refill KPI",
            ["Total Refill", "MoMo Refill", "EVD Refill", "DTC Refill", "DTR Refill", "Xtratime Refill"],
            index=0,
            key="refill_kpi_selector"
        )
        
        # Generate trend data for different refill types
        if 'refill_amount_trend' not in data['trend_data'].columns:
            num_days = len(data['trend_data'])
            
            # Generate realistic daily refill amounts that exceed budget overall
            budget_daily_total = data['budget_refill']['total_refill'] / 365
            
            # Create realistic fluctuations that trend above budget
            daily_total_refill = []
            for i in range(num_days):
                # Progressive improvement: starts near budget, ends well above
                trend = 1.02 + (i / num_days) * 0.10  # Start at 102%, end at 112%
                seasonality = 1.0 + 0.05 * np.sin(i / 20)  # Slight waves
                random_var = np.random.uniform(0.97, 1.03)  # Small daily variation
                
                daily_value = budget_daily_total * trend * seasonality * random_var
                daily_total_refill.append(daily_value)
            
            daily_total_refill = np.array(daily_total_refill)
            
            # Calculate channel splits with slight variations
            daily_momo = daily_total_refill * 0.51 * np.random.uniform(0.98, 1.02, num_days)
            daily_evd = daily_total_refill * 0.27 * np.random.uniform(0.96, 1.04, num_days)
            daily_dtc = daily_total_refill * 0.12 * np.random.uniform(0.94, 1.06, num_days)
            daily_dtr = daily_total_refill * 0.06 * np.random.uniform(0.92, 1.08, num_days)
            daily_xtratime = daily_total_refill * 0.04 * np.random.uniform(0.90, 1.10, num_days)
            
            # Cumulative for YTD view
            data['trend_data']['refill_total_trend'] = np.cumsum(daily_total_refill)
            data['trend_data']['refill_momo_trend'] = np.cumsum(daily_momo)
            data['trend_data']['refill_evd_trend'] = np.cumsum(daily_evd)
            data['trend_data']['refill_dtc_trend'] = np.cumsum(daily_dtc)
            data['trend_data']['refill_dtr_trend'] = np.cumsum(daily_dtr)
            data['trend_data']['refill_xtratime_trend'] = np.cumsum(daily_xtratime)
            
            # Store daily for table use
            data['trend_data']['daily_refill_amount'] = daily_total_refill
        
        # Map selection to data column and budget
        refill_kpi_mapping = {
            "Total Refill": ('refill_total_trend', data['budget_refill']['total_refill']),
            "MoMo Refill": ('refill_momo_trend', data['budget_refill']['momo_refill']),
            "EVD Refill": ('refill_evd_trend', data['budget_refill']['evd_refill']),
            "DTC Refill": ('refill_dtc_trend', data['budget_refill']['dtc_refill']),
            "DTR Refill": ('refill_dtr_trend', data['budget_refill']['dtr_refill']),
            "Xtratime Refill": ('refill_xtratime_trend', data['budget_refill']['xtratime_refill'])
        }
        
        selected_refill_col, selected_refill_budget = refill_kpi_mapping[refill_kpi]
        
        # Create the chart
        fig_refill_trend = go.Figure()
        
        # Actual line
        fig_refill_trend.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=data['trend_data'][selected_refill_col],
            name='Actual',
            mode='lines',
            line=dict(color=MTN_YELLOW, width=3),
            fill='tozeroy',
            fillcolor='rgba(255, 203, 5, 0.1)'
        ))
        
        # Budget line - cumulative YTD budget
        daily_budget = selected_refill_budget / 365
        cumulative_budget = np.array([daily_budget * (i + 1) for i in range(len(data['trend_data']))])
        
        fig_refill_trend.add_trace(go.Scatter(
            x=data['trend_data']['date'],
            y=cumulative_budget,
            name='Budget',
            mode='lines',
            line=dict(color=MTN_BLACK, width=2, dash='dash')
        ))
        
        fig_refill_trend.update_layout(
            height=400,
            plot_bgcolor=MTN_WHITE,
            paper_bgcolor=MTN_WHITE,
            font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 11},
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="left",
                x=0,
                bgcolor='rgba(255,255,255,0.8)'
            ),
            margin=dict(l=40, r=20, t=40, b=40),
            xaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Date',
                linecolor='#E0E0E0'
            ),
            yaxis=dict(
                showgrid=True,
                gridcolor='#F0F0F0',
                title='Refill Amount (FCFA)',
                linecolor='#E0E0E0'
            ),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_refill_trend, use_container_width=True, config={'displayModeBar': False})
    
    # RIGHT GRAPH: Regional Map Visualization with KPI Selector
    with col_graph2:
        st.markdown('<div class="chart-title">🗺️ Refill Metrics by Region</div>', unsafe_allow_html=True)
        
        # Add KPI selector for the map
        regional_refill_kpi = st.selectbox(
            "Select Refill KPI",
            ["Total Refill", "MoMo Refill", "EVD Refill", "DTC Refill", "DTR Refill", "Xtratime Refill"],
            index=0,
            key="section2_regional_refill_kpi_selector"
        )
        
        # Add refill breakdown columns to regional data if not present
        if 'total_refill_regional' not in data['regional_data'].columns:
            # Generate regional refill data
            base_refill = np.random.uniform(15000000000, 35000000000, len(data['regional_data']))
            data['regional_data']['total_refill_regional'] = base_refill
            data['regional_data']['momo_refill_regional'] = base_refill * 0.51
            data['regional_data']['evd_refill_regional'] = base_refill * 0.27
            data['regional_data']['dtc_refill_regional'] = base_refill * 0.12
            data['regional_data']['dtr_refill_regional'] = base_refill * 0.06
            data['regional_data']['xtratime_refill_regional'] = base_refill * 0.04
        
        # Map KPI to column (with _regional suffix)
        regional_kpi_mapping = {
            "Total Refill": 'total_refill_regional',
            "MoMo Refill": 'momo_refill_regional',
            "EVD Refill": 'evd_refill_regional',
            "DTC Refill": 'dtc_refill_regional',
            "DTR Refill": 'dtr_refill_regional',
            "Xtratime Refill": 'xtratime_refill_regional'
        }
        
        selected_regional_col = regional_kpi_mapping.get(regional_refill_kpi, 'total_refill_regional')
        
        try:
            # Try to load the GeoJSON file
            import os
            geojson_path = 'gadm41_BEN_1.json'
            
            if os.path.exists(geojson_path):
                with open(geojson_path, 'r', encoding='utf-8') as f:
                    benin_geo = json.load(f)
                
                # Prepare data for map
                map_df = data['regional_data'][['region', selected_regional_col]].copy()
                map_df.columns = ['department', 'kpi_value']
                
                # Create choropleth
                fig_map = px.choropleth(
                    map_df,
                    geojson=benin_geo,
                    locations='department',
                    featureidkey='properties.NAME_1',
                    color='kpi_value',
                    hover_name='department',
                    hover_data={'kpi_value': ':,.0f'},
                    color_continuous_scale='YlOrRd',
                    labels={'kpi_value': regional_refill_kpi}
                )
            
                # Update layout for better visualization
                fig_map.update_geos(
                    fitbounds='locations',
                    visible=False,
                    projection_type='mercator'
                )
                
                fig_map.update_layout(
                    height=400,
                    margin={'l': 10, 'r': 10, 't': 10, 'b': 50},
                    coloraxis_colorbar=dict(
                        title=regional_refill_kpi,
                        orientation='h',
                        y=-0.15,
                        x=0.5,
                        xanchor='center',
                        thickness=12,
                        len=0.6,
                        tickfont=dict(size=9)
                    ),
                    paper_bgcolor='white',
                    plot_bgcolor='white',
                    font=dict(family='Segoe UI', size=10)
                )
                
                st.plotly_chart(fig_map, use_container_width=True, config={'displayModeBar': False})
                
            else:
                raise FileNotFoundError("GeoJSON file not found")
                
        except Exception as e:
            # Fallback: Display horizontal bar chart
            st.info("📍 Map requires 'gadm41_BEN_1.json' file. Showing bar chart.")
            
            # Bar chart as fallback
            fig_regional = px.bar(
                data['regional_data'].sort_values(selected_regional_col, ascending=True).head(8),
                y='region',
                x=selected_regional_col,
                orientation='h',
                color=selected_regional_col,
                color_continuous_scale='YlOrRd',
                text=selected_regional_col
            )
            
            fig_regional.update_traces(
                texttemplate='%{text:,.0f}',
                textposition='outside'
            )
            
            fig_regional.update_layout(
                height=400,
                plot_bgcolor=MTN_WHITE,
                paper_bgcolor=MTN_WHITE,
                font={'family': 'Segoe UI', 'color': MTN_BLACK, 'size': 10},
                showlegend=False,
                coloraxis_showscale=False,
                margin=dict(l=80, r=40, t=20, b=40),
                xaxis=dict(showgrid=True, gridcolor='#F0F0F0', title=''),
                yaxis=dict(showgrid=False, title='')
            )
            
            st.plotly_chart(fig_regional, use_container_width=True, config={'displayModeBar': False})
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # ===== DAILY REFILL TRENDS TABLE =====
    st.markdown('<div class="chart-container">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">📋 Daily Refill Trends - Total Refill (Last 7 Days)</div>', unsafe_allow_html=True)
    
    # Prepare daily data for last 7 days
    last_7_days = data['trend_data'].tail(7).copy()
    
    # Calculate variations for Total Refill (use daily values)
    refill_values = last_7_days['daily_refill_amount'].values
    refill_dod = [(refill_values[i] - refill_values[i-1]) / refill_values[i-1] * 100 if i > 0 else np.nan 
                  for i in range(len(refill_values))]
    refill_wow = [np.nan] * 7
    refill_mom = [np.nan] * 7
    
    # Calculate Actual vs Budget for Total Refill (daily comparison)
    budget_refill_daily = data['budget_refill']['total_refill'] / 365
    refill_vs_budget = [(val - budget_refill_daily) / budget_refill_daily * 100 for val in refill_values]
    
    # For WoW and MoM, use sample data
    for i in range(len(refill_dod)):
        if i >= 1:
            refill_wow[i] = np.random.uniform(0.5, 3.0)
            refill_mom[i] = np.random.uniform(2.5, 8.5)
    
    # Create display dataframe
    display_df = pd.DataFrame({
        'Date': last_7_days['date'].dt.strftime('%Y-%m-%d'),
        
        # Total Refill and its variances (use daily values)
        'Total Refill': last_7_days['daily_refill_amount'].apply(lambda x: f"{x/1e6:.2f}M"),
        'DoD': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in refill_dod],
        'WoW': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in refill_wow],
        'MoM': [f"{x:+.1f}%" if not np.isnan(x) else "-" for x in refill_mom],
        'vs Budget': [f"{x:+.1f}%" for x in refill_vs_budget],
    })
    
    # Apply color styling to variance columns only
    variation_columns = ['DoD', 'WoW', 'MoM', 'vs Budget']
    
    def color_variations(val):
        """Apply color based on percentage value"""
        if pd.isna(val) or val == '-' or val == 'nan%':
            return ''
        try:
            # Extract numeric value
            num_val = float(val.replace('%', '').replace('+', ''))
            color = get_color_for_percentage(num_val)
            return f'background-color: {color}; color: white; font-weight: bold; padding: 4px;'
        except:
            return ''
    
    # Style the dataframe
    styled_df = display_df.style.applymap(
        color_variations,
        subset=variation_columns
    ).set_properties(**{
        'text-align': 'center',
        'font-size': '11px',
        'border': '1px solid #E0E0E0'
    }).set_table_styles([
        {'selector': 'th', 'props': [
            ('background-color', '#000000'),
            ('color', '#FFCB05'),
            ('font-weight', 'bold'),
            ('text-align', 'center'),
            ('font-size', '10px'),
            ('padding', '8px')
        ]},
        {'selector': 'td', 'props': [
            ('padding', '6px')
        ]}
    ])
    
    st.dataframe(styled_df, use_container_width=True, height=400)
    
    st.markdown('</div>', unsafe_allow_html=True)

# ==================== MAIN APP ====================
def main():
    data = generate_sample_data()
    
    # ==================== TOP HEADER ====================
    st.markdown('<div style="margin-top: 0; position: relative; z-index: 100;">', unsafe_allow_html=True)
    
    header_col1, header_col2, header_col3 = st.columns([1, 4, 2])
    
    with header_col1:
        # Use actual MTN logo image with base64 encoding
        import base64
        try:
            with open("MTN_Logo.PNG", "rb") as f:
                logo_data = base64.b64encode(f.read()).decode()
            
            st.markdown(f"""
            <div style="background: #FFCB05; padding: 15px; border-radius: 0; height: 100px; display: flex; align-items: center; justify-content: center;">
                <img src="data:image/png;base64,{logo_data}" style="width: 120px; height: auto; object-fit: contain;">
            </div>
            """, unsafe_allow_html=True)
        except:
            # Fallback to text logo if image not found
            st.markdown("""
            <div style="background: #FFCB05; padding: 15px; border-radius: 0; height: 100px; display: flex; align-items: center; justify-content: center;">
                <div style="background: #000000; border-radius: 50%; width: 60px; height: 60px; display: flex; align-items: center; justify-content: center;">
                    <span style="color: #FFCB05; font-size: 24px; font-weight: 900; font-family: 'Arial Black', sans-serif;">MTN</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with header_col2:
        st.markdown("""
        <div style="background: #FFFFFF; padding: 15px 30px; height: 100px; display: flex; align-items: center; border-bottom: 2px solid #E0E0E0;">
            <h1 style="color: #000000; font-size: 20px; font-weight: 600; margin: 0; font-family: 'Segoe UI', sans-serif;">
                Executive Dashboard | Consumer (CBU)
            </h1>
        </div>
        """, unsafe_allow_html=True)
    
    with header_col3:
        st.markdown("""
        <div style="background: #F8F8F8; padding: 12px 20px 16px 20px; border-bottom: 2px solid #E0E0E0; border-left: 1px solid #E0E0E0;">
            <div style="color: #4A4A4A; font-size: 11px; font-weight: 600; margin-bottom: 12px;">Report Date</div>
        </div>
        """, unsafe_allow_html=True)
        
        selected_date = st.date_input(
            "Report Date",
            datetime.now(),
            label_visibility="collapsed",
            key="report_date"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ==================== LAYOUT: FILTERS LEFT + CONTENT RIGHT ====================
    col_filter, col_content = st.columns([1, 5])
    
    # ==================== LEFT FILTER PANEL ====================
    with col_filter:
        st.markdown('<div class="filter-title">🎛 FILTERS</div>', unsafe_allow_html=True)
        
        # Date Range Filter
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-label">📅 Date Range</div>', unsafe_allow_html=True)
        date_option = st.selectbox(
            "date_range",
            ["YTD", "QTD", "MTD", "Last 7 Days"],
            label_visibility="collapsed",
            key="date_filter"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Region Filter - Benin Administrative Hierarchy
        # st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        # st.markdown('<div class="filter-label">🗺️ Region</div>', unsafe_allow_html=True)
        
        # Region Filter - Benin Administrative Hierarchy
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-label">🗺️ Region</div>', unsafe_allow_html=True)
        
        # Level 1: Region (Main regions of Benin)
        selected_region = st.selectbox(
            "Region",
            ["All Regions", "North", "Center", "South"],
            label_visibility="visible",
            key="region_filter"
        )
        
        # Level 2: Département (12 departments in Benin)
        departement_options = ["All Départements"]
        if selected_region == "North":
            departement_options += ["Alibori", "Atakora", "Borgou", "Donga"]
        elif selected_region == "Center":
            departement_options += ["Collines", "Zou"]
        elif selected_region == "South":
            departement_options += ["Atlantique", "Couffo", "Littoral", "Mono", "Ouémé", "Plateau"]
        else:
            departement_options += ["Alibori", "Atakora", "Atlantique", "Borgou", "Collines", 
                                   "Couffo", "Donga", "Littoral", "Mono", "Ouémé", "Plateau", "Zou"]
        
        selected_departement = st.selectbox(
            "Département",
            departement_options,
            label_visibility="visible",
            key="departement_filter"
        )
        
        # Level 3: Commune (real communes by département)
        commune_options = ["All Communes"]
        if selected_departement == "Alibori":
            commune_options += ["Banikoara", "Gogounou", "Kandi", "Karimama", "Malanville", "Ségbana"]
        elif selected_departement == "Atakora":
            commune_options += ["Boukoumbé", "Cobly", "Kérou", "Kouandé", "Matéri", "Natitingou", "Péhunco", "Tanguiéta"]
        elif selected_departement == "Atlantique":
            commune_options += ["Abomey-Calavi", "Allada", "Kpomassè", "Ouidah", "Sô-Ava", "Toffo", "Tori-Bossito", "Zè"]
        elif selected_departement == "Borgou":
            commune_options += ["Bembéréké", "Kalalé", "N'Dali", "Nikki", "Parakou", "Pèrèrè", "Sinendé", "Tchaourou"]
        elif selected_departement == "Collines":
            commune_options += ["Bantè", "Dassa-Zoumè", "Glazoué", "Ouèssè", "Savalou", "Savè"]
        elif selected_departement == "Couffo":
            commune_options += ["Aplahoué", "Djakotomey", "Dogbo", "Klouékanmè", "Lalo", "Toviklin"]
        elif selected_departement == "Donga":
            commune_options += ["Bassila", "Copargo", "Djougou", "Ouaké"]
        elif selected_departement == "Littoral":
            commune_options += ["Cotonou"]
        elif selected_departement == "Mono":
            commune_options += ["Athiémé", "Bopa", "Comè", "Grand-Popo", "Houéyogbé"]
        elif selected_departement == "Ouémé":
            commune_options += ["Adjarra", "Adjohoun", "Aguégués", "Akpro-Missérété", "Avrankou", "Bonou", "Dangbo", "Porto-Novo", "Sèmè-Kpodji"]
        elif selected_departement == "Plateau":
            commune_options += ["Adja-Ouèrè", "Ifangni", "Kétou", "Pobè", "Sakété"]
        elif selected_departement == "Zou":
            commune_options += ["Abomey", "Agbangnizoun", "Bohicon", "Cové", "Djidja", "Ouinhi", "Za-Kpota", "Zagnanado", "Zogbodomey"]
        
        selected_commune = st.selectbox(
            "Commune",
            commune_options,
            label_visibility="visible",
            key="commune_filter"
        )
        
        # Level 4: Arrondissement (real arrondissements by commune)
        arrondissement_options = ["All Arrondissements"]
        
        # Alibori arrondissements
        if selected_commune == "Banikoara":
            arrondissement_options += ["Banikoara I", "Banikoara II", "Founougo", "Gomparou", "Goumori", "Kokiborou", "Kokey", "Ounet", "Sori", "Toura"]
        elif selected_commune == "Kandi":
            arrondissement_options += ["Kandi I", "Kandi II", "Kandi III", "Angaradébou", "Bensékou", "Donwari", "Kassakou", "Sam", "Sonsoro"]
        elif selected_commune == "Malanville":
            arrondissement_options += ["Malanville", "Garou", "Guéné", "Madécali", "Toumboutou"]
        
        # Atakora arrondissements
        elif selected_commune == "Natitingou":
            arrondissement_options += ["Natitingou I", "Natitingou II", "Natitingou III", "Kotopounga", "Perma", "Tchatcha"]
        elif selected_commune == "Boukoumbé":
            arrondissement_options += ["Boukoumbé", "Dipoli", "Korontière", "Kossoucoingou", "Manta", "Natta"]
        
        # Atlantique arrondissements
        elif selected_commune == "Abomey-Calavi":
            arrondissement_options += ["Akassato", "Calavi", "Godomey", "Hêvié", "Kpanroun", "Ouèdo", "Togba"]
        elif selected_commune == "Allada":
            arrondissement_options += ["Allada", "Attogon", "Ayou", "Hinvi", "Lon-Agonmey", "Sékou", "Togoudo"]
        elif selected_commune == "Ouidah":
            arrondissement_options += ["Ouidah I", "Ouidah II", "Ouidah III", "Ouidah IV", "Pahou", "Savi"]
        
        # Borgou arrondissements
        elif selected_commune == "Parakou":
            arrondissement_options += ["Parakou I", "Parakou II", "Parakou III", "Guinagourou"]
        elif selected_commune == "Nikki":
            arrondissement_options += ["Nikki", "Biro", "Ouénou", "Tasso"]
        
        # Collines arrondissements
        elif selected_commune == "Savalou":
            arrondissement_options += ["Savalou", "Djalloukou", "Gobada", "Logozohe", "Ouesse"]
        elif selected_commune == "Dassa-Zoumè":
            arrondissement_options += ["Dassa-Zoumè", "Kéré-Kéré", "Lèma", "Paouignan"]
        elif selected_commune == "Glazoué":
            arrondissement_options += ["Glazoué", "Kpakpassa", "Magoumi", "Ouèdèmè", "Sokponta"]
        
        # Couffo arrondissements
        elif selected_commune == "Aplahoué":
            arrondissement_options += ["Aplahoué", "Atomey", "Azovè", "Dekpo", "Gohomey", "Lonkly"]
        elif selected_commune == "Dogbo":
            arrondissement_options += ["Dogbo", "Ayomi", "Lokogohoué", "Madjrè"]
        
        # Donga arrondissements
        elif selected_commune == "Djougou":
            arrondissement_options += ["Djougou I", "Djougou II", "Djougou III", "Barei"]
        
        # Littoral arrondissements (Cotonou's 13 arrondissements)
        elif selected_commune == "Cotonou":
            arrondissement_options += ["Cotonou 1er", "Cotonou 2ème", "Cotonou 3ème", "Cotonou 4ème", 
                                      "Cotonou 5ème", "Cotonou 6ème", "Cotonou 7ème", "Cotonou 8ème",
                                      "Cotonou 9ème", "Cotonou 10ème", "Cotonou 11ème", "Cotonou 12ème", "Cotonou 13ème"]
        
        # Mono arrondissements
        elif selected_commune == "Grand-Popo":
            arrondissement_options += ["Grand-Popo", "Agoué", "Comé", "Sè"]
        elif selected_commune == "Comè":
            arrondissement_options += ["Comè", "Akodéha", "Ouedeme-Pedah"]
        
        # Ouémé arrondissements
        elif selected_commune == "Porto-Novo":
            arrondissement_options += ["Porto-Novo 1er", "Porto-Novo 2ème", "Porto-Novo 3ème", "Porto-Novo 4ème", "Porto-Novo 5ème"]
        elif selected_commune == "Sèmè-Kpodji":
            arrondissement_options += ["Sèmè-Kpodji", "Agblangandan", "Djeffa", "Ekpè", "Tohouè"]
        elif selected_commune == "Adjarra":
            arrondissement_options += ["Adjarra", "Aglogbé", "Malanhoui"]
        
        # Plateau arrondissements
        elif selected_commune == "Kétou":
            arrondissement_options += ["Kétou", "Idigny", "Issaba", "Okpometa"]
        elif selected_commune == "Pobè":
            arrondissement_options += ["Pobè", "Aguidi", "Igolo", "Towé"]
        elif selected_commune == "Sakété":
            arrondissement_options += ["Sakété", "Akiza", "Ita-Djèbou", "Takon"]
        
        # Zou arrondissements
        elif selected_commune == "Abomey":
            arrondissement_options += ["Abomey", "Djègbé", "Zoungoudo"]
        elif selected_commune == "Bohicon":
            arrondissement_options += ["Bohicon", "Avogbana", "Lissèzoun", "Ouanho", "Sodohomè"]
        elif selected_commune == "Cové":
            arrondissement_options += ["Cové", "Houin-Agouagon", "Koussoukpa", "Zoungoudo"]
        elif selected_commune == "Zogbodomey":
            arrondissement_options += ["Zogbodomey", "Avlamè", "Cana", "Kpokissa"]
        
        selected_arrondissement = st.selectbox(
            "Arrondissement",
            arrondissement_options,
            label_visibility="visible",
            key="arrondissement_filter"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Segments Filter
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-label">👥 Segments</div>', unsafe_allow_html=True)
        selected_segment = st.selectbox(
            "segment",
            ["All Segments", "HVC", "MVC", "LVC"],
            label_visibility="collapsed",
            key="segment_filter"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Device Category
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown('<div class="filter-label">📱 Device Category</div>', unsafe_allow_html=True)
        selected_device = st.selectbox(
            "device",
            ["All Devices", "Smartphone", "Feature Phone", "Tablet", "Modem"],
            label_visibility="collapsed",
            key="device_filter"
        )
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div style="margin-top: 30px;">', unsafe_allow_html=True)
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("🏠 Back to Home", key="home_btn", use_container_width=True):
                st.info("Redirecting to home...")
        
        with col_btn2:
            if st.button("📥 Export", key="export_btn", use_container_width=True):
                st.info("Export functionality")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # ==================== RIGHT CONTENT AREA WITH TAB NAVIGATION ====================
    with col_content:
        # Tab Navigation
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
            "💰 CBU Revenue",
            "👥 Subscribers",
            "📈 Traffic",
            "🗣️ Voice Drivers",
            "📊 Data Drivers",
            "🏠 Home",
            "🌐 Digital",
            "📈 Market Share",
            "🔄 Refill"
        ])
        
        with tab1:
            render_cbu_revenue_content(data)
        
        with tab2:
            render_subscribers_content(data)
        
        with tab3:
            render_traffic_content(data)
        
        with tab4:
            render_voice_drivers_content(data)
        
        with tab5:
            render_data_drivers_content(data)
        
        with tab6:
            render_home_content(data)
        
        with tab7:
            render_digital_content(data)
        
        with tab8:
            render_market_share_content(data)
        
        with tab9:
            render_refill_content(data)
    
    # ==================== FOOTER ====================
    st.markdown("---")
    st.markdown(f"""
    <div style="text-align: center; padding: 16px 0;">
        <p style="color: #000000; font-weight: 600; margin: 0; font-size: 12px;">
            MTN Benin - Consumer Dashboard (CBU) - IMPROVED VERSION
        </p>
        <p style="color: #4A4A4A; font-size: 10px; margin: 6px 0 0 0;">
            Powered by Streamlit • Data refreshes every 15 minutes • © 2025 MTN Benin
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()