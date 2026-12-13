FROM apache/airflow:3.0.3

# Pin Airflow while adding packages so pip
# cannot silently upgrade it.
RUN pip install --no-cache-dir "apache-airflow==${AIRFLOW_VERSION}" \
    apache-airflow-providers-snowflake \
    apache-airflow-providers-fab \
    openai python-dotenv

# dbt gets its own venv so its dependencies
# never clash with Airflow's.
RUN python -m venv /opt/airflow/dbt_venv && \
    /opt/airflow/dbt_venv/bin/pip install --no-cache-dir "dbt-snowflake==1.8.*"