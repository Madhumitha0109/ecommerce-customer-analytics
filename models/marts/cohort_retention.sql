-- Monthly cohort retention: of the customers who first bought in month X,
-- what share bought again N months later?
with orders as (
    select user_id, order_month
    from {{ ref('fct_orders') }}
    where is_valid_order
),

first_month as (
    select user_id, min(order_month) as cohort_month
    from orders
    group by user_id
),

activity as (
    select distinct
        f.cohort_month,
        o.user_id,
        date_diff(o.order_month, f.cohort_month, month) as months_since_first_order
    from orders as o
    join first_month as f using (user_id)
),

cohort_size as (
    select cohort_month, count(*) as cohort_customers
    from first_month
    group by cohort_month
)

select
    a.cohort_month,
    a.months_since_first_order,
    c.cohort_customers,
    count(distinct a.user_id)                                         as active_customers,
    safe_divide(count(distinct a.user_id), c.cohort_customers)        as retention_rate
from activity as a
join cohort_size as c using (cohort_month)
group by a.cohort_month, a.months_since_first_order, c.cohort_customers
