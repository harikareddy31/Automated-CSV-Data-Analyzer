import pandas as pd


def analyze_data(df):

    print("\n========== AUTOMATIC DATA ANALYSIS ==========")

    # 1. Dataset overview
    print("\n1. DATASET OVERVIEW")
    print("Total Rows:", df.shape[0])
    print("Total Columns:", df.shape[1])
    print("Total Cells:", df.size)

    print("\nColumn Names:")
    print(df.columns.tolist())

    # 2. Data types
    print("\n2. DATA TYPES")
    print(df.dtypes)

    numeric_data = df.select_dtypes(include="number")
    categorical_data = df.select_dtypes(include=["object", "category", "bool"])

    # 3. Numeric statistics
    print("\n3. NUMERIC STATISTICS")

    if not numeric_data.empty:
        print(numeric_data.describe())
    else:
        print("No numeric columns found.")

    # 4. Categorical analysis
    print("\n4. CATEGORICAL ANALYSIS")

    if not categorical_data.empty:
        for column in categorical_data.columns:
            print(f"\nColumn: {column}")
            print(categorical_data[column].value_counts().head(10))
    else:
        print("No categorical columns found.")

    # 5. Column totals
    print("\n5. NUMERIC COLUMN TOTALS")

    if not numeric_data.empty:
        print(numeric_data.sum())
    else:
        print("No numeric columns found.")

    # 6. Column averages
    print("\n6. NUMERIC COLUMN AVERAGES")

    if not numeric_data.empty:
        print(numeric_data.mean())
    else:
        print("No numeric columns found.")

    # 7. Highest and lowest values
    print("\n7. HIGHEST AND LOWEST VALUES")

    for column in numeric_data.columns:
        print(f"\n{column}")
        print("Maximum:", numeric_data[column].max())
        print("Minimum:", numeric_data[column].min())

    # 8. Missing values
    print("\n8. MISSING VALUE ANALYSIS")
    print(df.isnull().sum())

    # 9. Duplicate records
    print("\n9. DUPLICATE RECORDS")
    print("Total Duplicates:", df.duplicated().sum())

    # 10. Unique values
    print("\n10. UNIQUE VALUES")

    for column in df.columns:
        print(column, ":", df[column].nunique())

    # 11. Correlation analysis
    print("\n11. CORRELATION ANALYSIS")

    if len(numeric_data.columns) >= 2:
        print(numeric_data.corr())
    else:
        print("At least two numeric columns are required.")

    # 12. Automatic insights
    print("\n12. AUTOMATIC INSIGHTS")

    print("Dataset contains", df.shape[0], "records.")

    if not numeric_data.empty:
        average_values = numeric_data.mean()
        highest_average_column = average_values.idxmax()

        print(
            "Column with highest average:",
            highest_average_column
        )

        for column in numeric_data.columns:
            print(
                f"Average of {column}: "
                f"{numeric_data[column].mean():.2f}"
            )

    print("\n========== ANALYSIS COMPLETED ==========")