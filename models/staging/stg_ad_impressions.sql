select
    impression_id,
    user_id,
    cast(event_date as date) as event_date,
    cast(impression_ts as timestamp) as impression_ts,
    campaign_id,
    placement,
    ad_format,
    cast(bid_requests as integer) as bid_requests,
    cast(filled_impressions as integer) as filled_impressions,
    cast(clicks as integer) as clicks,
    cast(estimated_revenue_usd as decimal(18, 6)) as estimated_revenue_usd
from {{ ref('raw_ad_impressions') }}
