-- One row per order with net revenue and margin (cancelled and returned items excluded).
with items as (
    select
        order_id,
        count(*)                                                           as item_count,
        sum(sale_price)                                                    as gross_revenue,
        sum(if(is_revenue_item, sale_price, 0))                            as net_revenue,
        sum(if(is_revenue_item, item_margin, 0))                           as net_margin,
        countif(item_status = 'Returned')                                  as returned_items
    from {{ ref('int_order_items_enriched') }}
    group by order_id
)

select
    o.order_id,
    o.user_id,
    o.order_status,
    o.ordered_at,
    date_trunc(date(o.ordered_at), month)                                  as order_month,
    o.delivered_at,
    timestamp_diff(o.delivered_at, o.ordered_at, hour) / 24.0             as days_to_deliver,
    i.item_count,
    i.gross_revenue,
    i.net_revenue,
    i.net_margin,
    i.returned_items,
    o.order_status in ('Complete', 'Shipped', 'Processing')               as is_valid_order
from {{ ref('stg_orders') }} as o
left join items as i
    on o.order_id = i.order_id
