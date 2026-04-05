"""
AI Job Analyzer — AI Engine
=============================
LLM integration (Google Gemini API) with template fallback.
All AI features gracefully degrade when no API key is configured.
"""

import json
import re
import pandas as pd
from config import GEMINI_API_KEY, JOBS_CSV_PATH

# Try to import Gemini SDK
_gemini_available = False
try:
    import google.generativeai as genai
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
        _gemini_available = True
except ImportError:
    genai = None


def _call_gemini(prompt: str, temperature: float = 0.7) -> str | None:
    """Call Gemini API. Returns response text or None on failure."""
    if not _gemini_available or not genai:
        return None
    try:
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=4096,
            ),
        )
        return response.text
    except Exception as e:
        print(f"[AI Engine] Gemini API error: {e}")
        return None


def is_ai_available() -> bool:
    """Check if AI features are available."""
    return _gemini_available


# ── Resume Generation ─────────────────────────────────────────

def generate_resume(user_info: dict, target_role: str) -> dict:
    """
    Generate an ATS-optimized resume using AI.
    Falls back to template-based generation.

    Args:
        user_info: {name, email, phone, summary, skills, experience, education, projects}
        target_role: Target job title

    Returns:
        dict with resume sections
    """
    prompt = f"""Generate a professional, ATS-optimized resume for the following person targeting a {target_role} role.

Person Details:
- Name: {user_info.get('name', 'N/A')}
- Email: {user_info.get('email', 'N/A')}
- Phone: {user_info.get('phone', 'N/A')}
- Skills: {user_info.get('skills', 'N/A')}
- Experience: {user_info.get('experience', 'N/A')}
- Education: {user_info.get('education', 'N/A')}
- Projects: {user_info.get('projects', 'N/A')}
- Summary/About: {user_info.get('summary', 'N/A')}

Requirements:
1. Write a strong professional summary (3-4 sentences) tailored to {target_role}
2. Format experience with bullet points using ACTION VERBS and QUANTIFIED RESULTS
3. List relevant skills grouped by category
4. Make it ATS-friendly with relevant keywords for {target_role}
5. Keep it concise and impactful

Return the result as JSON with these keys:
- "summary": professional summary paragraph
- "experience": formatted experience section (string)
- "education": formatted education section (string)
- "skills": list of relevant skills
- "projects": formatted projects section (string)
- "ats_keywords": list of important ATS keywords included

Return ONLY valid JSON, no markdown formatting."""

    response = _call_gemini(prompt, temperature=0.6)

    if response:
        try:
            # Clean potential markdown code fences
            cleaned = re.sub(r"```json\s*", "", response)
            cleaned = re.sub(r"```\s*", "", cleaned)
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

    # Template fallback
    return _template_resume(user_info, target_role)


def _template_resume(user_info: dict, target_role: str) -> dict:
    """Template-based resume generation (fallback)."""
    name = user_info.get("name", "Professional")
    skills = user_info.get("skills", "")
    experience = user_info.get("experience", "")
    education = user_info.get("education", "")
    projects = user_info.get("projects", "")

    summary = (
        f"Results-driven professional with a passion for {target_role}. "
        f"Bringing expertise in {skills[:100] if skills else 'relevant technologies'}, "
        f"with a proven track record of delivering high-quality solutions. "
        f"Seeking to leverage technical skills and collaborative experience in a {target_role} role."
    )

    skill_list = [s.strip() for s in skills.split(",") if s.strip()] if skills else []

    return {
        "summary": summary,
        "experience": experience or "• Developed and maintained software solutions\n• Collaborated with cross-functional teams\n• Implemented best practices and code reviews",
        "education": education or "Bachelor's Degree in Computer Science",
        "skills": skill_list or ["Python", "Problem Solving", "Teamwork"],
        "projects": projects or "• Personal portfolio projects demonstrating technical skills",
        "ats_keywords": [target_role, "team player", "problem solving"] + skill_list[:5],
    }


# ── Job Match Analysis ────────────────────────────────────────

def analyze_job_match(resume_text: str, job_description: str) -> dict | None:
    """
    Use AI to analyze how well a resume matches a job description.
    Returns detailed analysis or None.
    """
    prompt = f"""Analyze how well this resume matches the job description. Be specific and actionable.

RESUME:
{resume_text[:3000]}

JOB DESCRIPTION:
{job_description[:3000]}

Return a JSON object with:
- "match_score": integer 0-100
- "matched_skills": list of skills found in both resume and JD
- "missing_skills": list of skills in JD but not in resume
- "strengths": list of 3-5 key strengths of this candidate for this role
- "weaknesses": list of 2-4 areas where the candidate falls short
- "suggestions": list of 3-5 specific actionable improvements
- "overall_assessment": 2-3 sentence summary

Return ONLY valid JSON, no markdown formatting."""

    response = _call_gemini(prompt, temperature=0.4)

    if response:
        try:
            cleaned = re.sub(r"```json\s*", "", response)
            cleaned = re.sub(r"```\s*", "", cleaned)
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass

    return None


# ── Role Recommendations ──────────────────────────────────────

def recommend_roles(skills: list[str], exp_text: str = "", proj_text: str = "", edu_text: str = "") -> list[dict]:
    """
    Recommend suitable roles by matching the user's skills against the scraped jobs dataset.
    Returns [{role, match_reason, confidence, salary_range}, ...].
    """
    if not JOBS_CSV_PATH.exists():
        return _fallback_generic_recommendations(skills)

    try:
        df = pd.read_csv(JOBS_CSV_PATH)
        if df.empty:
            return _fallback_generic_recommendations(skills)
    except Exception as e:
        print(f"Error reading dataset: {e}")
        return _fallback_generic_recommendations(skills)
        
    from utils.nlp_engine import extract_keywords, extract_experience_years
    
    # Enrich skills with project/education keywords
    extra_kws = extract_keywords(proj_text + " " + edu_text, top_n=10)
    enriched_skills = set(skills)
    for kw, count in extra_kws:
        enriched_skills.add(kw)

    skills_lower = {s.lower() for s in enriched_skills if len(s.strip()) > 1}
    
    # Parse exact experience years from text
    user_exp_years = extract_experience_years(exp_text) if exp_text else None
    
    def score_job(row):
        score = 0
        text_to_search = (str(row.get('job_title', '')) + " " + str(row.get('category', ''))).lower()
        matched_skills = []
        for skill in skills_lower:
            if skill in text_to_search:
                score += 20
                matched_skills.append(skill)
                
        # Parse job experience requirement
        req_exp_str = str(row.get('experience', '')).lower()
        exp_score = 0
        if user_exp_years is not None and req_exp_str and req_exp_str not in ["nan", "not available"]:
            # Basic parsing of "X-Y years" or "X+ years"
            match_range = re.search(r"(\d+)[\s-]*(\d+)?", req_exp_str)
            if match_range:
                min_exp = float(match_range.group(1))
                max_exp = float(match_range.group(2)) if match_range.group(2) else min_exp + 3
                
                if min_exp <= user_exp_years <= max_exp:
                    exp_score = +15
                elif user_exp_years > max_exp:
                    exp_score = +5 # Overqualified is slightly better than underqualified
                else:
                    exp_score = -10 # Underqualified penalty
                    
        score += exp_score
        
        # Base confidence for any job is purely random 20-30% if no skills match to indicate poor fit 
        confidence = min(98, 30 + score)
        return pd.Series([confidence, ", ".join(matched_skills[:4])])

    # Apply scoring
    df[['confidence', 'matched_skills_str']] = df.apply(score_job, axis=1, result_type='expand')
    
    # Sort by confidence
    df = df.sort_values(by=['confidence'], ascending=False)
    
    # Filter to top 5, prefer having salary
    top_matches = df.head(15).copy()
    top_matches['has_salary'] = top_matches['salary'].apply(lambda x: 1 if pd.notna(x) and str(x).strip() not in ["", "Not Available"] else 0)
    top_matches = top_matches.sort_values(by=['confidence', 'has_salary'], ascending=[False, False]).head(5)

    recommendations = []
    for _, row in top_matches.iterrows():
        salary = str(row.get("salary", "Not Available")).strip()
        loc = str(row.get("location", "Location N/A")).strip()
        company = str(row.get("company", "Company N/A")).strip()
        
        matched_str = str(row.get("matched_skills_str", ""))
        if matched_str:
            reason = f"Matches your skills ({matched_str}). From {company} in {loc}."
        else:
            reason = f"General recommendation from {company} in {loc} based on industry demand."
            
        recommendations.append({
            "role": str(row.get("job_title", "Unknown Role")).title(),
            "match_reason": reason,
            "confidence": int(row['confidence']),
            "salary_range": salary if salary != "Not Available" else "Salary N/A",
        })

    return recommendations


def _fallback_generic_recommendations(skills: list[str]) -> list[dict]:
    """Fallback if the CSV doesn't exist."""
    skills_lower = {s.lower() for s in skills}

    role_map = [
        {"role": "Software Engineer", "keywords": {"python", "java", "javascript", "c++", "git", "sql", "react", "node.js"}, "salary_range": "$70,000 - $150,000"},
        {"role": "Data Scientist", "keywords": {"python", "pandas", "numpy", "machine learning", "tensorflow", "pytorch", "r", "sql"}, "salary_range": "$80,000 - $160,000"},
        {"role": "DevOps Engineer", "keywords": {"docker", "kubernetes", "aws", "linux", "ci/cd"}, "salary_range": "$80,000 - $150,000"},
    ]

    recommendations = []
    for role_info in role_map:
        overlap = skills_lower & role_info["keywords"]
        if overlap:
            confidence = min(95, int(len(overlap) / len(role_info["keywords"]) * 100))
            recommendations.append({
                "role": role_info["role"],
                "match_reason": f"Matches {len(overlap)} key skills.",
                "confidence": confidence,
                "salary_range": role_info["salary_range"],
            })

    recommendations.sort(key=lambda x: x["confidence"], reverse=True)
    return recommendations[:5]


# ── Learning Recommendations ──────────────────────────────────

def get_learning_resources(missing_skills: list[str]) -> list[dict]:
    """
    Get learning resource recommendations for missing skills.
    Returns [{skill, resources: [{title, url, platform}]}, ...].
    """
    if not missing_skills:
        return []

    skills_str = ", ".join(missing_skills[:10])

    prompt = f"""Suggest the best learning resources for these skills: {skills_str}

For each skill, provide 2-3 top resources including:
- Free online courses (YouTube, freeCodeCamp, Khan Academy)
- Paid courses (Coursera, Udemy, edX)
- Official documentation or tutorials

Return a JSON array, each item:
{{
  "skill": "skill name",
  "resources": [
    {{"title": "course title", "url": "URL", "platform": "platform name", "type": "free/paid"}}
  ]
}}

Return ONLY valid JSON array, no markdown."""

    response = _call_gemini(prompt, temperature=0.5)

    if response:
        try:
            cleaned = re.sub(r"```json\s*", "", response)
            cleaned = re.sub(r"```\s*", "", cleaned)
            result = json.loads(cleaned)
            if isinstance(result, list):
                return result
        except json.JSONDecodeError:
            pass

    # Fallback
    return _template_learning_resources(missing_skills)


def _template_learning_resources(missing_skills: list[str]) -> list[dict]:
    """Template-based learning resources (fallback)."""
    resource_templates = {
        "default": [
            {"title": "Learn {skill} - freeCodeCamp", "url": "https://www.freecodecamp.org", "platform": "freeCodeCamp", "type": "free"},
            {"title": "{skill} Course - Coursera", "url": "https://www.coursera.org", "platform": "Coursera", "type": "paid"},
            {"title": "{skill} Tutorial - YouTube", "url": "https://www.youtube.com/results?search_query={skill}+tutorial", "platform": "YouTube", "type": "free"},
        ]
    }

    results = []
    for skill in missing_skills[:10]:
        resources = []
        for tmpl in resource_templates["default"]:
            resources.append({
                "title": tmpl["title"].format(skill=skill),
                "url": tmpl["url"].format(skill=skill.replace(" ", "+")),
                "platform": tmpl["platform"],
                "type": tmpl["type"],
            })
        results.append({"skill": skill, "resources": resources})

    return results
