import re
import pdfplumber
import docx
from pathlib import Path

SKILLS_DB = [
    "python","java","javascript","typescript","c++","c#","go","rust","scala","r","sql","bash","php","ruby",
    "machine learning","deep learning","nlp","computer vision","tensorflow","pytorch","keras","scikit-learn",
    "pandas","numpy","matplotlib","seaborn","xgboost","lightgbm","hugging face","transformers","langchain",
    "rag","llm","openai","bert","gpt","gemini","vertex ai","google cloud",
    "spark","hadoop","kafka","airflow","dbt","snowflake","redshift","bigquery","databricks","etl",
    "aws","gcp","azure","docker","kubernetes","terraform","ci/cd","jenkins","mlflow",
    "fastapi","flask","django","react","node.js","rest api","graphql",
    "postgresql","mysql","mongodb","redis","elasticsearch","sqlite",
    "tableau","power bi","looker","streamlit","gradio",
    "communication","leadership","teamwork","problem solving","project management","agile","scrum",
]

EDUCATION_KEYWORDS = [
    "b.tech","b.e","m.tech","m.e","bsc","msc","phd","mba","bachelor","master",
    "doctorate","degree","university","college","institute","b.s","m.s",
]

EXPERIENCE_PATTERNS = [
    r"(\d+)\+?\s*years?\s*of\s*experience",
    r"experience\s*[:\-]?\s*(\d+)\+?\s*years?",
    r"(\d+)\+?\s*yrs?\s*exp",
]


def extract_text(file_path: str) -> str:
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
        return text
    elif ext in [".docx", ".doc"]:
        doc = docx.Document(file_path)
        return "\n".join([p.text for p in doc.paragraphs])
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def extract_skills(text: str) -> list:
    text_lower = text.lower()
    found = []
    for skill in SKILLS_DB:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            found.append(skill)
    return list(set(found))


def extract_experience_years(text: str) -> int:
    text_lower = text.lower()
    for pattern in EXPERIENCE_PATTERNS:
        match = re.search(pattern, text_lower)
        if match:
            return int(match.group(1))
    return 0


def extract_education(text: str) -> list:
    text_lower = text.lower()
    return list(set([kw.upper() for kw in EDUCATION_KEYWORDS if kw in text_lower]))


def extract_email(text: str) -> str:
    match = re.search(r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', text)
    return match.group(0) if match else ""


def parse_resume(file_path: str) -> dict:
    raw_text = extract_text(file_path)
    return {
        "raw_text": raw_text[:3000],
        "skills": extract_skills(raw_text),
        "experience_years": extract_experience_years(raw_text),
        "education": extract_education(raw_text),
        "email": extract_email(raw_text),
    }
