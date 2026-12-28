import pandas as pd

from src.cleaner import (
    load_dataset,
    normalize_dataset,
    get_duplicate_columns,
    clean_dataset,
    save_cleaned_data
)


def test_normalize_dataset_removes_extra_spaces():

    df = pd.DataFrame({
        "Name": ["  Shoaib  ", " Ali "]
    })

    result = normalize_dataset(df)

    assert result["Name"].tolist() == ["Shoaib", "Ali"]


def test_normalize_dataset_converts_numeric_values():

    df = pd.DataFrame({
        "Age": ["21", "25", "invalid"]
    })

    result = normalize_dataset(df)

    assert result["Age"].iloc[0] == 21
    assert result["Age"].iloc[1] == 25
    assert pd.isna(result["Age"].iloc[2])


def test_get_duplicate_columns_ignores_id():

    df = pd.DataFrame({
        "ID": [1, 2],
        "Name": ["Ali", "Ahmed"],
        "Age": [21, 22]
    })

    result = get_duplicate_columns(df)

    assert result == ["Name", "Age"]


def test_clean_dataset_removes_duplicates():

    df = pd.DataFrame({
        "ID": [1, 2, 3],
        "Name": ["Ali", "Ahmed", "Ali"],
        "Age": [21, 22, 21],
        "Salary": [20000, 25000, 20000]
    })

    result = clean_dataset(df)

    assert len(result) == 2


def test_clean_dataset_handles_missing_values():

    df = pd.DataFrame({
        "Name": ["Ali", None, "Ahmed"],
        "Age": [20, None, 30],
        "Salary": [20000, 30000, None]
    })

    result = clean_dataset(df)

    assert result.isnull().sum().sum() == 0


def test_clean_dataset_handles_invalid_age():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed", "Shoaib"],
        "Age": [-5, 25, 150]
    })

    result = clean_dataset(df)

    assert result["Age"].tolist() == [25, 25, 25]


def test_clean_dataset_handles_negative_salary():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed", "Shoaib"],
        "Salary": [-5000, 20000, 30000]
    })

    result = clean_dataset(df)

    assert result["Salary"].min() >= 0


def test_load_dataset_successfully(tmp_path):

    file_path = tmp_path / "test.csv"

    pd.DataFrame({
        "Name": ["Ali"],
        "Age": [21]
    }).to_csv(file_path, index=False)

    result = load_dataset(file_path)

    assert result is not None
    assert len(result) == 1


def test_load_dataset_missing_file(tmp_path):

    file_path = tmp_path / "missing.csv"

    result = load_dataset(file_path)

    assert result is None


def test_save_cleaned_data(tmp_path):

    df = pd.DataFrame({
        "Name": ["Ali"],
        "Age": [21]
    })

    output_path = tmp_path / "output" / "cleaned.csv"

    save_cleaned_data(df, output_path)

    assert output_path.exists()

    saved_df = pd.read_csv(output_path)

    assert len(saved_df) == 1
