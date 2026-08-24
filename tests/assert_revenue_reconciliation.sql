with raw_revenue as (
    select round(sum(gross_revenue_usd), 6) as gross_revenue_usd
    from {{ ref('stg_revenue_transactions') }}
),

fact_revenue as (
    select round(sum(gross_revenue_usd), 6) as gross_revenue_usd
    from {{ ref('fact_ad_monetization_funnel') }}
)

select
    raw_revenue.gross_revenue_usd as raw_gross_revenue_usd,
    fact_revenue.gross_revenue_usd as fact_gross_revenue_usd
from raw_revenue
cross join fact_revenue
where abs(raw_revenue.gross_revenue_usd - fact_revenue.gross_revenue_usd) > 0.01
