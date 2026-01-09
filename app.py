import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# --- 0. DEPENDENCY CHECK ---
try:
    from scipy.stats import linregress
except ImportError:
    st.error("Critical Error: 'scipy' is missing. Please run: pip install scipy")
    st.stop()

from src.data_generator import generate_data
from src.logic import KPITrustEngine

# --- 1. PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Data Lies Detector ",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- 2. ADVANCED CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600&display=swap');
    
    html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }
    
    /* Dark Theme & Gradients */
    .stApp {
        background: radial-gradient(circle at 10% 20%, #0f172a 0%, #020617 90%);
    }

    /* Inputs */
    div[data-baseweb="select"] > div {
        background-color: rgba(255, 255, 255, 0.05);
        border-color: rgba(255, 255, 255, 0.1);
        color: white;
    }
    
    /* File Uploader */
    [data-testid="stFileUploader"] section {
        background-color: rgba(255, 255, 255, 0.02);
        border: 1px dashed rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    [data-testid="stFileUploader"] section:hover {
        background-color: rgba(0, 173, 181, 0.05);
        border-color: #00ADB5;
        transform: scale(1.005);
    }

    /* Glass Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin-bottom: 20px;
    }
    .glass-card h4 {
        color: #94a3b8; font-size: 11px; font-weight: 600; letter-spacing: 1.5px; text-transform: uppercase; margin-bottom: 8px;
    }
    .glass-card h2 {
        color: #f8fafc; font-size: 28px; font-weight: 700; margin: 0;
    }

    /* Footer */
    .footer {
        position: fixed; bottom: 0; left: 0; width: 100%;
        background: #020617; border-top: 1px solid #1e293b;
        color: #64748b; text-align: center; padding: 12px; font-size: 12px;
        z-index: 999;
    }
</style>
""", unsafe_allow_html=True)

# --- 3. ROBUST DATA PROCESSING PIPELINE ---

@st.cache_data
def load_raw_data(file):
    """Loads file with explicit error handling."""
    try:
        if file.name.endswith('.csv'):
            return pd.read_csv(file), None
        else:
            return pd.read_excel(file), None
    except Exception as e:
        return None, str(e)

def clean_and_validate_data(df, date_col, metric_col):
    """Sanitizes specific columns dynamically."""
    clean_df = df.copy()
    
    # A. Date Parsing
    try:
        clean_df[date_col] = pd.to_datetime(clean_df[date_col], errors='coerce')
        clean_df = clean_df.dropna(subset=[date_col])
    except Exception:
        return None, "Critical Error: Failed to process Date column."
    
    if clean_df.empty:
        return None, "All dates failed to parse. Check date format."

    # B. Metric Validation
    if metric_col not in clean_df.columns:
        return None, f"Column '{metric_col}' not found."

    # Prevent Date as Metric
    if pd.api.types.is_datetime64_any_dtype(clean_df[metric_col]):
        return None, f"⚠️ Error: You selected a DATE column ('{metric_col}') as your Metric. Please select a numeric column."

    # C. Aggressive Number Cleaning
    if clean_df[metric_col].dtype == 'object':
        # Regex removes: $, %, comma, and whitespace
        clean_df[metric_col] = clean_df[metric_col].astype(str).str.replace(r'[$,%\s]', '', regex=True)
        clean_df[metric_col] = pd.to_numeric(clean_df[metric_col], errors='coerce')
    
    # Drop bad data
    clean_df = clean_df.dropna(subset=[metric_col])

    if clean_df.empty:
        return None, f"Column '{metric_col}' contains no valid numbers."
        
    return clean_df, None

def render_gauge(score):
    """Renders the Trust Score Gauge."""
    color = "#00ADB5" if score > 80 else "#f59e0b" if score > 50 else "#ef4444"
    fig = go.Figure(go.Indicator(
        mode = "gauge+number", value = score,
        number = {'font': {'size': 40, 'color': "white", 'family': "Inter"}},
        gauge = { 'axis': {'range': [None, 100], 'tickwidth': 0}, 'bar': {'color': color}, 'bgcolor': "rgba(255,255,255,0.05)", 'borderwidth': 0 }
    ))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", height=200, margin=dict(l=20,r=20,t=20,b=20))
    return fig

# --- 4. MAIN APP LOGIC ---

# Header
c1, c2 = st.columns([1, 10])
with c1: st.markdown("# ")
with c2: 
    st.markdown("# Data Lies Detector")
    st.markdown("<p style='color: #94a3b8; margin-top: -15px;'>Statistical Integrity Audit System</p>", unsafe_allow_html=True)

# State Management
if 'raw_df' not in st.session_state:
    st.session_state['raw_df'] = None

# Input Section
with st.container():
    col_up, col_demo = st.columns([3, 1])
    with col_up:
        uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"], label_visibility="collapsed")
    with col_demo:
        st.write("") 
        if st.button("Load Demo Data", use_container_width=True):
            st.session_state['raw_df'] = generate_data()
            st.rerun()

    if uploaded_file:
        loaded_df, error_msg = load_raw_data(uploaded_file)
        if loaded_df is not None:
            st.session_state['raw_df'] = loaded_df
        else:
            st.error(f"Failed to load file: {error_msg}")

# Analysis Section
if st.session_state['raw_df'] is not None:
    raw_df = st.session_state['raw_df']
    st.divider()
    
    with st.expander("  **Audit Configuration**", expanded=True):
        cols = raw_df.columns.tolist()
        
        # Intelligent Defaults
        guess_date = next((c for c in cols if 'date' in c.lower()), cols[0])
        guess_seg = next((c for c in cols if 'region' in c.lower() or 'segment' in c.lower()), cols[1] if len(cols)>1 else cols[0])
        guess_metric = next((c for c in cols if 'discount' in c.lower()), cols[0])
        
        c1, c2, c3, c4 = st.columns(4)
        with c1: date_col = st.selectbox("Time Series", cols, index=cols.index(guess_date))
        with c2: seg_col = st.selectbox("Segment", cols, index=cols.index(guess_seg))
        with c3: metric_col = st.selectbox("Target Metric", cols, index=cols.index(guess_metric))
        with c4: agg_method = st.radio("Logic", ["Average", "Sum"], horizontal=True)

    # Process Data
    clean_df, error_msg = clean_and_validate_data(raw_df, date_col, metric_col)

    if error_msg:
        st.error(error_msg)
    else:
        # Namespace Safety: Isolate needed columns
        audit_df = clean_df[[date_col, seg_col, metric_col]].copy()
        audit_df.columns = ['Date', 'Segment', 'Target_Metric']
        
        try:
            engine = KPITrustEngine(audit_df)
            kpi_type = "avg" if agg_method == "Average" else "sum"
            res = engine.analyze_kpi(metric_col, "Target_Metric", kpi_type)

            # Tabs
            tab_audit, tab_viz = st.tabs([" Audit Results", "The Lie Detector"])

            with tab_audit:
                st.markdown("<br>", unsafe_allow_html=True)
                k1, k2, k3 = st.columns(3)
                with k1:
                    st.markdown('<div class="glass-card"><h4>TRUST SCORE</h4>', unsafe_allow_html=True)
                    st.plotly_chart(render_gauge(res['Score']), use_container_width=True)
                    st.markdown('</div>', unsafe_allow_html=True)
                with k2:
                    c = "#00ADB5" if res['Score'] > 80 else "#ef4444"
                    st.markdown(f'<div class="glass-card" style="border-left: 4px solid {c}"><h4>VERDICT</h4><h2 style="color:{c}">{res["Status"]}</h2></div>', unsafe_allow_html=True)
                with k3:
                     st.markdown(f'<div class="glass-card"><h4>RISKS DETECTED</h4><h2>{len(res["Penalties"])}</h2></div>', unsafe_allow_html=True)
                
                if res['Penalties']:
                    st.warning(f"⚠️ **Why is this score low?**\n" + "\n".join([f"- {p}" for p in res['Penalties']]))

            with tab_viz:
                st.markdown("<br>", unsafe_allow_html=True)
                
                monthly_global = audit_df.groupby(audit_df['Date'].dt.to_period('M'))['Target_Metric'].mean().reset_index()
                monthly_global['Date'] = monthly_global['Date'].dt.to_timestamp()
                monthly_global['Type'] = 'Global Average (Official)'
                
                monthly_segment = audit_df.groupby([audit_df['Date'].dt.to_period('M'), 'Segment'])['Target_Metric'].mean().reset_index()
                monthly_segment['Date'] = monthly_segment['Date'].dt.to_timestamp()
                monthly_segment.rename(columns={'Segment': 'Type'}, inplace=True)
                
                combined = pd.concat([monthly_global, monthly_segment])
                
                if not combined.empty:
                    fig = px.line(combined, x='Date', y='Target_Metric', color='Type', 
                                  color_discrete_map={'Global Average (Official)': '#00ADB5'})
                    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", 
                                      font_color="#94a3b8", xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor="#334155"))
                    fig.update_traces(patch={"line": {"width": 4}}, selector={"legendgroup": "Global Average (Official)"})
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning("Not enough data to visualize.")

        except Exception as e:
            st.error(f"Analysis Engine Error: {e}")

else:
    st.info("👆 Upload a CSV/Excel file to begin.")
