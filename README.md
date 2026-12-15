# E-commerce Supply Chain Performance & Improvement

**Python | SQL | SQLite | pandas | Streamlit**

An operational analytics project using the historical [Olist Brazilian E-Commerce Public Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (approximately 100,000 source orders, 2016–2018). The project explores delivery service levels, fulfilment bottlenecks, seller performance and commercial exposure to delays.

## Business questions

1. Which product categories, sellers and regions warrant operational investigation?
2. Which stages of the order-to-delivery process are associated with late deliveries?
3. How do order volumes and delivery performance change over time?
4. What sales value is associated with delays, and what could an improvement scenario mean for avoidable costs?
5. Where reviews are available, how does delivery performance relate to customer satisfaction?

## Results

The revised pipeline analysed 99,441 source orders. Of these, 96,470 delivered orders met the criteria for the delivery analysis.

| KPI | Result |
|---|---:|
| Eligible delivered orders | 96,470 |
| On-time delivery | 93.2% |
| Median lead time | 10.2 days |
| Sales associated with late orders | R$985,924 (7.46% of eligible item sales) |

Sales associated with late orders are not realised losses, refunds or profit. These results supersede the original estimates, which used different order and item counting rules.

## Dashboard preview

### Executive overview

![Streamlit executive overview showing order volume and four headline KPIs](docs/screenshots/executive-overview.jpg)

### Operational performance

![Streamlit operational dashboard comparing the average approval, processing and transit times for late and on-time orders](docs/screenshots/operational-performance.jpg)

Among orders with complete, valid timestamps, average transit time was **27.9 days for late orders versus 8.0 days for on-time orders**. That makes transit a useful place to investigate, but it does not identify what caused the delay. See the [management findings and action plan](reports/findings.md) for the decision framework.

## Methodology

| KPI | Definition |
|---|---|
| On-time delivery | Delivered on or before promised calendar date / eligible delivered orders |
| Lead time | Actual delivery timestamp minus purchase timestamp |
| Delay severity | Calendar days after promised date, averaged among late orders only |
| Delayed sales exposure | Sum of item prices on late orders, not realised loss |
| Seller/category SLA | Distinct orders within each segment; orders may belong to several segments |
| Fulfilment stages | Purchase→approval→carrier handover→customer; complete valid timestamp chains |
| Dispatch proxy | Order-level carrier handover compared with item shipping deadline |
| Monthly demand proxy | Purchased orders by purchase month, all statuses |

Overall metrics use the entire eligible population before segment filters. Segment sales reconcile to the overall sales total. Minimum sample thresholds apply only to ranking displays. P50/P90 lead times complement means. Data quality output records source counts and nulls; the pipeline rejects duplicate keys and invalid item prices.

## Quick start

Python 3.12 recommended. Back up any existing local raw files before pulling this revision, since the old repository tracked them.

```bash
git clone https://github.com/Nat882/supply-chain-analysis.git
cd supply-chain-analysis
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
# Download required CSVs into data/raw/ (see data/README.md).
python -m unittest discover -s tests
python analyse.py
streamlit run dashboard.py
```

Alternatively, open the numbered notebooks in order. The first notebook runs the same pipeline, and later notebooks display the generated outputs.

## Deliverables

- `analyse.py`: ingestion, validation, metrics, segment analysis, stage breakdown and export.
- `sql/metrics.sql`: reusable SQL views for eligible orders and line items.
- `dashboard.py`: interactive executive, operational and commercial views.
- `tests/test_metrics.py`: synthetic regression tests for calendar-day SLA, duplicate order weighting, financial grain and invalid stage timestamps.
- `outputs/processed/`: generated CSV tables and KPI JSON.
- `outputs/charts/`: generated PNG charts.
- `reports/findings.md`: management recommendations framework and limitations.

Optional reviews and customers CSVs unlock satisfaction and destination-route analysis. The dashboard includes a hypothetical financial scenario with explicit assumptions; it is not a measured ROI calculation.

## Retail relevance

The techniques transfer to retail distribution planning, dispatch monitoring, seller or supplier performance reviews, peak-period capacity planning and customer service. They do not measure Harrods' own operations or actual inventory availability. The dataset does not support genuine OTIF or stock optimisation claims.

Data source: Olist (Kaggle), source licence documented as CC BY-NC-SA 4.0. Raw data, the generated database and local environments are excluded from version control.
