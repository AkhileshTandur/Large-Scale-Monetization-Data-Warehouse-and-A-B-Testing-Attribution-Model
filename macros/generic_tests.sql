{% test non_negative(model, column_name) %}
select *
from {{ model }}
where {{ column_name }} < 0
{% endtest %}

{% test at_least_one_row(model) %}
select 1
where not exists (select 1 from {{ model }})
{% endtest %}
