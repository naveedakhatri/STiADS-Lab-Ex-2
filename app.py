
import streamlit as st
import pandas as pd
import plotly.express as px

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="US Poverty & Income Dashboard",
    page_icon="🇺🇸",
    layout="wide"
)

# --------------------------------------------------
# LOAD AND CLEAN DATA
# --------------------------------------------------

@st.cache_data
def load_data():

    df = pd.read_excel(
        "dataset.xls",
        sheet_name="est10ALL",
        header=2
    )

    df = df.dropna(subset=["Name"]).copy()

    numeric_cols = [
        "Poverty Estimate All Ages",
        "Poverty Percent All Ages",
        "Poverty Percent Under Age 18",
        "Poverty Percent Ages 5-17",
        "Median Household Income"
    ]

    for col in numeric_cols:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(",", ""),
            errors="coerce"
        )

    national = df[df["Name"] == "United States"]

    states = df[
        (df["County FIPS"] == 0) &
        (df["Name"] != "United States")
    ].copy()

    counties = df[
        df["County FIPS"] != 0
    ].copy()

    return df, national, states, counties


df, national, states, counties = load_data()

us = national.iloc[0]

# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.title("US Poverty and Median Household Income Dashboard")

st.subheader("by: Naveed Ahmed Khatri")
st.markdown("### Matric No: M152520004")

st.caption(
    "An interactive exploration of poverty and household "
    "income across US states and counties | 2010"
)

st.divider()

# --------------------------------------------------
# DASHBOARD TABS
# --------------------------------------------------

tab1, tab2, tab3 = st.tabs([
    "🌎 National Overview",
    "📊 State Analysis",
    "🏘️ County Analysis"
])

# ==================================================
# TAB 1: NATIONAL OVERVIEW
# ==================================================

with tab1:

    st.subheader("National Overview")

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

    st.divider()

    # US Poverty Map
    st.subheader("Geographic Distribution of Poverty")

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
        }
    )

    fig_map.update_layout(
        height=580,
        margin=dict(l=0, r=0, t=20, b=0)
    )

    st.plotly_chart(
        fig_map,
        use_container_width=True
    )

    st.divider()

    # County Distribution
    st.subheader("County Poverty Distribution")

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
        .reindex([
            "Below 10%",
            "10%–15%",
            "15%–20%",
            "Above 20%"
        ])
        .fillna(0)
        .rename_axis("Poverty Category")
        .reset_index(name="Number of Counties")
    )

    fig_donut = px.pie(
        category_counts,
        names="Poverty Category",
        values="Number of Counties",
        hole=0.55,
        color_discrete_sequence=px.colors.sequential.OrRd
    )

    fig_donut.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    fig_donut.update_layout(height=480)

    st.plotly_chart(
        fig_donut,
        use_container_width=True
    )


# ==================================================
# TAB 2: STATE ANALYSIS
# ==================================================

with tab2:

    st.subheader("Poverty Rates Across States")

    # Heatmap
    heatmap_data = states[
        [
            "Name",
            "Poverty Percent All Ages",
            "Poverty Percent Under Age 18",
            "Poverty Percent Ages 5-17"
        ]
    ].dropna().copy()

    heatmap_data = heatmap_data.sort_values(
        "Poverty Percent All Ages",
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
        text_auto=".1f"
    )

    fig_heatmap.update_layout(
        height=1000,
        margin=dict(l=10, r=10, t=30, b=20)
    )

    st.plotly_chart(
        fig_heatmap,
        use_container_width=True
    )

    st.divider()

    # Income vs Poverty
    st.subheader("Household Income vs Poverty Rate")

    fig_scatter = px.scatter(
        states,
        x="Median Household Income",
        y="Poverty Percent All Ages",
        size="Poverty Estimate All Ages",
        color="Poverty Percent All Ages",
        hover_name="Name",
        hover_data={
            "Median Household Income": ":,.0f",
            "Poverty Percent All Ages": ":.1f"
        },
        color_continuous_scale="YlOrRd",
        size_max=35,
        labels={
            "Median Household Income": "Median Income ($)",
            "Poverty Percent All Ages": "Poverty Rate (%)"
        }
    )

    fig_scatter.update_layout(height=550)

    st.plotly_chart(
        fig_scatter,
        use_container_width=True
    )

    st.divider()

    # State Rankings
    st.subheader("State Poverty Rankings")

    col1, col2 = st.columns(2)

    with col1:

        top_states = states.sort_values(
            "Poverty Percent All Ages",
            ascending=False
        ).head(10)

        fig_top = px.bar(
            top_states,
            x="Poverty Percent All Ages",
            y="Name",
            orientation="h",
            color="Poverty Percent All Ages",
            color_continuous_scale="OrRd",
            title="10 Highest Poverty Rates"
        )

        fig_top.update_layout(
            height=500,
            yaxis={"categoryorder": "total ascending"}
        )

        st.plotly_chart(
            fig_top,
            use_container_width=True
        )

    with col2:

        lowest_states = states.sort_values(
            "Poverty Percent All Ages",
            ascending=True
        ).head(10)

        fig_low = px.bar(
            lowest_states,
            x="Poverty Percent All Ages",
            y="Name",
            orientation="h",
            color="Poverty Percent All Ages",
            color_continuous_scale="Blues",
            title="10 Lowest Poverty Rates"
        )

        fig_low.update_layout(
            height=500,
            yaxis={"categoryorder": "total descending"}
        )

        st.plotly_chart(
            fig_low,
            use_container_width=True
        )

    st.divider()

    # Median Income Ranking
    st.subheader("Highest Median Household Income")

    income_states = states.sort_values(
        "Median Household Income",
        ascending=False
    ).head(10)

    fig_income = px.bar(
        income_states,
        x="Median Household Income",
        y="Name",
        orientation="h",
        color="Median Household Income",
        color_continuous_scale="Blues"
    )

    fig_income.update_layout(
        height=500,
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_income,
        use_container_width=True
    )


# ==================================================
# TAB 3: COUNTY ANALYSIS
# ==================================================

with tab3:

    st.subheader("Explore Poverty at County Level")

    selected_state = st.selectbox(
        "Select a State",
        sorted(states["Name"].tolist())
    )

    state_postal = states.loc[
        states["Name"] == selected_state,
        "Postal"
    ].iloc[0]

    state_counties = counties[
        counties["Postal"] == state_postal
    ].dropna(
        subset=["Poverty Percent All Ages"]
    ).copy()

    st.write(
        f"County records available for {selected_state}: "
        f"**{len(state_counties)}**"
    )

    # County KPIs
    avg_poverty = state_counties[
        "Poverty Percent All Ages"
    ].mean()

    avg_income = state_counties[
        "Median Household Income"
    ].mean()

    highest_county = state_counties.loc[
        state_counties["Poverty Percent All Ages"].idxmax()
    ]

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average County Poverty Rate",
        f"{avg_poverty:.1f}%"
    )

    c2.metric(
        "Average County Median Income",
        f"${avg_income:,.0f}"
    )

    c3.metric(
        "Highest Poverty Rate",
        f"{highest_county['Poverty Percent All Ages']:.1f}%",
        help=highest_county["Name"]
    )

    st.divider()

    # Top 10 counties
    st.subheader("Counties with Highest Poverty Rates")

    top_counties = state_counties.sort_values(
        "Poverty Percent All Ages",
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
        }
    )

    fig_counties.update_layout(
        height=550,
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig_counties,
        use_container_width=True
    )

    st.divider()

    # County data table
    st.subheader("Detailed County Records")

    st.dataframe(
        state_counties[
            [
                "Name",
                "Poverty Estimate All Ages",
                "Poverty Percent All Ages",
                "Poverty Percent Under Age 18",
                "Median Household Income"
            ]
        ].sort_values(
            "Poverty Percent All Ages",
            ascending=False
        ),
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Data Source: U.S. Census Bureau | "
    "Small Area Estimates Branch | November 2011"
)
