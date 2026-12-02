# Sales Trend Analysis — Trend Trackers

An interactive sales analytics dashboard built with Python, Streamlit, Pandas and Plotly.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this folder.
3. (Optional) Create a virtual environment:
   - Windows: `python -m venv venv`
   - Windows PowerShell: `venv\Scripts\Activate.ps1`
4. Install packages: `pip install -r requirements.txt`
5. Start the dashboard: `streamlit run app.py`
6. Open the local URL shown in the terminal (usually http://localhost:8501).

## Features
- KPI cards for sales, profit, units sold, records and profit margin
- Daily, monthly and quarterly sales trend
- Product-wise sales and sales share
- Regional comparison
- Date, region and product filters
- Searchable data table and CSV export
- Upload your own CSV file

## CSV format
Required columns: `Date`, `Sales`
Optional columns: `Product`, `Category`, `Region`, `Quantity`, `Profit`

Example:
Date,Product,Category,Region,Quantity,Sales,Profit
2026-01-05,Laptop,Computers,North,2,110000,18000

The dashboard starts with illustrative sample data if no CSV is uploaded. Replace it with real sales data for real business insights.
