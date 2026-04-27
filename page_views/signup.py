"""
Sign Up page — full registration with validation and password-strength meter.
"""

import time
import random
import streamlit as st
from auth import (
    hash_password,
    validate_email,
    validate_password_strength,
    validate_username,
    password_strength_label,
)
from database import create_user, get_user_by_email, get_user_by_username

AVATAR_COLORS = ["#6C63FF", "#48CAE4", "#10b981", "#f59e0b", "#ef4444", "#EC4899"]


def show_signup(navigate):
    st.markdown('<div class="auth-card">', unsafe_allow_html=True)

    st.markdown("""
        <div class="brand-logo">
            <h1>🔐 AuthFlow</h1>
            <p>Create your account</p>
        </div>
    """, unsafe_allow_html=True)

    full_name = st.text_input("Full Name", placeholder="Jane Doe", key="su_name")
    username  = st.text_input("Username", placeholder="jane_doe", key="su_uname")
    email     = st.text_input("Email Address", placeholder="jane@example.com", key="su_email")
    password  = st.text_input("Password", type="password", placeholder="Min 8 chars, upper, digit, symbol", key="su_pass")

    # ── Live password-strength indicator ─────────────────────────────────────
    if password:
        label, color = password_strength_label(password)
        pct = {"Weak": 25, "Fair": 50, "Good": 75, "Strong": 100}[label]
        st.markdown(f"""
            <div style="margin-top:-8px; margin-bottom:10px;">
                <div style="background:rgba(255,255,255,0.08); border-radius:4px; height:5px;">
                    <div class="strength-bar"
                         style="width:{pct}%; background:{color}; height:5px;"></div>
                </div>
                <span style="color:{color}; font-size:0.78rem;">{label}</span>
            </div>
        """, unsafe_allow_html=True)

    confirm   = st.text_input("Confirm Password", type="password", placeholder="Re-enter password", key="su_conf")
    agree     = st.checkbox("I agree to the Terms of Service & Privacy Policy", key="su_agree")

    st.markdown("<br>", unsafe_allow_html=True)

    if st.button("Create Account", key="su_btn", use_container_width=True):
        # ── Validation chain ─────────────────────────────────────────────────
        errors = []

        if not full_name.strip():
            errors.append("Full name is required.")

        ok, msg = validate_username(username)
        if not ok:
            errors.append(msg)

        ok, msg = validate_email(email)
        if not ok:
            errors.append(msg)

        ok, msg = validate_password_strength(password)
        if not ok:
            errors.append(msg)

        if password != confirm:
            errors.append("Passwords do not match.")

        if not agree:
            errors.append("You must accept the Terms of Service.")

        if errors:
            for e in errors:
                st.error(f"❌ {e}")
        else:
            with st.spinner("Creating your account…"):
                time.sleep(0.8)
                color = random.choice(AVATAR_COLORS)
                ok, msg = create_user(
                    full_name.strip(),
                    username.strip(),
                    email.strip(),
                    hash_password(password),
                    color,
                )
            if ok:
                st.success(f"🎉 {msg}")
                time.sleep(1)
                navigate("signin")
            else:
                st.error(f"❌ {msg}")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    col_l, col_r = st.columns([3, 2])
    with col_l:
        st.markdown("Already have an account?")
    with col_r:
        if st.button("Sign In →", key="goto_signin"):
            navigate("signin")

    st.markdown('</div>', unsafe_allow_html=True)