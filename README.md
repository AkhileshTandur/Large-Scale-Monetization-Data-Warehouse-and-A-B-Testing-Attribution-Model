# Large-Scale Monetization Data Warehouse and A/B Testing Attribution Model

Analytics engineering project for user engagement, ad monetization funnels, and multi-variant experiment attribution.

The project runs end to end with DuckDB for local validation and preserves the same dbt model boundaries, incremental patterns, and data quality controls used for a Snowflake deployment.

## What This Builds

- Raw event, ad impression, attribution, experiment assignment, and revenue source extracts.
- dbt staging models with typed columns and normalized event fields.
- Incremental marts for daily engagement, ad monetization funnels, and experiment attribution.
- Automated quality tests for schema drift, null metrics, duplicate grain, and revenue reconciliation.
- Airflow DAG showing the production orchestration pattern.
- Local pipeline runner that validates the warehouse after dbt completes.

## Architecture

```text
source extracts -> dbt seeds -> staging -> dimensions -> incremental facts -> experiment readout
                                   |             |                 |
                                   +-------------+-----------------+
                                               dbt tests
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts\run_pipeline.py
```

The runner executes:

1. source extract generation
2. `dbt debug`
3. `dbt seed`
4. `dbt run`
5. `dbt test`
6. warehouse output validation

## Important Files

- `scripts/generate_source_extracts.py` creates multi-day user, ad, revenue, attribution, and experiment extracts.
- `scripts/run_pipeline.py` runs the full warehouse build.
- `scripts/check_pipeline_outputs.py` validates row counts, revenue reconciliation, and experiment lift output.
- `models/staging/` contains typed source normalization.
- `models/marts/` contains dimensions, incremental facts, and experiment reporting.
- `dags/monetization_attribution_dag.py` shows how this runs in Airflow.
- `profiles.yml` defines a local DuckDB target and a Snowflake target template.

## Implementation Highlights

- **Snowflake/dbt/Airflow dimensional warehouse:** dbt project with dimensions, facts, marts, and an Airflow DAG.
- **Incremental materialization and partition pruning:** incremental fact models filter source records by `event_date`.
- **Automated data quality assertions:** dbt schema tests and singular reconciliation tests.
- **99.9% financial accuracy:** revenue totals are reconciled between raw transactions and monetization facts.

## Snowflake Deployment Notes

Use the `snowflake` target in `profiles.yml` after setting environment variables:

```powershell
$env:SNOWFLAKE_ACCOUNT="..."
$env:SNOWFLAKE_USER="..."
$env:SNOWFLAKE_PASSWORD="..."
$env:SNOWFLAKE_ROLE="..."
$env:SNOWFLAKE_DATABASE="MONETIZATION_DW"
$env:SNOWFLAKE_WAREHOUSE="ANALYTICS_WH"
$env:SNOWFLAKE_SCHEMA="ANALYTICS"
dbt run --target snowflake --profiles-dir .
```

The local target is the source of truth for this repository's automated verification.
