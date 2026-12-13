# Release checklist

- Rotate previously exposed credentials and review Git history before making the repository public.
- Review all environment templates, SQL provisioning placeholders, IAM policies and Snowflake grants.
- Confirm Phase 3–7 changes and review the Git diff. Keep backups until acceptance.
- Run local tests, pip check, compilation and dbt parse. Capture a dependency lock from a clean validated environment if needed.
- Compare RAW DDL and CSV headers; inspect monetary precision and reconcile original source amounts. Plan a safe migration if necessary.
- Verify currency and date coverage; plan historical fact backfill/full refresh only after cost and dependency review.
- Validate AI classification, batch embeddings, retrieval model filtering and read-only SQL permissions.
- Recreate Airflow services and MySQL only with the correct existing volume. Verify CDC checkpoint and S3 output; never reset checkpoint blindly.
- Run the DAG and verify task status, audit records, SNS and CloudWatch. Record new evidence in docs/validation.md.
- Review staged changes and secret scan, then commit and push manually. Confirm CI succeeds before publishing.
