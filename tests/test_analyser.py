import pandas as pd
import pytest

from src.analyser import (
    generate_statistics,
    generate_insights,
    generate_visualisations
)


# ==========================================
# TEST 1: STATISTICS WITH NUMERIC DATA
# ==========================================

def test_generate_statistics_with_numeric_data():

    df = pd.DataFrame({
        "Age": [20, 25, 30],
        "Salary": [20000, 30000, 40000]
    })

    result = generate_statistics(df)

    assert isinstance(result, pd.DataFrame)
    assert not result.empty
    assert "Age" in result.columns
    assert "Salary" in result.columns


# ==========================================
# TEST 2: STATISTICS WITHOUT NUMERIC DATA
# ==========================================

def test_generate_statistics_without_numeric_data():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed", "Shoaib"]
    })

    result = generate_statistics(df)

    assert isinstance(result, pd.DataFrame)


# ==========================================
# TEST 3: GENERATE INSIGHTS
# ==========================================

def test_generate_insights():

    df = pd.DataFrame({
        "Age": [20, 30, 40],
        "Salary": [20000, 30000, 40000],
        "Department": ["IT", "HR", "IT"]
    })

    insights = generate_insights(df)

    assert isinstance(insights, list)
    assert len(insights) == 3

    assert any("Average Age" in item for item in insights)
    assert any("Average Salary" in item for item in insights)
    assert any("Largest Department" in item for item in insights)


# ==========================================
# TEST 4: INSIGHTS WITHOUT SUPPORTED COLUMNS
# ==========================================

def test_generate_insights_without_supported_columns():

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed"]
    })

    insights = generate_insights(df)

    assert isinstance(insights, list)
    assert insights == []


# ==========================================
# TEST 5: GENERATE VISUALISATIONS
# ==========================================

def test_generate_visualisations(tmp_path):

    df = pd.DataFrame({
        "Department": ["IT", "HR", "IT", "Sales"],
        "Salary": [20000, 30000, 25000, 40000],
        "Age": [21, 25, 30, 35]
    })

    charts = generate_visualisations(df, tmp_path)

    assert isinstance(charts, list)
    assert len(charts) == 3

    for chart in charts:

        assert chart.exists()
        assert chart.is_file()
        assert chart.stat().st_size > 0


# ==========================================
# TEST 6: VISUALISATIONS WITHOUT SUPPORTED COLUMNS
# ==========================================

def test_generate_visualisations_without_supported_columns(tmp_path):

    df = pd.DataFrame({
        "Name": ["Ali", "Ahmed"]
    })

    charts = generate_visualisations(df, tmp_path)

    assert isinstance(charts, list)
    assert charts == []


# ==========================================
# TEST 7: EMPTY DATAFRAME STATISTICS
# ==========================================

def test_generate_statistics_with_empty_dataframe():

    df = pd.DataFrame()

    result = generate_statistics(df)

    assert isinstance(result, pd.DataFrame)


# ==========================================
# TEST 8: EMPTY DATAFRAME INSIGHTS
# ==========================================

def test_generate_insights_with_empty_dataframe():

    df = pd.DataFrame()

    insights = generate_insights(df)

    assert isinstance(insights, list)
    assert insights == []


# ==========================================
# TEST 9: EMPTY DATAFRAME VISUALISATIONS
# ==========================================

def test_generate_visualisations_with_empty_dataframe(tmp_path):

    df = pd.DataFrame()

    charts = generate_visualisations(df, tmp_path)

    assert isinstance(charts, list)
    assert charts == []
