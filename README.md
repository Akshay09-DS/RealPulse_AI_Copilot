# RealPulse AI Copilot

**Ask your lakehouse a question. Get the SQL, the data, and the story behind it.**

RealPulse AI Copilot is a small command-line assistant for exploring the RealPulse
Parquet warehouse with natural-language questions. It asks Gemini to draft DuckDB
SQL, checks the query with lightweight read-only guardrails, runs it locally, and
asks Gemini for a short plain-English summary of the first rows.

## What happens when you ask a question?

1. The app reads the schemas of Parquet files in `RealPulse_Lakehouse/warehouse`.
2. Gemini (`gemini-3.5-flash-lite`) drafts a SQL query and a short explanation.
3. The guardrail checks that the SQL starts with `SELECT` or `WITH` and does not
   contain blocked keywords.
4. DuckDB runs the query against the local Parquet files.
5. Gemini summarizes up to the first 10 result rows; the CLI prints the SQL, full
   result table, and summary.

If DuckDB rejects the SQL, the error is added to the next prompt. Temporary Gemini
`429` and `503` errors are retried with short delays.

## Project layout

```text
RealPulse_AI_Copilot/
├── main.py                 # Interactive command-line loop
├── README.md
└── src/
    ├── copilot.py          # Gemini prompting, retries, and result summary
    ├── guardrails.py       # Basic read-only SQL checks
    ├── schema_reader.py    # Reads Parquet column names and types
    └── sql_executor.py     # Executes SQL with DuckDB
```

## Requirements

- Python 3.10 or newer
- A Gemini API key
- The three warehouse files listed below
- Python packages: `google-genai`, `duckdb`, and `pandas`

## Set up

Open PowerShell in the project folder and create an environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install google-genai duckdb pandas
```

Set your API key in the **same PowerShell window** that you will use to run the
program:

```powershell
$env:GEMINI_API_KEY = "your-gemini-api-key"
```

Get a key from [Google AI Studio](https://aistudio.google.com/apikey). Keep it
private; do not put it in Python files or commit it to GitHub.

## Add the warehouse data

The app expects these files under a directory named `RealPulse_Lakehouse/warehouse`,
relative to the process's current working directory:

```text
RealPulse_Lakehouse/
└── warehouse/
    ├── fact_orders.parquet
    ├── dim_customers.parquet
    └── dim_products.parquet
```

The Parquet data is intentionally not included in this repository. Add the files
locally; `.gitignore` excludes Parquet files in this warehouse folder.

In the original workspace, `RealPulse_Lakehouse` sits next to this project folder.
From that parent directory, run:

```powershell
python .\RealPulse_AI_Copilot\main.py
```

For a standalone clone, place `RealPulse_Lakehouse` beside `main.py` inside the
cloned project folder, then run the app from that folder:

```powershell
python main.py
```

Running from the right directory matters because both schema discovery and
DuckDB's `read_parquet()` paths are relative.

## Ask a question

At the prompt, try a question such as:

```text
Which products had the highest sales?
```

The app prints the generated SQL, query results, and a two-sentence summary. Enter
`exit` or `quit` to end the session.

## Safety and privacy notes

- The SQL checks are simple text-based guardrails, **not a security sandbox or a
  complete SQL parser**. Do not expose this prototype to untrusted users or rely
  on it as the only protection for sensitive data.
- DuckDB reads the local Parquet files, but the question, schema, generated SQL,
  and up to 10 result rows are sent to Gemini. Do not use data you are not allowed
  to share with that service.
- Gemini calls require network access and may be subject to API quota, pricing,
  or temporary availability limits.

## Push this project to GitHub

Create an empty repository on GitHub first, then use the commands in the project
folder. Replace `<YOUR-USERNAME>` with your GitHub username:

```powershell
git init -b main
git add README.md .gitignore main.py src
git diff --cached --check
git commit -m "Add RealPulse AI Copilot"
git remote add origin https://github.com/<YOUR-USERNAME>/RealPulse_AI_Copilot.git
git push -u origin main
```

The warehouse Parquet files and local secrets are ignored and should not be pushed.