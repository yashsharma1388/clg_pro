"""
AI Job Analyzer — Main Streamlit Application
===============================================
Entry point for the Streamlit web application.
Handles navigation, authentication, and page routing.
"""

import streamlit as st
from pathlib import Path

# ── Page Configuration (must be first Streamlit call) ──
st.set_page_config(
    page_title="AI Job Analyzer",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "About": "# AI Job Analyzer\nYour AI-powered career assistant.",
    },
)

# ── Load Custom CSS ──
css_path = Path(__file__).parent / "assets" / "style.css"
if css_path.exists():
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── Initialize Database ──
from utils.db import init_db
init_db()

# ── Auth Check ──
from utils.auth import is_authenticated, render_auth_page, logout, get_current_username

if not is_authenticated():
    render_auth_page()
    st.stop()

# ── Sidebar Navigation ──
with st.sidebar:
    # User info
    username = get_current_username()
    st.markdown(f"""
    <div style="text-align: center; padding: 20px 0 10px;">
        <div style="font-size: 2.5rem;">🎯</div>
        <div style="font-size: 1.2rem; font-weight: 700;
                    background: linear-gradient(135deg, #6C63FF, #00D4AA);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text; margin-top: 4px;">
            AI Job Analyzer
        </div>
        <div style="color: #9CA3AF; font-size: 0.85rem; margin-top: 6px;">
            Welcome, <strong style="color: #E0E0E0;">{username}</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Navigation
    pages = {
        "🏠 Home": "home",
        "📄 Upload Resume": "upload_resume",
        "🔍 Job Analyzer": "job_analyzer",
        "✨ Resume Builder": "resume_builder",
        "📊 Dashboard": "dashboard",
    }

    # Handle navigation from quick-action buttons
    if "nav_page" in st.session_state:
        default_index = list(pages.keys()).index(st.session_state["nav_page"]) if st.session_state["nav_page"] in pages else 0
        del st.session_state["nav_page"]
    else:
        default_index = 0

    selected_page = st.radio(
        "Navigation",
        options=list(pages.keys()),
        index=default_index,
        label_visibility="collapsed",
    )

    st.markdown("---")

    # AI Status indicator
    from utils.ai_engine import is_ai_available
    if is_ai_available():
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px; padding: 8px 0;">
            <span class="status-dot status-active"></span>
            <span style="color: #9CA3AF; font-size: 0.8rem;">AI Engine Active</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px; padding: 8px 0;">
            <span class="status-dot status-warning"></span>
            <span style="color: #9CA3AF; font-size: 0.8rem;">Template Mode</span>
        </div>
        """, unsafe_allow_html=True)

    # Logout button
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚪 Logout", use_container_width=True):
        logout()
        st.rerun()

    # Footer
    st.markdown("""
    <div style="position: absolute; bottom: 20px; left: 20px; right: 20px;
                text-align: center; color: #6B7280; font-size: 0.75rem;">
        AI Job Analyzer v1.0<br>
        Built with Streamlit & Gemini
    </div>
    """, unsafe_allow_html=True)


# ── Page Routing ──
page_key = pages[selected_page]

if page_key == "home":
    from views.home import render
    render()
elif page_key == "upload_resume":
    from views.upload_resume import render
    render()
elif page_key == "job_analyzer":
    from views.job_analyzer import render
    render()
elif page_key == "resume_builder":
    from views.resume_builder import render
    render()
elif page_key == "dashboard":
    from views.dashboard import render
    render()
