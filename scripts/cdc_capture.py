"""Capture MySQL row changes and upload them to AWS S3."""

import os
import json
import hashlib

from pathlib import Path

import boto3

from dotenv import load_dotenv

from pymysqlreplication import BinLogStreamReader

from pymysqlreplication.row_event import (
    WriteRowsEvent,
    UpdateRowsEvent,
    DeleteRowsEvent,
)


ROOT = Path(__file__).resolve().parents[1]

load_dotenv(ROOT / "cdc" / ".env")

STATE = ROOT / ".cdc_checkpoint.json"


def main():

    saved = (
        json.loads(STATE.read_text())
        if STATE.exists()
        else {}
    )

    if not STATE.exists():
        saved = {
            "log_file": os.environ["MYSQL_BINLOG_FILE"],
            "log_pos": int(
                os.environ["MYSQL_BINLOG_POS"]
            ),
        }

    if not isinstance(saved, dict) or not isinstance(saved.get("log_file"), str) or not saved["log_file"] or type(saved.get("log_pos")) is not int or saved["log_pos"] < 4:
        raise ValueError("Invalid CDC checkpoint; investigate before restarting")

    session = boto3.Session(
        profile_name=os.environ["AWS_PROFILE"],
        region_name=os.getenv(
            "AWS_DEFAULT_REGION",
            "ap-south-2"
        ),
    )

    s3 = session.client("s3")

    bucket = os.environ["ZOMATO_BUCKET"]

    stream = BinLogStreamReader(
        connection_settings={
            "host": os.getenv(
                "MYSQL_HOST",
                "127.0.0.1"
            ),
            "port": int(
                os.getenv("MYSQL_PORT", "3307")
            ),
            "user": os.environ["MYSQL_CDC_USER"],
            "passwd": os.environ[
                "MYSQL_CDC_PASSWORD"
            ],
        },
        server_id=2001,
        blocking=True,
        resume_stream=True,
        only_schemas=["zomato_source"],
        only_tables=["cdc_test_orders"],
        only_events=[
            WriteRowsEvent,
            UpdateRowsEvent,
            DeleteRowsEvent,
        ],
        **saved,
    )

    print("CDC collector started", flush=True)

    print(
        "Starting checkpoint:",
        saved,
        flush=True
    )

    try:

        for event in stream:

            rows = []

            for i, row in enumerate(event.rows):

                record = {
                    "schema": event.schema,
                    "table": event.table,
                    "operation": type(event).__name__,
                    "file": stream.log_file,
                    "position": stream.log_pos,
                    "row_index": i,
                    "data": row,
                }

                rows.append(
                    json.dumps(record, default=str)
                )

            if not rows:
                continue

            payload = (
                "\n".join(rows) + "\n"
            ).encode("utf-8")

            file_hash = hashlib.sha256(
                payload
            ).hexdigest()

            key = (
                f"cdc/{event.table}/"
                f"{file_hash}.jsonl"
            )

            s3.put_object(
                Bucket=bucket,
                Key=key,
                Body=payload,
                ContentType="application/x-ndjson",
            )

            checkpoint = {
                "log_file": stream.log_file,
                "log_pos": stream.log_pos,
            }

            # Flush checkpoint to disk only after successful S3 upload.
            tmp = STATE.with_suffix(".tmp")
            with tmp.open("w", encoding="utf-8") as handle:
                json.dump(checkpoint, handle)
                handle.flush()
                os.fsync(handle.fileno())
            tmp.replace(STATE)

            print(
                f"{type(event).__name__} | "
                f"{event.table} | "
                f"Rows: {len(rows)} | "
                f"Position: {stream.log_pos}",
                flush=True
            )

            print(
                f"Uploaded: s3://{bucket}/{key}",
                flush=True
            )

    except KeyboardInterrupt:

        print("\nCDC collector stopped.")

    finally:

        stream.close()


if __name__ == "__main__":
    main()