from pyspark.sql import functions as F


def validate_table(df, table_name, key_col, expected_rows=None):
    row_count = df.count()
    null_count = df.filter(F.col(key_col).isNull()).count()
    dup_count = df.groupBy(key_col).count().filter(F.col("count") > 1).count()

    row_ok = (row_count == expected_rows) if expected_rows is not None else True
    status = "PASS" if (row_ok and null_count == 0 and dup_count == 0) else "FAIL"

    return {
        "table": table_name,
        "row_count": row_count,
        "null_keys": null_count,
        "duplicates": dup_count,
        "status": status,
    }
