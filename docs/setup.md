# Setup

Use Python 3.11, Git, Docker Compose, AWS credentials with least privilege, a Snowflake account and an OpenRouter key. Run commands from the repository root unless noted.

```bash
python -m venv .venv
source .venv/Scripts/activate  # Windows Git Bash
python -m pip install -r requirements.txt
```

Copy each `example.env` to `.env` in `ai`, `airflow`, `cdc`, and `cdc/mysql`; populate privately. Never commit keys, passwords or datasets. Generate a Snowflake keypair with `scripts/generate_snowflake_keypair.py` and configure the public key in Snowflake. Review SQL placeholders and grants before executing provisioning, storage integration, stage, raw table creation and load scripts. Validate CSV headers and raw schema before loading. Do not rerun provisioning against an existing account without reviewing its effects.

For a fresh MySQL deployment only, create a named Docker volume (`docker volume create zomato_mysql_data`) and set `MYSQL_DATA_VOLUME=zomato_mysql_data`. Existing deployments must use their original volume instead. Configure CDC replication privileges and a valid initial binlog position before starting the collector.

```bash
(cd cdc/mysql && docker compose up -d)
(cd airflow && docker compose up -d --build)
```

Review Airflow initialization requirements and private environment values before startup. Configure `AWS_CONFIG_DIR` to your local AWS configuration directory.

For dbt in Git Bash:

```bash
set -a
source ai/.env
set +a
cd zomato
dbt debug --profiles-dir .
dbt build --exclude tag:ai --profiles-dir .
```

Run AI enrichment and embedding from the root with `python ai/enrich_reviews.py` and `python ai/embed_reviews.py`, then build AI-tagged dbt models. Launch apps with `streamlit run ai/rag_chat.py` or `streamlit run ai/text_to_sql.py`. Start `python scripts/cdc_capture.py` only after verifying the checkpoint and source binlog. These operations may incur cloud costs.

## Final release configuration

Set `ZOMATO_SOURCE_DIR` to the directory containing the source CSV files. Set `AIRFLOW_FERNET_KEY` in the private Airflow environment using `python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"`. Preserve any existing nonempty Fernet key; migrate existing encrypted values deliberately. Set `AWS_CONFIG_DIR` to the actual AWS directory.

Before public deployment, provision separate read-only application identities and restrict grants to approved non-PII views. Existing shared service credentials are suitable only for a trusted local demonstration. Do not expose either Streamlit app publicly until this is done. Replace SQL provisioning placeholders privately. Existing raw precision and historical AI model consistency require live validation. Generate a dependency lock in a clean validated environment; do not assume a local pip freeze is portable.
