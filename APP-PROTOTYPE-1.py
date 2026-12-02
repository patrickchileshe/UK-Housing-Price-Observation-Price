"""
UK House Price Dashboard
------------------------
Explores UK house prices by region using the UK House Price Index (UK HPI),
published by HM Land Registry and the Office for National Statistics.

Tools: Python, pandas (data), Plotly (charts), Streamlit (web app).
Run it with:  python -m streamlit run app_uk.py
"""

# Import necessary libraries
import os
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="UK House Price Dashboard", layout="wide")

# path to the CSV file containing UK House Price Index data you can also swap this out for a different dataset if you have one
DATA_PATH =  r"C:\Users\GAMING\Documents\DMU School Work\Projects\Data Dashboard\UK-HPI-full-file-2026-09.csv"
REQUIRED = ["Date", "RegionName", "AveragePrice"]


# loading data from the CSV file and cleaning it up for analysis
@st.cache_data
def load_data(source) -> pd.DataFrame:
    # The real UK HPI file is Windows-1252 encoded (contains the £ sign),
    # so plain UTF-8 fails. Try UTF-8 first, then fall back to cp1252.
    
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            if hasattr(source, "seek"):
                source.seek(0)
            df = pd.read_csv(source, encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValueError("Could not read the file. Is it a valid CSV?")

    # Checking if the file has the columns we need, with a clear error if not.
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"CSV is missing expected columns: {missing}")

    # Dates in this file are written day/month/year, so tell pandas that.
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")

    # Keep only the columns we use. SalesVolume is optional.
    keep = [c for c in ["Date", "RegionName", "AveragePrice", "SalesVolume", "12m%Change"] if c in df.columns]
    df = df[keep].dropna(subset=["Date", "AveragePrice"])

    # Make column names friendlier for the charts and tables.
    return df.rename(columns={"RegionName": "Region", "AveragePrice": "Average price (£)",
                              "SalesVolume": "Sales volume", "12m%Change": "12-month change (%)"})



# Get the data, either from the local CSV or from an uploaded file. If neither is available, stop the app.
# Use the local CSV if it exists. Otherwise let the user upload it,
# so the app never crashes on a missing file
if os.path.exists(DATA_PATH):
    source = DATA_PATH
else:
    st.title("UK House Price Dashboard")
    st.info("Data file not found. Upload the UK HPI full file CSV from GOV.UK to begin.")
    source = st.file_uploader("Upload CSV", type="csv")
    if source is None:
        st.stop()

try:
    df = load_data(source)
except ValueError as e:
    st.error(str(e))
    st.stop()


# 5. Sidebar filters for region and date range, with defaults for readability
# Default to a handful of regions so the first chart is readable.

st.sidebar.header("Filters")
all_regions = sorted(df["Region"].unique())
defaults = [r for r in ["England", "London", "North East", "Wales", "Scotland"] if r in all_regions]
regions = st.sidebar.multiselect("Region", all_regions, default=defaults)

min_d, max_d = df["Date"].min().date(), df["Date"].max().date()
start, end = st.sidebar.slider("Date range", min_value=min_d, max_value=max_d, value=(min_d, max_d))

# Apply the filters to the data and check if any data is left after filtering
data = df[df["Region"].isin(regions) & df["Date"].between(pd.Timestamp(start), pd.Timestamp(end))]
if data.empty:
    st.warning("No data for this selection. Choose at least one region.")
    st.stop()

# Latest month in the selection, one row per region.
latest_date = data["Date"].max()
latest = data[data["Date"] == latest_date]


# For each region we compare the first and last price in the range
# to show total growth. We show the first selected region as headline.
st.title("UK House Price Dashboard")
st.caption(f"Latest data in selection: {latest_date:%B %Y}. Source: HM Land Registry / ONS UK HPI.")

first_row = data.sort_values("Date").groupby("Region").first()["Average price (£)"]
last_row = data.sort_values("Date").groupby("Region").last()["Average price (£)"]
growth = ((last_row / first_row - 1) * 100).round(1)

c1, c2, c3 = st.columns(3)
c1.metric("Highest average price", f"£{latest['Average price (£)'].max():,.0f}",
          latest.loc[latest["Average price (£)"].idxmax(), "Region"])
c2.metric("Lowest average price", f"£{latest['Average price (£)'].min():,.0f}",
          latest.loc[latest["Average price (£)"].idxmin(), "Region"])
c3.metric("Fastest growth in range", f"{growth.max():.0f}%", growth.idxmax())

# Price over time chart, one line per region
st.subheader("Average house price over time")
st.plotly_chart(px.line(data, x="Date", y="Average price (£)", color="Region"), width="stretch")

# Latest average price and total growth charts side by side
left, right = st.columns(2)
with left:
    st.subheader("Latest average price")
    st.plotly_chart(px.bar(latest.sort_values("Average price (£)"), x="Average price (£)",
                           y="Region", orientation="h"), width="stretch")
with right:
    st.subheader("Total growth over selected period (%)")
    g = growth.reset_index().rename(columns={"Average price (£)": "Growth (%)"}).sort_values("Growth (%)")
    st.plotly_chart(px.bar(g, x="Growth (%)", y="Region", orientation="h"), width="stretch")

# Sales volume chart, if the column exists and has any non-null values
if "Sales volume" in data.columns and data["Sales volume"].notna().any():
    st.subheader("Number of sales over time")
    st.plotly_chart(px.line(data.dropna(subset=["Sales volume"]), x="Date",
                            y="Sales volume", color="Region"), width="stretch")

# download button for the filtered data
with st.expander("View and download the data"):
    st.dataframe(data, width="stretch")
    st.download_button("Download as CSV", data.to_csv(index=False).encode("utf-8"),
                       file_name="uk_house_prices.csv", mime="text/csv")
