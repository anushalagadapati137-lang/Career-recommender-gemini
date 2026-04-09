"""
app/streamlit_app.py — CLEAN FINAL VERSION (No Edge Error)
"""

import os
import requests
import streamlit as st
import pandas as pd
from dotenv import load_dotenv

# Load env
load_dotenv()
API_URL = os.getenv("FASTAPI_URL", "http://localhost:8000")

# Page config
st.set_page_config(
    page_title="Career Path Recommender",
    page_icon="🚀",
    layout="wide",
)

# ── Styling ─────────────────────────────────────────────
st.markdown("""
<style>
.skill-chip {
    display: inline-block;
    background: #d4edda;
    color: #155724;
    border-radius: 20px;
    padding: 3px 12px;
    margin: 3px;
    font-size: 13px;
}
.skill-chip.missing { background: #f8d7da; color: #721c24; }
.skill-chip.neutral { background: #cce5ff; color: #004085; }
.job-card {
    border: 1px solid #ddd;
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 10px;
    background: white;
}
.gemini-box {
    background: #eef7ff;
    border-left: 4px solid #1a73e8;
    padding: 15px;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ─────────────────────────────────────────────
with st.sidebar:
    st.title("🚀 Career Recommender")

    job_query = st.text_input("Target Role", "Data Scientist")
    location = st.text_input("Location", "India")

    st.markdown("---")

    # API Health Check
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        if r.status_code == 200:
            st.success("✅ API Connected")
        else:
            st.warning("⚠️ API issue")
    except:
        st.error("❌ Backend not running\nRun:\nuvicorn app.main:app --reload")

# ── Main ─────────────────────────────────────────────
st.title("🚀 Career Path Recommender")

uploaded_file = st.file_uploader(
    "📎 Upload Resume (PDF or DOCX)",
    type=["pdf", "docx"]
)

if uploaded_file:

    if st.button("🔍 Analyze Resume"):

        with st.spinner("Analyzing..."):

            try:
                response = requests.post(
                    f"{API_URL}/analyze",
                    files={"file": uploaded_file},
                    params={
                        "job_query": job_query,
                        "location": location
                    },
                    timeout=120
                )

                response.raise_for_status()
                data = response.json()

            except requests.exceptions.ConnectionError:
                st.error("❌ Cannot connect to backend. Run FastAPI server.")
                st.stop()

            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                st.stop()

        st.success("✅ Analysis Complete")

        # ── Extract Data ─────────────────────────────
        parsed = data.get("parsed_resume", {})
        roles = data.get("top_roles", [])
        jobs = data.get("matched_jobs", [])
        gap = data.get("skill_gap", {})
        salary = data.get("salary_range", {})
        roadmap = data.get("roadmap", [])
        gemini = data.get("gemini_insights", {})

        # ── Summary ─────────────────────────────
        st.subheader("📊 Summary")
        c1, c2, c3 = st.columns(3)

        c1.metric("Skills", len(parsed.get("skills", [])))
        c2.metric("Experience", f"{parsed.get('experience_years',0)} yrs")
        c3.metric("Salary", f"₹{salary.get('mid','--')} LPA")

        # ── Career Summary ─────────────────────────
        st.markdown("### 🤖 AI Career Summary")
        st.markdown(f'<div class="gemini-box">{gemini.get("career_summary","No summary")}</div>', unsafe_allow_html=True)

        # ── Roles ─────────────────────────────
        st.markdown("### 🎯 Recommended Roles")
        for role in roles:
            st.markdown(f"**{role['role']}** — {role['match_pct']}% match")

        # ── Jobs ─────────────────────────────
        st.markdown("### 💼 Job Matches")
        for job in jobs:
            st.markdown(f"""
<div class="job-card">
<b>{job['title']}</b> — {job['company']}<br>
📍 {job['location']}<br>
Match: {int(job['score']*100)}%
</div>
""", unsafe_allow_html=True)

        # ── Skill Gap ─────────────────────────
        st.markdown("### 📉 Skill Gap")
        st.write("Missing Skills:", gap.get("missing_skills", []))

        # ── Roadmap ─────────────────────────
        st.markdown("### 📚 Learning Roadmap")
        for r in roadmap:
            st.write(f"{r['skill']} - {r['months']} months")

        # ── Gemini Insights ───────────────────
        st.markdown("### ✨ Gemini Insights")
        st.write("Interview Tips:", gemini.get("interview_tips", ""))
        st.write("Skill Advice:", gemini.get("skill_advice", ""))

else:
    st.info("Upload a resume to get started.")