import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data_manager import DatasetRegistry
from datetime import datetime

# Page Config
st.set_page_config(
    page_title="Dataset Version Registry | Day 38",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
with open("style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# Initialize Registry
registry = DatasetRegistry()

# Sidebar
with st.sidebar:
    st.markdown("<h2 style='color: #6366f1;'>🗄️ Registry Control</h2>", unsafe_allow_html=True)
    datasets = registry.get_datasets()
    selected_dataset = st.selectbox("Select Dataset", datasets)
    
    st.markdown("---")
    st.markdown("### 🆕 Register Version")
    with st.form("new_version_form"):
        new_v = st.text_input("Version Tag", placeholder="e.g. v2.0.1")
        new_summary = st.text_area("Summary", placeholder="What changed?")
        col1, col2 = st.columns(2)
        new_rows = col1.number_input("Rows", min_value=0, value=1000)
        new_cols = col2.number_input("Features", min_value=1, value=10)
        
        submitted = st.form_submit_button("Log New Version", use_container_width=True)
        if submitted and new_v:
            registry.add_version(
                selected_dataset, 
                new_v, 
                new_summary, 
                new_rows, 
                new_cols,
                {"missing_pct": 0.0, "class_balance": 0.5}
            )
            st.success(f"Logged {new_v}!")
            st.rerun()

# Main Header
st.markdown(f"<h1 class='hero-text'>{selected_dataset}</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: var(--text-muted); font-size: 1.2rem;'>Dataset Versioning & Audit Trail</p>", unsafe_allow_html=True)

# Quick Stats
versions = registry.get_versions(selected_dataset)
if versions:
    latest = versions[0]
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Latest Version</div>
                <div class="metric-value">{latest['version']}</div>
            </div>
        ''', unsafe_allow_html=True)
    with c2:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Total Rows</div>
                <div class="metric-value">{latest['num_rows']:,}</div>
            </div>
        ''', unsafe_allow_html=True)
    with c3:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Features</div>
                <div class="metric-value">{latest['num_features']}</div>
            </div>
        ''', unsafe_allow_html=True)
    with c4:
        st.markdown(f'''
            <div class="metric-card">
                <div class="metric-label">Data Hash</div>
                <div class="metric-value" style="font-size: 1.2rem; margin-top: 1.2rem; font-family: monospace;">{latest['hash']}</div>
            </div>
        ''', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Tabs for different views
tab1, tab2, tab3 = st.tabs(["🕒 Version Timeline", "🔄 Comparison Viewer", "📋 Detailed Logs"])

with tab1:
    st.markdown("### 📅 Evolutionary Timeline")
    for v in versions:
        dt = datetime.fromisoformat(v['timestamp']).strftime("%b %d, %Y | %H:%M")
        st.markdown(f'''
            <div class="timeline-container">
                <div class="timeline-item">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h4 style="margin: 0; color: var(--primary);">{v['version']}</h4>
                        <span style="font-size: 0.8rem; color: var(--text-muted);">{dt}</span>
                    </div>
                    <p style="margin: 10px 0; color: #cbd5e1;">{v['summary']}</p>
                    <code style="background: rgba(0,0,0,0.3); padding: 2px 6px; border-radius: 4px; font-size: 0.8rem;">SHA: {v['hash']}</code>
                </div>
            </div>
        ''', unsafe_allow_html=True)

with tab2:
    st.markdown("### 🔍 Version Delta Analysis")
    col_a, col_b = st.columns(2)
    v_list = [v['version'] for v in versions]
    
    with col_a:
        v1_sel = st.selectbox("Base Version", v_list, index=min(1, len(v_list)-1))
    with col_b:
        v2_sel = st.selectbox("Comparison Version", v_list, index=0)
    
    v1_data, v2_data = registry.compare_versions(selected_dataset, v1_sel, v2_sel)
    
    if v1_data and v2_data:
        # Metrics Comparison
        m1, m2, m3 = st.columns(3)
        
        row_delta = v2_data['num_rows'] - v1_data['num_rows']
        feat_delta = v2_data['num_features'] - v1_data['num_features']
        
        with m1:
            st.metric("Row Growth", f"{v2_data['num_rows']:,}", f"{row_delta:+}")
        with m2:
            st.metric("Feature Delta", f"{v2_data['num_features']}", f"{feat_delta:+}")
        with m3:
            bal_delta = v2_data['metrics']['class_balance'] - v1_data['metrics']['class_balance']
            st.metric("Class Balance", f"{v2_data['metrics']['class_balance']:.2f}", f"{bal_delta:+.2f}")
            
        # Visualization
        plot_data = pd.DataFrame([
            {"Version": v1_sel, "Rows": v1_data['num_rows'], "Features": v1_data['num_features']},
            {"Version": v2_sel, "Rows": v2_data['num_rows'], "Features": v2_data['num_features']}
        ])
        
        fig = px.bar(plot_data, x="Version", y="Rows", color="Version", 
                     title="Volume Comparison", template="plotly_dark",
                     color_discrete_sequence=[px.colors.qualitative.Pastel[0], px.colors.qualitative.Pastel[1]])
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.markdown("### 📊 Inventory Audit")
    df = pd.DataFrame(versions)
    # Format dates
    df['timestamp'] = pd.to_datetime(df['timestamp']).dt.strftime('%Y-%m-%d %H:%M')
    # Reorder columns
    cols = ['version', 'timestamp', 'num_rows', 'num_features', 'hash', 'summary']
    st.dataframe(df[cols], use_container_width=True)

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: var(--text-muted); font-size: 0.8rem;'>Advanced Dataset Registry • Build 2026.04.14 • Antigravity AI</div>", unsafe_allow_html=True)
