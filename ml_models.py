import re
from utils.resume_parser import SKILLS_DB

ROLE_SKILL_MAP = {
    "Data Scientist":          ["python","machine learning","pandas","numpy","scikit-learn","statistics","deep learning","tensorflow","pytorch","sql"],
    "ML Engineer":             ["python","pytorch","tensorflow","docker","kubernetes","mlflow","aws","ci/cd","rest api","machine learning"],
    "NLP Engineer":            ["nlp","transformers","bert","gpt","hugging face","langchain","rag","python","gemini","spacy"],
    "Data Engineer":           ["spark","kafka","airflow","etl","sql","python","dbt","snowflake","bigquery","aws"],
    "Business Analyst":        ["sql","excel","tableau","power bi","communication","agile","scrum","project management"],
    "Cloud / DevOps Engineer": ["aws","azure","gcp","terraform","docker","kubernetes","ci/cd","jenkins","bash"],
    "Full Stack Developer":    ["javascript","typescript","react","node.js","python","fastapi","postgresql","rest api","docker"],
    "AI Research Scientist":   ["python","pytorch","deep learning","reinforcement learning","llm","nlp","statistics","gemini","vertex ai"],
}

SALARY_BASE = {
    "Data Scientist":          {"base": 8,  "per_year": 1.5},
    "ML Engineer":             {"base": 10, "per_year": 1.8},
    "NLP Engineer":            {"base": 9,  "per_year": 1.6},
    "Data Engineer":           {"base": 8,  "per_year": 1.4},
    "Business Analyst":        {"base": 5,  "per_year": 0.8},
    "Cloud / DevOps Engineer": {"base": 9,  "per_year": 1.5},
    "Full Stack Developer":    {"base": 7,  "per_year": 1.2},
    "AI Research Scientist":   {"base": 12, "per_year": 2.0},
}

HIGH_VALUE_SKILLS = {
    "pytorch": 0.5, "tensorflow": 0.5, "aws": 0.5, "kubernetes": 0.5,
    "langchain": 0.7, "llm": 0.7, "gemini": 0.8, "vertex ai": 0.8,
    "rag": 0.7, "spark": 0.5, "react": 0.3,
}

LEARNING_RESOURCES = {
    "machine learning":  "https://www.coursera.org/learn/machine-learning",
    "deep learning":     "https://www.deeplearning.ai/courses/",
    "python":            "https://docs.python.org/3/tutorial/",
    "pytorch":           "https://pytorch.org/tutorials/",
    "tensorflow":        "https://www.tensorflow.org/learn",
    "nlp":               "https://huggingface.co/learn/nlp-course",
    "gemini":            "https://ai.google.dev/gemini-api/docs",
    "vertex ai":         "https://cloud.google.com/vertex-ai/docs",
    "sql":               "https://mode.com/sql-tutorial/",
    "spark":             "https://spark.apache.org/docs/latest/",
    "aws":               "https://aws.amazon.com/training/",
    "docker":            "https://docs.docker.com/get-started/",
    "kubernetes":        "https://kubernetes.io/docs/tutorials/",
    "langchain":         "https://python.langchain.com/docs/get_started/",
    "react":             "https://react.dev/learn",
    "tableau":           "https://www.tableau.com/learn/training",
}


def analyze_skill_gap(resume_skills: list, job_description: str) -> dict:
    jd_lower = job_description.lower()
    jd_skills = []
    for skill in SKILLS_DB:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, jd_lower):
            jd_skills.append(skill)
    resume_lower = [s.lower() for s in resume_skills]
    matched = [s for s in jd_skills if s in resume_lower]
    missing = [s for s in jd_skills if s not in resume_lower]
    total = len(jd_skills) if jd_skills else 1
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "all_jd_skills":  jd_skills,
        "match_score":    round((len(matched) / total) * 100, 1),
    }


def classify_roles(resume_skills: list, top_n: int = 3) -> list:
    resume_set = set(s.lower() for s in resume_skills)
    scores = []
    for role, required in ROLE_SKILL_MAP.items():
        matched = [s for s in required if s in resume_set]
        pct = round((len(matched) / len(required)) * 100, 1)
        scores.append({
            "role":           role,
            "match_pct":      pct,
            "matched_skills": matched,
            "missing_skills": [s for s in required if s not in resume_set],
        })
    scores.sort(key=lambda x: x["match_pct"], reverse=True)
    return scores[:top_n]


def predict_salary(role: str, resume_skills: list, experience_years: int) -> dict:
    config = SALARY_BASE.get(role, {"base": 6, "per_year": 1.0})
    base = config["base"]
    exp_bonus = config["per_year"] * experience_years
    skills_lower = [s.lower() for s in resume_skills]
    skill_bonus = min(sum(v for k, v in HIGH_VALUE_SKILLS.items() if k in skills_lower), 4.0)
    mid = round(base + exp_bonus + skill_bonus, 1)
    return {"min": round(mid * 0.85, 1), "mid": mid, "max": round(mid * 1.20, 1), "currency": "INR LPA"}


def generate_roadmap(missing_skills: list) -> list:
    roadmap = []
    for skill in missing_skills:
        resource = LEARNING_RESOURCES.get(skill, f"https://www.google.com/search?q=learn+{skill.replace(' ', '+')}")
        months = 2 if skill in ["machine learning", "deep learning", "pytorch", "tensorflow", "nlp", "spark", "kubernetes", "aws", "gemini"] else 1
        roadmap.append({
            "skill":    skill,
            "resource": resource,
            "months":   months,
            "priority": "High" if months >= 2 else "Medium",
        })
    return roadmap
