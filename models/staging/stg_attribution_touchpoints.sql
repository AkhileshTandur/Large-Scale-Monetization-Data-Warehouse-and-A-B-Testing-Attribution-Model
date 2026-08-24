select
    touchpoint_id,
    user_id,
    cast(event_date as date) as event_date,
    cast(touchpoint_ts as timestamp) as touchpoint_ts,
    campaign_id,
    channel,
    cast(attribution_weight as decimal(18, 4)) as attribution_weight
from {{ ref('raw_attribution_touchpoints') }}
