"""
AI Job Analyzer — Skill Matcher
=================================
Algorithms for matching user skills against job requirements.
"""

from __future__ import annotations


def _normalize(skills: list[str]) -> set[str]:
    """Normalize skills to lowercase for comparison."""
    return {s.strip().lower() for s in skills if s.strip()}


def calculate_match_score(user_skills: list[str],
                          required_skills: list[str]) -> float:
    """
    Calculate a match score (0–100) between user skills and required skills.
    Uses weighted Jaccard-like similarity.
    """
    user_set = _normalize(user_skills)
    req_set = _normalize(required_skills)

    if not req_set:
        return 100.0  # No requirements = perfect match
    if not user_set:
        return 0.0

    matched = user_set & req_set
    # Score is weighted toward coverage of required skills
    coverage = len(matched) / len(req_set)
    # Bonus for having extra relevant skills (capped)
    extra = len(user_set - req_set)
    bonus = min(extra * 0.5, 10)  # Up to 10 points bonus

    score = min(100.0, coverage * 90 + bonus)
    return round(score, 1)


def identify_missing_skills(user_skills: list[str],
                            required_skills: list[str]) -> tuple[list[str], list[str]]:
    """
    Identify matched and missing skills.
    Returns (matched_skills, missing_skills) preserving original casing from required_skills.
    """
    user_set = _normalize(user_skills)

    matched = []
    missing = []
    seen = set()

    for skill in required_skills:
        skill_lower = skill.strip().lower()
        if skill_lower in seen:
            continue
        seen.add(skill_lower)

        if skill_lower in user_set:
            matched.append(skill)
        else:
            missing.append(skill)

    return matched, missing


def rank_skills_by_importance(skills: list[str], job_text: str) -> list[str]:
    """
    Rank skills by their frequency/importance in the job text.
    Skills mentioned more often are ranked higher.
    """
    text_lower = job_text.lower()
    scored = []
    for skill in skills:
        count = text_lower.count(skill.lower())
        scored.append((skill, count))
    scored.sort(key=lambda x: x[1], reverse=True)
    return [s[0] for s in scored]


def generate_match_report(matched: list[str], missing: list[str],
                          score: float) -> list[str]:
    """Generate actionable suggestions based on the match result."""
    suggestions = []

    if score >= 80:
        suggestions.append("✅ Strong match! Tailor your resume to emphasize the matched skills prominently.")
        suggestions.append("💡 Quantify your achievements with numbers and metrics where possible.")
    elif score >= 60:
        suggestions.append("📈 Good foundation. Focus on acquiring the missing skills to strengthen your candidacy.")
    elif score >= 40:
        suggestions.append("📚 Consider taking courses to bridge the skill gaps before applying.")
    else:
        suggestions.append("🎯 This role requires significant upskilling. Start with the most critical missing skills.")

    if missing:
        top_missing = missing[:5]
        suggestions.append(
            f"🔧 Priority skills to learn: {', '.join(top_missing)}"
        )

    if matched:
        suggestions.append(
            f"💪 Highlight these matching skills in your resume: {', '.join(matched[:5])}"
        )

    suggestions.append("📝 Use keywords from the job description verbatim in your resume for better ATS scores.")
    suggestions.append("🔍 Include a 'Skills' section near the top of your resume for ATS scanners.")

    return suggestions


def calculate_category_scores(user_skills: list[str],
                              required_skills: list[str],
                              categorized_required: dict) -> dict:
    """
    Calculate match score per category.
    Returns {category: score_0_to_100}.
    """
    user_set = _normalize(user_skills)
    scores = {}

    for category, skills in categorized_required.items():
        req_set = _normalize(skills)
        if not req_set:
            continue
        matched = user_set & req_set
        scores[category] = round(len(matched) / len(req_set) * 100, 1)

    return scores
