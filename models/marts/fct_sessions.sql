-- One row per website session with funnel flags. Used for the funnel dashboard
-- and as the unit of analysis in analysis/experiment_analysis.py.
select
    session_id,
    any_value(user_id)                                      as user_id,
    any_value(traffic_source)                               as traffic_source,
    any_value(browser)                                      as browser,
    min(event_at)                                           as session_started_at,
    date(min(event_at))                                     as session_date,
    count(*)                                                as events_in_session,
    logical_or(event_type = 'product')                      as viewed_product,
    logical_or(event_type = 'cart')                         as added_to_cart,
    logical_or(event_type = 'purchase')                     as purchased
from {{ ref('stg_events') }}
group by session_id
