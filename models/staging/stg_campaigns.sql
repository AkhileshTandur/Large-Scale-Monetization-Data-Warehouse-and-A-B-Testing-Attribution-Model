select
    cast(campaign_id as varchar) as campaign_id,
    campaign_name,
    channel,
    primary_country,
    cast(daily_budget_usd as decimal(18, 2)) as daily_budget_usd,
    cast(is_active as boolean) as is_active
from {{ ref('raw_campaigns') }}
