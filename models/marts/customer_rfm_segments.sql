-- RFM segmentation: each buyer gets a 1-5 score for Recency, Frequency and Monetary value,
-- then a business-friendly segment name.
with buyers as (
    select * from {{ ref('dim_customers') }}
    where is_buyer
),

scored as (
    select
        user_id,
        country,
        acquisition_channel,
        days_since_last_order,
        total_orders,
        lifetime_revenue,
        ntile(5) over (order by days_since_last_order desc)   as recency_score,   -- 5 = bought most recently
        ntile(5) over (order by total_orders asc)             as frequency_score,
        ntile(5) over (order by lifetime_revenue asc)         as monetary_score
    from buyers
)

select
    *,
    case
        when recency_score >= 4 and frequency_score >= 4 and monetary_score >= 4 then 'Champions'
        when recency_score >= 3 and frequency_score >= 3                         then 'Loyal'
        when recency_score >= 4 and frequency_score <= 2                         then 'New / Promising'
        when recency_score <= 2 and (frequency_score >= 4 or monetary_score >= 4) then 'At Risk'
        when recency_score <= 2 and frequency_score <= 2                         then 'Hibernating'
        else 'Needs Attention'
    end as rfm_segment
from scored
