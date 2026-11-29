import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="COVID-19 Dashboard", layout="wide")
st.title("COVID-19 Interactive Dashboard")
st.write("Select a country and metric to explore how the values changed over time.")

COVID_DATA_URL = (
    "https://raw.githubusercontent.com/owid/covid-19-data/"
    "master/public/data/owid-covid-data.csv"
)

METRICS = {
    "Daily new cases": "new_cases",
    "Daily new deaths": "new_deaths",
    "People vaccinated": "people_vaccinated",
}


@st.cache_data
def load_data():
    columns = ["location", "date", *METRICS.values()]

    data = pd.read_csv(
        COVID_DATA_URL,
        usecols=columns,
        parse_dates=["date"],
    )

    data["new_cases"] = data["new_cases"].fillna(0)

    return data


# Load the COVID dataset into a Pandas DataFrame.
df = load_data()

# Get a sorted list of all countries in the dataset.
# - dropna() removes missing values.
# - unique() keeps only one copy of each country name.
# - sorted() puts the country names in alphabetical order.
countries = sorted(df["location"].dropna().unique())

# Use the United States as the default selection if it is available.
# Otherwise, use the first country in the list.
default_country = "United States" if "United States" in countries else countries[0]

# Create a dropdown menu in the sidebar.
# The user's selection is stored in the variable country.
country = st.sidebar.selectbox(
    "Select a country",
    countries,
    index=countries.index(default_country),
)

# Create another dropdown for the metric to visualize,
# such as daily new cases, daily new deaths, or people vaccinated.
metric_label = st.sidebar.selectbox("Select a metric", list(METRICS))

# Convert the user-friendly label into the actual column name used in the dataset.
metric = METRICS[metric_label]

# Allow users to select the moving-average window.
window_days = st.sidebar.slider(
    "Moving average window (days)",
    min_value=3,
    max_value=30,
    value=7,
    step=1
)

# Keep only rows for the selected country.
# Also keep only the date column and the chosen metric.
filtered = (
    df.loc[df["location"] == country, ["date", metric]]
    # Remove rows where the selected metric is missing.
    .dropna(subset=[metric])
    # Put the rows in chronological order.
    .sort_values("date")
)

# Create a Plotly line chart.
# Plotly automatically uses the remaining dates and metric values.
fig = px.line(
    filtered,
    x="date",
    y=metric,
    title=f"{metric_label} in {country}",
    labels={"date": "Date", metric: metric_label},
    # Format the information shown when the mouse hovers over the chart.
    hover_data={"date": "|%B %d, %Y", metric: ":,.0f"},
)

# Display the interactive chart in Streamlit.
st.plotly_chart(fig, use_container_width=True)

# Tell users about the Plotly controls available above the chart.
st.caption("Use the Plotly toolbar to zoom, pan, reset the view, or download the chart.")

# ------------------------------------------
# Plot 1: Daily COVID-19 Cases Moving Average
# ------------------------------------------

# Prepare data for the selected country.
country_data = (
    df.loc[
        df["location"] == country,
        ["date", "new_cases", "new_deaths"]
    ]
    .dropna(subset=["date"])
    .sort_values("date")
    .copy()
)

# Fill missing daily case values with zero, consistent
# with the tutorial's initial data preparation.
country_data["new_cases"] = country_data["new_cases"].fillna(0)

# Calculate the moving average.
country_data["cases_moving_avg"] = (
    country_data["new_cases"]
    .rolling(window=window_days, min_periods=1)
    .mean()
)

st.subheader("Daily COVID-19 Cases: Moving Average")

cases_fig = px.line(
    country_data,
    x="date",
    y="cases_moving_avg",
    title=f"{window_days}-Day Moving Average of New Cases in {country}",
    labels={
        "date": "Date",
        "cases_moving_avg": "Average Daily Cases"
    },
)

cases_fig.update_layout(hovermode="x unified")

st.plotly_chart(cases_fig, use_container_width=True)

# ------------------------------------------
# Plot 2: Annual COVID-19 Deaths
# ------------------------------------------

# Remove rows where the death count is missing.
death_data = country_data.dropna(subset=["new_deaths"]).copy()

# Extract the calendar year.
death_data["year"] = death_data["date"].dt.year

# Calculate the total reported daily deaths for each year.
annual_deaths = (
    death_data
    .groupby("year", as_index=False)["new_deaths"]
    .sum()
)

st.subheader("Annual COVID-19 Deaths")

deaths_fig = px.bar(
    annual_deaths,
    x="year",
    y="new_deaths",
    title=f"Annual Reported COVID-19 Deaths in {country}",
    labels={
        "year": "Year",
        "new_deaths": "Total Reported Deaths"
    },
)

deaths_fig.update_layout(
    xaxis_title="Year",
    yaxis_title="Total Reported Deaths"
)

deaths_fig.update_yaxes(tickformat=",")

st.plotly_chart(deaths_fig, use_container_width=True)

st.caption(
    "Annual totals are calculated by summing reported daily deaths. "
    "The latest calendar year may be incomplete."
)
