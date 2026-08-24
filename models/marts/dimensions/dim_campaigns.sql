select
    campaign_id,
    campaign_name,
    channel,
    primary_country,
    daily_budget_usd,
    is_active
from {{ ref('stg_campaigns') }}
