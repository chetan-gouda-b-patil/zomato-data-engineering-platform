
import os
import sqlite3
import json
import tempfile
import csv
import re
from pathlib import Path


SOURCE = Path(os.getenv("ZOMATO_SOURCE_DIR", str(Path.home() / "Downloads")))
OUT = Path(__file__).resolve().parents[1] / "data_upload"

SCHEMAS = {
    "restaurants": (
        "id name city rating rating_count cost cuisine lic_no"
    ),
    "users": (
        "user_id name email age gender marital_status "
        "occupation monthly_income education family_size"
    ),
    "food": (
        "f_id item veg_or_non_veg"
    ),
    "menu": (
        "menu_id r_id f_id cuisine price"
    ),
    "orders": (
        "order_id order_timestamp order_date user_id r_id "
        "restaurant_city cuisine items_count sales_qty "
        "subtotal discount delivery_fee gst sales_amount "
        "currency payment_method order_status customer_rating "
        "delivery_time_min"
    ),
    "order_items": (
        "order_item_id order_id r_id f_id price quantity line_amount"
    ),
    "reviews": (
        "review_id order_id user_id restaurant_id rating "
        "comment review_date"
    ),
}

PRIMARY_KEYS = {
    "restaurants": ("id",),
    "users": ("user_id",),
    "food": ("f_id",),
    "menu": ("menu_id", "f_id"),
    "orders": ("order_id",),
    "order_items": ("order_item_id",),
    "reviews": ("review_id",),
}

ALIASES = {
    "educational_qualifications": "education"
}


def normalize(name):
    name = re.sub(
        r"[^a-z0-9]+",
        "_",
        name.strip().lower()
    ).strip("_")

    return ALIASES.get(name, name)


def main():
    if not SOURCE.is_dir():
        raise FileNotFoundError(
            f"Source directory not found: {SOURCE}"
        )

    print("=" * 70)
    print("ZOMATO SOURCE DATA VALIDATION")
    print("=" * 70)
    print(f"Source directory: {SOURCE}")
    print(f"Output directory: {OUT}")
    print("-" * 70)

    csv_files = [
        path for path in SOURCE.rglob("*")
        if path.is_file() and path.suffix.lower() == ".csv"
    ]

    total_records = 0

    for table, fields in SCHEMAS.items():

        names = {f"{table}.csv"}

        if table == "restaurants":
            names.add("restaurant.csv")

        paths = [
            path for path in csv_files
            if path.name.lower() in names
        ]

        if len(paths) != 1:
            raise ValueError(
                f"{table}: expected one CSV, found {paths}"
            )

        cols = fields.split()
        key_columns = PRIMARY_KEYS[table]

        target = OUT / table / f"{table}.csv"
        target.parent.mkdir(parents=True, exist_ok=True)

        tmp = target.with_suffix(".tmp")

        count = 0
        key_db = tempfile.TemporaryDirectory()
        seen = sqlite3.connect(str(Path(key_db.name) / "keys.sqlite"))
        seen.execute("CREATE TABLE keys (pk TEXT PRIMARY KEY) WITHOUT ROWID")

        try:
            with paths[0].open(
                encoding="utf-8-sig",
                newline=""
            ) as src:

                reader = csv.DictReader(src)

                if not reader.fieldnames:
                    raise ValueError(
                        f"{table}: CSV header is missing"
                    )

                mapping = {}

                for column in reader.fieldnames:
                    normalized = normalize(column)

                    if not normalized:
                        continue

                    if normalized in mapping:
                        raise ValueError(
                            f"{table}: duplicate column {normalized}"
                        )

                    mapping[normalized] = column

                missing = set(cols) - mapping.keys()

                if missing:
                    raise ValueError(
                        f"{table}: missing columns {sorted(missing)}"
                    )

                with tmp.open(
                    "w",
                    encoding="utf-8",
                    newline=""
                ) as dst:

                    writer = csv.writer(dst)
                    writer.writerow(cols)

                    for row in reader:

                        if None in row or any(
                            row[mapping[k]] is None
                            for k in cols
                        ):
                            raise ValueError(
                                f"{table}: malformed row "
                                f"{reader.line_num}"
                            )

                        pk = tuple(
                            row[mapping[column]].strip()
                            for column in key_columns
                        )

                        if any(not value for value in pk):
                            raise ValueError(
                                f"{table}: missing primary key "
                                f"at row {reader.line_num}"
                            )

                        if seen.execute("INSERT OR IGNORE INTO keys VALUES (?)", (json.dumps(pk),)).rowcount == 0:
                            raise ValueError(
                                f"{table}: duplicate primary key "
                                f"{pk} at row {reader.line_num}"
                            )


                        values = [
                            row[mapping[column]].strip()
                            if column in key_columns
                            else row[mapping[column]]
                            for column in cols
                        ]

                        writer.writerow(values)
                        count += 1

            if count == 0:
                raise ValueError(
                    f"{table}: CSV contains no data records"
                )

            tmp.replace(target)

        except Exception:
            tmp.unlink(missing_ok=True)
            raise

        finally:
            seen.close()
            key_db.cleanup()

        total_records += count

        print(
            f"[SUCCESS] {table:<15} "
            f"| Records: {count:>12,} "
            f"| Key: {', '.join(key_columns)}"
        )

    print("-" * 70)
    print(f"Total datasets validated: {len(SCHEMAS)}")
    print(f"Total records processed: {total_records:,}")
    print("SOURCE DATA VALIDATION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":
    main()
