"""
utils/gemini_ai.py — FINAL FIXED VERSION (WORKING)
"""

import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

# ✅ Correct way to get API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY","AIzaSyCQkdsqRN6zhwavdF6OdDaa4XAw9zibMxAs")

print("DEBUG GEMINI:", GEMINI_API_KEY)  # remove later

# ---------------- COMMON FUNCTION ---------------- #
def _ask_gemini(prompt: str, fallback: str) -> str:
    try:
        # If no API key → return fallback
        if not GEMINI_API_KEY:
            print("[Gemini] No API key found")
            return fallback

        # ✅ Create client (NEW SDK)
        client = genai.Client(api_key=GEMINI_API_KEY)

        # ✅ Call Gemini model
        response = client.models.generate_content(
            model="gemini-1.5-flash",
            contents=prompt,
        )

        if response and response.text:
            return response.text.strip()

        return fallback

    except Exception as e:
        print(f"[Gemini ERROR] {e}")
        return fallback


# ---------------- FEATURES ---------------- #

def get_career_summary(skills: list, experience_years: int, top_role: str) -> str:
    skills_str = ", ".join(skills[:10])

    prompt = f"""
Write a professional 3-sentence career summary:
Skills: {skills_str}
Experience: {experience_years} years
Target Role: {top_role}
"""

    fallback = (
        f"Experienced professional with {experience_years} years of experience "
        f"skilled in {', '.join(skills[:5])}. Seeking {top_role} opportunities."
    )

    return _ask_gemini(prompt, fallback)


def get_interview_tips(role: str, missing_skills: list) -> str:
    missing_str = ", ".join(missing_skills[:5]) if missing_skills else "none"

    prompt = f"""
Give 4 interview tips for {role} role in India.
Missing skills: {missing_str}
"""

    fallback = (
        "1. Study fundamentals\n"
        "2. Practice coding\n"
        "3. Prepare HR answers\n"
        f"4. Improve skills: {missing_str}"
    )

    return _ask_gemini(prompt, fallback)


def get_skill_advice(missing_skills: list, role: str) -> str:
    if not missing_skills:
        return f"You already have required skills for {role}."

    skills_str = ", ".join(missing_skills[:5])

    prompt = f"""
Create a 3-step learning plan for {role}.
Skills to learn: {skills_str}
"""

    fallback = (
        f"Learn {skills_str} using YouTube, Coursera, and build projects."
    )

    return _ask_gemini(prompt, fallback)


def get_cover_letter_snippet(email: str, role: str, company: str, skills: list) -> str:
    skills_str = ", ".join(skills[:5])

    prompt = f"""
Write a short cover letter intro:
Role: {role}
Company: {company}
Skills: {skills_str}
"""

    fallback = (
        f"I am excited to apply for {role} at {company}. "
        f"I have skills in {skills_str} and am eager to contribute."
    )

    return _ask_gemini(prompt, fallback)


def gemini_available() -> bool:
    return bool(GEMINI_API_KEY)