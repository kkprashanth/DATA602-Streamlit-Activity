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
    return pd.read_csv(
        COVID_DATA_URL,
        usecols=columns,
        parse_dates=["date"],
    )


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
