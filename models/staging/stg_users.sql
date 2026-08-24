select
    cast(user_id as varchar) as user_id,
    cast(signup_date as date) as signup_date,
    cast(country as varchar) as country,
    cast(platform as varchar) as platform,
    cast(acquisition_channel as varchar) as acquisition_channel,
    cast(is_creator as boolean) as is_creator,
    cast(generated_at as timestamp) as generated_at
from {{ ref('raw_users') }}
