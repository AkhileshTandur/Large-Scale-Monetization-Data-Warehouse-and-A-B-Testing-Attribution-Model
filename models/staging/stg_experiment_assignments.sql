select
    experiment_id,
    user_id,
    variant,
    cast(assigned_at as timestamp) as assigned_at,
    cast(assignment_date as date) as assignment_date
from {{ ref('raw_experiment_assignments') }}
