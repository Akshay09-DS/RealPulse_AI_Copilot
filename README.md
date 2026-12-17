⚡ RealPulse AI Copilot

Ask your lakehouse a question. Get the SQL, the data, and the story behind it.

A lightweight, local-first CLI assistant that translates plain-English questions into guarded DuckDB SQL over Parquet files—powered by Gemini.

   

</div>

🧠 How It Works

Instead of sending your whole dataset to an LLM, RealPulse AI Copilot keeps the heavy lifting local and only shares schemas and a small preview for storytelling.

  You ("Which products had the highest sales?")
    │
    ▼
  [schema_reader.py] ──► Inspects Parquet column names & types
    │
    ▼
  [copilot.py]       ──► Gemini (gemini-3.5-flash-lite) drafts SQL + explanation
    │
    ▼
  [guardrails.py]    ──► Enforces SELECT / WITH & blocks unsafe keywords
    │
    ▼
  [sql_executor.py]  ──► DuckDB queries local Parquet files (errors loop back to Gemini)
    │
    ▼
  Terminal Output    ──► Prints SQL + full result table + 2-sentence summary (from first 10 rows)

Self-healing retries: If DuckDB rejects a query, the error message is fed back into the next prompt. Temporary 429 and 503 API errors are automatically retried with short backoff delays.

🖥️ Sample Session

> Which products had the highest sales?

[SQL]
SELECT p.product_name, SUM(o.sales) AS total_sales
FROM read_parquet('RealPulse_Lakehouse/warehouse/fact_orders.parquet') o
JOIN read_parquet('RealPulse_Lakehouse/warehouse/dim_products.parquet') p
  ON o.product_id = p.product_id
GROUP BY p.product_name
ORDER BY total_sales DESC
LIMIT 5;

[Results]
  ...result table printed locally via pandas/DuckDB...

[Summary]
A concise, two-sentence plain-English takeaway based on the top rows.

(Type exit or quit to end the session.)

⚡ Quickstart

1. Prerequisites

Python 3.10+

A Gemini API key from Google AI Studio (keep it private—never commit it)

Python packages: google-genai, duckdb, and pandas

2. Install & Set API Key (PowerShell)

Open PowerShell in the project folder and create an environment:

py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install google-genai duckdb pandas

Set your API key in the same PowerShell window that you will use to run the program:

$env:GEMINI_API_KEY = "your-gemini-api-key"

3. Attach the Warehouse Data

The Parquet data is intentionally excluded from this repository via .gitignore. Place the required files under RealPulse_Lakehouse/warehouse/, relative to your current working directory:

RealPulse_Lakehouse/
└── warehouse/
    ├── fact_orders.parquet
    ├── dim_customers.parquet
    └── dim_products.parquet

4. Run It

Path tip: Running from the right directory matters because both schema discovery and DuckDB's read_parquet() paths are relative.

Sibling folder layout (in the original workspace, where RealPulse_Lakehouse sits next to this project folder):

python .\RealPulse_AI_Copilot\main.py

Standalone clone (place RealPulse_Lakehouse beside main.py inside the cloned project folder):

python main.py

🗂️ Project Layout

RealPulse_AI_Copilot/
├── main.py                 # Interactive CLI loop
├── README.md
└── src/
    ├── copilot.py          # Gemini prompting, retries & result summary
    ├── guardrails.py       # Lightweight read-only SQL checks
    ├── schema_reader.py    # Reads Parquet column names & types
    └── sql_executor.py     # Executes SQL locally with DuckDB

🔒 Safety & Privacy

This prototype is built for local exploration and clarity:

Guardrails ≠ Sandbox: guardrails.py uses simple text-based checks (SELECT/WITH + blocked keywords), not a security sandbox or a complete SQL parser. Do not expose this prototype to untrusted users or rely on it as the only protection for sensitive data.

What leaves your machine: DuckDB reads the local Parquet files, but your question, schema, generated SQL, and up to the first 10 result rows are sent to Gemini. Do not use data you are not allowed to share with that service.

API limits: Gemini calls require network access and may be subject to API quota, pricing, or temporary availability limits.
