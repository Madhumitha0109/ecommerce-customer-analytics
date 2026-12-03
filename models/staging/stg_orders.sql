select
    order_id,
    user_id,
    status          as order_status,
    num_of_item     as items_in_order,
    created_at      as ordered_at,
    shipped_at,
    delivered_at,
    returned_at
from {{ source('thelook', 'orders') }}
