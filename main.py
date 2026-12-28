from pathlib import Path

from src.cleaner import (
    load_dataset,
    analyse_data,
    clean_dataset,
    save_cleaned_data
)

from src.analyser import (
    generate_statistics,
    generate_insights,
    generate_visualisations
)

from src.reporter import generate_report


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = BASE_DIR / "data" / "raw_data.csv"
OUTPUT_FILE = BASE_DIR / "data" / "cleaned_data.csv"
REPORT_FILE = BASE_DIR / "reports" / "data_quality_report.txt"
CHARTS_DIR = BASE_DIR / "reports" / "charts"


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    print("\n" + "=" * 55)
    print("             CLEANX DATA CLEANING SYSTEM")
    print("=" * 55)

    # Create required directories
    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)

    # STEP 1: LOAD DATASET
    print("\n[1/8] Loading dataset...")

    original_df = load_dataset(INPUT_FILE)

    if original_df is None:
        print("ERROR: Unable to load dataset.")
        return

    # STEP 2: ANALYSE ORIGINAL DATA
    print("\n[2/8] Analysing original dataset...")

    analyse_data(original_df)

    # STEP 3: CLEAN DATASET
    print("\n[3/8] Cleaning dataset...")

    cleaned_df = clean_dataset(original_df)

    if cleaned_df is None or cleaned_df.empty:
        print("ERROR: Cleaned dataset is empty.")
        return

    # STEP 4: SAVE CLEANED DATA
    print("\n[4/8] Saving cleaned dataset...")

    save_cleaned_data(cleaned_df, OUTPUT_FILE)

    # STEP 5: GENERATE STATISTICS
    print("\n[5/8] Generating statistics...")

    generate_statistics(cleaned_df)

    # STEP 6: GENERATE INSIGHTS
    print("\n[6/8] Generating insights...")

    insights = generate_insights(cleaned_df)

    # STEP 7: GENERATE VISUALISATIONS
    print("\n[7/8] Generating visualisations...")

    generate_visualisations(
        cleaned_df,
        CHARTS_DIR
    )

    # STEP 8: GENERATE AUTOMATED REPORT
    print("\n[8/8] Generating data quality report...")

    generate_report(
        original_df,
        cleaned_df,
        insights,
        REPORT_FILE
    )

    # ==========================================
    # EXECUTION SUMMARY
    # ==========================================

    print("\n" + "=" * 55)
    print("              CLEANX EXECUTION SUMMARY")
    print("=" * 55)

    print(f"\nOriginal rows : {len(original_df)}")
    print(f"Cleaned rows  : {len(cleaned_df)}")

    print(f"Original cols : {len(original_df.columns)}")
    print(f"Cleaned cols  : {len(cleaned_df.columns)}")

    print("\nGenerated Files:")
    print(f"Cleaned Data  : {OUTPUT_FILE}")
    print(f"Quality Report: {REPORT_FILE}")
    print(f"Charts Folder : {CHARTS_DIR}")

    print("\nCLEANX EXECUTION COMPLETED SUCCESSFULLY!")

    print("=" * 55)


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()