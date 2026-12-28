import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path


# ==========================================
# CLEANX - DATA ANALYSIS ENGINE
# ==========================================


# ==========================================
# 1. GENERATE STATISTICS
# ==========================================

def generate_statistics(df):
    """
    Generate statistical summaries and
    descriptive analysis of the dataset.
    """

    print("\n========== DATA ANALYSIS ==========")

    if df is None or df.empty:
        print("Error: No data available for analysis.")
        return pd.DataFrame()

    # Numerical columns
    numeric_df = df.select_dtypes(include=np.number)

    print("\nSTATISTICAL SUMMARY")

    if not numeric_df.empty:

        statistics = numeric_df.describe()
        print(statistics)

    else:

        statistics = pd.DataFrame()
        print("No numerical columns found.")

    # Department Analysis
    if "Department" in df.columns:

        print("\nEMPLOYEES BY DEPARTMENT")

        department_counts = df["Department"].value_counts()

        print(department_counts)

    # Salary Analysis
    if "Salary" in df.columns:

        salary_data = pd.to_numeric(
            df["Salary"],
            errors="coerce"
        ).dropna()

        if not salary_data.empty:

            print("\nSALARY ANALYSIS")

            print(f"Average Salary: {salary_data.mean():.2f}")
            print(f"Highest Salary: {salary_data.max():.2f}")
            print(f"Lowest Salary: {salary_data.min():.2f}")

        else:

            print("\nNo valid salary values found.")

    # Age Analysis
    if "Age" in df.columns:

        age_data = pd.to_numeric(
            df["Age"],
            errors="coerce"
        ).dropna()

        if not age_data.empty:

            print("\nAGE ANALYSIS")

            print(f"Average Age: {age_data.mean():.2f}")
            print(f"Youngest Age: {age_data.min():.2f}")
            print(f"Oldest Age: {age_data.max():.2f}")

        else:

            print("\nNo valid age values found.")

    print("\n===================================")

    return statistics


# ==========================================
# 2. GENERATE AUTOMATED INSIGHTS
# ==========================================

def generate_insights(df):
    """
    Automatically generate meaningful
    insights from supported dataset columns.
    """

    insights = []

    if df is None or df.empty:
        print("\nNo data available for insight generation.")
        return insights

    # Age Insight
    if "Age" in df.columns:

        age_data = pd.to_numeric(
            df["Age"],
            errors="coerce"
        ).dropna()

        if not age_data.empty:

            average_age = age_data.mean()

            insights.append(
                f"Average Age: {average_age:.2f} years"
            )

    # Salary Insight
    if "Salary" in df.columns:

        salary_data = pd.to_numeric(
            df["Salary"],
            errors="coerce"
        ).dropna()

        if not salary_data.empty:

            average_salary = salary_data.mean()

            insights.append(
                f"Average Salary: {average_salary:.2f}"
            )

    # Department Insight
    if "Department" in df.columns:

        department_counts = (
            df["Department"]
            .dropna()
            .value_counts()
        )

        if not department_counts.empty:

            largest_department = department_counts.idxmax()

            insights.append(
                f"Largest Department: {largest_department} "
                f"({department_counts.max()} employees)"
            )

    # Display Insights
    print("\n========== AUTOMATED INSIGHTS ==========")

    if insights:

        for index, insight in enumerate(insights, start=1):
            print(f"{index}. {insight}")

    else:

        print("No insights could be generated.")

    print("========================================")

    return insights
    # Salary Insight
    if "Salary" in df.columns:

        salary_data = pd.to_numeric(
            df["Salary"],
            errors="coerce"
        ).dropna()

        if not salary_data.empty:

            average_salary = salary_data.mean()

            insights.append(
                f"Average salary is {average_salary:.2f}."
            )

    # Department Insight
    if "Department" in df.columns:

        department_counts = (
            df["Department"]
            .dropna()
            .value_counts()
        )

        if not department_counts.empty:

            largest_department = department_counts.idxmax()

            insights.append(
                f"Largest department is {largest_department} "
                f"with {department_counts.max()} employees."
            )

    # Display Insights
    print("\n========== AUTOMATED INSIGHTS ==========")

    if insights:

        for index, insight in enumerate(insights, start=1):

            print(f"{index}. {insight}")

    else:

        print("No insights could be generated.")

    print("========================================")

    return insights


# ==========================================
# 3. GENERATE DATA VISUALISATIONS
# ==========================================

def generate_visualisations(df, output_dir):
    """
    Generate professional data visualisations
    and save them as high-resolution PNG files.
    """

    output_dir = Path(output_dir)

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    generated_charts = []

    if df is None or df.empty:

        print("\nNo data available for visualisation.")

        return generated_charts

    # ======================================
    # CHART 1: DEPARTMENT DISTRIBUTION
    # ======================================

    if "Department" in df.columns:

        department_counts = (
            df["Department"]
            .dropna()
            .value_counts()
        )

        if not department_counts.empty:

            try:

                plt.figure(figsize=(9, 5))

                department_counts.plot(
                    kind="bar",
                    edgecolor="black"
                )

                plt.title(
                    "Employees by Department",
                    fontsize=14,
                    fontweight="bold"
                )

                plt.xlabel("Department")
                plt.ylabel("Number of Employees")

                plt.xticks(rotation=0)

                plt.grid(
                    axis="y",
                    linestyle="--",
                    alpha=0.4
                )

                plt.tight_layout()

                chart_path = output_dir / "department_chart.png"

                plt.savefig(
                    chart_path,
                    dpi=300,
                    bbox_inches="tight"
                )

                plt.close()

                generated_charts.append(chart_path)

            except Exception as error:

                plt.close("all")

                print(f"Department chart error: {error}")

    # ======================================
    # CHART 2: SALARY DISTRIBUTION
    # ======================================

    if "Salary" in df.columns:

        salary_data = pd.to_numeric(
            df["Salary"],
            errors="coerce"
        ).dropna()

        if not salary_data.empty:

            try:

                plt.figure(figsize=(9, 5))

                plt.hist(
                    salary_data,
                    bins=8,
                    edgecolor="black"
                )

                plt.title(
                    "Salary Distribution",
                    fontsize=14,
                    fontweight="bold"
                )

                plt.xlabel("Salary")
                plt.ylabel("Frequency")

                plt.grid(
                    axis="y",
                    linestyle="--",
                    alpha=0.4
                )

                plt.tight_layout()

                chart_path = output_dir / "salary_distribution.png"

                plt.savefig(
                    chart_path,
                    dpi=300,
                    bbox_inches="tight"
                )

                plt.close()

                generated_charts.append(chart_path)

            except Exception as error:

                plt.close("all")

                print(f"Salary chart error: {error}")

    # ======================================
    # CHART 3: AGE DISTRIBUTION
    # ======================================

    if "Age" in df.columns:

        age_data = pd.to_numeric(
            df["Age"],
            errors="coerce"
        ).dropna()

        if not age_data.empty:

            try:

                plt.figure(figsize=(9, 5))

                plt.hist(
                    age_data,
                    bins=8,
                    edgecolor="black"
                )

                plt.title(
                    "Age Distribution",
                    fontsize=14,
                    fontweight="bold"
                )

                plt.xlabel("Age")
                plt.ylabel("Frequency")

                plt.grid(
                    axis="y",
                    linestyle="--",
                    alpha=0.4
                )

                plt.tight_layout()

                chart_path = output_dir / "age_distribution.png"

                plt.savefig(
                    chart_path,
                    dpi=300,
                    bbox_inches="tight"
                )

                plt.close()

                generated_charts.append(chart_path)

            except Exception as error:

                plt.close("all")

                print(f"Age chart error: {error}")

    # ======================================
    # VISUALISATION SUMMARY
    # ======================================

    print("\n========== VISUALISATION SUMMARY ==========")

    for chart in generated_charts:

        print(f"Generated: {chart.name}")

    print(
        f"\nTotal charts generated: {len(generated_charts)}"
    )

    print(f"Charts saved in: {output_dir}")

    if len(generated_charts) == 3:

        print("\nAll three visualisations generated successfully!")

    elif generated_charts:

        print("\nAvailable visualisations generated successfully.")

    else:

        print("\nNo visualisations could be generated.")

    print("============================================")

    return generated_charts