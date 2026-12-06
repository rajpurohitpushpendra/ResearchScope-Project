import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = BASE_DIR / "data" / "processed" / "research_papers_clean.csv"


def load_data():
    return pd.read_csv(DATA_FILE)


def get_summary(df):
    return {
        "total_papers": int(len(df)),
        "total_citations": int(df["citations"].sum()),
        "average_citations": round(float(df["citations"].mean()), 2),
        "total_research_fields": int(df["research_field"].nunique()),
        "total_countries": int(df[df["country"] != "Unknown"]["country"].nunique()),
        "total_institutions": int(df[df["institution"] != "Unknown"]["institution"].nunique()),
        "year_range": [
            int(df["publication_year"].min()),
            int(df["publication_year"].max())
        ]
    }


def publications_by_year(df):
    result = (
        df.groupby("publication_year")
        .size()
        .reset_index(name="publications")
        .sort_values("publication_year")
    )
    return result.to_dict(orient="records")


def top_research_fields(df, limit=10):
    result = (
        df["research_field"]
        .value_counts()
        .head(limit)
        .reset_index()
    )
    result.columns = ["research_field", "papers"]
    return result.to_dict(orient="records")


def top_cited_papers(df, limit=10):
    result = df.nlargest(limit, "citations")[
        ["title", "authors", "publication_year", "citations", "research_field"]
    ]
    return result.to_dict(orient="records")


def top_countries(df, limit=10):
    result = (
        df[df["country"] != "Unknown"]["country"]
        .value_counts()
        .head(limit)
        .reset_index()
    )
    result.columns = ["country", "papers"]
    return result.to_dict(orient="records")


def top_institutions(df, limit=10):
    result = (
        df[df["institution"] != "Unknown"]["institution"]
        .value_counts()
        .head(limit)
        .reset_index()
    )
    result.columns = ["institution", "papers"]
    return result.to_dict(orient="records")


def top_keywords(df, limit=15):
    keywords = (
        df["keywords"]
        .dropna()
        .astype(str)
        .str.split(";")
        .explode()
        .str.strip()
    )

    keywords = keywords[
        (keywords != "") & (keywords.str.lower() != "unknown")
    ]

    result = keywords.value_counts().head(limit).reset_index()
    result.columns = ["keyword", "count"]

    return result.to_dict(orient="records")


if __name__ == "__main__":
    data = load_data()

    print("\n========== RESEARCHSCOPE EDA REPORT ==========")

    print("\nSUMMARY:")
    print(get_summary(data))

    print("\nPUBLICATIONS BY YEAR:")
    print(publications_by_year(data))

    print("\nTOP RESEARCH FIELDS:")
    print(top_research_fields(data))

    print("\nTOP 5 CITED PAPERS:")
    print(top_cited_papers(data, 5))

    print("\nTOP COUNTRIES:")
    print(top_countries(data))

    print("\nTOP KEYWORDS:")
    print(top_keywords(data))

    print("\nEDA completed successfully!")
