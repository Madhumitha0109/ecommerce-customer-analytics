# E-commerce Customer Analytics: dbt · BigQuery · Looker Studio · Python

An end-to-end analytics project on Google's public **theLook e-commerce** dataset (an online fashion retailer):
raw data → tested **dbt** models in **BigQuery** → customer segmentation, cohort retention and funnel analysis →
a **Looker Studio** dashboard → statistical **experiment analysis** in Python → AI-drafted retention actions.

> Author: **Madhumitha Ramakrishnan** · M.Sc. Data Science & Analytics, SRH University Heidelberg
> [LinkedIn](https://linkedin.com/in/madhumitha-ramakrishnan-6a5998355) · [GitHub](https://github.com/Madhumitha0109)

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

**Data quality:** 24 schema tests + 2 custom tests, all passing with `dbt build`
(unique/not-null keys, accepted status values, referential integrity, retention between 0–1, net ≤ gross revenue).

## Key findings
*Results as of 3 Dec 2026. Google refreshes the source data daily, so numbers shift slightly over time.*

**Customer segments (RFM): 66,048 buyers, $8.08M net revenue**

| Segment | Customers | % of buyers | % of revenue |
|---|---:|---:|---:|
| At Risk | 12,952 | 19.6% | **28.1%** |
| Champions | 8,149 | 12.3% | **26.0%** |
| Loyal | 17,191 | 26.0% | 23.3% |
| New / Promising | 9,167 | 13.9% | 9.8% |
| Needs Attention | 9,592 | 14.5% | 7.8% |
| Hibernating | 8,997 | 13.6% | 5.0% |

- **At Risk is the largest revenue segment**: former high-value customers who stopped buying hold 28.1% of revenue. A win-back campaign is the biggest single opportunity.
- **Champions** are 12.3% of buyers but bring in 26.0% of revenue.
- At Risk, Champions and Loyal together are 57.9% of buyers and **77.4% of revenue**.

**Retention: most customers buy only once**
- Only **3.2%** of customers order again one month after their first purchase, **2.2%** after three months and **1.8%** after six.
- Retention, not acquisition, is the main growth lever.

**Funnel by traffic channel: 680,905 sessions**
- Session conversion is almost identical across channels (26.1% Organic to 26.7% YouTube, a gap under 0.6 percentage points).
- **Email** brings 45% of all sessions, so it is the most important channel by volume.

**Experiment readiness (A/B testing)**
- Baseline session conversion: **26.6%**.
- Detecting a **+5%** relative uplift needs **17,626 sessions per group**; +2% needs 109,153.
- **A/A test on real sessions** passed: balanced split (SRM p = 0.65) and no false difference (p = 0.92, lift +0.04%).
- A simulated +5% uplift was detected (measured +5.05%, p < 0.001), confirming the test pipeline works.

## Data lineage (dbt docs)
![dbt lineage graph](dashboards/lineage.png)

## Dashboard
Looker Studio build guide: [dashboards/looker_studio_guide.md](dashboards/looker_studio_guide.md)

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
