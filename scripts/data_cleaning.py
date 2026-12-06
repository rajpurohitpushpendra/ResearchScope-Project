import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "processed" / "research_papers.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "research_papers_clean.csv"

print("Loading research paper dataset...")

df = pd.read_csv(INPUT_FILE)

initial_rows = len(df)

# Clean text columns
text_columns = [
    "paper_id", "doi", "title", "authors",
    "publication_date", "research_field",
    "keywords", "country", "institution", "source"
]

for col in text_columns:
    df[col] = df[col].fillna("").astype(str).str.strip()
    df[col] = df[col].str.replace(r"\s+", " ", regex=True)

# Remove records without titles
df = df[df["title"] != ""]

# Remove duplicate records
df = df.drop_duplicates(subset=["paper_id"], keep="first")

# Remove duplicate DOI values, but preserve missing DOI records
has_doi = df["doi"] != ""
df_with_doi = df[has_doi].drop_duplicates(subset=["doi"], keep="first")
df_without_doi = df[~has_doi]

df = pd.concat([df_with_doi, df_without_doi]).sort_index()

# Convert numeric columns
df["publication_year"] = pd.to_numeric(
    df["publication_year"], errors="coerce"
)

df["citations"] = pd.to_numeric(
    df["citations"], errors="coerce"
).fillna(0).astype(int)

# Handle missing categorical values
df["authors"] = df["authors"].replace("", "Unknown")
df["research_field"] = df["research_field"].replace("", "Unclassified")
df["keywords"] = df["keywords"].replace("", "Unknown")
df["country"] = df["country"].replace("", "Unknown")
df["institution"] = df["institution"].replace("", "Unknown")

# Save cleaned dataset
df.to_csv(OUTPUT_FILE, index=False)

print("\n========== DATA CLEANING REPORT ==========")
print("Original records:", initial_rows)
print("Cleaned records:", len(df))
print("Duplicates / invalid records removed:", initial_rows - len(df))
print("Output file:", OUTPUT_FILE)
print("\nMissing values:")
print(df.isnull().sum())
print("\nDataset shape:", df.shape)
print("\nData cleaning completed successfully!")
