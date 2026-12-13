"""Daily Zomato batch pipeline:
Load RAW, build and test dbt models,
enrich and embed reviews, build AI mart.
"""

import os
import logging

from datetime import datetime, timedelta

from airflow import DAG

from airflow.providers.common.sql.operators.sql import (
    SQLExecuteQueryOperator
)

from airflow.providers.standard.operators.bash import (
    BashOperator
)


DBT = "/opt/airflow/dbt_venv/bin/dbt"

DBT_ARGS = (
    "--project-dir /opt/airflow/dbt/zomato "
    "--profiles-dir /opt/airflow/dbt/zomato"
)


def audit_task(context, status):
    import sys
    try:
        sys.path.insert(0, "/opt/airflow/ai")
        from pipeline_audit import record_audit
        ti = context["task_instance"]
        record_audit(context["run_id"], ti.task_id, status,
                     error_count=1 if status == "FAILED" else 0)
    except Exception:
        logging.exception("Audit write failed")


def audit_success(context):
    audit_task(context, "SUCCESS")


def alert_failure(context):
    ti = context["task_instance"]
    message = f"{ti.dag_id}/{ti.task_id}: {context['run_id']}"
    logging.error("Pipeline failure: %s", message)
    audit_task(context, "FAILED")
    topic_arn = os.getenv("ZOMATO_ALERT_TOPIC_ARN")
    if topic_arn:
        try:
            import boto3
            boto3.client("sns").publish(TopicArn=topic_arn,
                Subject="Zomato pipeline failure", Message=message)
        except Exception:
            logging.exception("SNS notification failed")
    try:
        import boto3
        boto3.client("cloudwatch").put_metric_data(
            Namespace="ZomatoPipeline",
            MetricData=[{"MetricName": "FailedTasks", "Value": 1}])
    except Exception:
        logging.exception("CloudWatch metric failed")


with DAG(

    dag_id="zomato_elt_pipeline",

    start_date=datetime(2024, 1, 1),

    schedule="@daily",

    catchup=False,

    max_active_runs=1,

    default_args={
        "retries": 2,
        "retry_delay": timedelta(minutes=2),
        "execution_timeout": timedelta(hours=1),
        "on_failure_callback": alert_failure,
        "on_success_callback": audit_success,
    },

    template_searchpath=[
        "/opt/airflow/snowflake"
    ],

    tags=[
        "zomato",
        "dbt",
        "snowflake"
    ],

    doc_md=__doc__,

) as dag:

    # Task 1: Load RAW tables from S3

    reload_raw = SQLExecuteQueryOperator(

        task_id="reload_raw",

        conn_id="snowflake_default",

        sql="load_raw_tables.sql",

        split_statements=True,

        autocommit=True,

    )


    # Task 2: Build core dbt models

    dbt_build_core = BashOperator(

        task_id="dbt_build_core",

        bash_command=(
            f"{DBT} build --exclude tag:ai {DBT_ARGS}"
        ),

    )


    # Task 3: AI review enrichment

    enrich_reviews = BashOperator(

        task_id="enrich_reviews",

        bash_command=(
            "python /opt/airflow/ai/enrich_reviews.py"
        ),

    )


    # Task 4: Generate vector embeddings

    embed_reviews = BashOperator(

        task_id="embed_reviews",

        bash_command=(
            "python /opt/airflow/ai/embed_reviews.py"
        ),

    )


    # Task 5: Build AI analytical mart

    dbt_build_ai = BashOperator(

        task_id="dbt_build_ai",

        bash_command=(
            f"{DBT} build --select tag:ai {DBT_ARGS}"
        ),

    )


    # Define task dependencies

    reload_raw >> dbt_build_core

    dbt_build_core >> enrich_reviews >> dbt_build_ai

    dbt_build_core >> embed_reviews