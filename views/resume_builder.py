"""
AI Job Analyzer — Resume Builder Page
========================================
AI-powered resume generation with live preview and PDF download.
"""

import streamlit as st

from utils.auth import get_current_user_id
from utils.ai_engine import generate_resume
from utils.pdf_generator import generate_resume_pdf
from utils.db import save_generated_resume


def render():
    """Render the Resume Builder page."""
    user_id = get_current_user_id()

    st.markdown("""
    <div class="hero-container animate-in" style="padding: 32px 36px;">
        <div class="hero-title" style="font-size: 1.8rem;">✨ AI Resume Builder</div>
        <div class="hero-subtitle">
            Fill in your details and let AI generate a professional, ATS-optimized resume.
            Download it as a polished PDF ready to submit.
        </div>
    </div>
    """, unsafe_allow_html=True)

    tab_build, tab_preview = st.tabs(["📝 Build Resume", "👁️ Preview & Download"])

    # ── Tab 1: Build ──
    with tab_build:
        with st.form("resume_form", clear_on_submit=False):
            st.markdown("### 👤 Personal Information")
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Full Name *", placeholder="John Doe", key="rb_name")
                email = st.text_input("Email *", placeholder="john@example.com", key="rb_email")
            with col2:
                phone = st.text_input("Phone", placeholder="+1 (555) 123-4567", key="rb_phone")
                target_role = st.text_input("Target Role *", placeholder="e.g., Software Engineer", key="rb_role")

            st.markdown("---")
            st.markdown("### 📝 Professional Details")

            summary = st.text_area(
                "Professional Summary / About",
                height=100,
                placeholder="Brief overview of your background, key achievements, and career goals...",
                key="rb_summary",
            )

            skills = st.text_area(
                "Skills (comma-separated) *",
                height=80,
                placeholder="Python, JavaScript, React, Docker, AWS, Machine Learning, SQL, Git...",
                key="rb_skills",
            )

            experience = st.text_area(
                "Work Experience",
                height=150,
                placeholder="• Software Engineer at Google (2022-Present)\n  - Developed microservices handling 1M+ requests/day\n  - Led migration to Kubernetes, reducing costs by 30%\n\n• Junior Developer at Startup (2020-2022)\n  - Built REST APIs with Flask and PostgreSQL",
                key="rb_experience",
            )

            education = st.text_area(
                "Education",
                height=80,
                placeholder="B.S. Computer Science — Stanford University (2020)\nRelevant coursework: Data Structures, ML, Databases",
                key="rb_education",
            )

            projects = st.text_area(
                "Projects",
                height=100,
                placeholder="• E-commerce Platform: Built full-stack app with React + Node.js\n• ML Pipeline: Automated data processing with 95% accuracy",
                key="rb_projects",
            )

            st.markdown("---")

            submitted = st.form_submit_button("✨ Generate Resume with AI", use_container_width=True)

            if submitted:
                if not name or not email or not target_role or not skills:
                    st.error("Please fill in all required fields (marked with *).")
                else:
                    user_info = {
                        "name": name,
                        "email": email,
                        "phone": phone,
                        "summary": summary,
                        "skills": skills,
                        "experience": experience,
                        "education": education,
                        "projects": projects,
                    }

                    with st.spinner("🤖 AI is crafting your resume..."):
                        result = generate_resume(user_info, target_role)

                    # Merge user info into result for PDF generation
                    result["name"] = name
                    result["email"] = email
                    result["phone"] = phone

                    if not result.get("experience") and experience:
                        result["experience"] = experience
                    if not result.get("education") and education:
                        result["education"] = education

                    st.session_state["generated_resume"] = result
                    st.session_state["generated_target_role"] = target_role

                    # Save to DB
                    save_generated_resume(user_id, target_role, str(result), result)

                    st.success("✅ Resume generated! Switch to the **Preview & Download** tab to see it.")

    # ── Tab 2: Preview ──
    with tab_preview:
        if "generated_resume" not in st.session_state:
            st.info("No resume generated yet. Fill in the form in the **Build Resume** tab first.")
            return

        result = st.session_state["generated_resume"]
        target_role = st.session_state.get("generated_target_role", "Professional")

        st.markdown(f"""
        <div class="glass-card animate-in">
            <div style="text-align: center; margin-bottom: 20px;">
                <span class="skill-tag skill-tag-neutral" style="font-size: 0.9rem; padding: 8px 20px;">
                    🎯 Targeted for: {target_role}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Preview sections
        st.markdown("---")

        # Name & Contact
        st.markdown(f"## {result.get('name', 'Your Name')}")
        contact = []
        if result.get("email"):
            contact.append(f"📧 {result['email']}")
        if result.get("phone"):
            contact.append(f"📱 {result['phone']}")
        if contact:
            st.markdown(" | ".join(contact))

        # Professional Summary
        if result.get("summary"):
            st.markdown("### 📋 Professional Summary")
            st.markdown(result["summary"])

        # Experience
        if result.get("experience"):
            st.markdown("### 💼 Experience")
            exp = result["experience"]
            if isinstance(exp, list):
                for item in exp:
                    st.markdown(f"- {item}")
            else:
                st.markdown(str(exp))

        # Education
        if result.get("education"):
            st.markdown("### 🎓 Education")
            edu = result["education"]
            if isinstance(edu, list):
                for item in edu:
                    st.markdown(f"- {item}")
            else:
                st.markdown(str(edu))

        # Skills
        if result.get("skills"):
            st.markdown("### 🛠️ Skills")
            skills_list = result["skills"]
            if isinstance(skills_list, list):
                tags = " ".join(f'<span class="skill-tag skill-tag-neutral">{s}</span>' for s in skills_list)
                st.markdown(tags, unsafe_allow_html=True)
            else:
                st.markdown(str(skills_list))

        # Projects
        if result.get("projects"):
            st.markdown("### 🚀 Projects")
            proj = result["projects"]
            if isinstance(proj, list):
                for item in proj:
                    st.markdown(f"- {item}")
            else:
                st.markdown(str(proj))

        # ATS Keywords
        if result.get("ats_keywords"):
            st.markdown("### 🔑 ATS Keywords")
            kw_tags = " ".join(
                f'<span class="skill-tag skill-tag-match" style="font-size: 0.75rem;">{kw}</span>'
                for kw in result["ats_keywords"]
            )
            st.markdown(kw_tags, unsafe_allow_html=True)

        st.markdown("---")

        # ── Download PDF ──
        try:
            pdf_bytes = generate_resume_pdf(result)
            st.download_button(
                label="📥 Download Resume as PDF",
                data=bytes(pdf_bytes),
                file_name=f"resume_{target_role.replace(' ', '_').lower()}.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        except Exception as e:
            st.error(f"Error generating PDF: {e}")
