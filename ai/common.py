"""Shared Snowflake and OpenRouter settings."""

import os
from dotenv import load_dotenv

load_dotenv(
    os.path.join(os.path.dirname(__file__), ".env")
)

CHAT_MODEL = os.getenv(
    "OPENROUTER_CHAT_MODEL",
    "openai/gpt-4o-mini"
)

EMBEDDING_MODEL = os.getenv(
    "OPENROUTER_EMBEDDING_MODEL",
    "perplexity/pplx-embed-v2-context-0.6b"
)

EMBEDDING_DIM = 512


def get_connection(role="DBT_ROLE", schema="STAGING"):

    import snowflake.connector

    conn = snowflake.connector.connect(
        account=os.environ["SNOWFLAKE_ACCOUNT"],
        user=os.environ["SNOWFLAKE_USER"],
        private_key_file=os.environ[
            "SNOWFLAKE_PRIVATE_KEY_PATH"
        ],
        role=role,
        warehouse="ZOMATO_WH",
        database="ZOMATO",
        schema=schema,
    )

    conn.cursor().execute(
        "USE SECONDARY ROLES NONE"
    )

    return conn


def openai_client():

    from openai import OpenAI

    return OpenAI(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url=os.getenv(
            "OPENROUTER_BASE_URL",
            "https://openrouter.ai/api/v1"
        )
    )


def embed(client, texts, input_type="document"):

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=texts,
        dimensions=EMBEDDING_DIM,
        extra_body={
            "input_type": input_type
        }
    )

    return [
        item.embedding
        for item in response.data
    ]