from src.validations import validate_table


def test_validate_table_success(spark):
    data = [
        (1, "A", 10),
        (2, "B", 20),
    ]
    columns = ["id", "name", "value"]
    df = spark.createDataFrame(data, columns)

    result = validate_table(df, "test_table", "id", expected_rows=2)

    assert result["status"] == "PASS"
    assert result["row_count"] == 2
    assert result["null_keys"] == 0
    assert result["duplicates"] == 0


def test_validate_table_duplicates(spark):
    data = [
        (1, "A", 10),
        (1, "B", 20),
    ]
    columns = ["id", "name", "value"]
    df = spark.createDataFrame(data, columns)

    result = validate_table(df, "test_table", "id", expected_rows=2)

    assert result["status"] == "FAIL"
    assert result["duplicates"] == 1
