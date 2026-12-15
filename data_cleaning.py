import pandas as pd


def clean_data(df):

    print("\n========== DATA CLEANING ==========")

    # Create a copy so the original data remains unchanged
    cleaned_df = df.copy()

    # 1. Remove completely empty rows
    before_rows = len(cleaned_df)
    cleaned_df = cleaned_df.dropna(how="all")
    print("\nEmpty rows removed:", before_rows - len(cleaned_df))

    # 2. Remove completely empty columns
    before_columns = len(cleaned_df.columns)
    cleaned_df = cleaned_df.dropna(axis=1, how="all")
    print("Empty columns removed:", before_columns - len(cleaned_df.columns))

    # 3. Check missing values
    print("\nMissing values before cleaning:")
    print(cleaned_df.isnull().sum())

    # 4. Fill missing numeric values with median
    numeric_columns = cleaned_df.select_dtypes(include="number").columns

    for column in numeric_columns:
        if cleaned_df[column].isnull().any():
            median_value = cleaned_df[column].median()
            cleaned_df[column] = cleaned_df[column].fillna(median_value)

    # 5. Fill missing categorical values with mode
    categorical_columns = cleaned_df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns

    for column in categorical_columns:
        if cleaned_df[column].isnull().any():
            mode_values = cleaned_df[column].mode()

            if not mode_values.empty:
                cleaned_df[column] = cleaned_df[column].fillna(
                    mode_values.iloc[0]
                )

    # 6. Remove duplicate records
    before_duplicates = len(cleaned_df)
    cleaned_df = cleaned_df.drop_duplicates()
    removed_duplicates = before_duplicates - len(cleaned_df)

    print("\nDuplicate records removed:", removed_duplicates)

    # 7. Final missing values
    print("\nMissing values after cleaning:")
    print(cleaned_df.isnull().sum())

    print("\nFinal dataset shape:", cleaned_df.shape)

    print("\n========== CLEANING COMPLETED ==========")

    return cleaned_df