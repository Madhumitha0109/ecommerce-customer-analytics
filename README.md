# E-commerce Customer Analytics: dbt · BigQuery · Looker Studio · Python

An end-to-end analytics project on Google's public **theLook e-commerce** dataset (an online fashion retailer):
raw data → tested **dbt** models in **BigQuery** → customer segmentation, cohort retention and funnel analysis →
a **Looker Studio** dashboard → statistical **experiment analysis** in Python → AI-drafted retention actions.

> Author: **Madhumitha Ramakrishnan** · M.Sc. Data Science & Analytics, SRH University Heidelberg
> [LinkedIn](https://linkedin.com/in/madhumitha-ramakrishnan-6a5998355) · [Live dashboard](ADD_LOOKER_STUDIO_LINK)

---

## Business questions
1. How much **net revenue and margin** do we make after cancellations and returns, and how is it trending?
2. Which **customer segments** (Champions, Loyal, At Risk, Hibernating…) should CRM target, and with what?
3. How well do we **retain** customers after their first purchase (monthly cohorts)?
4. Which **traffic channels** convert sessions into purchases best?
5. If we run an **A/B test** on the checkout, how many sessions do we need, and is our assignment method sound?

## Architecture
```mermaid
flowchart LR
    A[BigQuery public data<br/>thelook_ecommerce] --> B[dbt staging]
    B --> C[dbt intermediate]
    C --> D[dbt marts]
    D --> E[Looker Studio dashboard]
    D --> F[Python experiment analysis]
    D --> G[LLM-drafted segment actions]
```
Details: [docs/architecture.md](docs/architecture.md)

## Data models
| Model | Grain | What it answers |
|---|---|---|
| `fct_orders` | order | Net revenue, margin, returns, delivery time |
| `dim_customers` | customer | Lifetime revenue, orders, recency, acquisition channel |
| `customer_rfm_segments` | buyer | RFM scores (1–5) and segment name |
| `cohort_retention` | cohort month × months since first order | Retention rate |
| `fct_sessions` | web session | Product view → cart → purchase funnel |

**Data quality:** 24 schema tests + 2 custom tests, run with `dbt build`
(unique/not-null keys, accepted status values, referential integrity, retention between 0–1, net ≤ gross revenue).

## Key findings
<!-- Fill these in from YOUR results after running the project. Use real numbers only. -->
- Net revenue of **$___** after excluding cancelled and returned items; return rate **___%**.
- **___%** of buyers are *Champions* and generate **___%** of revenue; **___%** are *At Risk*.
- Month-1 retention averages **___%**, so most customers buy only once. → Retention is the biggest lever.
- **___** traffic converts best (**___%** of sessions purchase); **___** converts worst.
- To detect a +5% relative uplift in conversion, a test needs **___ sessions per group**.
  The A/A test on real sessions passed the SRM check (p = ___) and showed no false difference (p = ___).

## Dashboard
![Overview](dashboards/overview.png)
Build guide: [dashboards/looker_studio_guide.md](dashboards/looker_studio_guide.md)

## Experiment analysis
`analysis/experiment_analysis.py` runs on the real `fct_sessions` table:
1. **Power analysis**: sessions needed per group for +2%, +5% and +10% uplift
2. **A/A test**: hash-based 50/50 split of real sessions, **sample ratio mismatch** check, two-proportion z-test
3. **Simulated uplift**: injects a known +5% effect to show the test detects it (clearly labelled as simulation)

## How to run
```bash
# 1. Setup
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
gcloud auth application-default login
cp profiles.yml.example ~/.dbt/profiles.yml              # then set your GCP project ID

# 2. Build and test all models (BigQuery sandbox / free tier is enough)
dbt build

# 3. Statistical analysis
python analysis/experiment_analysis.py --project YOUR_GCP_PROJECT_ID

# 4. Optional: AI-drafted segment actions (needs OPENAI_API_KEY in your environment)
python analysis/ai_insights.py --project YOUR_GCP_PROJECT_ID
```

## Tech stack
SQL (BigQuery) · dbt · Python (pandas, SciPy, statsmodels) · Looker Studio · Git · OpenAI API

## What I would add next
- Incremental dbt models and a scheduled run (GitHub Actions)
- Customer lifetime value (CLV) prediction
- Marketing attribution by first-touch vs last-touch traffic source
