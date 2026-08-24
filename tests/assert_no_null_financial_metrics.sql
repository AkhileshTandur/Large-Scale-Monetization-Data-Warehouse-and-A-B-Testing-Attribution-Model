select *
from {{ ref('fact_ad_monetization_funnel') }}
where gross_revenue_usd is null
   or platform_fee_usd is null
   or net_revenue_usd is null
