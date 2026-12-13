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

BATCH = 500


def main():

    limit = int(os.getenv("EMBED_LIMIT", "5000"))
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

            for (review_id, _, digest), vector in zip(rows, vectors):

                cur.execute(f"""
                    MERGE INTO ZOMATO.AI.REVIEW_EMBEDDINGS t

                    USING (
                        SELECT
                            %s AS REVIEW_ID,
                            %s AS COMMENT_HASH,
                            %s AS MODEL,

                            PARSE_JSON(%s)::ARRAY::VECTOR(
                                FLOAT, {EMBEDDING_DIM}
                            ) AS EMBEDDING
                    ) s

                    ON t.REVIEW_ID = s.REVIEW_ID

                    WHEN MATCHED THEN UPDATE SET

                        t.COMMENT_HASH = s.COMMENT_HASH,
                        t.MODEL = s.MODEL,
                        t.EMBEDDING = s.EMBEDDING

                    WHEN NOT MATCHED THEN INSERT (
                        REVIEW_ID,
                        COMMENT_HASH,
                        MODEL,
                        EMBEDDING
                    )

                    VALUES (
                        s.REVIEW_ID,
                        s.COMMENT_HASH,
                        s.MODEL,
                        s.EMBEDDING
                    )

                """, (
                    review_id,
                    digest,
                    EMBEDDING_MODEL,
                    json.dumps(vector)
                ))

            done += len(rows)

            print(f"Embedded {done} reviews")

    print(f"Finished: {done} new embeddings.")


if __name__ == "__main__":
    main()