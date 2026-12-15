import os
import sqlite3
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Automated CSV Analyzer",
    page_icon="📊",
    layout="wide"
)

DB_NAME = "analytics.db"
TABLE_NAME = "uploaded_data"

st.title("📊 Automated CSV Data Analysis System")
st.write("Upload, analyse, clean and visualize any CSV dataset.")

st.sidebar.title("Dashboard Menu")
st.sidebar.info("Automated CSV Analytics")


# ==================================================
# 2. DATABASE FUNCTIONS
# ==================================================

def save_database(data):
    conn = sqlite3.connect(DB_NAME)
    try:
        data.to_sql(
            TABLE_NAME,
            conn,
            if_exists="replace",
            index=False
        )
    finally:
        conn.close()


def read_database():
    conn = sqlite3.connect(DB_NAME)
    try:
        return pd.read_sql_query(
            f'SELECT * FROM "{TABLE_NAME}"',
            conn
        )
    finally:
        conn.close()


def database_exists():
    if not os.path.exists(DB_NAME):
        return False

    conn = sqlite3.connect(DB_NAME)
    try:
        result = conn.execute(
            "SELECT name FROM sqlite_master "
            "WHERE type='table' AND name=?",
            (TABLE_NAME,)
        ).fetchone()
        return result is not None
    finally:
        conn.close()


# ==================================================
# 3. CSV UPLOAD
# ==================================================

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload a CSV file to begin.")

else:

    try:
        df = pd.read_csv(uploaded_file)

    except Exception as e:
        st.error(f"CSV loading error: {e}")
        st.stop()

    if df.empty:
        st.error("The uploaded CSV file is empty.")
        st.stop()

    signature = (uploaded_file.name, uploaded_file.size)

    if st.session_state.get("file_signature") != signature:
        st.session_state["file_signature"] = signature
        st.session_state.pop("cleaned_df", None)

    st.success("Dataset uploaded successfully!")

    # ==================================================
    # 4. DATASET PREVIEW
    # ==================================================

    st.header("1. Dataset Preview")

    st.dataframe(df.head(20), use_container_width=True)

    # ==================================================
    # 5. DATASET OVERVIEW
    # ==================================================

    st.header("2. Dataset Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Rows", df.shape[0])
    c2.metric("Total Columns", df.shape[1])
    c3.metric("Missing Values", int(df.isnull().sum().sum()))
    c4.metric("Duplicate Records", int(df.duplicated().sum()))

    st.subheader("Column Information")

    info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values,
        "Missing Values": df.isnull().sum().values,
        "Unique Values": df.nunique().values
    })

    st.dataframe(info, use_container_width=True)

    # ==================================================
    # 6. STATISTICAL ANALYSIS
    # ==================================================

    st.header("3. Statistical Analysis")

    numeric_df = df.select_dtypes(include="number")

    categorical_df = df.select_dtypes(
        include=["object", "category", "bool"]
    )

    if not numeric_df.empty:

        st.subheader("Numerical Statistics")
        st.dataframe(
            numeric_df.describe(),
            use_container_width=True
        )

        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Column Averages")
            st.write(numeric_df.mean())

        with c2:
            st.subheader("Column Totals")
            st.write(numeric_df.sum())

    else:
        st.info("No numeric columns found.")

    # ==================================================
    # 7. CATEGORICAL ANALYSIS
    # ==================================================

    st.header("4. Categorical Analysis")

    if not categorical_df.empty:

        category = st.selectbox(
            "Select categorical column",
            categorical_df.columns
        )

        counts = (
            df[category]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(15)
        )

        st.bar_chart(counts)

    else:
        st.info("No categorical columns found.")

    # ==================================================
    # 8. DATA CLEANING
    # ==================================================

    st.header("5. Data Cleaning")

    if st.button("Clean Dataset"):

        cleaned = df.copy()

        cleaned = cleaned.dropna(how="all")
        cleaned = cleaned.dropna(axis=1, how="all")

        numeric_columns = cleaned.select_dtypes(
            include="number"
        ).columns

        for col in numeric_columns:
            if cleaned[col].isnull().any():
                cleaned[col] = cleaned[col].fillna(
                    cleaned[col].median()
                )

        categorical_columns = cleaned.select_dtypes(
            include=["object", "category", "bool"]
        ).columns

        for col in categorical_columns:
            if cleaned[col].isnull().any():
                modes = cleaned[col].mode()
                if not modes.empty:
                    cleaned[col] = cleaned[col].fillna(
                        modes.iloc[0]
                    )

        before = len(cleaned)
        cleaned = cleaned.drop_duplicates()
        removed = before - len(cleaned)

        st.session_state["cleaned_df"] = cleaned

        st.success("Data cleaning completed!")
        st.write("Duplicate records removed:", removed)
        st.write("Remaining rows:", len(cleaned))
        st.write(
            "Remaining missing values:",
            int(cleaned.isnull().sum().sum())
        )

    cleaned_df = st.session_state.get(
        "cleaned_df",
        df.copy()
    )

    st.subheader("Current Dataset")
    st.dataframe(cleaned_df.head(20), use_container_width=True)

    csv_data = cleaned_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Cleaned CSV",
        data=csv_data,
        file_name="Cleaned_Data.csv",
        mime="text/csv"
    )

    # ==================================================
    # 9. VISUALIZATION - ALL 15 CHARTS
    # ==================================================

    st.header("6. Advanced Data Visualization")

    st.write("Select any one of the 15 visualization types.")

    chart_types = [
        "1. Histogram",
        "2. Box Plot",
        "3. Violin Plot",
        "4. KDE Plot",
        "5. ECDF Plot",
        "6. Bar Chart",
        "7. Pie Chart",
        "8. Count Plot",
        "9. Scatter Plot",
        "10. Line Chart",
        "11. Area Chart",
        "12. Correlation Heatmap",
        "13. Pair Plot",
        "14. Strip Plot",
        "15. Swarm Plot"
    ]

    # All 15 options are placed in this dropdown
    chart_type = st.selectbox(
        "Choose Visualization",
        options=chart_types,
        index=0,
        key="visualization_selector"
    )

    st.info(f"Selected chart: {chart_type}")

    numeric_columns = cleaned_df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = cleaned_df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # 1-5: Single numeric column charts

    if chart_type.startswith((
        "1.", "2.", "3.", "4.", "5."
    )):

        if numeric_columns:

            column = st.selectbox(
                "Select Numeric Column",
                numeric_columns,
                key="numeric_single"
            )

            values = cleaned_df[column].dropna()

            if values.empty:
                st.warning("No usable numeric values.")
            else:
                fig, ax = plt.subplots(figsize=(9, 5))

                if chart_type.startswith("1."):
                    sns.histplot(values, kde=True, ax=ax)

                elif chart_type.startswith("2."):
                    sns.boxplot(x=values, ax=ax)

                elif chart_type.startswith("3."):
                    sns.violinplot(x=values, ax=ax)

                elif chart_type.startswith("4."):
                    if values.nunique() > 1:
                        sns.kdeplot(values, fill=True, ax=ax)
                    else:
                        ax.hist(values)

                elif chart_type.startswith("5."):
                    sns.ecdfplot(values, ax=ax)

                ax.set_title(chart_type)
                st.pyplot(fig)
                plt.close(fig)

        else:
            st.warning("This chart requires numeric columns.")

    # 6-8: Categorical charts

    elif chart_type.startswith(("6.", "7.", "8.")):

        if categorical_columns:

            column = st.selectbox(
                "Select Categorical Column",
                categorical_columns,
                key="category_single"
            )

            values = (
                cleaned_df[column]
                .fillna("Missing")
                .astype(str)
            )

            counts = values.value_counts().head(10)

            fig, ax = plt.subplots(figsize=(9, 5))

            if chart_type.startswith("6."):

                sns.barplot(
                    x=counts.index,
                    y=counts.values,
                    ax=ax
                )

                ax.set_ylabel("Count")
                ax.tick_params(axis="x", rotation=45)

            elif chart_type.startswith("7."):

                ax.pie(
                    counts.values,
                    labels=counts.index,
                    autopct="%1.1f%%"
                )

            elif chart_type.startswith("8."):

                sns.countplot(
                    x=values,
                    order=counts.index,
                    ax=ax
                )

                ax.tick_params(axis="x", rotation=45)

            ax.set_title(chart_type)
            st.pyplot(fig)
            plt.close(fig)

        else:
            st.warning("This chart requires categorical columns.")

    # 9-11: Two numeric column charts

    elif chart_type.startswith(("9.", "10.", "11.")):

        if len(numeric_columns) >= 2:

            c1, c2 = st.columns(2)

            with c1:
                x = st.selectbox(
                    "Select X-axis",
                    numeric_columns,
                    key="chart_x"
                )

            with c2:
                y = st.selectbox(
                    "Select Y-axis",
                    numeric_columns,
                    key="chart_y"
                )

            plot_df = (
                cleaned_df[[x, y]]
                .dropna()
                .sort_values(x)
            )

            if plot_df.empty:
                st.warning("No usable data for this chart.")
            else:
                fig, ax = plt.subplots(figsize=(9, 5))

                if chart_type.startswith("9."):

                    sns.scatterplot(
                        data=plot_df,
                        x=x,
                        y=y,
                        ax=ax
                    )

                elif chart_type.startswith("10."):

                    sns.lineplot(
                        data=plot_df,
                        x=x,
                        y=y,
                        ax=ax
                    )

                elif chart_type.startswith("11."):

                    ax.fill_between(
                        plot_df[x],
                        plot_df[y],
                        alpha=0.4
                    )

                    ax.set_xlabel(x)
                    ax.set_ylabel(y)

                ax.set_title(chart_type)
                st.pyplot(fig)
                plt.close(fig)

        else:
            st.warning(
                "This chart requires at least two numeric columns."
            )

    # 12: Correlation Heatmap

    elif chart_type.startswith("12."):

        if len(numeric_columns) >= 2:

            fig, ax = plt.subplots(figsize=(9, 6))

            sns.heatmap(
                cleaned_df[numeric_columns].corr(),
                annot=True,
                cmap="coolwarm",
                ax=ax
            )

            ax.set_title("Correlation Heatmap")

            st.pyplot(fig)
            plt.close(fig)

        else:
            st.warning(
                "Heatmap requires at least two numeric columns."
            )

    # 13: Pair Plot

    elif chart_type.startswith("13."):

        if len(numeric_columns) >= 2:

            selected = st.multiselect(
                "Select Numeric Columns (Maximum 4)",
                numeric_columns,
                default=numeric_columns[:min(
                    3, len(numeric_columns)
                )],
                key="pair_columns"
            )

            if len(selected) >= 2:

                pair_data = cleaned_df[selected].dropna()

                if len(pair_data) > 500:
                    pair_data = pair_data.sample(
                        500,
                        random_state=42
                    )

                pair_fig = sns.pairplot(pair_data)

                st.pyplot(pair_fig.fig)
                plt.close(pair_fig.fig)

            else:
                st.warning("Select at least two columns.")

        else:
            st.warning(
                "Pair Plot requires at least two numeric columns."
            )

    # 14-15: Strip and Swarm plots

    elif chart_type.startswith(("14.", "15.")):

        if numeric_columns and categorical_columns:

            c1, c2 = st.columns(2)

            with c1:
                y = st.selectbox(
                    "Select Numeric Column",
                    numeric_columns,
                    key="strip_y"
                )

            with c2:
                x = st.selectbox(
                    "Select Categorical Column",
                    categorical_columns,
                    key="strip_x"
                )

            plot_data = cleaned_df[[x, y]].dropna()

            top_categories = (
                plot_data[x]
                .value_counts()
                .head(10)
                .index
            )

            plot_data = plot_data[
                plot_data[x].isin(top_categories)
            ].copy()

            plot_data[x] = plot_data[x].astype(str)

            if chart_type.startswith("15.") and len(plot_data) > 500:
                plot_data = plot_data.sample(
                    500,
                    random_state=42
                )

            fig, ax = plt.subplots(figsize=(9, 5))

            if chart_type.startswith("14."):

                sns.stripplot(
                    data=plot_data,
                    x=x,
                    y=y,
                    ax=ax
                )

            else:

                sns.swarmplot(
                    data=plot_data,
                    x=x,
                    y=y,
                    ax=ax
                )

            ax.tick_params(axis="x", rotation=45)
            ax.set_title(chart_type)

            st.pyplot(fig)
            plt.close(fig)

        else:
            st.warning(
                "This chart requires numeric and categorical columns."
            )

    # ==================================================
    # 10. SQLITE DATABASE MANAGEMENT
    # ==================================================

    st.header("7. Database Management")

    if st.button("Save Dataset to Database"):

        try:
            save_database(cleaned_df)
            st.success("Dataset saved successfully!")
            st.rerun()

        except Exception as e:
            st.error(f"Database error: {e}")

    if database_exists():

        try:
            db_df = read_database()

            st.subheader("View Database Records")

            st.metric("Total Records", len(db_df))

            st.dataframe(
                db_df,
                use_container_width=True
            )

            # Search
            st.subheader("Search Records")

            search_text = st.text_input(
                "Enter a value to search",
                key="database_search"
            )

            if search_text:

                mask = db_df.astype(str).apply(
                    lambda col: col.str.contains(
                        search_text,
                        case=False,
                        na=False,
                        regex=False
                    )
                ).any(axis=1)

                st.dataframe(
                    db_df[mask],
                    use_container_width=True
                )

                st.write("Matching records:", int(mask.sum()))

            # Add, update and delete using editable table
            st.subheader("Manage Database Records")

            edited_df = st.data_editor(
                db_df,
                num_rows="dynamic",
                use_container_width=True,
                key="database_editor"
            )

            if st.button("Save Database Changes"):

                save_database(edited_df)

                st.success("Database changes saved!")
                st.rerun()

        except Exception as e:
            st.error(f"Database error: {e}")

    else:
        st.info("Save a dataset to create your database.")

    # ==================================================
    # 11. FINAL STATUS
    # ==================================================

    st.divider()

    st.header("Analysis Completed!")

    st.success(
        "Your CSV dataset has been processed successfully."
    )