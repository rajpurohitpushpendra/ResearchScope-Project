import os
import json
import time
import requests
import pandas as pd
from pathlib import Path

BASE_URL = "https://api.openalex.org/works"
API_KEY = os.getenv("OPENALEX_API_KEY", "")

RAW_DIR = Path("data/raw")
PROCESSED_DIR = Path("data/processed")

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

COUNTRIES = {
    "US": "United States", "GB": "United Kingdom",
    "IN": "India", "CN": "China", "DE": "Germany",
    "FR": "France", "CA": "Canada", "AU": "Australia",
    "JP": "Japan", "KR": "South Korea", "IT": "Italy",
    "ES": "Spain", "BR": "Brazil", "NL": "Netherlands",
    "SG": "Singapore", "CH": "Switzerland",
    "SE": "Sweden", "PK": "Pakistan", "BD": "Bangladesh",
    "RU": "Russia", "ZA": "South Africa"
}

def fetch_papers():
    params = {
        "filter": "type:article,from_publication_date:2018-01-01",
        "sort": "cited_by_count:desc",
        "per_page": 200,
        "select": (
            "id,doi,title,publication_year,publication_date,"
            "cited_by_count,authorships,primary_topic,keywords,"
            "primary_location"
        )
    }

    if API_KEY:
        params["api_key"] = API_KEY

    headers = {
        "User-Agent": "ResearchScope/1.0 (academic research analytics)"
    }

    print("Connecting to OpenAlex...")
    response = requests.get(
        BASE_URL, params=params, headers=headers, timeout=60
    )
    response.raise_for_status()

    results = response.json().get("results", [])

    with open(RAW_DIR / "openalex_raw.json", "w") as f:
        json.dump(results, f, indent=2)

    records = []

    for paper in results:
        authors = []
        institutions = []
        countries = []

        for authorship in paper.get("authorships", []):
            author = authorship.get("author") or {}
            name = author.get("display_name")
            if name:
                authors.append(name)

            for institution in authorship.get("institutions", []):
                inst_name = institution.get("display_name")
                country_code = institution.get("country_code")

                if inst_name:
                    institutions.append(inst_name)

                if country_code:
                    countries.append(
                        COUNTRIES.get(country_code, country_code)
                    )

        topic = paper.get("primary_topic") or {}
        topic_name = topic.get("display_name", "Unclassified")

        keywords = [
            item.get("display_name", "")
            for item in paper.get("keywords", [])
            if item.get("display_name")
        ]

        records.append({
            "paper_id": paper.get("id"),
            "doi": paper.get("doi"),
            "title": paper.get("title"),
            "authors": "; ".join(dict.fromkeys(authors)),
            "publication_year": paper.get("publication_year"),
            "publication_date": paper.get("publication_date"),
            "research_field": topic_name,
            "keywords": "; ".join(keywords),
            "citations": paper.get("cited_by_count", 0),
            "country": "; ".join(dict.fromkeys(countries)),
            "institution": "; ".join(dict.fromkeys(institutions)),
            "source": "OpenAlex"
        })

    df = pd.DataFrame(records)

    output = PROCESSED_DIR / "research_papers.csv"
    df.to_csv(output, index=False)

    print("\nDATA COLLECTION SUCCESSFUL")
    print("-" * 40)
    print(f"Records collected: {len(df)}")
    print(f"Saved to: {output}")
    print(f"Raw data: {RAW_DIR / 'openalex_raw.json'}")
    print(f"Unique authors: {df['authors'].nunique()}")
    print(f"Research fields: {df['research_field'].nunique()}")
    print("-" * 40)
    print(df.head(5).to_string(index=False))

if __name__ == "__main__":
    try:
        fetch_papers()
    except requests.exceptions.HTTPError as e:
        print("API HTTP error:", e)
        print("If authentication is required, configure a free OpenAlex API key.")
    except requests.exceptions.RequestException as e:
        print("Network error:", e)
    except Exception as e:
        print("Unexpected error:", e)

