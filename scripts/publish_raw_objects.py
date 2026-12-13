import os
import hashlib
import logging
from pathlib import Path

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError
from boto3.s3.transfer import TransferConfig


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger(__name__)

SOURCE_DIR = Path(__file__).resolve().parents[1] / "data_upload"

BUCKET = os.environ["ZOMATO_BUCKET"]
REGION = os.getenv("AWS_DEFAULT_REGION", "ap-south-2")

EXPECTED_DATASETS = {
    "food",
    "menu",
    "order_items",
    "orders",
    "restaurants",
    "reviews",
    "users",
}

client_config = Config(
    region_name=REGION,
    connect_timeout=30,
    read_timeout=300,
    retries={
        "total_max_attempts": 10,
        "mode": "standard",
    },
)

transfer_config = TransferConfig(
    multipart_threshold=64 * 1024 * 1024,
    multipart_chunksize=32 * 1024 * 1024,
    max_concurrency=2,
    use_threads=True,
)

s3 = boto3.client("s3", config=client_config)


def calculate_checksum(path):
    checksum = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(8 * 1024 * 1024), b""
        ):
            checksum.update(chunk)

    return checksum.hexdigest()


def object_exists(key, expected_size, checksum):
    try:
        response = s3.head_object(
            Bucket=BUCKET,
            Key=key,
        )

        return (response["ContentLength"] == expected_size
                and response.get("Metadata", {}).get("sha256") == checksum)

    except ClientError as error:
        code = error.response["Error"]["Code"]

        if code in {"404", "NoSuchKey", "NotFound"}:
            return False

        raise


def main():
    files = sorted(SOURCE_DIR.glob("*/*.csv"))

    datasets = {path.parent.name for path in files}

    if datasets != EXPECTED_DATASETS or len(files) != 7:
        raise RuntimeError(
            f"Invalid dataset collection. Found: {datasets}"
        )

    uploaded = 0
    skipped = 0
    failed = []

    logger.info("Starting Zomato raw data ingestion")

    for path in files:
        dataset = path.parent.name

        try:
            file_size = path.stat().st_size
            checksum = calculate_checksum(path)

            key = f"raw/{dataset}/{checksum}.csv"

            logger.info(
                "Processing %s | %.2f MiB",
                dataset,
                file_size / (1024 * 1024),
            )

            if object_exists(key, file_size, checksum):
                logger.info(
                    "SKIPPED | %s | Already uploaded",
                    dataset,
                )

                skipped += 1
                continue

            s3.upload_file(
                str(path),
                BUCKET,
                key,
                ExtraArgs={
                    "ContentType": "text/csv",
                    "Metadata": {
                        "sha256": checksum,
                        "dataset": dataset,
                    },
                },
                Config=transfer_config,
            )

            if not object_exists(key, file_size, checksum):
                raise RuntimeError(
                    "Uploaded object size or checksum metadata verification failed"
                )

            uploaded += 1

            logger.info("SUCCESS | %s", key)

        except Exception as error:
            failed.append(dataset)

            logger.error(
                "FAILED | %s | %s",
                dataset,
                error,
            )

    logger.info("========== INGESTION SUMMARY ==========")
    logger.info("Total datasets : %s", len(files))
    logger.info("Uploaded       : %s", uploaded)
    logger.info("Skipped        : %s", skipped)
    logger.info("Failed         : %s", len(failed))

    if failed:
        logger.error("Failed datasets: %s", failed)
        raise SystemExit(1)

    logger.info("All datasets are available in S3")


if __name__ == "__main__":
    main()