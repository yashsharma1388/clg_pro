"""
AI Job Analyzer — Job Analyzer Page
=====================================
Analyze job descriptions against user's resume.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from utils.auth import get_current_user_id
from utils.job_analyzer import full_analysis
from utils.nlp_engine import extract_skills_flat, categorize_skills
from utils.ai_engine import get_learning_resources, recommend_roles
from utils.db import save_analysis, get_latest_resume


def render():
    """Render the Job Analyzer page."""
    user_id = get_current_user_id()

    st.markdown("""
    <div class="hero-container animate-in" style="padding: 32px 36px;">
        <div class="hero-title" style="font-size: 1.8rem;">🔍 Job Analyzer</div>
        <div class="hero-subtitle">
            Paste a job description to see how well your resume matches.
            Get detailed skill gap analysis, match scores, and improvement suggestions.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Check for resume
    resume_text = st.session_state.get("current_resume_text", "")
    resume_skills = st.session_state.get("current_resume_skills", [])

    if not resume_text:
        # Try to load from DB
        latest = get_latest_resume(user_id)
        if latest:
            resume_text = latest.get("raw_text", "")
            resume_skills = latest.get("parsed_skills", [])
            st.session_state["current_resume_text"] = resume_text
            st.session_state["current_resume_skills"] = resume_skills

    if not resume_text:
        st.warning("⚠️ No resume found. Please upload your resume first!")
        if st.button("Go to Upload Resume →"):
            st.session_state["nav_page"] = "📄 Upload Resume"
            st.rerun()
        return

    # Show current resume info
    st.markdown(f"""
    <div class="stat-badge">
        <span class="status-dot status-active"></span>
        <span>Resume loaded: <strong>{len(resume_skills)} skills</strong> detected</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Job Description Input ──
    job_description = st.text_area(
        "📋 Paste the Job Description",
        height=250,
        placeholder="Paste the full job description here...\n\nInclude requirements, qualifications, responsibilities, and any other relevant details.",
        key="jd_input",
    )

    col1, col2 = st.columns([3, 1])
    with col1:
        analyze_btn = st.button("🔍 Analyze Match", use_container_width=True, key="analyze_btn")
    with col2:
        clear_btn = st.button("🗑️ Clear", use_container_width=True, key="clear_btn")

    if clear_btn:
        st.session_state.pop("analysis_result", None)
        st.rerun()

    if analyze_btn and job_description.strip():
        with st.spinner("🧠 Analyzing job match... This may take a moment."):
            result = full_analysis(resume_text, resume_skills, job_description)
            st.session_state["analysis_result"] = result

            # Save to DB
            save_analysis(
                user_id=user_id,
                job_title=result.get("jd_title", "Unknown"),
                job_description=job_description[:5000],
                match_score=result["match_score"],
                matched_skills=result["matched_skills"],
                missing_skills=result["missing_skills"],
                suggestions=result["suggestions"],
                full_result=result,
            )

    elif analyze_btn:
        st.warning("Please paste a job description first.")

    # ── Display Results ──
    if "analysis_result" in st.session_state:
        result = st.session_state["analysis_result"]
        _display_results(result, resume_skills)


def _display_results(result: dict, user_skills: list[str]):
    """Display the analysis results."""

    st.markdown("---")

    score = result["match_score"]
    matched = result["matched_skills"]
    missing = result["missing_skills"]

    # ── Score Section ──
    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        # Score gauge
        if score >= 75:
            color = "#00D4AA"
            label = "Excellent Match"
        elif score >= 50:
            color = "#FFE66D"
            label = "Good Match"
        elif score >= 30:
            color = "#FF9F43"
            label = "Moderate Match"
        else:
            color = "#FF6B6B"
            label = "Needs Work"

        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            number={"suffix": "%", "font": {"size": 48, "color": color}},
            title={"text": label, "font": {"size": 18, "color": "#9CA3AF"}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#374151"},
                "bar": {"color": color},
                "bgcolor": "#1A1F2E",
                "borderwidth": 0,
                "steps": [
                    {"range": [0, 30], "color": "rgba(255, 107, 107, 0.1)"},
                    {"range": [30, 50], "color": "rgba(255, 159, 67, 0.1)"},
                    {"range": [50, 75], "color": "rgba(255, 230, 109, 0.1)"},
                    {"range": [75, 100], "color": "rgba(0, 212, 170, 0.1)"},
                ],
            },
        ))
        fig_gauge.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=280,
            margin=dict(l=30, r=30, t=60, b=20),
        )
        st.plotly_chart(fig_gauge, use_container_width=True)

    # ── AI Badge ──
    if result.get("ai_enhanced"):
        st.markdown("""
        <div class="stat-badge" style="margin-bottom: 16px;">
            <span class="status-dot status-active"></span>
            <span>🤖 <strong>AI-Enhanced</strong> analysis</span>
        </div>
        """, unsafe_allow_html=True)

    # ── Overall Assessment ──
    st.markdown(f"""
    <div class="glass-card">
        <div style="font-size: 1.1rem; color: var(--text-primary); line-height: 1.6;">
            {result.get('overall_assessment', '')}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Quick Stats Row ──
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Matched Skills", len(matched))
    with col2:
        st.metric("Missing Skills", len(missing))
    with col3:
        st.metric("Text Similarity", f"{result.get('text_similarity', 0)}%")
    with col4:
        exp = result.get("jd_experience")
        st.metric("Required Exp", f"{int(exp)} yrs" if exp else "—")

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Skills Breakdown ──
    tab_skills, tab_charts, tab_suggest, tab_roles, tab_learn = st.tabs([
        "🏷️ Skills", "📊 Charts", "💡 Suggestions", "🎯 Recommendations", "📚 Learning"
    ])

    with tab_skills:
        _render_skills_tab(matched, missing)

    with tab_charts:
        _render_charts_tab(result, user_skills)

    with tab_suggest:
        _render_suggestions_tab(result)

    with tab_roles:
        _render_roles_tab()

    with tab_learn:
        _render_learning_tab(missing)


def _render_skills_tab(matched: list, missing: list):
    """Render skills breakdown tab."""

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### ✅ Matched Skills")
        if matched:
            tags = " ".join(f'<span class="skill-tag skill-tag-match">{s}</span>' for s in matched)
            st.markdown(tags, unsafe_allow_html=True)
        else:
            st.info("No matching skills found.")

    with col2:
        st.markdown("### ❌ Missing Skills")
        if missing:
            tags = " ".join(f'<span class="skill-tag skill-tag-missing">{s}</span>' for s in missing)
            st.markdown(tags, unsafe_allow_html=True)
        else:
            st.success("You have all the required skills! 🎉")


def _render_charts_tab(result: dict, user_skills: list[str]):
    """Render visualization charts tab."""

    matched = result["matched_skills"]
    missing = result["missing_skills"]

    # ── Radar Chart ──
    st.markdown("### 🕸️ Skill Category Comparison")

    matched_cat = result.get("matched_categorized", {})
    missing_cat = result.get("missing_categorized", {})

    all_categories = sorted(set(list(matched_cat.keys()) + list(missing_cat.keys())))

    if all_categories:
        matched_counts = [len(matched_cat.get(c, [])) for c in all_categories]
        missing_counts = [len(missing_cat.get(c, [])) for c in all_categories]
        total_counts = [m + mi for m, mi in zip(matched_counts, missing_counts)]

        # Radar
        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=matched_counts + [matched_counts[0]],
            theta=all_categories + [all_categories[0]],
            fill="toself",
            name="Your Skills",
            line_color="#00D4AA",
            fillcolor="rgba(0, 212, 170, 0.15)",
        ))
        fig_radar.add_trace(go.Scatterpolar(
            r=total_counts + [total_counts[0]],
            theta=all_categories + [all_categories[0]],
            fill="toself",
            name="Required Skills",
            line_color="#6C63FF",
            fillcolor="rgba(108, 99, 255, 0.1)",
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
            legend=dict(x=0.5, y=-0.15, xanchor="center", orientation="h"),
            height=450,
            margin=dict(l=60, r=60, t=40, b=60),
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # ── Bar Chart ──
    st.markdown("### 📊 Skill Match by Category")

    if all_categories:
        percentages = []
        for m, t in zip(matched_counts, total_counts):
            percentages.append(round(m / t * 100, 1) if t > 0 else 0)

        colors = ["#00D4AA" if p >= 75 else "#FFE66D" if p >= 50 else "#FF6B6B" for p in percentages]

        fig_bar = go.Figure(go.Bar(
            x=percentages,
            y=all_categories,
            orientation="h",
            marker=dict(color=colors, line=dict(width=0)),
            text=[f"{p}%" for p in percentages],
            textposition="outside",
            textfont=dict(color="#E0E0E0"),
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9CA3AF"),
            xaxis=dict(range=[0, 110], gridcolor="rgba(255,255,255,0.05)", title="Match %"),
            yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
            height=max(300, len(all_categories) * 45),
            margin=dict(l=20, r=20, t=20, b=40),
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # ── Pie Chart ──
    st.markdown("### 🥧 Skills Overview")
    col1, col2 = st.columns(2)
    with col1:
        fig_pie = go.Figure(go.Pie(
            labels=["Matched", "Missing"],
            values=[len(matched), len(missing)],
            marker=dict(colors=["#00D4AA", "#FF6B6B"]),
            hole=0.5,
            textinfo="label+percent",
            textfont=dict(color="#E0E0E0"),
        ))
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#9CA3AF"),
            showlegend=False,
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
        )
        st.plotly_chart(fig_pie, use_container_width=True)


def _render_suggestions_tab(result: dict):
    """Render suggestions tab."""

    suggestions = result.get("suggestions", [])
    strengths = result.get("strengths", [])
    weaknesses = result.get("weaknesses", [])

    if strengths:
        st.markdown("### 💪 Your Strengths")
        for s in strengths:
            st.markdown(f"- ✅ {s}")
        st.markdown("<br>", unsafe_allow_html=True)

    if weaknesses:
        st.markdown("### ⚠️ Areas to Improve")
        for w in weaknesses:
            st.markdown(f"- 🔸 {w}")
        st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("### 💡 Actionable Suggestions")
    if suggestions:
        for i, s in enumerate(suggestions, 1):
            st.markdown(f"""
            <div class="glass-card" style="padding: 16px 20px;">
                <span style="color: var(--text-primary);">{s}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No specific suggestions at this time.")

def _render_roles_tab():
    """Render recommended roles from dataset."""
    st.markdown("### 🎯 Recommended Jobs from Dataset")
    st.markdown("<p style='color: var(--text-secondary);'>These roles match your active resume's skills and experience.</p>", unsafe_allow_html=True)

    skills = st.session_state.get("current_resume_skills", [])
    if skills:
        with st.spinner("Finding best role matches..."):
            exp_text = ""
            proj_text = ""
            edu_text = ""
            
            # Try to grab extra details from session or latest db
            from utils.db import get_latest_resume
            from utils.auth import get_current_user_id
            latest = get_latest_resume(get_current_user_id())
            if latest and "parsed_data" in latest:
                p_data = latest["parsed_data"]
                exp_text = p_data.get("experience", "")
                proj_text = p_data.get("projects", "")
                edu_text = p_data.get("education", "")
                
            roles = recommend_roles(skills, exp_text=exp_text, proj_text=proj_text, edu_text=edu_text)

        if roles:
            for role in roles:
                conf = role.get("confidence", 0)
                if conf >= 70:
                    bar_color = "#00D4AA"
                elif conf >= 50:
                    bar_color = "#FFE66D"
                else:
                    bar_color = "#FF6B6B"

                st.markdown(f"""
                <div class="glass-card" style="padding: 16px 20px; margin-bottom: 12px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong style="color: var(--text-primary); font-size: 1.05rem;">{role.get('role', '')}</strong>
                            <div style="color: var(--text-secondary); font-size: 0.85rem; margin-top: 4px;">
                                {role.get('match_reason', '')}
                            </div>
                            <div style="color: var(--text-muted); font-size: 0.8rem; margin-top: 2px;">
                                💰 {role.get('salary_range', 'N/A')}
                            </div>
                        </div>
                        <div style="font-size: 1.3rem; font-weight: 700; color: {bar_color};">{conf}%</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
             st.info("No recommendations found.")
    else:
        st.info("No active resume found to calculate dataset matches.")



def _render_learning_tab(missing_skills: list):
    """Render learning recommendations tab."""

    if not missing_skills:
        st.success("🎉 No skill gaps detected! You're well-prepared.")
        return

    st.markdown("### 📚 Learning Resources for Missing Skills")
    st.markdown(f"<p style='color: var(--text-secondary);'>Resources to help you learn the {len(missing_skills)} missing skills.</p>", unsafe_allow_html=True)

    with st.spinner("Finding learning resources..."):
        resources = get_learning_resources(missing_skills[:8])

    for item in resources:
        skill = item.get("skill", "")
        skill_resources = item.get("resources", [])

        with st.expander(f"📖 {skill}", expanded=False):
            for res in skill_resources:
                badge_color = "#00D4AA" if res.get("type") == "free" else "#6C63FF"
                badge_text = "FREE" if res.get("type") == "free" else "PAID"

                st.markdown(f"""
                <div class="glass-card" style="padding: 12px 16px; margin-bottom: 8px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div>
                            <strong style="color: var(--text-primary);">{res.get('title', '')}</strong>
                            <div style="color: var(--text-muted); font-size: 0.8rem;">{res.get('platform', '')}</div>
                        </div>
                        <span style="background: {badge_color}; color: white; padding: 2px 10px; border-radius: 999px; font-size: 0.7rem; font-weight: 600;">{badge_text}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
