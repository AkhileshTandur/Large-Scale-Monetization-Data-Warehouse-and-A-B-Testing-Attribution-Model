from __future__ import annotations

from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator


PROJECT_DIR = "/opt/airflow/dags/repo"

default_args = {
    "owner": "analytics-engineering",
    "depends_on_past": False,
    "retries": 2,
    "retry_delay": timedelta(minutes=10),
}

with DAG(
    dag_id="monetization_attribution_daily",
    default_args=default_args,
    description="Build monetization data warehouse and experiment attribution marts.",
    schedule="0 6 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    max_active_runs=1,
    tags=["monetization", "experimentation", "dbt"],
) as dag:
    generate_extracts = BashOperator(
        task_id="generate_source_extracts",
        bash_command=f"cd {PROJECT_DIR} && python scripts/generate_source_extracts.py --days 21 --users 1200",
    )

    dbt_seed = BashOperator(
        task_id="dbt_seed_raw_extracts",
        bash_command=f"cd {PROJECT_DIR} && dbt seed --profiles-dir . --target snowflake",
    )

    dbt_build_marts = BashOperator(
        task_id="dbt_run_incremental_marts",
        bash_command=f"cd {PROJECT_DIR} && dbt run --profiles-dir . --target snowflake",
    )

    dbt_quality_gate = BashOperator(
        task_id="dbt_quality_gate",
        bash_command=f"cd {PROJECT_DIR} && dbt test --profiles-dir . --target snowflake",
    )

    publish_validation = BashOperator(
        task_id="publish_validation_summary",
        bash_command=f"cd {PROJECT_DIR} && python scripts/check_pipeline_outputs.py",
    )

    generate_extracts >> dbt_seed >> dbt_build_marts >> dbt_quality_gate >> publish_validation
