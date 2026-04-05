"""
Shared utilities for job scrapers.
Provides headers rotation, rate-limiting, and CSV helpers.
"""

import time
import random
import csv
import os
from datetime import datetime

try:
    from fake_useragent import UserAgent
    _ua = UserAgent()
except Exception:
    _ua = None

# ---------- Headers ----------

_FALLBACK_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 Edg/123.0.0.0",
]


def get_random_headers():
    """Return realistic browser-like request headers with a random User-Agent."""
    if _ua:
        try:
            ua_string = _ua.random
        except Exception:
            ua_string = random.choice(_FALLBACK_AGENTS)
    else:
        ua_string = random.choice(_FALLBACK_AGENTS)

    return {
        "User-Agent": ua_string,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Cache-Control": "max-age=0",
    }


# ---------- Rate-limiting ----------

def polite_sleep(min_sec=2, max_sec=5):
    """Sleep for a random interval to be polite to servers."""
    delay = random.uniform(min_sec, max_sec)
    time.sleep(delay)


# ---------- CSV helpers ----------

FIELDNAMES = [
    "job_title",
    "company",
    "location",
    "salary",
    "experience",
    "job_type",
    "category",
    "source",
    "scraped_at",
]


def ensure_data_dir(path="data"):
    """Create the output directory if it does not exist."""
    os.makedirs(path, exist_ok=True)


def write_jobs_to_csv(jobs: list[dict], filepath: str, mode: str = "w"):
    """Write a list of job dicts to a CSV file."""
    ensure_data_dir(os.path.dirname(filepath) or "data")
    file_exists = os.path.isfile(filepath)
    with open(filepath, mode, newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        if mode == "w" or not file_exists:
            writer.writeheader()
        writer.writerows(jobs)


def timestamp_now() -> str:
    """Return the current UTC timestamp as an ISO-8601 string."""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


# ---------- Job categories to scrape ----------

JOB_CATEGORIES = [
    "Software Engineer",
    "Data Scientist",
    "Data Analyst",
    "Web Developer",
    "Machine Learning Engineer",
    "DevOps Engineer",
    "Cybersecurity Analyst",
    "Cloud Engineer",
    "Product Manager",
    "Business Analyst",
    "Marketing Manager",
    "Digital Marketing",
    "Graphic Designer",
    "UI UX Designer",
    "Content Writer",
    "Human Resources",
    "Financial Analyst",
    "Accountant",
    "Sales Executive",
    "Operations Manager",
    "Mechanical Engineer",
    "Civil Engineer",
    "Electrical Engineer",
    "Teacher",
    "Nurse",
    "Pharmacist",
    "Doctor",
    "Lawyer",
    "Consultant",
    "Project Manager",
]
