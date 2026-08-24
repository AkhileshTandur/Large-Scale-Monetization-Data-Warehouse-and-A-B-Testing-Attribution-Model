select
    user_id,
    signup_date,
    country,
    platform,
    acquisition_channel,
    is_creator,
    datediff('day', signup_date, current_date) as account_age_days,
    generated_at
from {{ ref('stg_users') }}
