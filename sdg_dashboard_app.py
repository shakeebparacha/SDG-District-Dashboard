import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import glob

# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="SDG District Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CUSTOM CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem; font-weight: 700;
        color: #1a4f8a; text-align: center; margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1rem; color: #555; text-align: center; margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #f0f6ff; border-radius: 10px;
        padding: 1rem; border-left: 5px solid #1a4f8a;
    }
    .section-title {
        font-size: 1.3rem; font-weight: 600;
        color: #1a4f8a; border-bottom: 2px solid #1a4f8a;
        padding-bottom: 0.3rem; margin-bottom: 1rem;
    }
    .stAlert { border-radius: 10px; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# DATA LOADING  (supports multiple CSV / Excel)
# ─────────────────────────────────────────────
@st.cache_data
def load_data(folder: str = ".") -> pd.DataFrame:
    """
    Load all CSV and Excel files from `folder` that share the 5-column schema.
    Drop rows where 'value' cannot be coerced to numeric.
    """
    required_cols = {"district", "variable", "indicator", "category", "value"}
    frames = []

    patterns = [
        os.path.join(folder, "*.csv"),
        os.path.join(folder, "*.xlsx"),
        os.path.join(folder, "*.xls"),
    ]
    files = []
    for p in patterns:
        files.extend(glob.glob(p))

    for f in files:
        try:
            df = pd.read_csv(f) if f.endswith(".csv") else pd.read_excel(f)
            df.columns = [c.strip().lower() for c in df.columns]
            if required_cols.issubset(df.columns):
                df["source_file"] = os.path.basename(f)
                frames.append(df)
        except Exception:
            pass

    if not frames:
        return pd.DataFrame(columns=list(required_cols) + ["source_file"])

    combined = pd.concat(frames, ignore_index=True)
    combined["value"] = pd.to_numeric(combined["value"], errors="coerce")
    combined.dropna(subset=["value"], inplace=True)

    # Standardise text columns
    for col in ["district", "variable", "indicator", "category"]:
        combined[col] = combined[col].astype(str).str.strip()

    return combined


# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/e/e8/Sustainable_Development_Goals.jpg/320px-Sustainable_Development_Goals.jpg",
             use_container_width=True)
    st.markdown("## ⚙️ Settings")

    data_folder = st.text_input(
        "📁 Data folder path",
        value=".",
        help="Folder containing your CSV/Excel files. Use '.' for current directory."
    )

    if st.button("🔄 Reload Data"):
        st.cache_data.clear()

    st.markdown("---")
    st.markdown("### 🔍 Filters")


# ─────────────────────────────────────────────
# LOAD
# ─────────────────────────────────────────────
df_raw = load_data(data_folder)

# If folder data not found, fall back to embedded sample (your uploaded file)
if df_raw.empty:
    sample = {
        "district":   ["Kasur","Kasur","Kasur","Kasur","Kasur","Kasur","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot","Sialkot"],
        "variable":   ["Drinking Water","Drinking Water","Drinking Water","Drinking Water","Drinking Water","Drinking Water","MPI","MPI","Basic Services","Basic Services","Basic Services","Basic Services","Basic Services","Basic Services","Basic Services","Basic Services","Food Insecurity","Food Insecurity","Food Insecurity","Health","Health","Health","Health","Health","Health","Health","Health","Education","Education","Education","Education","Education","Education","ICT","ICT","ICT","Drinking Water","Drinking Water","Drinking Water","Drinking Water","Drinking Water","Drinking Water","Sanitation","Sanitation","Sanitation","Hygiene","Hygiene","Hygiene","Energy","Energy","Energy","Energy","Employment","Employment","Employment","Transport","Transport","Digital"],
        "indicator":  ["Improved Source","Improved Source","Improved Source","Within Premises","Within Premises","Within Premises","Poverty Rate","MPI Index","Drinking Water Services","Basic Sanitation Services","Basic Hygiene Facility","Clean Fuel & Technology","Basic Information","Basic Education","Mobility Rural","Mobility Urban","Moderate and Severe","Severe","Moderate","Skilled Birth Attendance","Skilled Birth Attendance","Skilled Birth Attendance","Skilled Birth Attendance","Skilled Birth Attendance","Fully Immunized","Fully Immunized","Fully Immunized","Literacy Rate","Literacy Rate","Literacy Rate","Primary Completion","Lower Secondary","Upper Secondary","Computer Access","Smartphone Access","Internet Access","Improved Source","Improved Source","Improved Source","Within Premises","Within Premises","Within Premises","Safely Managed Sanitation","Safely Managed Sanitation","Safely Managed Sanitation","Hand Washing Facility","Hand Washing Facility","Hand Washing Facility","Electricity Access","Clean Fuel & Technology","Clean Fuel & Technology","Clean Fuel & Technology","Informal Employment","Unemployment","NEET Rate","Rural Road Access","Urban Public Transport","Internet Use"],
        "category":   ["Total","Rural","Urban","Total","Rural","Urban","Total","Total","Total","Total","Total","Total","Total","Total","Total","Total","Total","Total","Total","Total","Doctor","Nurse","Midwife","LHV","Total","Rural","Urban","Total","Male","Female","Total","Total","Total","Total","Total","Total","Total","Rural","Urban","Total","Rural","Urban","Total","Rural","Urban","Total","Rural","Urban","Total","Total","Rural","Urban","Total","Total","Total","Total","Total","Total"],
        "value":      [99.37,99.21,99.86,80.3,81.3,77.21,4.77,0.019,98.7,79.88,95.93,64.5,55.39,50.5,91.38,62.44,9.65,1.43,8.22,54.0,37.0,15.0,1.0,1.0,94.0,95.0,91.0,78.37,80.24,76.5,87.0,71.0,34.0,16.67,95.87,55.39,98.7,98.18,99.85,76.73,70.36,90.96,79.88,81.82,75.54,95.93,95.96,95.84,99.09,64.5,52.48,91.33,68.4,6.3,28.5,91.38,62.44,32.42],
    }
    df_raw = pd.DataFrame(sample)
    df_raw["source_file"] = "sdg_water_data.csv"
    st.sidebar.info("ℹ️ Using built-in sample data. Place your CSV files in the data folder.")


# ─────────────────────────────────────────────
# SIDEBAR FILTERS (dynamic)
# ─────────────────────────────────────────────
with st.sidebar:
    all_districts = sorted(df_raw["district"].unique())
    sel_districts = st.multiselect("🏙️ Districts", all_districts, default=all_districts)

    all_vars = sorted(df_raw["variable"].unique())
    sel_vars = st.multiselect("📌 Variables", all_vars, default=all_vars)

    all_cats = sorted(df_raw["category"].unique())
    sel_cats = st.multiselect("🏷️ Categories", all_cats, default=all_cats)

    st.markdown("---")
    st.markdown("### 📥 Upload New File")
    uploaded = st.file_uploader("Add CSV/Excel file", type=["csv", "xlsx", "xls"])
    if uploaded:
        try:
            new_df = pd.read_csv(uploaded) if uploaded.name.endswith(".csv") else pd.read_excel(uploaded)
            new_df.columns = [c.strip().lower() for c in new_df.columns]
            new_df["value"] = pd.to_numeric(new_df["value"], errors="coerce")
            new_df["source_file"] = uploaded.name
            df_raw = pd.concat([df_raw, new_df], ignore_index=True).dropna(subset=["value"])
            st.success(f"✅ Loaded {uploaded.name} ({len(new_df)} rows)")
        except Exception as e:
            st.error(f"Error loading file: {e}")


# Apply filters
df = df_raw[
    df_raw["district"].isin(sel_districts) &
    df_raw["variable"].isin(sel_vars) &
    df_raw["category"].isin(sel_cats)
].copy()


# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown('<div class="main-header">📊 SDG District Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Health, Water, Education & Development Indicators — District-Level Analysis</div>', unsafe_allow_html=True)

if df.empty:
    st.warning("No data matches your current filters. Please adjust the sidebar filters.")
    st.stop()


# ─────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Overview", "🏙️ District Compare", "🔍 Indicator Deep Dive",
    "🧹 Data Quality", "📋 Raw Data"
])


# ══════════════════════════════════════════════
# TAB 1 — OVERVIEW
# ══════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">Key Metrics</div>', unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Districts", df["district"].nunique())
    col2.metric("Variables", df["variable"].nunique())
    col3.metric("Indicators", df["indicator"].nunique())
    col4.metric("Total Records", len(df))

    st.markdown("---")
    st.markdown('<div class="section-title">Average Value by Variable (Total category)</div>', unsafe_allow_html=True)

    df_total = df[df["category"] == "Total"]
    if not df_total.empty:
        var_avg = df_total.groupby("variable")["value"].mean().reset_index().sort_values("value", ascending=True)
        fig = px.bar(
            var_avg, x="value", y="variable", orientation="h",
            color="value", color_continuous_scale="Blues",
            labels={"value": "Average Value (%)", "variable": "Variable"},
            title="Average Indicator Values by Variable Domain"
        )
        fig.update_layout(height=450, coloraxis_showscale=False, plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Rural vs Urban vs Total Breakdown</div>', unsafe_allow_html=True)
    df_ruv = df[df["category"].isin(["Total", "Rural", "Urban"])].copy()
    if not df_ruv.empty:
        ruv_avg = df_ruv.groupby(["variable", "category"])["value"].mean().reset_index()
        fig2 = px.bar(
            ruv_avg, x="variable", y="value", color="category",
            barmode="group", color_discrete_map={"Total": "#1a4f8a", "Rural": "#e07b39", "Urban": "#2ca02c"},
            labels={"value": "Average Value (%)", "variable": "Variable"},
            title="Rural vs Urban vs Total — by Variable"
        )
        fig2.update_layout(height=420, plot_bgcolor="white", xaxis_tickangle=-30)
        st.plotly_chart(fig2, use_container_width=True)


# ══════════════════════════════════════════════
# TAB 2 — DISTRICT COMPARISON
# ══════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">District-Level Comparison</div>', unsafe_allow_html=True)

    df_total2 = df[df["category"] == "Total"]
    if df_total2.empty:
        st.info("No 'Total' category records available for the selected filters.")
    else:
        fig3 = px.bar(
            df_total2, x="indicator", y="value", color="district",
            barmode="group", facet_col="variable", facet_col_wrap=3,
            labels={"value": "Value (%)", "indicator": "Indicator"},
            title="All Indicators by District (Total Category)"
        )
        fig3.update_layout(height=700, showlegend=True, plot_bgcolor="white")
        fig3.update_xaxes(tickangle=-45, tickfont_size=9)
        st.plotly_chart(fig3, use_container_width=True)

        st.markdown("---")
        st.markdown('<div class="section-title">Heatmap — District × Variable (mean value)</div>', unsafe_allow_html=True)
        pivot = df_total2.pivot_table(index="district", columns="variable", values="value", aggfunc="mean").round(2)
        fig4 = px.imshow(
            pivot, text_auto=True, color_continuous_scale="RdYlGn",
            aspect="auto", title="District vs Variable Heatmap (Average %)"
        )
        fig4.update_layout(height=350)
        st.plotly_chart(fig4, use_container_width=True)

        st.markdown("---")
        st.markdown('<div class="section-title">Radar Chart — District Profile</div>', unsafe_allow_html=True)
        radar_data = df_total2.groupby(["district", "variable"])["value"].mean().reset_index()
        fig5 = go.Figure()
        for dist in radar_data["district"].unique():
            sub = radar_data[radar_data["district"] == dist]
            fig5.add_trace(go.Scatterpolar(
                r=sub["value"].tolist() + [sub["value"].iloc[0]],
                theta=sub["variable"].tolist() + [sub["variable"].iloc[0]],
                fill="toself", name=dist
            ))
        fig5.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            title="District Radar Profile", height=500
        )
        st.plotly_chart(fig5, use_container_width=True)


# ══════════════════════════════════════════════
# TAB 3 — INDICATOR DEEP DIVE
# ══════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">Explore a Specific Indicator</div>', unsafe_allow_html=True)

    col_v, col_i = st.columns(2)
    with col_v:
        sel_var_dd = st.selectbox("Select Variable", sorted(df["variable"].unique()))
    with col_i:
        indicators_for_var = sorted(df[df["variable"] == sel_var_dd]["indicator"].unique())
        sel_ind_dd = st.selectbox("Select Indicator", indicators_for_var)

    df_dd = df[(df["variable"] == sel_var_dd) & (df["indicator"] == sel_ind_dd)]

    if df_dd.empty:
        st.info("No data for this selection.")
    else:
        fig6 = px.bar(
            df_dd, x="category", y="value", color="district",
            barmode="group", text="value",
            labels={"value": "Value (%)", "category": "Category"},
            title=f"{sel_ind_dd} ({sel_var_dd}) — by Category & District",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig6.update_traces(texttemplate="%{text:.1f}", textposition="outside")
        fig6.update_layout(height=420, plot_bgcolor="white")
        st.plotly_chart(fig6, use_container_width=True)

        st.markdown("#### 📋 Data Table")
        st.dataframe(df_dd[["district", "category", "value"]].sort_values(["district", "category"]),
                     use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 4 — DATA QUALITY / EDA
# ══════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">Data Quality & Exploratory Analysis</div>', unsafe_allow_html=True)

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Missing Values**")
        missing = df_raw.isnull().sum().reset_index()
        missing.columns = ["Column", "Missing Count"]
        missing["% Missing"] = (missing["Missing Count"] / len(df_raw) * 100).round(2)
        st.dataframe(missing, use_container_width=True, hide_index=True)

    with col_b:
        st.markdown("**Descriptive Statistics**")
        st.dataframe(df_raw["value"].describe().reset_index().rename(columns={"index": "Stat", "value": "Value"}).round(3),
                     use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown('<div class="section-title">Value Distribution</div>', unsafe_allow_html=True)

    fig7 = px.histogram(
        df, x="value", nbins=30, color="variable",
        labels={"value": "Value", "count": "Frequency"},
        title="Distribution of All Indicator Values"
    )
    fig7.update_layout(height=380, plot_bgcolor="white")
    st.plotly_chart(fig7, use_container_width=True)

    st.markdown('<div class="section-title">Box Plot — Value Spread by Variable</div>', unsafe_allow_html=True)
    fig8 = px.box(
        df, x="variable", y="value", color="district",
        points="all", title="Value Spread by Variable & District"
    )
    fig8.update_layout(height=420, plot_bgcolor="white", xaxis_tickangle=-30)
    st.plotly_chart(fig8, use_container_width=True)

    st.markdown("---")
    st.markdown('<div class="section-title">Record Count by Variable & District</div>', unsafe_allow_html=True)
    count_tbl = df.groupby(["district", "variable"]).size().reset_index(name="Records")
    fig9 = px.bar(count_tbl, x="variable", y="Records", color="district", barmode="group",
                  title="Records per Variable per District")
    fig9.update_layout(height=360, plot_bgcolor="white", xaxis_tickangle=-30)
    st.plotly_chart(fig9, use_container_width=True)

    st.markdown('<div class="section-title">Outlier Detection (values outside 1.5×IQR)</div>', unsafe_allow_html=True)
    q1 = df["value"].quantile(0.25)
    q3 = df["value"].quantile(0.75)
    iqr = q3 - q1
    outliers = df[(df["value"] < q1 - 1.5 * iqr) | (df["value"] > q3 + 1.5 * iqr)]
    if outliers.empty:
        st.success("✅ No outliers detected in the filtered data.")
    else:
        st.warning(f"⚠️ {len(outliers)} potential outlier(s) detected:")
        st.dataframe(outliers, use_container_width=True, hide_index=True)


# ══════════════════════════════════════════════
# TAB 5 — RAW DATA
# ══════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">Raw Data Explorer</div>', unsafe_allow_html=True)

    search = st.text_input("🔎 Search (any column)", "")
    df_show = df.copy()
    if search:
        mask = df_show.apply(lambda col: col.astype(str).str.contains(search, case=False, na=False)).any(axis=1)
        df_show = df_show[mask]

    st.markdown(f"Showing **{len(df_show)}** records")
    st.dataframe(df_show.sort_values(["district", "variable", "indicator"]),
                 use_container_width=True, hide_index=True)

    csv_export = df_show.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=csv_export,
        file_name="sdg_filtered_data.csv",
        mime="text/csv"
    )

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#888; font-size:0.85rem;'>"
    "SDG District Dashboard · Built with Streamlit & Plotly · "
    "Add new CSV/Excel files via sidebar to update the dashboard"
    "</div>", unsafe_allow_html=True
)
