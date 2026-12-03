-- Net revenue can never exceed gross revenue.
select *
from {{ ref('fct_orders') }}
where net_revenue > gross_revenue + 0.01
