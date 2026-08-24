{{ config(unique_key='experiment_user_date_key') }}

with assignments as (
    select *
    from {{ ref('stg_experiment_assignments') }}
),

engagement as (
    select *
    from {{ ref('fact_user_daily_engagement') }}
    {% if is_incremental() %}
        where event_date >= (select coalesce(max(event_date), date '1900-01-01') from {{ this }})
    {% endif %}
),

monetization as (
    select
        user_id,
        event_date,
        sum(bid_requests) as bid_requests,
        sum(filled_impressions) as filled_impressions,
        sum(clicks) as clicks,
        sum(gross_revenue_usd) as gross_revenue_usd,
        sum(net_revenue_usd) as net_revenue_usd
    from {{ ref('fact_ad_monetization_funnel') }}
    group by 1, 2
),

touchpoints as (
    select
        user_id,
        event_date,
        sum(attribution_weight) as attribution_weight
    from {{ ref('stg_attribution_touchpoints') }}
    group by 1, 2
)

select
    a.experiment_id || '_' || a.user_id || '_' || cast(e.event_date as varchar) as experiment_user_date_key,
    a.experiment_id,
    a.variant,
    a.user_id,
    e.event_date,
    e.sessions,
    e.video_views,
    e.watch_seconds,
    coalesce(m.bid_requests, 0) as bid_requests,
    coalesce(m.filled_impressions, 0) as filled_impressions,
    coalesce(m.clicks, 0) as clicks,
    coalesce(m.gross_revenue_usd, 0) as gross_revenue_usd,
    coalesce(m.net_revenue_usd, 0) as net_revenue_usd,
    coalesce(t.attribution_weight, 0) as attribution_weight,
    coalesce(m.net_revenue_usd, 0) * coalesce(t.attribution_weight, 0) as attributed_net_revenue_usd,
    current_timestamp as modeled_at
from assignments a
join engagement e
    on a.user_id = e.user_id
    and e.event_date >= a.assignment_date
left join monetization m
    on e.user_id = m.user_id
    and e.event_date = m.event_date
left join touchpoints t
    on e.user_id = t.user_id
    and e.event_date = t.event_date
