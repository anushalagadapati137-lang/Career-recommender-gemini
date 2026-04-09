import os
import requests
from dotenv import load_dotenv

load_dotenv()
SERPAPI_KEY = os.getenv("SERPAPI_KEY", "e2a5658bea952e143056b3c7aaf41ff5beef004bca597c9a3169b8e889a76455")

SAMPLE_JOBS = [
    {"title": "Data Scientist", "company": "Google", "location": "Hyderabad, India",
     "description": "Python, machine learning, TensorFlow, SQL, pandas, deep learning, NLP, statistics, A/B testing, data visualization, scikit-learn, BigQuery, GCP."},
    {"title": "ML Engineer", "company": "Amazon", "location": "Bangalore, India",
     "description": "Python, PyTorch, AWS, Docker, Kubernetes, MLflow, CI/CD, REST API, distributed computing, machine learning, deep learning."},
    {"title": "NLP Engineer", "company": "Microsoft", "location": "Hyderabad, India",
     "description": "Python, transformers, BERT, GPT, LangChain, RAG, Hugging Face, spaCy, Azure, FastAPI, NLP, machine learning."},
    {"title": "Data Engineer", "company": "Flipkart", "location": "Bangalore, India",
     "description": "Python, Spark, Kafka, Airflow, SQL, dbt, Snowflake, BigQuery, AWS, Docker, ETL, data pipeline."},
    {"title": "AI Research Scientist", "company": "Google DeepMind", "location": "Remote",
     "description": "Python, deep learning, PyTorch, reinforcement learning, LLM, NLP, statistics, Gemini, Vertex AI, GCP, research."},
    {"title": "Business Analyst", "company": "Infosys", "location": "Pune, India",
     "description": "SQL, Excel, Tableau, Power BI, communication, agile, scrum, project management, stakeholder management."},
    {"title": "Cloud / DevOps Engineer", "company": "TCS", "location": "Mumbai, India",
     "description": "AWS, Azure, GCP, Terraform, Kubernetes, Docker, CI/CD, Jenkins, bash, networking, security."},
    {"title": "Full Stack Developer", "company": "Wipro", "location": "Chennai, India",
     "description": "React, Node.js, Python, FastAPI, PostgreSQL, Docker, REST API, TypeScript, AWS, javascript."},
]


def fetch_jobs(query: str = "Data Scientist", location: str = "India") -> list:
    if SERPAPI_KEY and len(SERPAPI_KEY) > 10:
        try:
            resp = requests.get("https://serpapi.com/search", params={
                "engine": "google_jobs",
                "q": query,
                "location": location,
                "api_key": SERPAPI_KEY,
                "num": 10,
            }, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            jobs = []
            for item in data.get("jobs_results", []):
                jobs.append({
                    "title":       item.get("title", ""),
                    "company":     item.get("company_name", ""),
                    "location":    item.get("location", location),
                    "description": item.get("description", ""),
                })
            if jobs:
                print(f"[SerpAPI] Got {len(jobs)} live jobs for '{query}'")
                return jobs
        except Exception as e:
            print(f"[SerpAPI error] {e}")

    print("[Info] Using sample jobs dataset.")
    query_lower = query.lower()
    filtered = [j for j in SAMPLE_JOBS if any(
        w in j["title"].lower() or w in j["description"].lower()
        for w in query_lower.split()
    )]
    return filtered if filtered else SAMPLE_JOBS
