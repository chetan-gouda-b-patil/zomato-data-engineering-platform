# Zomato Data Engineering Platform

## Project Overview

An end-to-end data engineering portfolio project designed to process restaurant, customer, order, food, menu and review datasets using a modern cloud-based ELT architecture.

The platform combines batch ingestion, cloud data warehousing, dimensional modelling, workflow orchestration, data quality testing and AI-powered review analytics.

The initial Snowflake RAW layer contains approximately 35.1 million records.

## Architecture

```text
CSV Source Files
       |
Python Validation and Sanitization
       |
AWS S3
       |
Snowflake RAW
       |
dbt STAGING
       |
Snowflake MARTS and SNAPSHOTS
       |
Streamlit Analytics Applications
```

Supporting components:

- Apache Airflow for workflow orchestration.
- Docker for containerized execution.
- AWS SNS and CloudWatch for failure monitoring.
- GitHub Actions for continuous integration.
- OpenRouter for LLM and embedding integration.
- MySQL binary log capture as an experimental CDC extension.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data validation, ingestion and AI integration |
| pandas | Data processing and evaluation |
| AWS S3 | Cloud object storage |
| AWS IAM | Authentication and access management |
| Snowflake | Cloud data warehouse |
| dbt | SQL transformations and data quality |
| Apache Airflow | Workflow orchestration |
| Docker | Containerized environment |
| PostgreSQL | Airflow metadata database |
| MySQL | Experimental CDC source |
| OpenRouter | LLM and embedding API gateway |
| Streamlit | AI-powered applications |
| Amazon SNS | Failure notifications |
| Amazon CloudWatch | Monitoring and alarms |
| GitHub Actions | Continuous integration |

## Source Datasets

| Dataset | Baseline records | Description |
|---|---:|---|
| Restaurants | 148,541 | Restaurant information |
| Users | 100,000 | Customer information |
| Food | 371,561 | Food catalogue |
| Menu | 1,179,936 | Restaurant menu information |
| Orders | 10,000,000 | Order transactions |
| Order Items | 22,998,179 | Individual order items |
| Reviews | 300,000 | Customer reviews |
| Total | 35,098,217 | Total baseline raw records |

## Project Structure

```text
zomato-data-engineering-platform/
├── .github/
│   └── workflows/
│       └── ci.yml
├── ai/
│   ├── common.py
│   ├── enrich_reviews.py
│   ├── embed_reviews.py
│   ├── rag_chat.py
│   ├── text_to_sql.py
│   ├── sql_guard.py
│   ├── pipeline_audit.py
│   └── example.env
├── airflow/
│   ├── dags/
│   │   ├── zomato_elt_pipeline.py
│   │   └── test_failure_alert.py
│   ├── Dockerfile
│   ├── docker-compose.yaml
│   └── example.env
├── cdc/
│   └── example.env
├── docs/
│   ├── screenshots/
│   └── validation.md
├── scripts/
│   ├── cdc_capture.py
│   └── evaluate.py
├── snowflake/
│   ├── load_raw_tables.sql
│   └── create_pipeline_audit.sql
├── tests/
│   └── test_pipeline_contracts.py
├── zomato/
│   ├── macros/
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   ├── snapshots/
│   ├── tests/
│   ├── dbt_project.yml
│   └── profiles.yml
├── .gitignore
├── requirements.txt
└── README.md
```

## Data Ingestion

Python scripts validate the source CSV files before uploading them to AWS S3.

The ingestion process includes:

- CSV structure validation.
- Primary key validation.
- Duplicate detection.
- Data sanitization.
- File hashing.
- Snowflake bulk loading using COPY INTO.
- Load history and error monitoring.

## Snowflake Data Warehouse

The warehouse is organized into five schemas:

| Schema | Purpose |
|---|---|
| RAW | Source data |
| STAGING | Cleaned and standardized data |
| MARTS | Analytical fact and dimension tables |
| SNAPSHOTS | Historical dimension changes |
| AI | Review enrichment and vector embeddings |

## Dimensional Modelling

Dimension tables:

- DIM_CUSTOMER
- DIM_RESTAURANTS
- DIM_FOOD
- DIM_DATE

Fact tables:

- FCT_ORDERS
- FACT_ORDER_ITEMS

Analytical marts:

- MART_DAILY_CITY_REVENUE
- MART_RESTAURANT_PERFORMANCE
- MART_DELIVERY_SLA
- MART_REVIEW_INSIGHTS

The transformation layer includes incremental MERGE models, deduplication, data type standardization and Slowly Changing Dimension Type 2 snapshots.

## Airflow Orchestration

The main DAG is named `zomato_elt_pipeline`.

```text
reload_raw
    |
dbt_build_core
    |
    +---- enrich_reviews ---- dbt_build_ai
    |
    +---- embed_reviews
```

The DAG includes retries, execution timeouts, failure callbacks and task dependencies.

## AI-Powered Review Analytics

### Sentiment Analysis

Customer reviews are classified into positive, negative and neutral sentiment categories.

### Topic Classification

Reviews are classified into food quality, delivery, pricing, service, packaging and other categories.

### Vector Embeddings

Review embeddings are designed to use a 512-dimensional vector representation for semantic similarity search.

### Retrieval-Augmented Generation

The RAG application retrieves relevant customer reviews from Snowflake and generates responses grounded in the retrieved review context.

### Text-to-SQL

The Text-to-SQL application converts natural-language business questions into SQL queries.

A SQL guard and a restricted Snowflake reader role are used to limit unauthorized database operations.

### AI Update Detection

Comment hashes and model identifiers are used to identify reviews requiring reprocessing. MERGE operations are used to update existing enrichment and embedding records.

## Experimental Change Data Capture

The project includes a local MySQL binary log collector designed to capture INSERT, UPDATE and DELETE events.

```text
MySQL
  |
Binary Logs
  |
Python CDC Collector
  |
AWS S3 CDC Landing
```

The collector uses JSONL event files, deterministic filenames and local checkpoint persistence.

CDC remains an experimental extension. Transaction-safe checkpointing, replay validation, Snowpipe integration and downstream Snowflake merging require further implementation and testing.

## Monitoring and Observability

The monitoring design includes:

- Snowflake COPY_HISTORY.
- Pipeline audit records.
- Restricted S3 quarantine storage.
- Airflow failure callbacks.
- AWS SNS email notifications.
- CloudWatch custom metrics and alarms.

Refer to the validation document for verified monitoring results.

## Security and Privacy

- Snowflake key-pair authentication.
- AWS IAM-based access management.
- Restricted Snowflake roles.
- Private environment configuration files.
- Hashed customer email addresses in staging.
- SQL write protection.
- Credentials and private datasets excluded from Git.
- Review data handled according to applicable privacy requirements.

## Prerequisites

- Python virtual environment.
- Git and VS Code.
- Docker Desktop.
- AWS account and configured AWS CLI profile.
- Snowflake account.
- OpenRouter API credentials.
- MySQL instance for optional CDC testing.

## Local Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
```

Create local environment files from the provided examples:

```bash
cp ai/example.env ai/.env
cp airflow/example.env airflow/.env
cp cdc/example.env cdc/.env
```

Configure the required credentials privately.

## AWS and Snowflake Setup

1. Configure AWS IAM permissions and the S3 bucket.
2. Create the Snowflake warehouse, database, schemas and roles.
3. Configure key-pair authentication.
4. Configure the Snowflake storage integration and external stage.
5. Upload the validated source datasets.
6. Execute the Snowflake RAW loading script.

## Execute dbt

```bash
set -a
source ai/.env
set +a

cd zomato
dbt debug --profiles-dir .
dbt build --exclude tag:ai --profiles-dir .
cd ..
```

## Execute AI Pipelines

```bash
python ai/enrich_reviews.py
python ai/embed_reviews.py
```

Build the AI mart:

```bash
cd zomato
dbt build --select tag:ai --profiles-dir .
cd ..
```

## Run Airflow

```bash
cd airflow
docker compose build
docker compose up -d
```

Open the Airflow interface:

http://localhost:8080

Trigger the `zomato_elt_pipeline` DAG after validating the individual components.

## Run Streamlit Applications

RAG chatbot:

```bash
streamlit run ai/rag_chat.py
```

Text-to-SQL:

```bash
streamlit run ai/text_to_sql.py
```

## Testing

```bash
python -m unittest discover -s tests -v
python -m compileall -q ai airflow/dags scripts
```

dbt tests:

```bash
cd zomato
dbt test --profiles-dir .
```

AI evaluation:

```bash
python scripts/evaluate.py
```

The AI evaluation requires private reference labels and exported model predictions.

## Validation Results

The baseline Snowflake RAW loading contains 35,098,217 reported records across seven source tables.

Detailed acceptance tests, actual execution results and supporting evidence are maintained in [docs/validation.md](docs/validation.md).

No unverified accuracy, performance or production-readiness claims are made.

## Limitations

- This is a personal portfolio project.
- Complete end-to-end orchestration requires live validation.
- Automated quarantine and audit instrumentation require further integration.
- CDC is an experimental extension.
- AI evaluation requires independently verified reference labels.
- Cloud services and external APIs may incur charges.

## Cleanup

Stop the local Airflow environment when not in use:

```bash
cd airflow
docker compose down
```

Pause scheduled workloads and suspend unused Snowflake compute resources.

Remove cloud resources only after completing validation and preserving the required evidence.

## Attribution

Based on the Zomato Data Engineering Platform tutorial, with adaptations for local Docker execution, OpenRouter integration, monitoring and experimental CDC capture.