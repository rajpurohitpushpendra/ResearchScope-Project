# ResearchScope – Research Paper Analytics & Visualization Dashboard

ResearchScope is a Python-based research analytics platform that collects, cleans, processes, and visualizes research paper metadata. It provides an interactive dashboard to explore publication trends, research fields, citations, authors, countries, institutions, and keywords.

The platform also supports uploading custom CSV and Excel datasets for research analytics.

## Features

- **Research Data Collection:** Fetch research paper metadata using the OpenAlex API.
- **Data Preprocessing:** Handle missing values, duplicates, and inconsistent data.
- **Interactive Dashboard:** Explore research data through charts, tables, filters, and summary metrics.
- **Custom Dataset Upload:** Upload CSV and Excel files for analysis.
- **Research Analytics:** Analyze publication trends, research fields, citations, countries, institutions, and keywords.
- **REST API:** Access research records and analytics through FastAPI endpoints.
- **CSV Export:** Download filtered research data.

- ## 👥 Team & Contributors

**1. Pushpendra Rajpurohit**
- Role: Backend & Data Processing
- OpenAlex API Integration
- Data Cleaning & Preprocessing
- FastAPI Backend & Analytics Logic
- Backend Testing

**2. Gourav Singh**
- GitHub: [gourav-singh01](https://github.com/gourav-singh01)
- Role: Frontend & Dashboard Development
- Streamlit Dashboard & UI Design
- Interactive Visualizations & Filters
- CSV/Excel Upload Workflow
- Dashboard Testing

**Project:** ResearchScope – Research Paper Analytics Dashboard  
**Tech Stack:** Python, Streamlit, FastAPI, Pandas, OpenAlex API

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Data Processing | Pandas |
| Data Visualization | Plotly |
| Dashboard | Streamlit |
| Backend | FastAPI |
| API Server | Uvicorn |
| Data Source | OpenAlex API |
| File Support | CSV, Excel |
| Excel Processing | OpenPyXL |

## Project Structure

```text
ResearchScope/
├── backend/
│   ├── __init__.py
│   ├── main.py
│   └── analytics.py
├── dashboard/
│   ├── app.py
│   ├── data_utils.py
│   └── upload_dashboard.py
├── data/
│   ├── raw/
│   └── processed/
├── scripts/
│   ├── fetch_data.py
│   └── data_cleaning.py
├── requirements.txt
├── .gitignore
└── README.md

```

## Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/rajpurohitpushpendra/ResearchScope-Project.git
cd ResearchScope-Project
