import re
import pandas as pd

ALIASES = {
    "title": ["title", "paper_title", "research_title", "article_title", "name"],
    "authors": ["authors", "author", "researchers", "author_names"],
    "publication_year": ["publication_year", "year", "published_year", "publication_date", "date"],
    "research_field": ["research_field", "field", "subject", "category", "discipline", "topic"],
    "keywords": ["keywords", "keyword", "tags", "research_keywords"],
    "citations": ["citations", "citation_count", "cited_by_count", "citation"],
    "country": ["country", "countries", "nation", "author_country"],
    "institution": ["institution", "university", "organization", "affiliation"],
    "doi": ["doi", "digital_object_identifier"],
    "paper_id": ["paper_id", "id", "work_id", "record_id"]
}


def normalize_name(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def suggest_column(columns, target):
    normalized = {normalize_name(c): c for c in columns}

    for alias in ALIASES[target]:
        if normalize_name(alias) in normalized:
            return normalized[normalize_name(alias)]

    return None


def read_uploaded_file(uploaded_file):
    filename = uploaded_file.name.lower()

    if filename.endswith(".csv"):
        try:
            return pd.read_csv(uploaded_file, encoding="utf-8-sig")
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            return pd.read_csv(uploaded_file, encoding="latin-1")

    if filename.endswith(".xlsx"):
        return pd.read_excel(uploaded_file, engine="openpyxl")

    raise ValueError("Please upload a CSV or XLSX file.")


def normalize_dataset(raw_df, mapping):
    defaults = {
        "title": "",
        "authors": "Unknown",
        "publication_year": None,
        "research_field": "Unclassified",
        "keywords": "Unknown",
        "citations": 0,
        "country": "Unknown",
        "institution": "Unknown",
        "doi": "",
        "paper_id": ""
    }

    df = pd.DataFrame(index=raw_df.index)

    for target, default in defaults.items():
        source = mapping.get(target)
        df[target] = raw_df[source] if source in raw_df.columns else default

    text_columns = [
        "title", "authors", "research_field", "keywords",
        "country", "institution", "doi", "paper_id"
    ]

    for col in text_columns:
        df[col] = df[col].fillna(defaults[col]).astype(str).str.strip()

    year_source = mapping.get("publication_year")

    if year_source and year_source in raw_df.columns:
        if year_source.lower() in ["date", "publication_date", "published_date"]:
            df["publication_year"] = pd.to_datetime(
                raw_df[year_source], errors="coerce"
            ).dt.year
        else:
            df["publication_year"] = pd.to_numeric(
                raw_df[year_source], errors="coerce"
            )

    df["citations"] = pd.to_numeric(
        df["citations"], errors="coerce"
    ).fillna(0)

    df = df[df["title"] != ""].copy()

    before = len(df)
    df = df.drop_duplicates(subset=["title"], keep="first")

    for col in ["authors", "research_field", "keywords", "country", "institution"]:
        df[col] = df[col].replace("", defaults[col])

    df["paper_id"] = df["paper_id"].replace("", pd.NA)
    df["paper_id"] = df["paper_id"].fillna(
        pd.Series(
            [f"UPLOAD-{i}" for i in range(len(df))],
            index=df.index
        )
    )

    df["publication_year"] = pd.to_numeric(
        df["publication_year"], errors="coerce"
    ).astype("Int64")

    df["citations"] = df["citations"].astype(int)

    report = {
        "cleaned_rows": len(df),
        "removed_duplicates": before - len(df)
    }

    return df.reset_index(drop=True), report
