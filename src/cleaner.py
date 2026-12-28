import pandas as pd
from pathlib import Path


# ==========================================
# 1. LOAD DATASET
# ==========================================

def load_dataset(file_path):
    """Load CSV dataset safely."""

    try:
        df = pd.read_csv(file_path)

        if df.empty:
            print("Error: Dataset is empty.")
            return None

        print("\nDataset loaded successfully!")
        return df

    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        return None

    except pd.errors.EmptyDataError:
        print("Error: CSV file contains no data.")
        return None

    except Exception as error:
        print(f"Error loading dataset: {error}")
        return None


# ==========================================
# 2. NORMALISE DATASET
# ==========================================

def normalize_dataset(df):
    """Standardise text and numeric values."""

    df = df.copy()

    # Remove unnecessary spaces
    for column in df.select_dtypes(include=["object", "str"]).columns:

        df[column] = df[column].apply(
            lambda value: value.strip()
            if isinstance(value, str)
            else value
        )

    # Convert numeric columns
    for column in ["Age", "Salary"]:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )

    return df


# ==========================================
# 3. IDENTIFY DUPLICATE RECORDS
# ==========================================

def get_duplicate_columns(df):
    """Return columns used for business-level duplicate detection."""

    return [
        column for column in df.columns
        if column.lower() != "id"
    ]


# ==========================================
# 4. ANALYSE DATA QUALITY
# ==========================================

def analyse_data(df):
    """Analyse dataset quality before cleaning."""

    normalised_df = normalize_dataset(df)

    duplicate_columns = get_duplicate_columns(normalised_df)

    print("\n========== DATA QUALITY REPORT ==========")

    print(f"\nTotal Rows: {len(df)}")
    print(f"Total Columns: {len(df.columns)}")

    print("\nMissing Values:")
    print(normalised_df.isnull().sum())

    print("\nTotal Missing Values:")
    print(normalised_df.isnull().sum().sum())

    print("\nDuplicate Employee Records:")

    if duplicate_columns:
        duplicates = normalised_df.duplicated(
            subset=duplicate_columns
        ).sum()
    else:
        duplicates = 0

    print(duplicates)

    print("\nColumn Data Types:")
    print(normalised_df.dtypes)

    print("\n=========================================")


# ==========================================
# 5. CLEAN DATASET
# ==========================================

def clean_dataset(df):
    """Clean and standardise dataset."""

    df = normalize_dataset(df)

    # Handle invalid ages
    if "Age" in df.columns:

        df.loc[
            (df["Age"] < 0) | (df["Age"] > 100),
            "Age"
        ] = float("nan")

    # Handle negative salaries
    if "Salary" in df.columns:

        df.loc[
            df["Salary"] < 0,
            "Salary"
        ] = float("nan")

    # Fill missing numeric values using median
    for column in ["Age", "Salary"]:

        if column in df.columns:

            median_value = df[column].median()

            if pd.notna(median_value):

                df[column] = df[column].fillna(
                    median_value
                )

    # Fill missing text values
    for column in df.select_dtypes(include=["object", "str"]).columns:

        df[column] = df[column].fillna("Unknown")

    # Remove business-level duplicates
    duplicate_columns = get_duplicate_columns(df)

    before_duplicates = len(df)

    if duplicate_columns:

        df = df.drop_duplicates(
            subset=duplicate_columns,
            keep="first"
        ).copy()

    removed_duplicates = before_duplicates - len(df)

    print("\n========== CLEANING SUMMARY ==========")

    print(f"Duplicates Removed: {removed_duplicates}")
    print(f"Remaining Rows: {len(df)}")

    print("Data cleaning completed successfully!")

    print("======================================")

    return df


# ==========================================
# 6. SAVE CLEANED DATASET
# ==========================================

def save_cleaned_data(df, output_path):
    """Save cleaned dataset as CSV."""

    try:

        Path(output_path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(
            output_path,
            index=False
        )

        print(
            f"\nCleaned dataset saved to: {output_path}"
        )

    except Exception as error:

        print(f"Error saving dataset: {error}")