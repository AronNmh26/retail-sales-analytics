# Sales Analytics Portfolio Project

End-to-end analytics project designed to look and behave like a junior data analyst portfolio repo.

This repository includes both:
- A production-style Python data analysis pipeline (cleaning, KPIs, trends, plots)
- A SQL + dashboard layer (SQLite analytics database and Streamlit interactive app)

## Tech Stack

- Python
- pandas, numpy
- matplotlib, seaborn
- SQLite
- Streamlit, Plotly

## Project Structure

```text
dta/
├── analysis.py                    # Compatibility launcher (calls src.analysis)
├── data/
│   └── sales_data.csv
├── dashboard/
│   └── app.py                     # Streamlit dashboard
├── outputs/
│   ├── cleaned_data.csv
│   ├── plots/
│   │   ├── category_vs_revenue.png
│   │   ├── correlation_heatmap.png
│   │   ├── monthly_revenue_trend.png
│   │   └── sales_distribution_by_category.png
│   └── sales_analytics.db         # SQLite database (generated)
├── screenshots/                   # README image assets
│   ├── 01_monthly_revenue_trend.png
│   ├── 02_category_vs_revenue.png
│   ├── 03_correlation_heatmap.png
│   └── 04_sales_distribution_by_category.png
├── sql/
│   ├── create_sales_db.py
│   └── queries.sql
├── src/
│   ├── __init__.py
│   ├── analysis.py
│   ├── data_loader.py
│   └── visualization.py
├── .gitignore
├── requirements.txt
└── README.md
```

## Dataset

Source dataset is stored in data/sales_data.csv with fields:
- Order Date
- Category
- Region
- Product
- Sales
- Profit
- Segment

## Features

### 1) Python Analytics Pipeline

- Modular architecture with clear responsibilities:
   - src/data_loader.py
   - src/analysis.py
   - src/visualization.py
- Data cleaning:
   - missing value handling (numeric median + categorical mode fallback)
   - duplicate removal
   - datetime conversion
   - type validation
- Business analysis:
   - total revenue, total profit, profit margin
   - revenue by category, region, segment
   - monthly and yearly trends
   - top and worst-performing products
   - most profitable region
   - 3-month moving average
- Output artifacts:
   - outputs/cleaned_data.csv
   - outputs/plots/*.png

### 2) SQL Analytics Layer

- sql/create_sales_db.py builds outputs/sales_analytics.db
- Stores cleaned data in table:
   - sales_cleaned
- Creates reusable views:
   - v_revenue_by_category
   - v_revenue_by_region
   - v_revenue_by_segment
   - v_monthly_trend
   - v_product_performance
- Includes reusable SQL script in sql/queries.sql

### 3) Interactive Dashboard

- Streamlit app at dashboard/app.py
- KPI cards:
   - total revenue
   - total profit
   - profit margin
- Interactive filters:
   - category, region, segment
- Charts:
   - monthly trend with moving average
   - category vs revenue
   - profitable regions
   - correlation heatmap
- Tables:
   - top 10 products
   - worst-performing products

## Quick Start

1. Install dependencies

```bash
py -m pip install -r requirements.txt
```

2. Run Python pipeline (clean + analyze + plots)

```bash
py src/analysis.py
```

3. Build SQLite database

```bash
py sql/create_sales_db.py
```

4. Launch dashboard

```bash
streamlit run dashboard/app.py
```

## Screenshots

### Monthly Revenue Trend
![Monthly Revenue Trend](screenshots/01_monthly_revenue_trend.png)

### Category vs Revenue
![Category vs Revenue](screenshots/02_category_vs_revenue.png)

### Correlation Heatmap
![Correlation Heatmap](screenshots/03_correlation_heatmap.png)

### Sales Distribution by Category
![Sales Distribution by Category](screenshots/04_sales_distribution_by_category.png)

## Portfolio Value

This repo demonstrates the full analytics stack expected in entry-level analyst roles:
- robust data cleaning
- business-focused analysis
- visual storytelling
- SQL modeling and query thinking
- dashboard delivery
- clean project organization for GitHub
