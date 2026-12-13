# Zomato Data Engineering Platform

An end-to-end portfolio project for batch ELT, dimensional analytics, review intelligence and a local CDC demonstration.

## Architecture

```mermaid
flowchart LR
    CSV[Source CSV] --> V[Python validation] --> S3[AWS S3] --> RAW[Snowflake RAW] --> STG[dbt staging] --> MART[dbt marts]
    STG --> AI[OpenRouter review enrichment and embeddings] --> MART
    AI --> RAG[Streamlit RAG]
    MART --> SQL[Streamlit text-to-SQL]
    AF[Airflow] --> RAW
    AF --> AI
    AF --> MART
    MYSQL[MySQL binlog] --> CDC[Python CDC collector] --> S3CDC[S3 JSONL]
    AF --> MON[SNS / CloudWatch / audit]
```

## Components

| Layer | Technology |
|---|---|
| Ingestion | Python, AWS S3, Snowflake COPY |
| Transformation | dbt, Snowflake SQL, incremental facts, SCD Type 2 snapshot |
| AI | OpenRouter, review classification, vector search, Streamlit |
| Orchestration | Apache Airflow, Docker Compose |
| CDC | MySQL row binlog, Python collector, S3 JSONL |
| Monitoring | SNS, CloudWatch, Snowflake audit |
| CI | GitHub Actions, unittest, dbt parse |

## Setup and validation

See [setup instructions](docs/setup.md) and [release checklist](docs/release_checklist.md). Historical results are recorded in [validation](docs/validation.md); they are not evidence that subsequent code changes have passed.

## Scope and limitations

- The CDC demonstration captures changes to S3; automatic Snowflake CDC application and transaction-level exactly-once delivery are not established by this repository.
- Generated SQL uses a guard and a Snowflake reader role. The guard is not a complete SQL security parser; review grants and sensitive columns before deployment.
- Revenue aggregation assumes one currency. Historical decimal precision must be checked against source data.
- AI evaluation is sample-based; model quality and retrieval accuracy require independent validation.
- This is a portfolio implementation, not a production-readiness certification. Cloud costs, data privacy, retention, recovery and access controls require deployment-specific review.
