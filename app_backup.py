
import streamlit as st
import pandas as pd
import plotly.express as px

# Page configuration
st.set_page_config(
    page_title="US Poverty and Income Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_excel(
        "dataset.xls",
        sheet_name="est10ALL",
        header=2
    )
    df = df.dropna(subset=["Name"])

    # Convert income and poverty columns to numeric
    numeric_cols = [
        "Poverty Estimate All Ages",
        "Poverty Percent All Ages",
        "Poverty Percent Under Age 18",
        "Poverty Percent Ages 5-17",
        "Median Household Income"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df

df = load_data()

# Separate national, state and county records
national = df[df["Name"] == "United States"]
states = df[
    (df["County FIPS"] == 0) &
    (df["Name"] != "United States")
].copy()

counties = df[df["County FIPS"] != 0].copy()

us = national.iloc[0]

# Dashboard heading
st.title("🇺🇸 US Poverty and Median Household Income Dashboard")
st.caption(
    "2010 County-Level Estimates | "
    "Source: U.S. Census Bureau, Small Area Estimates Branch"
)

# National overview
st.header("National Overview")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "People in Poverty",
    f"{us['Poverty Estimate All Ages']:,.0f}"
)

c2.metric(
    "National Poverty Rate",
    f"{us['Poverty Percent All Ages']:.1f}%"
)

c3.metric(
    "Child Poverty Rate",
    f"{us['Poverty Percent Under Age 18']:.1f}%"
)

c4.metric(
    "Median Household Income",
    f"${us['Median Household Income']:,.0f}"
)

# Interactive US poverty map
st.header("Geographic Distribution of Poverty")

fig_map = px.choropleth(
    states,
    locations="Postal",
    locationmode="USA-states",
    color="Poverty Percent All Ages",
    hover_name="Name",
    hover_data={
        "Postal": False,
        "Poverty Percent All Ages": ":.1f",
        "Median Household Income": ":,.0f"
    },
    color_continuous_scale="YlOrRd",
    scope="usa",
    labels={
        "Poverty Percent All Ages": "Poverty Rate (%)",
        "Median Household Income": "Median Income ($)"
    },
    title="Poverty Rate by State (2010)"
)

fig_map.update_layout(
    height=600,
    margin=dict(l=0, r=0, t=50, b=0)
)

st.plotly_chart(fig_map, use_container_width=True)

# Poverty Rate Heatmap by State and Age Group
st.header("Poverty Rate Across States and Age Groups")

heatmap_data = states[
    [
        "Name",
        "Poverty Percent All Ages",
        "Poverty Percent Under Age 18",
        "Poverty Percent Ages 5-17"
    ]
].copy()

heatmap_data = heatmap_data.sort_values(
    by="Poverty Percent All Ages",
    ascending=False
)

heatmap_data = heatmap_data.set_index("Name")

heatmap_data.columns = [
    "All Ages",
    "Under 18",
    "Ages 5–17"
]

fig_heatmap = px.imshow(
    heatmap_data,
    labels={
        "x": "Age Group",
        "y": "State",
        "color": "Poverty Rate (%)"
    },
    color_continuous_scale="YlOrRd",
    aspect="auto",
    text_auto=".1f",
    title="State Poverty Rates by Age Group (2010)"
)

fig_heatmap.update_layout(height=1100)

st.plotly_chart(fig_heatmap, use_container_width=True)

# County Poverty Rate Distribution
st.header("County Poverty Rate Distribution")

county_data = counties.dropna(
    subset=["Poverty Percent All Ages"]
).copy()

county_data["Poverty Category"] = pd.cut(
    county_data["Poverty Percent All Ages"],
    bins=[0, 10, 15, 20, 100],
    labels=[
        "Below 10%",
        "10%–15%",
        "15%–20%",
        "Above 20%"
    ],
    include_lowest=True
)

category_counts = (
    county_data["Poverty Category"]
    .value_counts()
    .reset_index()
)

category_counts.columns = ["Poverty Category", "Number of Counties"]

fig_donut = px.pie(
    category_counts,
    names="Poverty Category",
    values="Number of Counties",
    hole=0.55,
    color_discrete_sequence=px.colors.sequential.OrRd,
    title="Counties by Poverty Rate Category"
)

fig_donut.update_traces(
    textposition="inside",
    textinfo="percent+label"
)

fig_donut.update_layout(height=500)

st.plotly_chart(fig_donut, use_container_width=True)

# Relationship Between Income and Poverty
st.header("Household Income vs Poverty Rate")

fig_scatter = px.scatter(
    states,
    x="Median Household Income",
    y="Poverty Percent All Ages",
    size="Poverty Estimate All Ages",
    color="Poverty Percent All Ages",
    hover_name="Name",
    hover_data={
        "Median Household Income": ":,.0f",
        "Poverty Percent All Ages": ":.1f",
        "Poverty Estimate All Ages": ":,.0f"
    },
    color_continuous_scale="YlOrRd",
    size_max=35,
    labels={
        "Median Household Income": "Median Household Income ($)",
        "Poverty Percent All Ages": "Poverty Rate (%)",
        "Poverty Estimate All Ages": "People in Poverty"
    },
    title="Does Higher Household Income Correspond to Lower Poverty?"
)

fig_scatter.update_layout(height=600)

st.plotly_chart(fig_scatter, use_container_width=True)

# Interactive County Analysis
st.header("County-Level Analysis")

selected_state = st.selectbox(
    "Choose a state to explore its counties:",
    sorted(states["Name"].tolist()),
    key="county_state"
)

# Get postal abbreviation for selected state
state_postal = states.loc[
    states["Name"] == selected_state,
    "Postal"
].iloc[0]

# Filter counties belonging to selected state
state_counties = counties[
    counties["Postal"] == state_postal
].dropna(
    subset=["Poverty Percent All Ages"]
).copy()

# Display county count
st.write(
    f"Showing {len(state_counties)} counties in {selected_state}"
)

# Top 10 counties by poverty rate
top_counties = state_counties.sort_values(
    by="Poverty Percent All Ages",
    ascending=False
).head(10)

fig_counties = px.bar(
    top_counties,
    x="Poverty Percent All Ages",
    y="Name",
    orientation="h",
    color="Poverty Percent All Ages",
    color_continuous_scale="YlOrRd",
    hover_data={
        "Median Household Income": ":,.0f"
    },
    labels={
        "Poverty Percent All Ages": "Poverty Rate (%)",
        "Name": "County"
    },
    title=f"10 Highest Poverty Rates — {selected_state}"
)

fig_counties.update_layout(
    height=550,
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig_counties, use_container_width=True)

# County data table
st.subheader(f"County Details — {selected_state}")

st.dataframe(
    state_counties[
        [
            "Name",
            "Poverty Estimate All Ages",
            "Poverty Percent All Ages",
            "Median Household Income"
        ]
    ].sort_values(
        by="Poverty Percent All Ages",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)
# States with Lowest Poverty Rates
st.header("States with Lowest Poverty Rates")

lowest_states = states.sort_values(
    by="Poverty Percent All Ages",
    ascending=True
).head(10)

fig_lowest = px.bar(
    lowest_states,
    x="Poverty Percent All Ages",
    y="Name",
    orientation="h",
    color="Poverty Percent All Ages",
    color_continuous_scale="Blues",
    title="10 States with Lowest Poverty Rates"
)

fig_lowest.update_layout(
    height=550,
    yaxis={"categoryorder": "total descending"},
    xaxis_title="Poverty Rate (%)",
    yaxis_title="State"
)

st.plotly_chart(fig_lowest, use_container_width=True)