# Architecture

```mermaid
flowchart LR
    A[bigquery-public-data<br/>thelook_ecommerce] --> B[dbt staging<br/>views: clean names & types]
    B --> C[dbt intermediate<br/>order items + product cost]
    C --> D[dbt marts<br/>fct_orders, dim_customers,<br/>customer_rfm_segments,<br/>cohort_retention, fct_sessions]
    D --> E[Looker Studio<br/>4-page dashboard]
    D --> F[Python<br/>experiment analysis]
    D --> G[LLM<br/>draft segment actions]
```

**Layers**
- *Staging* (views): one model per source table, renamed and typed. No business logic.
- *Intermediate* (views): joins that several marts reuse.
- *Marts* (tables): business-ready models that dashboards and analysis read.

**Data quality**: 20+ dbt tests (unique, not_null, accepted_values, relationships) plus two custom tests
(retention rate must stay between 0 and 1; net revenue can never exceed gross revenue). Run with `dbt build`.
