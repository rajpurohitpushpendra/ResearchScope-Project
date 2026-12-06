import streamlit as st
import requests
import pandas as pd
import plotly.express as px
from upload_dashboard import render_upload_dashboard

# ---------------- CONFIG ----------------

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="ResearchScope | Research Analytics",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #e5e7eb;
}
[data-testid="stSidebar"] {
    background: #11182b;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
.metric-card {
    background: linear-gradient(135deg, #17213a, #202d4b);
    border: 1px solid #293958;
    padding: 20px;
    border-radius: 14px;
    min-height: 115px;
}
.metric-label {
    color: #a5b4fc;
    font-size: 14px;
}
.metric-value {
    color: #ffffff;
    font-size: 28px;
    font-weight: 700;
    margin-top: 8px;
}
.section-title {
    color: #e2e8f0;
    font-size: 20px;
    font-weight: 650;
    margin-top: 18px;
}
.small-note {
    color: #94a3b8;
    font-size: 12px;
}
div[data-testid="stPlotlyChart"] {
    background: #11182b;
    border-radius: 12px;
    padding: 8px;
}
</style>
""", unsafe_allow_html=True)


# ---------------- API FUNCTIONS ----------------

@st.cache_data(ttl=60)
def get_api_data(endpoint, params=None):
    response = requests.get(
        f"{API_URL}{endpoint}",
        params=params,
        timeout=15
    )
    response.raise_for_status()
    return response.json()


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ---------------- HEADER ----------------

st.markdown("# 📚 ResearchScope")
st.markdown(
    "<p style='color:#94a3b8;'>Research Paper Analytics & Visualization Dashboard</p>",
    unsafe_allow_html=True
)


# ---------------- DATASET MODE ----------------

mode = st.sidebar.radio(
    "Select Dataset",
    ["Original ResearchScope Dataset", "Upload Your Own Dataset"]
)

if mode == "Upload Your Own Dataset":
    render_upload_dashboard()
    st.markdown("---")
    st.caption("ResearchScope | Custom Dataset Analytics")
    st.stop()


try:
    health = get_api_data("/health")

    if health["status"] != "healthy":
        st.error("Backend is not healthy.")
        st.stop()

except Exception as e:
    st.error("Cannot connect to FastAPI backend.")
    st.code(str(e))
    st.info("Make sure FastAPI is running on port 8000.")
    st.stop()


# ---------------- SIDEBAR FILTERS ----------------

filters = get_api_data("/filters")

st.sidebar.markdown("## ResearchScope")
st.sidebar.caption("Explore research publications")

years = filters["years"]
fields = ["All"] + filters["fields"]
countries = ["All"] + filters["countries"]

selected_year = st.sidebar.selectbox(
    "Publication Year",
    ["All"] + years
)

selected_field = st.sidebar.selectbox(
    "Research Field",
    fields
)

selected_country = st.sidebar.selectbox(
    "Country",
    countries
)

if st.sidebar.button("Reset Filters", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

params = {}

if selected_year != "All":
    params["year"] = selected_year

if selected_field != "All":
    params["field"] = selected_field

if selected_country != "All":
    params["country"] = selected_country


# ---------------- FETCH ANALYTICS ----------------

summary = get_api_data("/analytics/summary", params)
year_data = get_api_data("/analytics/publications", params)
field_data = get_api_data("/analytics/fields", params)
country_data = get_api_data("/analytics/countries", params)
keyword_data = get_api_data("/analytics/keywords", params)
institution_data = get_api_data("/analytics/institutions", params)
citation_data = get_api_data("/analytics/citations", params)
paper_data = get_api_data("/papers", {**params, "limit": 200})


# ---------------- KPI CARDS ----------------

st.markdown("### Research Overview")

c1, c2, c3, c4 = st.columns(4)

with c1:
    metric_card("Total Papers", f"{summary['total_papers']:,}")

with c2:
    metric_card("Total Citations", f"{summary['total_citations']:,}")

with c3:
    metric_card("Research Fields", f"{summary['total_research_fields']:,}")

with c4:
    metric_card("Countries", f"{summary['total_countries']:,}")


st.markdown("")


# ---------------- PUBLICATIONS TREND ----------------

st.markdown("### Publication Trends")

if year_data:
    year_df = pd.DataFrame(year_data)

    fig = px.line(
        year_df,
        x="publication_year",
        y="publications",
        markers=True,
        labels={
            "publication_year": "Publication Year",
            "publications": "Number of Papers"
        },
        template="plotly_dark"
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=9)
    )

    fig.update_layout(
        paper_bgcolor="#11182b",
        plot_bgcolor="#11182b",
        font_color="#e5e7eb",
        margin=dict(l=20, r=20, t=30, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No publication data available for these filters.")


# ---------------- FIELD AND COUNTRY CHARTS ----------------

left, right = st.columns(2)

with left:
    st.markdown("### Top Research Fields")

    if field_data:
        field_df = pd.DataFrame(field_data)

        fig = px.bar(
            field_df,
            x="papers",
            y="research_field",
            orientation="h",
            template="plotly_dark",
            labels={
                "papers": "Number of Papers",
                "research_field": "Research Field"
            }
        )

        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb",
            yaxis={"categoryorder": "total ascending"},
            margin=dict(l=10, r=10, t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No field data available.")


with right:
    st.markdown("### Top Contributing Countries")

    if country_data:
        country_df = pd.DataFrame(country_data)

        fig = px.bar(
            country_df,
            x="papers",
            y="country",
            orientation="h",
            template="plotly_dark",
            labels={
                "papers": "Number of Papers",
                "country": "Country"
            }
        )

        fig.update_layout(
            paper_bgcolor="#11182b",
            plot_bgcolor="#11182b",
            font_color="#e5e7eb",
            yaxis={"categoryorder": "total ascending"},
            margin=dict(l=10, r=10, t=20, b=20)
        )

        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No country data available.")


# ---------------- KEYWORDS ----------------

st.markdown("### Popular Research Keywords")

if keyword_data:
    keyword_df = pd.DataFrame(keyword_data)

    fig = px.bar(
        keyword_df,
        x="keyword",
        y="count",
        template="plotly_dark",
        labels={
            "keyword": "Keyword",
            "count": "Frequency"
        }
    )

    fig.update_layout(
        paper_bgcolor="#11182b",
        plot_bgcolor="#11182b",
        font_color="#e5e7eb",
        xaxis_tickangle=-35,
        margin=dict(l=10, r=10, t=20, b=80)
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------- INSTITUTIONS ----------------

st.markdown("### Leading Research Institutions")

if institution_data:
    institution_df = pd.DataFrame(institution_data)

    fig = px.bar(
        institution_df,
        x="papers",
        y="institution",
        orientation="h",
        template="plotly_dark",
        labels={
            "papers": "Number of Papers",
            "institution": "Institution"
        }
    )

    fig.update_layout(
        paper_bgcolor="#11182b",
        plot_bgcolor="#11182b",
        font_color="#e5e7eb",
        yaxis={"categoryorder": "total ascending"},
        margin=dict(l=10, r=10, t=20, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------- TOP CITED PAPERS ----------------

st.markdown("### Most Cited Research Papers")

if citation_data:
    citation_df = pd.DataFrame(citation_data)

    st.dataframe(
        citation_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "title": "Research Paper",
            "authors": "Authors",
            "publication_year": "Year",
            "citations": st.column_config.NumberColumn(
                "Citations",
                format="%d"
            ),
            "research_field": "Research Field"
        }
    )


# ---------------- COMPLETE DATASET ----------------

st.markdown("### Research Paper Dataset")

if paper_data["papers"]:
    papers_df = pd.DataFrame(paper_data["papers"])

    st.caption(f"Showing {len(papers_df)} papers out of {paper_data['total']} matching records.")

    st.dataframe(
        papers_df,
        use_container_width=True,
        hide_index=True
    )

    csv_data = papers_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Research Dataset (CSV)",
        data=csv_data,
        file_name="researchscope_filtered_papers.csv",
        mime="text/csv"
    )
else:
    st.info("No papers match the selected filters.")


# ---------------- FOOTER ----------------

st.markdown("---")
st.markdown(
    "<p class='small-note'>ResearchScope | Built with Python, FastAPI, Streamlit, Pandas and Plotly</p>",
    unsafe_allow_html=True
)
