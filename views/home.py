"""
AI Job Analyzer — Home Page
=============================
Landing page with hero section, stats, quick actions, and feature overview.
"""

import streamlit as st
from utils.auth import get_current_username, get_current_user_id
from utils.db import get_user_stats, get_user_analyses
from utils.ai_engine import is_ai_available


def render():
    """Render the home page."""
    username = get_current_username()
    user_id = get_current_user_id()

    # ── Hero Section ──
    st.markdown(f"""
    <div class="hero-container animate-in">
        <div class="hero-title">Welcome back, {username} 👋</div>
        <div class="hero-subtitle">
            Your AI-powered career assistant is ready. Upload your resume, analyze job descriptions,
            identify skill gaps, and generate ATS-optimized resumes — all in one place.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── AI Status ──
    if is_ai_available():
        st.markdown("""
        <div class="stat-badge">
            <span class="status-dot status-active"></span>
            <span>AI Engine: <strong>Active</strong> (Gemini)</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="stat-badge">
            <span class="status-dot status-warning"></span>
            <span>AI Engine: <strong>Template Mode</strong> — Set GEMINI_API_KEY for full AI features</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Stats Cards ──
    stats = get_user_stats(user_id)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Resumes Uploaded", stats["resumes_uploaded"], help="Total resumes parsed")
    with col2:
        st.metric("Analyses Done", stats["analyses_done"], help="Job-resume analyses completed")
    with col3:
        score_display = f"{stats['avg_match_score']}%" if stats["avg_match_score"] else "—"
        st.metric("Avg Match Score", score_display, help="Average match score across analyses")
    with col4:
        st.metric("Resumes Generated", stats["resumes_generated"], help="AI-generated resumes")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Quick Actions ──
    st.markdown('<div class="section-header">🚀 Quick Actions</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📄</div>
            <div class="feature-title">Upload Resume</div>
            <div class="feature-desc">Parse your PDF/DOCX resume and extract skills automatically</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Upload Resume →", key="home_upload", use_container_width=True):
            st.session_state["nav_page"] = "📄 Upload Resume"
            st.rerun()

    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">Analyze Job</div>
            <div class="feature-desc">Compare your skills against any job description</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Analyze Job →", key="home_analyze", use_container_width=True):
            st.session_state["nav_page"] = "🔍 Job Analyzer"
            st.rerun()

    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">✨</div>
            <div class="feature-title">Build Resume</div>
            <div class="feature-desc">Generate an ATS-optimized resume with AI assistance</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Build Resume →", key="home_build", use_container_width=True):
            st.session_state["nav_page"] = "✨ Resume Builder"
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Recent Activity ──
    st.markdown('<div class="section-header">📊 Recent Activity</div>', unsafe_allow_html=True)

    analyses = get_user_analyses(user_id, limit=5)

    if analyses:
        for analysis in analyses:
            score = analysis.get("match_score", 0)
            if score >= 75:
                score_color = "#00D4AA"
            elif score >= 50:
                score_color = "#FFE66D"
            else:
                score_color = "#FF6B6B"

            title = analysis.get("job_title", "Untitled Job")
            date = analysis.get("created_at", "")

            st.markdown(f"""
            <div class="glass-card" style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <strong style="color: var(--text-primary);">{title}</strong>
                    <div style="color: var(--text-muted); font-size: 0.85rem; margin-top: 4px;">{date}</div>
                </div>
                <div style="font-size: 1.5rem; font-weight: 700; color: {score_color};">{score}%</div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No analyses yet. Upload a resume and analyze a job description to get started!")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── How It Works ──
    st.markdown('<div class="section-header">💡 How It Works</div>', unsafe_allow_html=True)

    steps = [
        ("1️⃣", "Upload Resume", "Upload your PDF/DOCX resume or paste text. Our parser extracts skills, experience, and keywords."),
        ("2️⃣", "Analyze Jobs", "Paste a job description. We compare required skills with yours and give a match score."),
        ("3️⃣", "Bridge Gaps", "See your skill gaps visualized. Get learning resources to close them."),
        ("4️⃣", "Build & Download", "Generate an ATS-optimized resume tailored to your target role. Download as PDF."),
    ]

    cols = st.columns(4)
    for i, (icon, title, desc) in enumerate(steps):
        with cols[i]:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon">{icon}</div>
                <div class="feature-title">{title}</div>
                <div class="feature-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)
