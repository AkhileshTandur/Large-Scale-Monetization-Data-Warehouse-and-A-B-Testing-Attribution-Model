{{ config(unique_key='funnel_key') }}

with impressions as (
    select *
    from {{ ref('stg_ad_impressions') }}
    {% if is_incremental() %}
        where event_date >= (select coalesce(max(event_date), date '1900-01-01') from {{ this }})
    {% endif %}
),

revenue as (
    select
        impression_id,
        sum(gross_revenue_usd) as gross_revenue_usd,
        sum(platform_fee_usd) as platform_fee_usd,
        sum(net_revenue_usd) as net_revenue_usd
    from {{ ref('stg_revenue_transactions') }}
    group by 1
),

joined as (
    select
        i.event_date,
        i.user_id,
        i.campaign_id,
        i.placement,
        i.ad_format,
        sum(i.bid_requests) as bid_requests,
        sum(i.filled_impressions) as filled_impressions,
        sum(i.clicks) as clicks,
        sum(coalesce(r.gross_revenue_usd, 0)) as gross_revenue_usd,
        sum(coalesce(r.platform_fee_usd, 0)) as platform_fee_usd,
        sum(coalesce(r.net_revenue_usd, 0)) as net_revenue_usd
    from impressions i
    left join revenue r using (impression_id)
    group by 1, 2, 3, 4, 5
)

select
    user_id || '_' || campaign_id || '_' || cast(event_date as varchar) || '_' || placement || '_' || ad_format as funnel_key,
    event_date,
    user_id,
    campaign_id,
    placement,
    ad_format,
    bid_requests,
    filled_impressions,
    clicks,
    gross_revenue_usd,
    platform_fee_usd,
    net_revenue_usd,
    case when bid_requests = 0 then 0 else filled_impressions::double / bid_requests end as fill_rate,
    case when filled_impressions = 0 then 0 else clicks::double / filled_impressions end as click_through_rate,
    case when filled_impressions = 0 then 0 else gross_revenue_usd * 1000 / filled_impressions end as ecpm,
    current_timestamp as modeled_at
from joined
