UK House Price Dashboard

An interactive dashboard exploring UK house prices by region and local authority, built with Python and Streamlit using the official UK House Price Index.

Live demo: add your Streamlit Community Cloud link here

Dashboard overview

Features
Filter by region or local authority and by date range
Headline figures: highest and lowest average price, and fastest growth in the selected period
Line chart of average house price over time
Bar charts of latest average price and total growth by area
Sales volume over time
Data table with CSV download of the filtered data
Screenshots

Price trends over time Price trend

Sales volume over time Sales volume

Searchable filter across hundreds of areas

<img src="Screenshot 2026-12-02 004709.png" width="1080" height="720">
<img src="Screenshot 2026-12-02 004726.png" width="1080" height="720">
<img src="Screenshot 2026-12-02 004853.png" width="1080" height="720">
<img src="Screenshot 2026-12-02 005128.png" width="1080" height="720">
Key findings

Based on the selection shown in the screenshots (Birmingham, Coventry, Greater Manchester, Isle of Wight, Newcastle upon Tyne and Oxford), with data to September 2026:

Oxford is the most expensive of these areas at about £486k, more than double Newcastle upon Tyne, the cheapest at about £211k.
Greater Manchester grew fastest, up about 532% since 1995 in this selection.
The 2008 financial crisis is clearly visible as a dip in prices across all areas, followed by a slow recovery.
Sales volumes fell sharply around 2008 and have not returned to their pre-crisis peaks. Short spikes appear around 2016 and 2021, which may be linked to changes in stamp duty (worth verifying before quoting).
Tech stack
Language: Python 3.9+
Libraries: pandas, Plotly, Streamlit
Getting started
Download the Full file CSV from the GOV.UK page "UK House Price Index: data downloads" (latest month).
Save it next to app.py as UK-HPI-full-file.csv, or upload it inside the app if it isn't found.
Install and run:
bash
pip install -r requirements.txt
python -m streamlit run app.py

The app opens at http://localhost:8501.

Data

Source: HM Land Registry / ONS UK House Price Index, published on GOV.UK. Check the licence and attribution requirements on the download page and credit the source in any public use. The data file is large, so it is not stored in this repository (see .gitignore).

Technical notes
The source CSV is Windows-1252 encoded (it contains the £ sign), so the loader tries UTF-8 first and falls back to other encodings.
Dates are in UK day/month/year format and are parsed accordingly.
Data loading is cached so filters respond quickly.
Limitations
The area list mixes countries, regions and local authorities, so comparing them directly can be misleading.
Different areas start at different dates. "Growth" is measured from each area's first date in the selected range, so set a common start date for fair comparison.
Average prices do not account for inflation.
Possible improvements
Separate region and local authority filters
Adjust prices for inflation
Add a map view
Add automated tests
Author

Patrick Chileshe
