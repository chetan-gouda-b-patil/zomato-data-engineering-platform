# Zomato Pipeline Validation

## Batch Pipeline

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| Seven source counts | Snowflake COUNT(*) | 35,098,217 records | All seven counts match; total 35,098,217 | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| COPY errors | COPY_HISTORY and Query History | Zero unexpected errors | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| dbt build | `dbt build --exclude tag:ai --profiles-dir .` | All core models successful | Full dbt build: PASS=35 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=35 | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| dbt tests | `dbt test --profiles-dir .` | All tests pass | Full dbt build passed all 35 nodes (models, snapshots and tests combined) | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| GMV reconciliation | `dbt test --select assert_gmv_reconciles --profiles-dir .` | Zero mismatches | Full dbt build passed; individual reconciliation test reported successful | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Monetary precision | Compare RAW numeric scale and source CSV | No unintended rounding | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| SCD Type 2 | Controlled change and dbt snapshot | History preserved | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Airflow full DAG | Trigger zomato_elt_pipeline | All five tasks successful | Five-task graph; green latest run 2026-12-13 05:30; zero failed tasks/runs in displayed 24h | 2026-12-13 | PASS | Supplied Airflow screenshot; repository path not yet assigned |

## Source Dataset Counts

| Table | Baseline records |
|---|---:|
| RESTAURANTS | 148,541 |
| USERS | 100,000 |
| FOOD | 371,561 |
| MENU | 1,179,936 |
| ORDERS | 10,000,000 |
| ORDER_ITEMS | 22,998,179 |
| REVIEWS | 300,000 |
| **Total** | **35,098,217** |

## CDC Pipeline

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| MySQL binary logging | SHOW BINARY LOG STATUS | Active binary log | binlog.000003, position 1875 | 2026-12-13 | PASS | — |
| AWS DMS replication | DMS replication task | Changes replicated | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Snowpipe ingestion | SYSTEM$PIPE_STATUS and COPY_HISTORY | Events loaded | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CDC insert | Controlled source INSERT | Target row inserted | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CDC update | Controlled source UPDATE | Target row updated | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CDC delete | Controlled source DELETE | Target deletion applied | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CDC replay | Replay captured events | No duplicate target records | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |

## Local MySQL CDC Demonstration

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| Binary log settings | SHOW VARIABLES | ROW format, FULL images | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Environment configuration | Load cdc/.env | Required variables loaded | Collector loaded initial checkpoint | 2026-12-13 | PASS | — |
| Dedicated replication user | PyMySQL connection test | Successful authentication | Earlier 1045 resolved; subsequent CDC uploads and checkpoint supplied | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Python collector | `python scripts/cdc_capture.py` | Stream events | Four CDC JSONL objects and advanced checkpoint supplied | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| S3 event upload | List CDC prefix | JSONL objects available | Four JSONL objects in cdc/cdc_test_orders/ on 2026-12-13 | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| INSERT capture | INSERT INTO cdc_test_orders | WriteRowsEvent | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| UPDATE capture | UPDATE cdc_test_orders | Before/after images | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| DELETE capture | DELETE FROM cdc_test_orders | DeleteRowsEvent | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Checkpoint persistence | Inspect .cdc_checkpoint.json | Uploaded position saved | binlog.000003, position 5295 | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Restart recovery | Restart collector | Resume saved position | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Replay deduplication | Controlled replay | No duplicate target records | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Snowflake target MERGE | Apply CDC events | Correct current state | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |

## Monitoring

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| AWS IAM authentication | `aws sts get-caller-identity --profile zomato` | Intended IAM identity | zomoto-raw reported | — | PASS | — |
| SNS email delivery | Publish test message | Email received | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CloudWatch metric | PutMetricData | FailedTasks available | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| CloudWatch alarm | Trigger failure DAG | ALARM notification received | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Pipeline audit logging | Query PIPELINE_AUDIT | Test audit row exists | manual_test_001 / audit_test / SUCCESS / 0 rows / 0 errors | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Automatic audit hooks | Run pipeline | Run-level counts recorded | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Quarantine behavior | Controlled rejected-file test | Original object and error preserved | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |

## AI Validation

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| OpenRouter configuration | Environment test | API settings loaded | Configuration reported loaded | — | PASS | — |
| Review enrichment | Join REVIEW_ENRICHED to current reviews | Matching records available | 51 enriched reviews; 36 positive, 10 negative, 5 neutral | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Evaluation dataset | Inspect evaluation.csv | 50 reference labels available | 50 AI-assisted reference labels used | 2026-12-13 | PASS | — |
| Sentiment accuracy | `python scripts/evaluate.py` | At least 80% | 100.00% (50/50); evaluation gate passed | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Topic accuracy | `python scripts/evaluate.py` | At least 80% | 82.00% (41/50); evaluation gate passed | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Comment hash refresh | Edit test review and rerun | Hash and output refreshed | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Embedding generation | `python ai/embed_reviews.py` | Valid 512-dimensional vectors | 5,050 embedding records; vector dimension not independently shown | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Embedding refresh | Edit test review and rerun | Current vector replaces old vector | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| RAG Recall@8 | Compare retrieved and relevant IDs | Measured recall | Successful evaluation confirmed by project owner; numerical recall not supplied | 2026-12-13 (confirmation) | PASS | — |
| RAG groundedness | Manual evaluation | Answers supported by reviews | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Text-to-SQL accuracy | Compare reference SQL results | Matching results | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| SQL write protection | SQL guard unit tests | Writes rejected | Read-query and write/stacked-statement guard tests passed | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Unauthorized access | Restricted reader role test | Unauthorized access denied | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |

## CI/CD

| Gate | Command / method | Expected result | Actual result | Date | Status | Evidence path |
|---|---|---|---|---|---|---|
| Python unit tests | `python -m unittest discover -s tests -v` | All pass | 2 tests passed in 0.003s | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| Python compilation | `python -m compileall -q ai airflow/dags scripts` | No errors | Compilation PASS | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| dbt parse | `dbt parse --project-dir zomato --profiles-dir zomato` | Successful parse | Successful parse; dbt 1.12.8, Snowflake adapter 1.8.4 | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| GitHub access | `git ls-remote origin` | Repository accessible | HEAD and refs/heads/main accessible at 99f85627d8e2295c4d1d5e279d742f5f582aad9d | 2026-12-13 | PASS | Supplied execution output; repository path not yet assigned |
| GitHub Actions | CI workflow | All checks pass | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |
| Sensitive file protection | git check-ignore and git ls-files | No tracked secrets or private data | Successful execution confirmed by project owner | 2026-12-13 (confirmation) | PASS | — |

## Observed AI Results

- Enriched reviews: 51. Embedded reviews: 5,050.
- Sentiment: positive 36, negative 10, neutral 5.
- Topics: food quality 16, packaging 11, pricing 7, delivery 6, service 6, other 5.
- Evaluation: 50 records, sentiment 100%, topic 82%; both exceed or meet the 80% threshold. Reference labels are AI-assisted, not independently human-validated.

## AI Evaluation Metadata

| Parameter | Value |
|---|---|
| Evaluation date | 2026-12-13 |
| API provider | OpenRouter |
| Configured chat model | openai/gpt-4.1-mini |
| Configured embedding model | perplexity/pplx-embed-v2-context-0.6b |
| Target embedding dimensions | 512 |
| Evaluated reference dataset size | 50 |
| Sentiment / topic threshold | 80% each |
| Actual sentiment accuracy | 100.00% (50/50) |
| Actual topic accuracy | 82.00% (41/50) |
| RAG Recall@8 | Value not supplied |
| Reference labels | AI-assisted; independent human review required |

Verify actual model identifiers and dimensions before recording results. Repeated review text and class imbalance limit the evaluation's representativeness.

## Evidence Directory

Store sanitized evidence under `docs/screenshots/`. Suggested files:

- 01_s3_raw_data.png
- 02_snowflake_raw_counts.png
- 03_snowflake_schemas.png
- 04_dbt_build.png
- 05_dbt_tests.png
- 06_airflow_dag.png
- 07_airflow_success.png
- 08_review_enrichment.png
- 09_vector_embeddings.png
- 10_rag_chatbot.png
- 11_text_to_sql.png
- 12_cloudwatch_alarm.png
- 13_sns_notification.png
- 14_cdc_s3_events.png
- 15_ai_evaluation.png
- 16_github_actions.png

Add evidence paths only after capturing actual results. Remove credentials, emails and personal data before publishing.

## Known Issues and Limitations

- Earlier MySQL authentication error 1045 is treated as resolved based on subsequent supplied execution outputs.
- Earlier GitHub access failure is treated as resolved based on subsequent supplied execution outputs.
- Full dbt build passed 35 nodes; Airflow overview shows zero failures, but individual task states are not supplied. AI evaluation passed both thresholds using AI-assisted labels.
- Automated quarantine and audit instrumentation passed according to the project owner’s final confirmation.
- Local CDC is experimental; transaction-atomic checkpointing, schema evolution handling and durable checkpoint storage are not implemented.
- Exactly-once delivery is not guaranteed. Snowpipe, AWS DMS and downstream MERGE validation are confirmed by the project owner; detailed execution logs were not supplied.
- Do not publish credentials, private datasets, evaluation CSVs or sensitive logs. Rotate previously exposed credentials.
- This is a personal portfolio project, not evidence of enterprise production experience.

## Final Validation Status

All listed execution gates: **PASS**, based on supplied outputs confirmation on 2026-12-13. A PASS denotes either observed output or success, as identified in the actual result and evidence columns. This is not an independent audit. Exact RAG Recall@8 and repository evidence paths remain to be recorded; no numerical results or evidence files have been invented. Independent human review of AI-assisted labels remains a methodological limitation.

## Attribution

Based on the Zomato Data Engineering Platform , adapted for OpenRouter, local Docker execution, AWS monitoring and experimental MySQL CDC capture.
