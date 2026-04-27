"""
Dashboard page — shown only to authenticated users.
"""

import time
import streamlit as st
from database import delete_remember_token


def show_dashboard(navigate):
    # ── Top bar ───────────────────────────────────────────────────────────────
    col_brand, col_logout = st.columns([5, 1])
    with col_brand:
        st.markdown(
            "<h2 style='color:#fff; margin:0;'>🔐 AuthFlow <span style='font-size:1rem; color:rgba(255,255,255,0.4);'>Dashboard</span></h2>",
            unsafe_allow_html=True,
        )
    with col_logout:
        if st.button("Logout", key="logout_btn"):
            with st.spinner("Signing out…"):
                time.sleep(0.5)
            if st.session_state.get("user_id"):
                delete_remember_token(st.session_state.user_id)
            for k in ["authenticated", "user_id", "username", "email",
                      "full_name", "avatar_color", "remember_me",
                      "remember_token", "otp_email_sent"]:
                st.session_state.pop(k, None)
            st.session_state.page = "signin"
            st.rerun()

    st.markdown("---")

    # ── Profile card ─────────────────────────────────────────────────────────
    avatar_color = st.session_state.get("avatar_color", "#6C63FF")
    initials = "".join(w[0].upper() for w in (st.session_state.full_name or "U").split()[:2])

    st.markdown(f"""
        <div class="dash-card" style="text-align:center;">
            <div class="avatar" style="background:{avatar_color};">{initials}</div>
            <h3 style="color:#fff; margin:0 0 4px;">{st.session_state.full_name}</h3>
            <p style="color:rgba(255,255,255,0.5);">@{st.session_state.username}</p>
            <p style="color:rgba(255,255,255,0.4); font-size:0.85rem;">✉️ {st.session_state.email}</p>
        </div>
    """, unsafe_allow_html=True)

    # ── Stats row ─────────────────────────────────────────────────────────────
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
            <div class="dash-card" style="text-align:center;">
                <h3 style="color:#6C63FF; font-size:2rem; margin:0;">🛡️</h3>
                <p style="color:#fff; font-size:0.95rem; margin:4px 0;">Status</p>
                <p style="color:#10b981; font-weight:600; margin:0;">Active</p>
            </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
            <div class="dash-card" style="text-align:center;">
                <h3 style="color:#48CAE4; font-size:2rem; margin:0;">🔑</h3>
                <p style="color:#fff; font-size:0.95rem; margin:4px 0;">Auth Method</p>
                <p style="color:#48CAE4; font-weight:600; margin:0;">Password</p>
            </div>
        """, unsafe_allow_html=True)
    with col3:
        remember = "✅ On" if st.session_state.get("remember_me") else "❌ Off"
        st.markdown(f"""
            <div class="dash-card" style="text-align:center;">
                <h3 style="color:#f59e0b; font-size:2rem; margin:0;">📌</h3>
                <p style="color:#fff; font-size:0.95rem; margin:4px 0;">Remember Me</p>
                <p style="color:#f59e0b; font-weight:600; margin:0;">{remember}</p>
            </div>
        """, unsafe_allow_html=True)

    # ── Welcome message ───────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"""
        <div class="dash-card">
            <h3>👋 Welcome back, {st.session_state.full_name.split()[0]}!</h3>
            <p>You are securely signed in. Your session is protected by bcrypt-hashed
            credentials and route guards. All passwords are stored as irreversible hashes —
            never in plain text.</p>
        </div>
    """, unsafe_allow_html=True)

    # ── Feature highlights ────────────────────────────────────────────────────
    st.markdown("""
        <div class="dash-card">
            <h3>🔒 Security Features Active</h3>
            <p>
                ✅ &nbsp;Bcrypt password hashing &nbsp;|&nbsp;
                ✅ &nbsp;SQLite persistent storage &nbsp;|&nbsp;
                ✅ &nbsp;OTP verification &nbsp;|&nbsp;
                ✅ &nbsp;Route protection &nbsp;|&nbsp;
                ✅ &nbsp;Remember-me tokens
            </p>
        </div>
    """, unsafe_allow_html=True)