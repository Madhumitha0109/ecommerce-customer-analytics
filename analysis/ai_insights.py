"""
AI-assisted insight draft (optional).

Pulls the RFM segment summary from BigQuery and asks an LLM to draft retention
actions for each segment. The numbers come only from the query; the LLM writes
the wording, and the analyst reviews every recommendation before it is shared.

Requires: OPENAI_API_KEY in your environment (never commit it, see .gitignore).
Usage:    python analysis/ai_insights.py --project YOUR_GCP_PROJECT_ID
"""

import argparse
import os

from google.cloud import bigquery
from openai import OpenAI

SEGMENT_SQL = """
select
    rfm_segment,
    count(*)                              as customers,
    round(avg(lifetime_revenue), 2)       as avg_lifetime_revenue,
    round(avg(total_orders), 2)           as avg_orders,
    round(avg(days_since_last_order), 0)  as avg_days_since_last_order
from `{project}.{dataset}.customer_rfm_segments`
group by rfm_segment
order by customers desc
"""

PROMPT = """You are a CRM analyst at an online fashion retailer.
Below is a customer segment summary (RFM). For each segment, write:
- one sentence describing who these customers are, using the numbers given
- one concrete retention or marketing action
- one metric to measure whether the action worked
Use only the numbers in the table. Do not invent figures.

{table}
"""


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--dataset", default="ecommerce_analytics_marts")
    ap.add_argument("--model", default="gpt-4o-mini")
    args = ap.parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        raise SystemExit("Set OPENAI_API_KEY first.")

    table = bigquery.Client(project=args.project).query(
        SEGMENT_SQL.format(project=args.project, dataset=args.dataset)
    ).to_dataframe()
    print(table.to_string(index=False))

    reply = OpenAI().chat.completions.create(
        model=args.model,
        messages=[{"role": "user", "content": PROMPT.format(table=table.to_markdown(index=False))}],
        temperature=0.2,
    )
    print("\nDRAFT RECOMMENDATIONS (review before sharing):\n")
    print(reply.choices[0].message.content)


if __name__ == "__main__":
    main()
