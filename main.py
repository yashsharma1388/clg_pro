"""
Job Data Scraper — Main Orchestrator
=====================================
Runs all three scrapers (Indeed, Naukri.com, LinkedIn),
merges the results, and exports a unified CSV dataset.

Usage:
    python main.py
"""

import os
import sys

# Add project root to path so `scraper` package is importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pandas as pd
from scraper.utils import FIELDNAMES, ensure_data_dir, JOB_CATEGORIES
from scraper.indeed_scraper import scrape_indeed
from scraper.naukri_scraper import scrape_naukri
from scraper.linkedin_scraper import scrape_linkedin


OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "jobs_dataset.csv")


def main():
    print("=" * 60)
    print("   JOB DATA WEB SCRAPER")
    print("   Sources: Indeed | Naukri.com | LinkedIn")
    print(f"   Categories: {len(JOB_CATEGORIES)}")
    print("=" * 60)

    all_jobs = []

    # ---- Run each scraper ----
    try:
        indeed_jobs = scrape_indeed(max_pages=1)
        all_jobs.extend(indeed_jobs)
    except Exception as e:
        print(f"\n[ERROR] Indeed scraper failed: {e}")

    try:
        naukri_jobs = scrape_naukri(max_pages=1)
        all_jobs.extend(naukri_jobs)
    except Exception as e:
        print(f"\n[ERROR] Naukri scraper failed: {e}")

    try:
        linkedin_jobs = scrape_linkedin(max_pages=1)
        all_jobs.extend(linkedin_jobs)
    except Exception as e:
        print(f"\n[ERROR] LinkedIn scraper failed: {e}")

    if not all_jobs:
        print("\n[WARNING] No jobs collected from any source!")
        return

    # ---- Build DataFrame ----
    df = pd.DataFrame(all_jobs, columns=FIELDNAMES)

    # Clean up
    df.drop_duplicates(subset=["job_title", "company", "source"], keep="first", inplace=True)
    df.fillna("Not Available", inplace=True)
    df.reset_index(drop=True, inplace=True)

    # ---- Save CSV ----
    ensure_data_dir(OUTPUT_DIR)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")

    # ---- Summary ----
    print("\n" + "=" * 60)
    print("   SCRAPING COMPLETE — SUMMARY")
    print("=" * 60)
    print(f"\n  Total jobs collected : {len(df)}")
    print(f"  Unique companies    : {df['company'].nunique()}")
    print(f"  Unique categories   : {df['category'].nunique()}")
    print(f"  Sources             : {', '.join(df['source'].unique())}")
    print(f"\n  Jobs by source:")
    for source, count in df["source"].value_counts().items():
        print(f"    {source:15s} : {count}")
    print(f"\n  Jobs by type:")
    for jtype, count in df["job_type"].value_counts().items():
        print(f"    {jtype:15s} : {count}")
    print(f"\n  Dataset saved to: {OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
