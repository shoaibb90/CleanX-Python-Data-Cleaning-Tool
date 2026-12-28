import pandas as pd

from src.analyser import (
    generate_statistics,
    generate_insights,
    generate_visualisations
)


def test_generate_statistics_with_numeric_data():

    df = pd.DataFrame({
        "Age": [20, 25, 30],
        "Salary": [20000, 30000, 40000]
    })

    result = generate_statistics(df)

    assert not result.empty
    assert "Age" in result.columns
    assert "Salary" in result.columns


def test_generate_statistics_without_numeric_data():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed", "Shoaib"]
    })

    result = generate_statistics(df)

    assert isinstance(result, pd.DataFrame)


def test_generate_insights():

    df = pd.DataFrame({
        "Age": [20, 30, 40],
        "Salary": [20000, 30000, 40000],
        "Department": ["IT", "HR", "IT"]
    })

    insights = generate_insights(df)

    assert len(insights) == 3

    assert any("Average Age" in item for item in insights)
    assert any("Average Salary" in item for item in insights)
    assert any("Largest Department" in item for item in insights)


def test_generate_insights_without_supported_columns():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed"]
    })

    insights = generate_insights(df)

    assert insights == []


def test_generate_visualisations(tmp_path):

    df = pd.DataFrame({
        "Department": ["IT", "HR", "IT", "Sales"],
        "Salary": [20000, 30000, 25000, 40000],
        "Age": [21, 25, 30, 35]
    })

    charts = generate_visualisations(df, tmp_path)

    assert len(charts) == 3

    for chart in charts:
        assert chart.exists()
        assert chart.stat().st_size > 0


def test_generate_visualisations_without_supported_columns(tmp_path):

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed"]
    })

    charts = generate_visualisations(df, tmp_path)

    assert charts == []
