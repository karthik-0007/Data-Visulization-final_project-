import streamlit as st
import pandas as pd
import plotly.express as px

# Page settings
st.set_page_config(
    page_title="Olympic Insights",
    page_icon="🏅",
    layout="wide"
)

# Custom colourful style
st.markdown("""
<style>
    .main-title {
        font-size: 2.6rem;
        font-weight: 700;
        color: #1e3a8a;
    }
    .stMetric {
        background-color: #f0f9ff;
        border-radius: 12px;
        padding: 12px;
        border: 1px solid #bae6fd;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">🏅 Olympic Insights Dashboard</p>', unsafe_allow_html=True)
st.markdown("### Colourful exploration of gender, performance & global trends in the Olympics")

# Load data
@st.cache_data
def load_data():
    athletes = pd.read_csv("data/athlete_events.csv")
    regions = pd.read_csv("data/noc_regions.csv")
    df = athletes.merge(regions, on="NOC", how="left")
    df["Medal"] = df["Medal"].fillna("None")
    df["Has_Medal"] = df["Medal"] != "None"
    df["Decade"] = (df["Year"] // 10) * 10
    df["Sex"] = df["Sex"].map({"M": "Male", "F": "Female"})
    df = df[df["Year"] >= 1960].copy()
    return df

df = load_data()

# Sidebar
st.sidebar.header("🎛️ Filters")
season = st.sidebar.selectbox("Season", ["All", "Summer", "Winter"])
decade_range = st.sidebar.slider("Decade Range", 1960, 2010, (1960, 2010))

# Filter data
filtered = df.copy()
if season != "All":
    filtered = filtered[filtered["Season"] == season]
filtered = filtered[(filtered["Decade"] >= decade_range[0]) & (filtered["Decade"] <= decade_range[1])]

# Metrics
total_athletes = filtered["ID"].nunique()
total_medals = int(filtered["Has_Medal"].sum())
unique_countries = filtered[filtered["Has_Medal"]]["NOC"].nunique()
female_share = (filtered[filtered["Sex"] == "Female"].shape[0] / len(filtered) * 100) if len(filtered) > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("👨‍🚀 Total Athletes", f"{total_athletes:,}")
col2.metric("🏅 Total Medals", f"{total_medals:,}")
col3.metric("👩 Female Share", f"{female_share:.1f}%")
col4.metric("🌍 Countries with Medals", unique_countries)

st.markdown("---")

# Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Gender Progress",
    "🏆 Country Performance",
    "👤 Athlete Profiles",
    "🌍 Global Diversity"
])

# ===== TAB 1 =====
with tab1:
    st.subheader("Female Participation by Region")
    if len(filtered) > 0:
        gender = (
            filtered.groupby(["Decade", "region", "Sex"])
                    .size()
                    .reset_index(name="Athletes")
        )
        pivot = gender.pivot_table(index=["Decade", "region"], columns="Sex", values="Athletes", fill_value=0).reset_index()
        pivot["Female_Share"] = pivot["Female"] / (pivot["Female"] + pivot["Male"] + 0.0001)

        fig1 = px.line(
            pivot,
            x="Decade",
            y="Female_Share",
            color="region",
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Vivid
        )
        fig1.update_traces(line=dict(width=3.5), marker=dict(size=9))
        fig1.update_layout(template="plotly_white", yaxis_tickformat=".0%", height=460, title="Female Participation Share Over Time")
        st.plotly_chart(fig1, use_container_width=True)

# ===== TAB 2 =====
with tab2:
    st.subheader("Top Countries by Medal Efficiency")
    if len(filtered) > 0:
        eff = (
            filtered.groupby("NOC")
                    .agg(Athletes=("ID", "nunique"), Medals=("Has_Medal", "sum"))
                    .reset_index()
        )
        eff["Efficiency"] = eff["Medals"] / eff["Athletes"]
        eff = eff[eff["Athletes"] >= 30].sort_values("Efficiency", ascending=False).head(12)

        fig2 = px.bar(
            eff,
            x="Efficiency",
            y="NOC",
            orientation="h",
            color="Efficiency",
            color_continuous_scale="Turbo",
            title="Top 12 Most Efficient Countries"
        )
        fig2.update_layout(template="plotly_white", yaxis=dict(categoryorder="total ascending"), height=460, coloraxis_showscale=False)
        st.plotly_chart(fig2, use_container_width=True)

# ===== TAB 3 =====
with tab3:
    st.subheader("Age of Gold Medalists")
    gold = filtered[(filtered["Medal"] == "Gold") & (filtered["Age"].notna())]
    if len(gold) > 0:
        fig3 = px.box(
            gold,
            x="Decade",
            y="Age",
            color="Sex",
            color_discrete_map={"Male": "#2563eb", "Female": "#db2777"},
            title="Age Distribution of Gold Medalists by Gender"
        )
        fig3.update_layout(template="plotly_white", height=460)
        st.plotly_chart(fig3, use_container_width=True)

# ===== TAB 4 =====
with tab4:
    st.subheader("Diversity of Medal-Winning Countries")
    if len(filtered) > 0:
        div = (
            filtered[filtered["Has_Medal"]]
                    .groupby("Decade")["NOC"]
                    .nunique()
                    .reset_index(name="Countries")
        )
        fig4 = px.bar(
            div,
            x="Decade",
            y="Countries",
            color="Countries",
            color_continuous_scale="Rainbow",
            text_auto=True,
            title="Number of Countries Winning Medals Over Time"
        )
        fig4.update_layout(template="plotly_white", coloraxis_showscale=False, height=460)
        st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")
st.caption("Full analysis with 12 analytical questions available in the GitHub repository | Data Visualization Final Project 2026")