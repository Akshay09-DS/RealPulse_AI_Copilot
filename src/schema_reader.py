import duckdb
from pathlib import Path

def get_warehouse_schema(warehouse_dir="RealPulse_Lakehouse/warehouse"):
    schemas = {}
    for pqt in Path(warehouse_dir).glob("*.parquet"):
        files = duckdb.sql("""DESCRIBE SELECT * 
        FROM read_parquet(?) """,params=[str(pqt)],).fetchall()
        schemas[pqt.name] = {
            column[0]:column[1] for column in files
        }
    return schemas
       
if __name__ == '__main__':
    print(get_warehouse_schema())











