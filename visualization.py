import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


def visualize_data(df):

    print("\n========== DATA VISUALIZATION ==========")

    # Create folder for charts
    os.makedirs("charts", exist_ok=True)

    numeric_columns = df.select_dtypes(include="number").columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    chart_count = 0

    def save_chart(name):
        nonlocal chart_count

        plt.tight_layout()
        plt.savefig(f"charts/{name}.png")
        plt.show()
        plt.close()

        chart_count += 1
        print(f"{chart_count}. {name} created successfully!")

    # 1. Histograms
    for column in numeric_columns:
        plt.figure(figsize=(7, 4))
        sns.histplot(df[column].dropna(), kde=True)
        plt.title(f"Histogram - {column}")
        plt.xlabel(column)
        plt.ylabel("Frequency")
        save_chart(f"histogram_{column}")

    # 2. Box plots
    for column in numeric_columns:
        plt.figure(figsize=(7, 4))
        sns.boxplot(x=df[column])
        plt.title(f"Box Plot - {column}")
        save_chart(f"boxplot_{column}")

    # 3. Bar charts
    for column in categorical_columns:
        counts = df[column].value_counts().head(10)

        if not counts.empty:
            plt.figure(figsize=(8, 4))
            sns.barplot(x=counts.index.astype(str), y=counts.values)
            plt.title(f"Bar Chart - {column}")
            plt.xticks(rotation=45, ha="right")
            plt.ylabel("Count")
            save_chart(f"bar_{column}")

    # 4. Pie charts
    for column in categorical_columns:
        counts = df[column].value_counts().head(8)

        if not counts.empty:
            plt.figure(figsize=(6, 6))
            plt.pie(
                counts.values,
                labels=counts.index.astype(str),
                autopct="%1.1f%%"
            )
            plt.title(f"Pie Chart - {column}")
            save_chart(f"pie_{column}")

    # 5. Scatter plots
    if len(numeric_columns) >= 2:
        x = numeric_columns[0]
        y = numeric_columns[1]

        plt.figure(figsize=(7, 4))
        sns.scatterplot(data=df, x=x, y=y)
        plt.title(f"Scatter Plot - {x} vs {y}")
        save_chart("scatter_plot")

    # 6. Correlation heatmap
    if len(numeric_columns) >= 2:
        plt.figure(figsize=(8, 5))
        sns.heatmap(
            df[numeric_columns].corr(),
            annot=True,
            cmap="coolwarm"
        )
        plt.title("Correlation Heatmap")
        save_chart("correlation_heatmap")

    # 7. Line chart
    if len(numeric_columns) >= 2:
        plt.figure(figsize=(8, 4))
        plt.plot(df[numeric_columns[0]], label=numeric_columns[0])
        plt.plot(df[numeric_columns[1]], label=numeric_columns[1])
        plt.title("Line Chart")
        plt.legend()
        save_chart("line_chart")

    # 8. Violin plot
    for column in numeric_columns:
        plt.figure(figsize=(7, 4))
        sns.violinplot(x=df[column])
        plt.title(f"Violin Plot - {column}")
        save_chart(f"violin_{column}")

    # 9. Count plots
    for column in categorical_columns:
        plt.figure(figsize=(8, 4))
        sns.countplot(
            data=df,
            x=column,
            order=df[column].value_counts().head(10).index
        )
        plt.title(f"Count Plot - {column}")
        plt.xticks(rotation=45, ha="right")
        save_chart(f"count_{column}")

    # 10. Pair plot
    if len(numeric_columns) >= 2:
        selected = numeric_columns[:4]
        pair = sns.pairplot(df[selected].dropna())
        pair.fig.suptitle("Pair Plot", y=1.02)
        pair.savefig("charts/pair_plot.png")
        plt.close(pair.fig)
        chart_count += 1
        print("Pair plot created successfully!")

    print("\nTotal charts created:", chart_count)
    print("Charts saved inside the charts folder.")