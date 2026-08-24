select
    event_id,
    user_id,
    session_id,
    cast(event_ts as timestamp) as event_ts,
    cast(event_date as date) as event_date,
    event_name,
    cast(watch_seconds as integer) as watch_seconds,
    cast(likes as integer) as likes,
    cast(shares as integer) as shares,
    cast(comments as integer) as comments,
    platform
from {{ ref('raw_events') }}
