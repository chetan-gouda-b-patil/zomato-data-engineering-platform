"""Embed new reviews into Snowflake.
EMBED_LIMIT per run; 0 means all of them.
"""

import json
import os

from common import (
    EMBEDDING_DIM,
    EMBEDDING_MODEL,
    embed,
    get_connection,
    openai_client
)

BATCH = int(os.getenv("EMBED_BATCH_SIZE", "100"))


def main():

    if not 1 <= BATCH <= 500:
        raise ValueError("EMBED_BATCH_SIZE must be between 1 and 500")
    limit = int(os.getenv("EMBED_LIMIT", "5000"))
    if limit < 0:
        raise ValueError("EMBED_LIMIT must be nonnegative")
    client = openai_client()
    done = 0

    with get_connection() as conn, conn.cursor() as cur:

        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS ZOMATO.AI.REVIEW_EMBEDDINGS (
                REVIEW_ID NUMBER,
                COMMENT_HASH STRING,
                MODEL STRING,
                EMBEDDING VECTOR(FLOAT, {EMBEDDING_DIM})
            )
        """)

        while limit == 0 or done < limit:

            size = BATCH if limit == 0 else min(
                BATCH, limit - done
            )

            cur.execute(f"""
                SELECT
                    s.REVIEW_ID,
                    s.COMMENT,
                    SHA2(s.COMMENT, 256)

                FROM ZOMATO.STAGING.STG_REVIEWS s

                WHERE NOT EXISTS (
                    SELECT 1
                    FROM ZOMATO.AI.REVIEW_EMBEDDINGS e

                    WHERE e.REVIEW_ID = s.REVIEW_ID
                      AND e.COMMENT_HASH = SHA2(s.COMMENT, 256)
                      AND e.MODEL = %s
                )

                ORDER BY s.REVIEW_ID

                LIMIT {size}

            """, (EMBEDDING_MODEL,))

            rows = cur.fetchall()

            if not rows:
                break

            vectors = embed(
                client,
                [comment for _, comment, _ in rows],
                input_type="document"
            )

            # One MERGE per batch, with bound JSON values.
            payload = json.dumps([
                {"id": rid, "digest": digest, "vector": vector}
                for (rid, _, digest), vector in zip(rows, vectors, strict=True)
            ], allow_nan=False)
            cur.execute(f"""
                MERGE INTO ZOMATO.AI.REVIEW_EMBEDDINGS t
                USING (
                    SELECT value:id::NUMBER AS REVIEW_ID,
                           value:digest::STRING AS COMMENT_HASH,
                           %s AS MODEL,
                           value:vector::ARRAY::VECTOR(FLOAT, {EMBEDDING_DIM}) AS EMBEDDING
                    FROM TABLE(FLATTEN(INPUT => PARSE_JSON(%s)))
                ) s ON t.REVIEW_ID = s.REVIEW_ID
                WHEN MATCHED THEN UPDATE SET
                    t.COMMENT_HASH = s.COMMENT_HASH,
                    t.MODEL = s.MODEL,
                    t.EMBEDDING = s.EMBEDDING
                WHEN NOT MATCHED THEN INSERT (REVIEW_ID, COMMENT_HASH, MODEL, EMBEDDING)
                    VALUES (s.REVIEW_ID, s.COMMENT_HASH, s.MODEL, s.EMBEDDING)
            """, (EMBEDDING_MODEL, payload))
            conn.commit()

            done += len(rows)

            print(f"Embedded {done} reviews")

    print(f"Finished: {done} new embeddings.")


if __name__ == "__main__":
    main()