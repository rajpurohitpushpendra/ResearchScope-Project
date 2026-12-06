from typing import Optional
import json

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.analytics import (
    load_data,
    get_summary,
    publications_by_year,
    top_research_fields,
    top_cited_papers,
    top_countries,
    top_institutions,
    top_keywords
)

app = FastAPI(
    title="ResearchScope API",
    description="Research Paper Analytics and Visualization Dashboard API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


def get_filtered_data(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None,
    institution: Optional[str] = None,
    keyword: Optional[str] = None
):
    df = load_data()

    if year is not None:
        df = df[df["publication_year"] == year]

    if field:
        df = df[df["research_field"].str.contains(field, case=False, na=False)]

    if country:
        df = df[df["country"].str.contains(country, case=False, na=False)]

    if institution:
        df = df[df["institution"].str.contains(institution, case=False, na=False)]

    if keyword:
        df = df[df["keywords"].str.contains(keyword, case=False, na=False)]

    return df


@app.get("/")
def home():
    return {
        "message": "Welcome to ResearchScope API",
        "status": "running",
        "documentation": "/docs"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "dataset": "loaded",
        "total_records": len(load_data())
    }


@app.get("/papers")
def get_papers(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None,
    institution: Optional[str] = None,
    keyword: Optional[str] = None,
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0)
):
    df = get_filtered_data(year, field, country, institution, keyword)

    total = len(df)
    records = json.loads(df.iloc[offset:offset + limit].to_json(orient="records"))

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "papers": records
    }


@app.get("/analytics/summary")
def summary(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None,
    institution: Optional[str] = None,
    keyword: Optional[str] = None
):
    df = get_filtered_data(year, field, country, institution, keyword)
    return get_summary(df)


@app.get("/analytics/publications")
def publications(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None,
    institution: Optional[str] = None,
    keyword: Optional[str] = None
):
    df = get_filtered_data(year, field, country, institution, keyword)
    return publications_by_year(df)


@app.get("/analytics/fields")
def fields(
    year: Optional[int] = None,
    country: Optional[str] = None,
    keyword: Optional[str] = None
):
    df = get_filtered_data(year=year, country=country, keyword=keyword)
    return top_research_fields(df)


@app.get("/analytics/citations")
def citations(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None
):
    df = get_filtered_data(year=year, field=field, country=country)
    return top_cited_papers(df)


@app.get("/analytics/countries")
def countries(
    year: Optional[int] = None,
    field: Optional[str] = None
):
    df = get_filtered_data(year=year, field=field)
    return top_countries(df)


@app.get("/analytics/institutions")
def institutions(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None
):
    df = get_filtered_data(year=year, field=field, country=country)
    return top_institutions(df)


@app.get("/analytics/keywords")
def keywords(
    year: Optional[int] = None,
    field: Optional[str] = None,
    country: Optional[str] = None
):
    df = get_filtered_data(year=year, field=field, country=country)
    return top_keywords(df)


@app.get("/filters")
def available_filters():
    df = load_data()

    return {
        "years": sorted(df["publication_year"].dropna().astype(int).unique().tolist()),
        "fields": sorted(df["research_field"].dropna().unique().tolist()),
        "countries": sorted(
            country for country in df["country"].dropna().unique().tolist()
            if country != "Unknown"
        ),
        "institutions": sorted(
            institution for institution in df["institution"].dropna().unique().tolist()
            if institution != "Unknown"
        )
    }
