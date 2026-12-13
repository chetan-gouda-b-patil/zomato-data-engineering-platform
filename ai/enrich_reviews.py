"""Classify reviews that have not been enriched yet (SAMPLE_N per run)."""

import json
import os

from common import CHAT_MODEL, get_connection, openai_client


TOPICS = [
    "food quality",
    "delivery",
    "pricing",
    "service",
    "packaging",
    "other"
]


SYSTEM_PROMPT = (
    "You classify customer reviews for a food delivery app. "
    "sentiment_score is between -1.0 and 1.0. "
    "key_issue is the main problem in 6 words or fewer, "
    "or null if none."
)


RESPONSE_FORMAT = {
    "type": "json_schema",
    "json_schema": {
        "name": "review_labels",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "sentiment_label": {
                    "type": "string",
                    "enum": ["positive", "negative", "neutral"]
                },
                "sentiment_score": {
                    "type": "number"
                },
                "topic": {
                    "type": "string",
                    "enum": TOPICS
                },
                "key_issue": {
                    "type": ["string", "null"]
                },
            },
            "required": [
                "sentiment_label",
                "sentiment_score",
                "topic",
                "key_issue"
            ],
            "additionalProperties": False,
        },
    },
}


def sample_size():

    n = int(os.getenv("SAMPLE_N", "50"))

    if n < 1:
        raise ValueError("SAMPLE_N must be 1 or more")

    return n


def classify(client, comment):

    response = client.chat.completions.create(
        model=CHAT_MODEL,
        response_format=RESPONSE_FORMAT,
        max_tokens=300,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": comment
            },
        ],
    )

    result = json.loads(response.choices[0].message.content)
    if not isinstance(result, dict) or set(result) != {"sentiment_label", "sentiment_score", "topic", "key_issue"}:
        raise ValueError("Invalid response fields")
    if result.get("sentiment_label") not in {"positive", "negative", "neutral"}:
        raise ValueError("Invalid sentiment")
    score = result.get("sentiment_score")
    if type(score) not in (int, float) or not -1 <= score <= 1:
        raise ValueError("Invalid sentiment score")
    if result.get("topic") not in TOPICS:
        raise ValueError("Invalid topic")
    issue = result["key_issue"]
    if issue is not None and (not isinstance(issue, str) or len(issue.split()) > 6 or len(issue) > 120):
        raise ValueError("Invalid key issue")
    return result


def main():

    limit = sample_size()
    client = openai_client()

    with get_connection() as conn, conn.cursor() as cur:

        cur.execute("""
            CREATE TABLE IF NOT EXISTS ZOMATO.AI.REVIEW_ENRICHED (
                REVIEW_ID NUMBER,
                SENTIMENT_LABEL STRING,
                SENTIMENT_SCORE FLOAT,
                TOPIC STRING,
                KEY_ISSUE STRING,
                MODEL STRING,
                COMMENT_HASH STRING,
                ENRICHED_AT TIMESTAMP_LTZ
                    DEFAULT CURRENT_TIMESTAMP()
            )
        """)

        cur.execute(f"""
            SELECT
                s.REVIEW_ID,
                s.COMMENT,
                SHA2(s.COMMENT, 256)

            FROM ZOMATO.STAGING.STG_REVIEWS s

            WHERE NOT EXISTS (
                SELECT 1
                FROM ZOMATO.AI.REVIEW_ENRICHED e

                WHERE e.REVIEW_ID = s.REVIEW_ID
                  AND e.COMMENT_HASH = SHA2(s.COMMENT, 256)
                  AND e.MODEL = %s
            )

            ORDER BY s.REVIEW_ID

            LIMIT {limit}

        """, (CHAT_MODEL,))

        reviews = cur.fetchall()

        if not reviews:
            print("No new reviews to enrich.")
            return

        rows = []

        for review_id, comment, digest in reviews:

            try:

                r = classify(client, comment)

                rows.append((
                    review_id,
                    r["sentiment_label"],
                    r["sentiment_score"],
                    r["topic"],
                    r["key_issue"],
                    CHAT_MODEL,
                    digest
                ))

            except Exception as exc:

                # One bad review must not stop the batch.
                print(f"Review {review_id} failed: {type(exc).__name__}")

        if not rows:

            raise RuntimeError(
                "Every classification failed; "
                "check the API key and model."
            )

        cur.executemany(
            """
            MERGE INTO ZOMATO.AI.REVIEW_ENRICHED t

            USING (
                SELECT
                    %s AS REVIEW_ID,
                    %s AS SENTIMENT_LABEL,
                    %s AS SENTIMENT_SCORE,
                    %s AS TOPIC,
                    %s AS KEY_ISSUE,
                    %s AS MODEL,
                    %s AS COMMENT_HASH
            ) s

            ON t.REVIEW_ID = s.REVIEW_ID

            WHEN MATCHED THEN UPDATE SET

                t.SENTIMENT_LABEL = s.SENTIMENT_LABEL,
                t.SENTIMENT_SCORE = s.SENTIMENT_SCORE,
                t.TOPIC = s.TOPIC,
                t.KEY_ISSUE = s.KEY_ISSUE,
                t.MODEL = s.MODEL,
                t.COMMENT_HASH = s.COMMENT_HASH,
                t.ENRICHED_AT = CURRENT_TIMESTAMP()

            WHEN NOT MATCHED THEN INSERT (
                REVIEW_ID,
                SENTIMENT_LABEL,
                SENTIMENT_SCORE,
                TOPIC,
                KEY_ISSUE,
                MODEL,
                COMMENT_HASH
            )

            VALUES (
                s.REVIEW_ID,
                s.SENTIMENT_LABEL,
                s.SENTIMENT_SCORE,
                s.TOPIC,
                s.KEY_ISSUE,
                s.MODEL,
                s.COMMENT_HASH
            )
            """,
            rows
        )

        conn.commit()
        print(f"Saved {len(rows)} of {len(reviews)} reviews.")
        if len(rows) != len(reviews):
            raise RuntimeError("Partial enrichment failure; retry remaining reviews")


if __name__ == "__main__":
    main()