from pyspark.sql import functions as F


def validate_table(df, table_name, key_col, expected_rows=None):
    """
    Core validation logic: checks row count, nulls in primary key, and duplicate keys.
    """
    row_count = df.count()
    null_count = df.filter(F.col(key_col).isNull()).count()
    dup_count = df.groupBy(key_col).count().filter(F.col("count") > 1).count()
    
    row_ok = (row_count == expected_rows) if expected_rows is not None else True
    status = "PASS" if (row_ok and null_count == 0 and dup_count == 0) else "FAIL"
    
    return {
        "table": table_name,
        "rows": row_count,
        "nulls": null_count,
        "duplicates": dup_count,
        "status": status
    }
