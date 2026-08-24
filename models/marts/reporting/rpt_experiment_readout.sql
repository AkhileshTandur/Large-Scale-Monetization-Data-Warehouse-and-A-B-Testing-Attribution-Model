with variant_metrics as (
    select
        experiment_id,
        variant,
        count(distinct user_id) as assigned_users,
        count(distinct event_date) as observed_days,
        sum(sessions) as sessions,
        sum(video_views) as video_views,
        sum(watch_seconds) as watch_seconds,
        sum(bid_requests) as bid_requests,
        sum(filled_impressions) as filled_impressions,
        sum(clicks) as clicks,
        sum(gross_revenue_usd) as gross_revenue_usd,
        sum(net_revenue_usd) as net_revenue_usd,
        sum(attributed_net_revenue_usd) as attributed_net_revenue_usd
    from {{ ref('fact_experiment_attribution') }}
    group by 1, 2
),

with_rates as (
    select
        *,
        gross_revenue_usd / nullif(assigned_users, 0) as revenue_per_assigned_user,
        watch_seconds / nullif(assigned_users, 0) as watch_seconds_per_assigned_user,
        filled_impressions / nullif(bid_requests, 0) as fill_rate,
        clicks / nullif(filled_impressions, 0) as click_through_rate
    from variant_metrics
),

control as (
    select
        experiment_id,
        revenue_per_assigned_user as control_revenue_per_user,
        watch_seconds_per_assigned_user as control_watch_seconds_per_user
    from with_rates
    where variant = 'control'
)

select
    r.experiment_id,
    r.variant,
    r.assigned_users,
    r.observed_days,
    r.sessions,
    r.video_views,
    r.watch_seconds,
    r.bid_requests,
    r.filled_impressions,
    r.clicks,
    r.gross_revenue_usd,
    r.net_revenue_usd,
    r.attributed_net_revenue_usd,
    r.revenue_per_assigned_user,
    r.watch_seconds_per_assigned_user,
    r.fill_rate,
    r.click_through_rate,
    r.revenue_per_assigned_user - c.control_revenue_per_user as revenue_lift_per_user,
    (r.revenue_per_assigned_user / nullif(c.control_revenue_per_user, 0)) - 1 as revenue_lift_pct,
    r.watch_seconds_per_assigned_user - c.control_watch_seconds_per_user as watch_time_lift_per_user
from with_rates r
join control c using (experiment_id)
