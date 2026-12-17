import json
import time
from google import genai
from google.genai import errors

if __package__:
    from .schema_reader import get_warehouse_schema
    from .sql_executor import execute_safe_sql
else:
    from schema_reader import get_warehouse_schema
    from sql_executor import execute_safe_sql


def _create_interaction_with_retry(client, input_text, response_format=None):
    for attempt in range(3):
        try:
            request = {
                "model": "gemini-3.5-flash-lite",
                "input": input_text,
            }
            if response_format:
                request["response_format"] = response_format
            return client.interactions.create(**request)
        except errors.APIError as exc:
            status_code = str(getattr(exc, "code", ""))
            if status_code not in {"429", "503"} or attempt == 2:
                raise
            print(
                f"Gemini is busy. Retrying in {2**attempt} seconds "
                f"({attempt + 1}/2)...",
                flush=True,
            )
            time.sleep(2**attempt)


def ask_copilot(question,max_retries=2):
    client = genai.Client()
    print("Loading the warehouse schema...", flush=True)
    schema = get_warehouse_schema()
    prompt = f"""
    You are a DuckDB SQL expert.

    Question:
    {question}

    AvailableWarehouse schemas:
    {json.dumps(schema, indent=2)}

    Use these exact parquet files:
    - 'RealPulse_Lakehouse/warehouse/fact_orders.parquet'
    - 'RealPulse_Lakehouse/warehouse/dim_customers.parquet'
    - 'RealPulse_Lakehouse/warehouse/dim_products.parquet'

    Rules:
    - Wrap each parquet file with DuckDB's read_parquet() function.
    - Return only a JSON object with "sql" and "explanation" keys.
    - Do not include Markdown or text outside the JSON object."""

    data = None

    for attempt in range(max_retries + 1):
        print(
            f"Generating SQL (attempt {attempt + 1}/{max_retries + 1})...",
            flush=True,
        )
        interaction = _create_interaction_with_retry(
            client,
            prompt,
            {
                "type": "text",
                "mime_type": "application/json",
                "schema": {
                    "type": "object",
                    "properties": {
                        "sql": {"type": "string"},
                        "explanation": {"type": "string"},
                    },
                    "required": ["sql", "explanation"],
                },
            },
        )
        
        data = json.loads(interaction.output_text)
        print("Running the query against the warehouse...", flush=True)
        df, error = execute_safe_sql(data["sql"])
        if error is None:
            print("Summarizing the results...", flush=True)
            summary = _create_interaction_with_retry(
                client,
                (
                    "Summarize these SQL result values in exactly 2 plain-English "
                    "sentences:\n"
                    f"{df.head(10).to_string()}"
                ),
            )
            return (data["sql"], df, summary.output_text)
        prompt += f"""

        The previous SQL failed:
        {data["sql"]}

        DuckDB error:
        {error}

        Fix the SQL and return only the corrected SQL statement.
        """
    return (data["sql"] if data else None, None, data["explanation"] if data else str(error))







