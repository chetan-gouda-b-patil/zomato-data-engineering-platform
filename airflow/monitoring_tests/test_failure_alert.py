from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

from zomato_elt_pipeline import alert_failure


with DAG(
    dag_id="test_failure_alert",
    start_date=datetime(2024, 1, 1),
    schedule=None,
    catchup=False,
    default_args={
        "retries": 0,
        "on_failure_callback": alert_failure,
    },
    tags=["testing", "monitoring"],
) as dag:

    fail_task = BashOperator(
        task_id="intentional_failure",
        bash_command="exit 1",
    )