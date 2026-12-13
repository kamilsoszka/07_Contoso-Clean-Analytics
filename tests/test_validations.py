from src.validations import validate_table


def test_validate_table_success(spark):
    data = [(1, "A"), (2, "B")]
    df = spark.createDataFrame(data, ["id", "name"])
    result = validate_table(df, "test_table", "id", expected_rows=2)
    assert result["status"] == "PASS"
    assert result["rows"] == 2

def test_validate_table_duplicates(spark):
    data = [(1, "A"), (1, "B")]
    df = spark.createDataFrame(data, ["id", "name"])
    result = validate_table(df, "test_table", "id", expected_rows=2)
    assert result["status"] == "FAIL"
    assert result["duplicates"] == 1
