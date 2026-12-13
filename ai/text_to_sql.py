"""Ask the Gold layer questions in English."""

import json
import pandas as pd
import streamlit as st

from common import (
    CHAT_MODEL,
    get_connection,
    openai_client
)

from sql_guard import is_safe


MAX_ROWS = 100

EXAMPLES = [
    "Top 10 cities by GMV",
    "Which cuisine has the most orders?",
    "Average delivery time by city, worst first",
    "Cancel rate by payment method"
]


def connect():

    return get_connection(
        role="ZOMATO_READER",
        schema="MARTS"
    )


@st.cache_data(ttl=600)
def load_schema():

    """Read table and column names from Snowflake,
    so the prompt never drifts.
    """

    with connect() as conn, conn.cursor() as cur:

        cur.execute("""
            SELECT
                TABLE_NAME,

                LISTAGG(
                    COLUMN_NAME || ' ' || DATA_TYPE,
                    ', '
                ) WITHIN GROUP (
                    ORDER BY ORDINAL_POSITION
                )

            FROM ZOMATO.INFORMATION_SCHEMA.COLUMNS

            WHERE TABLE_SCHEMA = 'MARTS'

            GROUP BY TABLE_NAME

            ORDER BY TABLE_NAME
        """)

        return "\n".join(
            f"{table}({columns})"
            for table, columns in cur.fetchall()
        )


def generate_sql(question, schema):

    prompt = (
        'You write Snowflake SQL. '
        'Reply as JSON {"sql": "..."} with ONE SELECT query. '
        f'Use bare table names. Add LIMIT {MAX_ROWS} or less. '
        'gmv means delivered revenue. '
        f'Prefer MART_ tables when they fit.\n\n'
        f'Tables:\n{schema}'
    )

    response = openai_client().chat.completions.create(

        model=CHAT_MODEL,
        max_tokens=1000,

        response_format={
            "type": "json_object"
        },

        messages=[
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": question
            }
        ],
    )

    return json.loads(
        response.choices[0].message.content
    )["sql"].strip().rstrip(";")


st.title("Chat with your Zomato data")


with st.sidebar:

    st.header("Example questions")

    for example in EXAMPLES:

        st.markdown(f"- {example}")


question = st.text_input("Your question")


if question:

    try:
        sql = generate_sql(question, load_schema())
    except Exception:
        st.error("Unable to generate a query. Please try again.")
        st.stop()

    st.code(sql, language="sql")

    if not is_safe(sql):

        st.error(
            "Only single read-only queries are allowed."
        )

        st.stop()

    try:

        with connect() as conn, conn.cursor() as cur:

            cur.execute(
                "ALTER SESSION SET "
                "STATEMENT_TIMEOUT_IN_SECONDS = 60"
            )

            cur.execute(f"SELECT * FROM ({sql}) AS bounded_result LIMIT {MAX_ROWS}")

            df = pd.DataFrame(
                cur.fetchmany(MAX_ROWS),
                columns=[
                    c[0] for c in cur.description
                ]
            )

    except Exception as exc:

        st.error(f"Query failed ({type(exc).__name__}).")

        st.stop()

    st.success(f"{len(df)} rows")

    st.dataframe(df, hide_index=True)

    if (
        len(df.columns) == 2
        and pd.api.types.is_numeric_dtype(df.iloc[:, 1])
    ):

        st.bar_chart(
            df,
            x=df.columns[0],
            y=df.columns[1]
        )