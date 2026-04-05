"""
AI Job Analyzer — Authentication
=================================
Lightweight auth system with bcrypt password hashing and Streamlit session state.
"""

import streamlit as st
import bcrypt

from utils.db import create_user, get_user_by_email, get_user_by_username
from config import MIN_PASSWORD_LENGTH


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    """Verify a password against a bcrypt hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


def signup(username: str, email: str, password: str) -> tuple[bool, str]:
    """
    Create a new user account.
    Returns (success: bool, message: str).
    """
    # Validation
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if "@" not in email or "." not in email:
        return False, "Please enter a valid email address."
    if len(password) < MIN_PASSWORD_LENGTH:
        return False, f"Password must be at least {MIN_PASSWORD_LENGTH} characters."

    # Check existing
    if get_user_by_email(email):
        return False, "An account with this email already exists."
    if get_user_by_username(username):
        return False, "This username is already taken."

    # Create user
    pw_hash = hash_password(password)
    user_id = create_user(username, email, pw_hash)

    if user_id is None:
        return False, "Could not create account. Please try again."

    return True, "Account created successfully! Please log in."


def login(email: str, password: str) -> tuple[bool, str]:
    """
    Authenticate a user.
    Returns (success: bool, message: str).
    On success, sets session state.
    """
    email = email.strip().lower()

    if not email or not password:
        return False, "Please enter both email and password."

    user = get_user_by_email(email)
    if user is None:
        return False, "No account found with this email."

    if not verify_password(password, user["password_hash"]):
        return False, "Incorrect password."

    # Set session
    st.session_state["authenticated"] = True
    st.session_state["user_id"] = user["id"]
    st.session_state["username"] = user["username"]
    st.session_state["email"] = user["email"]

    return True, f"Welcome back, {user['username']}!"


def logout():
    """Clear session state."""
    for key in ["authenticated", "user_id", "username", "email"]:
        st.session_state.pop(key, None)


def is_authenticated() -> bool:
    """Check if the current session is authenticated."""
    return st.session_state.get("authenticated", False)


def get_current_user_id() -> int | None:
    """Get the current user's ID from session."""
    return st.session_state.get("user_id")


def get_current_username() -> str:
    """Get the current user's username from session."""
    return st.session_state.get("username", "Guest")


def render_auth_page():
    """Render the login/signup page."""
    st.markdown("""
    <div class="hero-container" style="text-align: center;">
        <div class="hero-title">🎯 AI Job Analyzer</div>
        <div class="hero-subtitle">Your AI-powered career assistant</div>
    </div>
    """, unsafe_allow_html=True)

    tab_login, tab_signup = st.tabs(["🔑 Login", "📝 Sign Up"])

    with tab_login:
        with st.form("login_form", clear_on_submit=False):
            st.subheader("Welcome Back")
            email = st.text_input("Email", placeholder="you@example.com", key="login_email")
            password = st.text_input("Password", type="password",
                                     placeholder="Enter your password", key="login_pass")
            submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                success, msg = login(email, password)
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with tab_signup:
        with st.form("signup_form", clear_on_submit=True):
            st.subheader("Create Account")
            username = st.text_input("Username", placeholder="johndoe", key="signup_user")
            email = st.text_input("Email", placeholder="you@example.com", key="signup_email")
            password = st.text_input("Password", type="password",
                                     placeholder="Min 6 characters", key="signup_pass")
            confirm = st.text_input("Confirm Password", type="password",
                                    placeholder="Repeat password", key="signup_confirm")
            submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                if password != confirm:
                    st.error("Passwords do not match.")
                else:
                    success, msg = signup(username, email, password)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
