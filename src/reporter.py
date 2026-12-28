from datetime import datetime
from pathlib import Path


def generate_report(original_df, cleaned_df, insights, output_path):
    """
    Generate a professional and transparent data quality report.

    Data completeness formula:
    (Valid Cells / Total Cells) * 100
    """

    report = []

    # ==========================================
    # 1. DATA QUALITY CALCULATIONS
    # ==========================================

    original_rows = len(original_df)
    cleaned_rows = len(cleaned_df)

    original_columns = len(original_df.columns)
    cleaned_columns = len(cleaned_df.columns)

    total_cells = original_df.size

    missing_values = int(original_df.isnull().sum().sum())

    valid_cells = total_cells - missing_values

    duplicates = int(original_df.duplicated().sum())

    remaining_duplicates = int(cleaned_df.duplicated().sum())

    duplicates_removed = max(
        0, duplicates - remaining_duplicates
    )

    rows_removed = original_rows - cleaned_rows

    # Data completeness calculation
    if total_cells > 0:
        quality_score = (valid_cells / total_cells) * 100
    else:
        quality_score = 0.0

    missing_by_column = original_df.isnull().sum()

    # Record retention calculation
    retention_rate = (
        (cleaned_rows / original_rows) * 100
        if original_rows > 0 else 0.0
    )

    # ==========================================
    # 2. QUALITY STATUS
    # ==========================================

    if quality_score >= 90:
        quality_status = "EXCELLENT"
    elif quality_score >= 75:
        quality_status = "GOOD"
    elif quality_score >= 50:
        quality_status = "MODERATE"
    else:
        quality_status = "POOR"

    # ==========================================
    # 3. REPORT HEADER
    # ==========================================

    report.append("=" * 70)
    report.append("                         CLEANX")
    report.append("              PROFESSIONAL DATA QUALITY REPORT")
    report.append("=" * 70)

    report.append(
        f"\nGenerated On: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
    )

    report.append("\n" + "=" * 70)

    # ==========================================
    # 4. DATASET OVERVIEW
    # ==========================================

    report.append("\n1. DATASET OVERVIEW")
    report.append("-" * 70)

    report.append(f"Original Rows          : {original_rows}")
    report.append(f"Cleaned Rows           : {cleaned_rows}")
    report.append(f"Original Columns       : {original_columns}")
    report.append(f"Cleaned Columns        : {cleaned_columns}")
    report.append(f"Original Data Cells    : {total_cells}")
    report.append(f"Cleaned Data Cells     : {cleaned_df.size}")

    # ==========================================
    # 5. DATA COMPLETENESS SCORE
    # ==========================================

    report.append("\n2. DATA QUALITY SCORE")
    report.append("-" * 70)

    report.append("Quality Metric         : Data Completeness")
    report.append(f"Total Data Cells       : {total_cells}")
    report.append(f"Missing Data Cells     : {missing_values}")
    report.append(f"Valid Data Cells       : {valid_cells}")

    report.append("\nCalculation Formula:")
    report.append(
        "(Valid Data Cells / Total Data Cells) * 100"
    )

    report.append("\nCalculation:")

    report.append(
        f"({valid_cells} / {total_cells}) * 100"
        if total_cells > 0 else "Cannot calculate: Empty dataset."
    )

    report.append(
        f"\nDATA COMPLETENESS SCORE: {quality_score:.2f}%"
    )

    report.append(f"Quality Status         : {quality_status}")

    report.append(
        "\nNote: This score measures data completeness only. "
        "It does not independently measure accuracy, validity, "
        "uniqueness or consistency."
    )

    # ==========================================
    # 6. MISSING VALUE ANALYSIS
    # ==========================================

    report.append("\n\n3. MISSING VALUE ANALYSIS")
    report.append("-" * 70)

    report.append(f"Total Missing Values: {missing_values}\n")

    report.append(
        f"{'Column':<20}{'Missing Values':<20}{'Missing Percentage'}"
    )

    report.append("-" * 70)

    for column, count in missing_by_column.items():

        percentage = (
            (count / original_rows) * 100
            if original_rows > 0 else 0.0
        )

        report.append(
            f"{column:<20}{count:<20}{percentage:.2f}%"
        )

    # ==========================================
    # 7. DUPLICATE RECORD ANALYSIS
    # ==========================================

    report.append("\n\n4. DUPLICATE RECORD ANALYSIS")
    report.append("-" * 70)

    report.append(
        f"Duplicate Records Detected  : {duplicates}"
    )

    report.append(
        f"Duplicate Records Removed   : {duplicates_removed}"
    )

    report.append(
        f"Remaining Duplicate Records : {remaining_duplicates}"
    )

    duplicate_status = (
        "SUCCESSFUL"
        if remaining_duplicates == 0
        else "DUPLICATES REMAIN"
    )

    report.append(
        f"Duplicate Removal Status    : {duplicate_status}"
    )

    # ==========================================
    # 8. DATA CLEANING SUMMARY
    # ==========================================

    report.append("\n\n5. DATA CLEANING SUMMARY")
    report.append("-" * 70)

    report.append(f"Rows Before Cleaning  : {original_rows}")
    report.append(f"Rows After Cleaning   : {cleaned_rows}")
    report.append(f"Rows Removed          : {rows_removed}")

    report.append(
        f"Record Retention Rate : {retention_rate:.2f}%"
    )

    report.append("\nRetention Formula:")
    report.append(
        "(Cleaned Rows / Original Rows) * 100"
    )

    report.append(
        f"Calculation: ({cleaned_rows} / {original_rows}) * 100"
        if original_rows > 0 else "Cannot calculate: Empty dataset."
    )

    # ==========================================
    # 9. STATISTICAL OVERVIEW
    # ==========================================

    report.append("\n\n6. STATISTICAL OVERVIEW")
    report.append("-" * 70)

    numeric_columns = cleaned_df.select_dtypes(
        include="number"
    )

    if not numeric_columns.empty:

        statistics = numeric_columns.describe()

        report.append(statistics.to_string())

    else:

        report.append("No numerical columns available.")

    # ==========================================
    # 10. AUTOMATED DATA INSIGHTS
    # ==========================================

    report.append("\n\n7. AUTOMATED DATA INSIGHTS")
    report.append("-" * 70)

    if insights:

        for index, insight in enumerate(insights, start=1):

            report.append(f"{index}. {insight}")

    else:

        report.append("No automated insights generated.")

    # ==========================================
    # 11. FINAL SUMMARY
    # ==========================================

    report.append("\n\n8. FINAL SUMMARY")
    report.append("-" * 70)

    report.append(f"Data Completeness Score : {quality_score:.2f}%")
    report.append(f"Quality Status          : {quality_status}")
    report.append(f"Missing Values          : {missing_values}")
    report.append(f"Duplicate Records       : {duplicates}")
    report.append(f"Records Removed         : {rows_removed}")
    report.append(f"Records Remaining       : {cleaned_rows}")
    report.append(f"Record Retention Rate   : {retention_rate:.2f}%")

    report.append("\nProcessing Status: SUCCESSFUL")

    # ==========================================
    # 12. RECOMMENDATIONS
    # ==========================================

    report.append("\n\n9. DATA QUALITY RECOMMENDATIONS")
    report.append("-" * 70)

    if missing_values > 0:
        report.append(
            "1. Review and resolve missing data values."
        )
    else:
        report.append(
            "1. No missing values detected."
        )

    if duplicates > 0:
        report.append(
            "2. Continue monitoring duplicate records."
        )
    else:
        report.append(
            "2. No duplicate records detected."
        )

    if missing_values == 0 and duplicates == 0:
        report.append(
            "3. Dataset passed missing-value and duplicate checks."
        )
    else:
        report.append(
            "3. Perform additional validation before production use."
        )

    # ==========================================
    # 13. REPORT FOOTER
    # ==========================================

    report.append("\n" + "=" * 70)
    report.append("                    END OF REPORT")
    report.append("              CLEANX DATA QUALITY SYSTEM")
    report.append("=" * 70)

    # ==========================================
    # 14. SAVE REPORT
    # ==========================================

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(output_path, "w", encoding="utf-8") as file:

        file.write("\n".join(report))

    print("\nProfessional data quality report generated successfully!")

    print(f"Report Location: {output_path}")

    print(f"Data Completeness Score: {quality_score:.2f}%")

    return output_path