-- Adds product cost and margin to every order item and flags items that count as real revenue.
select
    oi.order_item_id,
    oi.order_id,
    oi.user_id,
    oi.product_id,
    oi.item_status,
    oi.ordered_at,
    oi.sale_price,
    p.unit_cost,
    p.category,
    p.brand,
    p.department,
    oi.sale_price - p.unit_cost                                   as item_margin,
    oi.item_status not in ('Cancelled', 'Returned')               as is_revenue_item
from {{ ref('stg_order_items') }} as oi
left join {{ ref('stg_products') }} as p
    on oi.product_id = p.product_id
