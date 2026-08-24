{{ config(unique_key='user_date_key') }}

with events as (
    select *
    from {{ ref('stg_events') }}
    {% if is_incremental() %}
        where event_date >= (select coalesce(max(event_date), date '1900-01-01') from {{ this }})
    {% endif %}
),

aggregated as (
    select
        user_id,
        event_date,
        count(distinct session_id) as sessions,
        count(*) as video_views,
        sum(watch_seconds) as watch_seconds,
        sum(likes) as likes,
        sum(shares) as shares,
        sum(comments) as comments
    from events
    group by 1, 2
)

select
    user_id || '_' || cast(event_date as varchar) as user_date_key,
    user_id,
    event_date,
    sessions,
    video_views,
    watch_seconds,
    likes,
    shares,
    comments,
    current_timestamp as modeled_at
from aggregated
