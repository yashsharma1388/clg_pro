"""
AI Job Analyzer — Job Analyzer
=================================
Orchestrates resume-vs-job-description analysis pipeline.
"""

import re
from utils.nlp_engine import (
    extract_skills_flat,
    extract_experience_years,
    extract_keywords,
    categorize_skills,
    calculate_text_similarity,
)
from utils.ai_engine import analyze_job_match, is_ai_available
from models.skill_matcher import (
    calculate_match_score,
    identify_missing_skills,
    generate_match_report,
)


def parse_job_description(text: str) -> dict:
    """
    Parse job description to extract structured information.
    Returns dict with title, skills, experience, requirements, responsibilities.
    """
    lines = text.strip().split("\n")
    title = lines[0].strip() if lines else "Unknown Position"

    # Extract skills
    skills = extract_skills_flat(text)

    # Extract experience
    exp_years = extract_experience_years(text)

    # Extract keywords
    keywords = extract_keywords(text, top_n=15)

    # Try to identify requirements vs responsibilities
    requirements = []
    responsibilities = []
    current_section = None

    for line in lines:
        line_lower = line.strip().lower()
        if re.search(r"(?:requirements?|qualifications?|must\s*have|what\s*you\s*need)", line_lower):
            current_section = "requirements"
            continue
        elif re.search(r"(?:responsibilities?|duties|what\s*you.?ll\s*do|role)", line_lower):
            current_section = "responsibilities"
            continue

        stripped = line.strip()
        if stripped and (stripped.startswith(("•", "-", "*", "●")) or re.match(r"^\d+\.", stripped)):
            clean = re.sub(r"^[•\-\*●\d.]+\s*", "", stripped)
            if current_section == "requirements":
                requirements.append(clean)
            elif current_section == "responsibilities":
                responsibilities.append(clean)

    return {
        "title": title,
        "skills": skills,
        "experience_years": exp_years,
        "keywords": keywords,
        "requirements": requirements,
        "responsibilities": responsibilities,
        "raw_text": text,
    }


def full_analysis(resume_text: str, resume_skills: list[str],
                  job_description: str) -> dict:
    """
    Run the complete analysis pipeline.
    Combines NLP-based matching with optional AI analysis.

    Returns comprehensive result dict.
    """
    # Step 1: Parse job description
    jd_parsed = parse_job_description(job_description)
    jd_skills = jd_parsed["skills"]

    # Step 2: Calculate match score
    score = calculate_match_score(resume_skills, jd_skills)

    # Step 3: Identify gaps
    matched, missing = identify_missing_skills(resume_skills, jd_skills)

    # Step 4: Categorize skills
    matched_categorized = categorize_skills(matched)
    missing_categorized = categorize_skills(missing)

    # Step 5: Text similarity
    text_sim = calculate_text_similarity(resume_text, job_description)

    # Step 6: Try AI analysis for enrichment
    ai_analysis = None
    if is_ai_available():
        ai_analysis = analyze_job_match(resume_text, job_description)

    # Step 7: Build result
    # If AI provided a score, blend it with our NLP score
    if ai_analysis and "match_score" in ai_analysis:
        ai_score = ai_analysis["match_score"]
        # Weighted average: 40% NLP, 60% AI
        blended_score = round(score * 0.4 + ai_score * 0.6, 1)
    else:
        blended_score = score

    # Generate suggestions
    suggestions = []
    if ai_analysis and "suggestions" in ai_analysis:
        suggestions = ai_analysis["suggestions"]
    else:
        suggestions = generate_match_report(matched, missing, score)

    strengths = ai_analysis.get("strengths", []) if ai_analysis else []
    weaknesses = ai_analysis.get("weaknesses", []) if ai_analysis else []
    overall = ai_analysis.get("overall_assessment", "") if ai_analysis else ""

    if not overall:
        if blended_score >= 80:
            overall = "Excellent match! Your skills align very well with this role."
        elif blended_score >= 60:
            overall = "Good match with room for improvement. Focus on the missing skills."
        elif blended_score >= 40:
            overall = "Moderate match. Consider upskilling in the missing areas."
        else:
            overall = "This role requires significant skill development. See suggestions below."

    return {
        "match_score": blended_score,
        "nlp_score": score,
        "text_similarity": round(text_sim * 100, 1),
        "matched_skills": matched,
        "missing_skills": missing,
        "matched_categorized": matched_categorized,
        "missing_categorized": missing_categorized,
        "jd_title": jd_parsed["title"],
        "jd_skills": jd_skills,
        "jd_experience": jd_parsed["experience_years"],
        "jd_requirements": jd_parsed["requirements"],
        "jd_responsibilities": jd_parsed["responsibilities"],
        "suggestions": suggestions,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "overall_assessment": overall,
        "ai_enhanced": ai_analysis is not None,
    }
