select
    transaction_id,
    impression_id,
    user_id,
    cast(event_date as date) as event_date,
    cast(transaction_ts as timestamp) as transaction_ts,
    cast(gross_revenue_usd as decimal(18, 6)) as gross_revenue_usd,
    cast(platform_fee_usd as decimal(18, 6)) as platform_fee_usd,
    cast(net_revenue_usd as decimal(18, 6)) as net_revenue_usd
from {{ ref('raw_revenue_transactions') }}
