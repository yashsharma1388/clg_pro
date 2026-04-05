"""
AI Job Analyzer — Upload Resume Page
=======================================
Upload and parse resume files (PDF/DOCX) or paste text directly.
"""

import streamlit as st
from utils.auth import get_current_user_id
from utils.resume_parser import parse_resume_file, clean_text, extract_sections, extract_email, extract_phone
from utils.nlp_engine import extract_skills, extract_skills_flat, extract_experience_years
from utils.db import save_resume, get_user_resumes


def render():
    """Render the Upload Resume page."""
    user_id = get_current_user_id()

    st.markdown("""
    <div class="hero-container animate-in" style="padding: 32px 36px;">
        <div class="hero-title" style="font-size: 1.8rem;">📄 Upload Your Resume</div>
        <div class="hero-subtitle">
            Upload a PDF or DOCX file, or paste your resume text. We'll extract your skills,
            experience, and keywords automatically.
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_upload, tab_paste, tab_history = st.tabs(["📁 Upload File", "📝 Paste Text", "🕐 History"])

    # ── Tab 1: Upload File ──
    with tab_upload:
        uploaded_file = st.file_uploader(
            "Drop your resume here",
            type=["pdf", "docx"],
            help="Supported formats: PDF, DOCX (max 10MB)",
            key="resume_uploader",
        )

        if uploaded_file:
            with st.spinner("Parsing your resume..."):
                raw_text = parse_resume_file(uploaded_file, uploaded_file.name)
                raw_text = clean_text(raw_text)

            if raw_text.startswith("[Error"):
                st.error(raw_text)
            else:
                st.success(f"✅ Successfully parsed **{uploaded_file.name}** ({len(raw_text)} characters)")
                _display_parsed_resume(raw_text, uploaded_file.name, user_id)

    # ── Tab 2: Paste Text ──
    with tab_paste:
        resume_text = st.text_area(
            "Paste your resume content",
            height=300,
            placeholder="Paste your resume text here...\n\nInclude your skills, experience, education, and projects.",
            key="resume_paste",
        )

        if st.button("Parse Resume", key="parse_pasted", use_container_width=True):
            if resume_text.strip():
                with st.spinner("Analyzing your resume..."):
                    cleaned = clean_text(resume_text)
                    _display_parsed_resume(cleaned, "pasted_resume.txt", user_id)
            else:
                st.warning("Please paste your resume text first.")

    # ── Tab 3: History ──
    with tab_history:
        resumes = get_user_resumes(user_id)

        if resumes:
            st.markdown(f"<p style='color: var(--text-secondary);'>You have <strong>{len(resumes)}</strong> uploaded resumes.</p>", unsafe_allow_html=True)

            for i, resume in enumerate(resumes):
                with st.expander(f"📄 {resume['filename']} — {resume['created_at']}", expanded=(i == 0)):
                    skills = resume.get("parsed_skills", [])
                    if skills:
                        tags = " ".join(f'<span class="skill-tag skill-tag-neutral">{s}</span>' for s in skills)
                        st.markdown(f"**Skills Found ({len(skills)}):**", unsafe_allow_html=True)
                        st.markdown(tags, unsafe_allow_html=True)

                    if resume.get("raw_text"):
                        st.text_area("Resume Text", resume["raw_text"][:2000], height=200,
                                     key=f"history_text_{resume['id']}", disabled=True)
        else:
            st.info("No resumes uploaded yet. Upload or paste your resume above!")


def _display_parsed_resume(text: str, filename: str, user_id: int):
    """Display parsed resume analysis and save option."""

    # Extract skills
    skills_categorized = extract_skills(text)
    skills_flat = extract_skills_flat(text)
    experience = extract_experience_years(text)
    email = extract_email(text)
    phone = extract_phone(text)
    sections = extract_sections(text)

    st.markdown("---")
    st.markdown('<div class="section-header">🎯 Analysis Results</div>', unsafe_allow_html=True)

    # Quick stats
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Skills Found", len(skills_flat))
    with col2:
        exp_display = f"{int(experience)} years" if experience else "Not detected"
        st.metric("Experience", exp_display)
    with col3:
        st.metric("Categories", len(skills_categorized))

    st.markdown("<br>", unsafe_allow_html=True)

    # Skills by category
    if skills_categorized:
        st.markdown("### 🏷️ Extracted Skills")

        for category, skills in skills_categorized.items():
            tags = " ".join(f'<span class="skill-tag skill-tag-neutral">{s}</span>' for s in skills)
            st.markdown(f"**{category}** ({len(skills)})", unsafe_allow_html=True)
            st.markdown(tags, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
    else:
        st.warning("No skills detected. Try pasting more detailed resume content.")

    # Contact info
    if email or phone:
        st.markdown("### 📧 Contact Information")
        col1, col2 = st.columns(2)
        with col1:
            if email:
                st.markdown(f"**Email:** {email}")
        with col2:
            if phone:
                st.markdown(f"**Phone:** {phone}")

    # Resume sections
    st.markdown("### 📋 Detected Sections")
    for section_name, content in sections.items():
        if content and section_name != "other":
            with st.expander(f"📑 {section_name.title()}", expanded=False):
                st.text(content[:1000])

    # Save to profile
    st.markdown("---")
    if st.button("💾 Save to My Profile", key="save_resume", use_container_width=True):
        parsed_data = {
            "email": email,
            "phone": phone,
            "experience_years": experience,
            "sections": {k: v[:500] for k, v in sections.items()},
        }
        save_resume(user_id, filename, text, skills_flat, parsed_data)
        st.success("✅ Resume saved to your profile!")
        st.balloons()

    # Store in session for use in other pages
    st.session_state["current_resume_text"] = text
    st.session_state["current_resume_skills"] = skills_flat
