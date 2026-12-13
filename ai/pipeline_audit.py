"""Record pipeline execution details in Snowflake."""

from common import get_connection


def record_audit(
    run_id,
    task,
    status,
    row_count=None,
    error_count=None
):
    conn = get_connection(schema="RAW")

    try:
        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                INSERT INTO ZOMATO.RAW.PIPELINE_AUDIT (
                    RUN_ID,
                    TASK,
                    STATUS,
                    ROW_COUNT,
                    ERROR_COUNT
                )
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    run_id,
                    task,
                    status,
                    row_count,
                    error_count
                )
            )

            conn.commit()

        finally:
            cursor.close()

    finally:
        conn.close()