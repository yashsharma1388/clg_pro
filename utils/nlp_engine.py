"""
AI Job Analyzer — NLP Engine
==============================
Skill extraction, keyword analysis, and text processing.
Uses regex + curated skill database (no heavy NLP dependencies like spaCy).
"""

import re
import json
from collections import Counter
from pathlib import Path

from config import SKILL_CATEGORIES, SKILLS_DB_PATH


def _load_skills_db() -> dict:
    """Load the curated skills database."""
    if SKILLS_DB_PATH.exists():
        with open(SKILLS_DB_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return SKILL_CATEGORIES


def extract_skills(text: str) -> dict:
    """
    Extract skills from text using the curated skills database.
    Returns {category: [matched_skills]}.
    """
    text_lower = text.lower()
    skills_db = _load_skills_db()
    found = {}

    for category, skills in skills_db.items():
        matched = []
        for skill in skills:
            # Build a regex pattern for the skill (word boundary matching)
            escaped = re.escape(skill.lower())
            # Allow for common variations
            pattern = r"(?<![a-zA-Z])" + escaped + r"(?![a-zA-Z])"
            if re.search(pattern, text_lower):
                matched.append(skill)
        if matched:
            found[category] = matched

    return found


def extract_skills_flat(text: str) -> list[str]:
    """Extract skills as a flat list."""
    categorized = extract_skills(text)
    flat = []
    for skills in categorized.values():
        flat.extend(skills)
    return sorted(set(flat), key=str.lower)


def extract_experience_years(text: str) -> float | None:
    """Parse years of experience from text."""
    patterns = [
        r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)",
        r"(?:experience|exp)\s*(?:of)?\s*(\d+)\+?\s*(?:years?|yrs?)",
        r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:in|of)\s",
    ]
    for pattern in patterns:
        match = re.search(pattern, text.lower())
        if match:
            return float(match.group(1))
    return None


def extract_keywords(text: str, top_n: int = 20) -> list[tuple[str, int]]:
    """
    Extract top keywords from text using frequency analysis.
    Returns [(word, count), ...].
    """
    # Common stop words to filter out
    stop_words = {
        "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
        "have", "has", "had", "do", "does", "did", "will", "would", "could",
        "should", "may", "might", "shall", "can", "need", "must", "and", "or",
        "but", "if", "for", "with", "at", "by", "from", "to", "in", "on",
        "of", "it", "this", "that", "these", "those", "i", "you", "he", "she",
        "we", "they", "me", "him", "her", "us", "them", "my", "your", "his",
        "our", "their", "its", "not", "no", "so", "as", "up", "out", "all",
        "any", "who", "what", "which", "when", "where", "how", "than", "also",
        "just", "about", "into", "over", "such", "make", "like", "well",
        "work", "working", "using", "used", "use", "new", "able", "etc",
        "including", "experience", "skills", "strong", "good", "knowledge",
        "understanding", "team", "role", "job", "position", "company",
        "required", "requirements", "preferred", "looking", "join",
    }

    # Tokenize
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
    filtered = [w for w in words if w not in stop_words]
    counts = Counter(filtered)
    return counts.most_common(top_n)


def categorize_skills(skills: list[str]) -> dict:
    """Group a list of skills into categories."""
    skills_db = _load_skills_db()
    categorized = {}
    uncategorized = []

    skills_lower_map = {s.lower(): s for s in skills}

    for category, db_skills in skills_db.items():
        db_lower = {s.lower(): s for s in db_skills}
        matched = []
        for skill_lower, skill_original in skills_lower_map.items():
            if skill_lower in db_lower:
                matched.append(skill_original)
        if matched:
            categorized[category] = matched

    # Find uncategorized
    all_categorized = set()
    for cat_skills in categorized.values():
        all_categorized.update(s.lower() for s in cat_skills)
    for skill in skills:
        if skill.lower() not in all_categorized:
            uncategorized.append(skill)
    if uncategorized:
        categorized["Other"] = uncategorized

    return categorized


def calculate_text_similarity(text1: str, text2: str) -> float:
    """
    Simple cosine similarity between two texts using word frequency vectors.
    Returns a score between 0 and 1.
    """
    words1 = set(re.findall(r"\b[a-zA-Z]{3,}\b", text1.lower()))
    words2 = set(re.findall(r"\b[a-zA-Z]{3,}\b", text2.lower()))

    if not words1 or not words2:
        return 0.0

    intersection = words1 & words2
    union = words1 | words2
    return len(intersection) / len(union) if union else 0.0
