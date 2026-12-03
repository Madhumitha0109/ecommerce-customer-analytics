-- One row per customer with lifetime value metrics. Recency is measured against the
-- latest order date in the data, so results stay stable however often the source refreshes.
with valid_orders as (
    select * from {{ ref('fct_orders') }}
    where is_valid_order
),

reference_date as (
    select max(date(ordered_at)) as as_of_date from valid_orders
),

customer_orders as (
    select
        user_id,
        min(ordered_at)                      as first_order_at,
        max(ordered_at)                      as last_order_at,
        count(*)                             as total_orders,
        sum(net_revenue)                     as lifetime_revenue,
        sum(net_margin)                      as lifetime_margin,
        avg(net_revenue)                     as avg_order_value
    from valid_orders
    group by user_id
)

select
    u.user_id,
    u.age,
    u.gender,
    u.country,
    u.acquisition_channel,
    u.signed_up_at,
    co.first_order_at,
    co.last_order_at,
    coalesce(co.total_orders, 0)                                          as total_orders,
    coalesce(co.lifetime_revenue, 0)                                      as lifetime_revenue,
    coalesce(co.lifetime_margin, 0)                                       as lifetime_margin,
    co.avg_order_value,
    date_diff(r.as_of_date, date(co.last_order_at), day)                  as days_since_last_order,
    co.total_orders is not null                                           as is_buyer
from {{ ref('stg_users') }} as u
cross join reference_date as r
left join customer_orders as co
    on u.user_id = co.user_id
