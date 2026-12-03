# Looker Studio dashboard: build guide

Looker Studio is free and connects directly to BigQuery.
Go to lookerstudio.google.com → Create → Report → BigQuery → your project → `ecommerce_analytics_marts`.

## Page 1: Business overview  (source: `fct_orders`, filter `is_valid_order = true`)
- Scorecards: **Net revenue** (SUM net_revenue), **Orders** (COUNT order_id), **AOV** (net revenue / orders), **Margin %** (SUM net_margin / SUM net_revenue)
- Time series: net revenue by `order_month`
- Bar: return rate by month (SUM returned_items / SUM item_count)
- Controls: date range on `ordered_at`

## Page 2: Customer segments  (source: `customer_rfm_segments`)
- Bar: customers per `rfm_segment`
- Table: segment | customers | avg lifetime_revenue | avg total_orders | avg days_since_last_order
- Controls: `country`, `acquisition_channel`

## Page 3: Cohort retention  (source: `cohort_retention`)
- Pivot table: rows `cohort_month`, columns `months_since_first_order` (0–12), metric AVG `retention_rate`
- Add a heatmap colour scale (Style → Conditional formatting → colour scale)

## Page 4: Funnel by channel  (source: `fct_sessions`)
- Calculated fields:
  - `product_view_rate` = SUM(CAST(viewed_product AS NUMBER)) / COUNT(session_id)
  - `cart_rate` = SUM(CAST(added_to_cart AS NUMBER)) / COUNT(session_id)
  - `conversion_rate` = SUM(CAST(purchased AS NUMBER)) / COUNT(session_id)
- Table: `traffic_source` × the three rates
- Controls: `browser`, date range on `session_date`

## Publish
Share → Manage access → "Anyone with the link can view" → copy the link into the README and your LinkedIn Featured section.
Take a screenshot of each page and save it in `dashboards/` (e.g. `overview.png`) for the README.
