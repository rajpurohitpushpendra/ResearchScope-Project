import streamlit as st
import pandas as pd
import plotly.express as px
import re

from data_utils import (
    read_uploaded_file,
    suggest_column,
    normalize_dataset
)


def render_upload_dashboard():

    st.markdown("## Upload Your Research Dataset")
    st.caption("Upload CSV or Excel files to generate analytics dynamically.")

    uploaded_file = st.file_uploader(
        "Choose CSV or Excel file",
        type=["csv", "xlsx"]
    )

    if uploaded_file is None:
        st.info("Upload a CSV or XLSX file to get started.")
        return

    try:
        uploaded_file.seek(0)
        raw_df = read_uploaded_file(uploaded_file)
    except Exception as e:
        st.error(f"Could not read file: {e}")
        return

    if raw_df.empty:
        st.warning("The uploaded file is empty.")
        return

    st.success(
        f"File loaded: {len(raw_df):,} rows and {len(raw_df.columns)} columns"
    )

    st.markdown("### Original Data Preview")
    st.dataframe(raw_df.head(10), use_container_width=True)

    targets = [
        "title",
        "authors",
        "publication_year",
        "research_field",
        "keywords",
        "citations",
        "country",
        "institution",
        "doi",
        "paper_id"
    ]

    mapping = {}

    st.markdown("### Column Mapping")
    st.caption("Automatically detected columns. You can change them manually.")

    with st.expander("Review and adjust column mapping", expanded=True):

        for target in targets:
            detected = suggest_column(raw_df.columns, target)
            options = ["Not mapped"] + list(raw_df.columns)

            default_index = (
                options.index(detected)
                if detected in options
                else 0
            )

            selected = st.selectbox(
                target.replace("_", " ").title(),
                options,
                index=default_index,
                key=f"upload_mapping_{target}"
            )

            mapping[target] = (
                selected if selected != "Not mapped" else None
            )

    if not mapping["title"]:
        st.error("A Title column is required to analyze research papers.")
        return

    try:
        cleaned_df, report = normalize_dataset(raw_df, mapping)
    except Exception as e:
        st.error(f"Dataset processing failed: {e}")
        return

    if cleaned_df.empty:
        st.warning("No valid research paper records were found.")
        return

    st.markdown("### Cleaned Data Preview")
    st.caption(
        f"{report['cleaned_rows']} records retained | "
        f"{report['removed_duplicates']} duplicate records removed"
    )

    edited_df = st.data_editor(
        cleaned_df,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        key="uploaded_research_editor"
    )

    df = edited_df.copy()

    if df.empty:
        st.warning("The dataset has no records.")
        return

    # Convert numeric fields safely
    df["citations"] = pd.to_numeric(
        df["citations"], errors="coerce"
    ).fillna(0)

    df["publication_year"] = pd.to_numeric(
        df["publication_year"], errors="coerce"
    )

    # Filters
    st.sidebar.markdown("---")
    st.sidebar.markdown("## Uploaded Dataset Filters")

    years = sorted(
        df["publication_year"].dropna().astype(int).unique().tolist()
    )

    fields = sorted(
        df["research_field"].dropna().astype(str).unique().tolist()
    )

    countries = sorted(
        df["country"].dropna().astype(str).unique().tolist()
    )

    selected_years = st.sidebar.multiselect(
        "Publication Year",
        years,
        default=years
    )

    selected_fields = st.sidebar.multiselect(
        "Research Field",
        fields,
        default=fields
    )

    selected_countries = st.sidebar.multiselect(
        "Country",
        countries,
        default=countries
    )

    filtered = df.copy()

    if selected_years:
        filtered = filtered[
            filtered["publication_year"].isin(selected_years)
        ]
    else:
        filtered = filtered.iloc[0:0]

    if selected_fields:
        filtered = filtered[
            filtered["research_field"].isin(selected_fields)
        ]
    else:
        filtered = filtered.iloc[0:0]

    if selected_countries:
        filtered = filtered[
            filtered["country"].isin(selected_countries)
        ]
    else:
        filtered = filtered.iloc[0:0]

    st.markdown("---")
    st.markdown("## Uploaded Dataset Analytics")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Papers", f"{len(filtered):,}")
    c2.metric("Total Citations", f"{filtered['citations'].sum():,.0f}")
    c3.metric(
        "Research Fields",
        filtered["research_field"].nunique()
    )
    c4.metric(
        "Countries",
        filtered["country"].nunique()
    )

    if filtered.empty:
        st.warning("No records match the selected filters.")
        return

    # Publication trends
    st.markdown("### Publication Trends")

    year_df = (
        filtered.dropna(subset=["publication_year"])
        .groupby("publication_year")
        .size()
        .reset_index(name="publications")
    )

    if not year_df.empty:
        fig = px.line(
            year_df,
            x="publication_year",
            y="publications",
            markers=True,
            template="plotly_dark",
            title="Publications by Year"
        )
        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb"
        )
        st.plotly_chart(fig, use_container_width=True)

    # Research fields and countries
    left, right = st.columns(2)

    with left:
        st.markdown("### Top Research Fields")

        field_df = (
            filtered.groupby("research_field")
            .size()
            .reset_index(name="papers")
            .sort_values("papers", ascending=False)
            .head(10)
        )

        fig = px.bar(
            field_df,
            x="papers",
            y="research_field",
            orientation="h",
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb",
            yaxis={"categoryorder": "total ascending"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("### Top Countries")

        country_df = (
            filtered.groupby("country")
            .size()
            .reset_index(name="papers")
            .sort_values("papers", ascending=False)
            .head(10)
        )

        fig = px.bar(
            country_df,
            x="papers",
            y="country",
            orientation="h",
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb",
            yaxis={"categoryorder": "total ascending"}
        )
        st.plotly_chart(fig, use_container_width=True)

    # Keywords
    st.markdown("### Popular Research Keywords")

    keyword_series = (
        filtered["keywords"]
        .dropna()
        .astype(str)
        .str.split(r"[;,|]")
        .explode()
        .str.strip()
    )

    keyword_series = keyword_series[
        (keyword_series != "") &
        (keyword_series.str.lower() != "unknown")
    ]

    if not keyword_series.empty:
        keyword_df = (
            keyword_series.value_counts()
            .head(15)
            .reset_index()
        )
        keyword_df.columns = ["keyword", "count"]

        fig = px.bar(
            keyword_df,
            x="keyword",
            y="count",
            template="plotly_dark"
        )
        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb",
            xaxis_tickangle=-35
        )
        st.plotly_chart(fig, use_container_width=True)

    # Top cited papers
    st.markdown("### Most Cited Research Papers")

    top_papers = filtered.sort_values(
        "citations", ascending=False
    ).head(10)

    st.dataframe(
        top_papers[
            ["title", "authors", "publication_year", "citations", "research_field"]
        ],
        use_container_width=True,
        hide_index=True
    )

    # Complete filtered dataset
    st.markdown("### Filtered Dataset")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    csv_data = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Analyzed Dataset (CSV)",
        data=csv_data,
        file_name="researchscope_uploaded_analysis.csv",
        mime="text/csv"
    )
