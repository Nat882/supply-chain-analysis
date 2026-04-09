# Supply Chain Delay Analyser

**End-to-end Python & SQL analysis of delivery delays and revenue at risk across 100,000 Brazilian e-commerce orders.**

---

## Project Overview

Delivery delays are one of the most damaging operational problems in e-commerce — they erode customer trust, increase refund rates, and tie up revenue in unfulfilled promises. This project analyses real order data from Olist, a Brazilian marketplace platform, to identify which product categories and seller regions are driving the most delays, and quantifies the financial impact.

The analysis answers three business questions:
1. Which product categories have the highest delivery delay rates?
2. Which seller states have the slowest lead times and worst delay severity?
3. How much revenue is at risk from delayed orders — by category and by state?

---

## Key Findings

> **R$1.11M out of R$12.7M total revenue (8.8%) is associated with delayed orders across the dataset.**

| # | Finding |
|---|---------|
| 1 | The **audio** and **fashion/underwear/beach** categories have delay rates of ~13% — nearly **double** the dataset average of 7.8% |
| 2 | **CE and MA seller states** are the worst performers on both lead time (17–18 days vs. 13.6 day average) and delay severity (1.7–1.8 days over estimate) |
| 3 | **MA state** has 22.7% of its revenue at risk from delays — more than double any other state |
| 4 | The **auto** category carries the highest revenue-at-risk rate at 13.4% — significant given higher average order values |
| 5 | **SP (São Paulo)** accounts for the largest absolute revenue at risk (R$800k+) due to its dominant order volume, despite a 9.6% risk rate that is close to the national average |

---

## Charts

### Delay Rate by Product Category
![Delay rate by category](outputs/charts/delay_rate_by_category.png)

### Supply Chain Performance by Seller State
![Lead time by state](outputs/charts/lead_time_by_state.png)

### Cost-at-Risk Analysis
![Cost at risk by category](outputs/charts/cost_at_risk_by_category.png)
![Cost at risk by state](outputs/charts/cost_at_risk_by_state.png)

---

## Dataset

**Source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) — Kaggle

| Table | Rows | Description |
|-------|------|-------------|
| orders | 99,441 | Core order records with status and timestamps |
| order_items | 112,650 | Line items per order with price and seller |
| sellers | 3,095 | Seller location by state |
| products | 32,951 | Product metadata and category |
| categories | 71 | Portuguese to English category translation |

**Coverage:** September 2016 – October 2018 | **Delivered orders only** used for delay analysis

---

## Tech Stack

| Tool | Usage |
|------|-------|
| Python 3.12 | Core analysis language |
| pandas | Data loading, cleaning, transformation |
| SQLite | Local relational database for querying |
| matplotlib | Chart creation and formatting |
| seaborn | Statistical visualisations |
| Jupyter Notebooks | Interactive analysis environment |
| VS Code | Development environment |

---

## Project Structure

```
supply-chain-analysis/
│
├── data/
│   ├── raw/              ← Original unmodified CSVs (not committed)
│   └── processed/        ← Cleaned outputs
│
├── notebooks/
│   ├── 01_setup.ipynb            ← Load CSVs into SQLite database
│   ├── 02_lead_time.ipynb        ← Lead time & delay analysis by state
│   ├── 03_visualisations.ipynb   ← Delay rate by category
│   └── 04_cost_at_risk.ipynb     ← Revenue at risk analysis
│
├── sql/
│   ├── lead_time_by_state.sql
│   ├── delay_rate_by_category.sql
│   └── cost_at_risk.sql
│
├── outputs/
│   └── charts/           ← Saved PNG visualisations
│
├── findings.md           ← Full written findings and recommendations
├── requirements.txt      ← Python dependencies
└── README.md
```

---

## Methodology

**Defining a delay:** An order is classified as delayed when `order_delivered_customer_date > order_estimated_delivery_date`. Only orders with a `delivered` status and non-null delivery dates are included.

**Lead time:** Calculated as the number of days between `order_purchase_timestamp` and `order_delivered_customer_date` using SQLite's `julianday()` function.

**Revenue at risk:** The sum of `order_items.price` for all delayed orders in a given segment (category or state). Expressed both as an absolute R$ figure and as a percentage of total segment revenue.

**Minimum thresholds:** Categories with fewer than 100 orders and states with fewer than 50 orders are excluded to avoid misleading percentages from small samples.

---

## How to Reproduce

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/supply-chain-analysis.git
cd supply-chain-analysis

# 2. Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download the Olist dataset from Kaggle and place CSVs in data/raw/

# 5. Run notebooks in order
#    01_setup.ipynb → builds the SQLite database
#    02, 03, 04    → analysis and charts
```

---

## About

Built as a portfolio project to demonstrate end-to-end data analytics skills — from raw data ingestion through SQL querying, Python analysis, and business insight generation.

**Skills demonstrated:** Python · pandas · SQL · SQLite · matplotlib · seaborn · data cleaning · exploratory data analysis · business intelligence

---

*Data source: Olist Brazilian E-Commerce Dataset, licensed under CC BY-NC-SA 4.0*
