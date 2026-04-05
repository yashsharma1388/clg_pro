"""
AI Job Analyzer — Dashboard Page
===================================
Analytics dashboard with charts, history, and insights.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

from utils.auth import get_current_user_id, get_current_username
from utils.db import get_user_stats, get_user_analyses, get_user_resumes, get_user_generated_resumes
from utils.ai_engine import recommend_roles
from utils.nlp_engine import categorize_skills


def render():
    """Render the Dashboard page."""
    user_id = get_current_user_id()
    username = get_current_username()

    st.markdown(f"""
    <div class="hero-container animate-in" style="padding: 32px 36px;">
        <div class="hero-title" style="font-size: 1.8rem;">📊 Dashboard</div>
        <div class="hero-subtitle">
            Your career analytics at a glance. Track your progress, review past analyses,
            and monitor your skill development over time.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Stats Overview ──
    stats = get_user_stats(user_id)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Resumes", stats["resumes_uploaded"])
    with col2:
        st.metric("Analyses", stats["analyses_done"])
    with col3:
        st.metric("Avg Score", f"{stats['avg_match_score']}%" if stats["avg_match_score"] else "—")
    with col4:
        st.metric("Generated", stats["resumes_generated"])

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Tabs ──
    tab_history, tab_skills, tab_trends, tab_roles = st.tabs([
        "📜 Analysis History", "🏷️ Skill Profile", "📈 Trends", "🎯 Career Fit"
    ])

    # ── History Tab ──
    with tab_history:
        analyses = get_user_analyses(user_id, limit=20)

        if analyses:
            # Summary table
            df_data = []
            for a in analyses:
                df_data.append({
                    "Date": a["created_at"],
                    "Job Title": a.get("job_title", "—"),
                    "Match Score": f"{a.get('match_score', 0)}%",
                    "Matched": len(a.get("matched_skills", [])),
                    "Missing": len(a.get("missing_skills", [])),
                })

            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("<br>", unsafe_allow_html=True)

            # Detailed view
            st.markdown("### 🔍 Detailed View")
            for i, analysis in enumerate(analyses):
                score = analysis.get("match_score", 0)
                if score >= 75:
                    color = "#00D4AA"
                elif score >= 50:
                    color = "#FFE66D"
                else:
                    color = "#FF6B6B"

                with st.expander(
                    f"{analysis.get('job_title', 'Untitled')} — {score}% — {analysis['created_at']}",
                    expanded=(i == 0),
                ):
                    col1, col2 = st.columns(2)
                    with col1:
                        matched = analysis.get("matched_skills", [])
                        if matched:
                            st.markdown("**✅ Matched Skills:**")
                            tags = " ".join(f'<span class="skill-tag skill-tag-match">{s}</span>' for s in matched)
                            st.markdown(tags, unsafe_allow_html=True)
                    with col2:
                        missing = analysis.get("missing_skills", [])
                        if missing:
                            st.markdown("**❌ Missing Skills:**")
                            tags = " ".join(f'<span class="skill-tag skill-tag-missing">{s}</span>' for s in missing)
                            st.markdown(tags, unsafe_allow_html=True)

                    suggestions = analysis.get("suggestions", [])
                    if suggestions:
                        st.markdown("**💡 Suggestions:**")
                        for s in suggestions[:3]:
                            st.markdown(f"- {s}")
        else:
            st.info("No analyses yet. Go to the Job Analyzer to create your first analysis!")

    # ── Skill Profile Tab ──
    with tab_skills:
        resume_skills = st.session_state.get("current_resume_skills", [])

        if not resume_skills:
            latest = None
            resumes = get_user_resumes(user_id)
            if resumes:
                latest = resumes[0]
                resume_skills = latest.get("parsed_skills", [])

        if resume_skills:
            st.markdown("### 🏷️ Your Skill Profile")

            categorized = categorize_skills(resume_skills)

            # Radar chart of skill categories
            categories = list(categorized.keys())
            counts = [len(v) for v in categorized.values()]

            if categories:
                fig_radar = go.Figure(go.Scatterpolar(
                    r=counts + [counts[0]],
                    theta=categories + [categories[0]],
                    fill="toself",
                    line_color="#6C63FF",
                    fillcolor="rgba(108, 99, 255, 0.15)",
                    name="Your Skills",
                ))
                fig_radar.update_layout(
                    polar=dict(
                        bgcolor="rgba(0,0,0,0)",
                        radialaxis=dict(visible=True, gridcolor="rgba(255,255,255,0.1)"),
                        angularaxis=dict(gridcolor="rgba(255,255,255,0.1)"),
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#9CA3AF"),
                    height=400,
                    margin=dict(l=60, r=60, t=40, b=40),
                    showlegend=False,
                )
                st.plotly_chart(fig_radar, use_container_width=True)

            # Skills by category
            for category, skills in categorized.items():
                tags = " ".join(f'<span class="skill-tag skill-tag-neutral">{s}</span>' for s in skills)
                st.markdown(f"**{category}** ({len(skills)})")
                st.markdown(tags, unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

            st.markdown(f"**Total Skills: {len(resume_skills)}**")
        else:
            st.info("Upload a resume to see your skill profile!")

    # ── Trends Tab ──
    with tab_trends:
        analyses = get_user_analyses(user_id, limit=20)

        if len(analyses) >= 2:
            # Score over time
            st.markdown("### 📈 Match Score Trend")

            dates = [a["created_at"] for a in reversed(analyses)]
            scores = [a.get("match_score", 0) for a in reversed(analyses)]
            titles = [a.get("job_title", "—") for a in reversed(analyses)]

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=list(range(1, len(dates) + 1)),
                y=scores,
                mode="lines+markers",
                marker=dict(size=10, color="#6C63FF"),
                line=dict(color="#6C63FF", width=3),
                text=titles,
                hovertemplate="<b>%{text}</b><br>Score: %{y}%<extra></extra>",
                fill="tozeroy",
                fillcolor="rgba(108, 99, 255, 0.08)",
            ))
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#9CA3AF"),
                xaxis=dict(title="Analysis #", gridcolor="rgba(255,255,255,0.05)"),
                yaxis=dict(title="Match Score %", range=[0, 105], gridcolor="rgba(255,255,255,0.05)"),
                height=350,
                margin=dict(l=20, r=20, t=20, b=40),
            )
            st.plotly_chart(fig_line, use_container_width=True)

            # Most common missing skills
            st.markdown("### 🔴 Most Frequently Missing Skills")
            all_missing = {}
            for a in analyses:
                for skill in a.get("missing_skills", []):
                    all_missing[skill] = all_missing.get(skill, 0) + 1

            if all_missing:
                sorted_missing = sorted(all_missing.items(), key=lambda x: x[1], reverse=True)[:10]
                skills_names = [s[0] for s in sorted_missing]
                skills_counts = [s[1] for s in sorted_missing]

                fig_missing = go.Figure(go.Bar(
                    x=skills_counts,
                    y=skills_names,
                    orientation="h",
                    marker=dict(color="#FF6B6B", line=dict(width=0)),
                    text=skills_counts,
                    textposition="outside",
                    textfont=dict(color="#E0E0E0"),
                ))
                fig_missing.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#9CA3AF"),
                    xaxis=dict(title="Times Missing", gridcolor="rgba(255,255,255,0.05)"),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", autorange="reversed"),
                    height=max(300, len(sorted_missing) * 40),
                    margin=dict(l=20, r=20, t=20, b=40),
                )
                st.plotly_chart(fig_missing, use_container_width=True)
        else:
            st.info("Complete at least 2 analyses to see trends!")

    # ── Career Fit Tab ──
    with tab_roles:
        resume_skills = st.session_state.get("current_resume_skills", [])
        resume_data = {}

        resumes = get_user_resumes(user_id)
        if resumes:
            if not resume_skills:
                resume_skills = resumes[0].get("parsed_skills", [])
            resume_data = resumes[0].get("parsed_data", {})

        if resume_skills:
            st.markdown("### 🎯 Your Top Career Matches")

            with st.spinner("Analyzing career fit using skills, experience, projects, and education..."):
                exp_text = resume_data.get("experience", "")
                proj_text = resume_data.get("projects", "")
                edu_text = resume_data.get("education", "")
                roles = recommend_roles(resume_skills, exp_text=exp_text, proj_text=proj_text, edu_text=edu_text)

            if roles:
                # Horizontal bar chart
                role_names = [r["role"] for r in roles]
                confidences = [r.get("confidence", 0) for r in roles]
                colors = ["#00D4AA" if c >= 70 else "#FFE66D" if c >= 50 else "#FF6B6B" for c in confidences]

                fig_roles = go.Figure(go.Bar(
                    x=confidences,
                    y=role_names,
                    orientation="h",
                    marker=dict(color=colors, line=dict(width=0)),
                    text=[f"{c}%" for c in confidences],
                    textposition="outside",
                    textfont=dict(color="#E0E0E0"),
                ))
                fig_roles.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#9CA3AF"),
                    xaxis=dict(title="Match Confidence", range=[0, 110], gridcolor="rgba(255,255,255,0.05)"),
                    yaxis=dict(gridcolor="rgba(255,255,255,0.05)", autorange="reversed"),
                    height=max(250, len(roles) * 50),
                    margin=dict(l=20, r=20, t=20, b=40),
                )
                st.plotly_chart(fig_roles, use_container_width=True)

                # Details
                for role in roles:
                    st.markdown(f"""
                    <div class="glass-card" style="padding: 16px 20px;">
                        <strong style="color: var(--text-primary);">{role.get('role', '')}</strong>
                        <div style="color: var(--text-secondary); font-size: 0.9rem; margin-top: 4px;">
                            {role.get('match_reason', '')}
                        </div>
                        <div style="color: var(--text-muted); font-size: 0.8rem; margin-top: 2px;">
                            💰 {role.get('salary_range', 'N/A')}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No role recommendations available.")
        else:
            st.info("Upload a resume to get career fit analysis!")
