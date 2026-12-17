import duckdb
try:
    from .guardrails import validate_read_only_sql
except ImportError:
    from guardrails import validate_read_only_sql


def execute_safe_sql(sql):
    try:
        validate_read_only_sql(sql)
        df = duckdb.sql(sql).df()
        return (df, None)
    except (ValueError, duckdb.Error) as e:
        return (None, str(e))

if __name__== '__main__':
    execute_safe_sql("" "")


    