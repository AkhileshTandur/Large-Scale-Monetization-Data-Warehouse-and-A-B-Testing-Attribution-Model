with variants as (
    select count(distinct variant) as variant_count
    from {{ ref('rpt_experiment_readout') }}
)

select *
from variants
where variant_count <> 3
