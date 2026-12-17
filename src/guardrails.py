import re

def validate_read_only_sql(sql):
    norm_sql = sql.upper().strip()
    if not norm_sql.startswith(("SELECT","WITH")):
        raise ValueError("Unsafe SQL: Query must starts with SELECT or WITH")
    forbidden = ("DROP", 
                "DELETE", 
                "INSERT",
                "UPDATE", 
                "ALTER", 
                "TRUNCATE",
                "CREATE", 
                "ATTACH")
    for keyword in forbidden:
        if re.search(rf"\b{keyword}\b",norm_sql):
            raise ValueError(f"Unsafe SQL:Forbidden Keyword : {keyword}")
    return True

if __name__== '__main__':
    validate_read_only_sql("" "")
    





