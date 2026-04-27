"""
Sign In page — Email/Password, Username/Password, Google OAuth (mock), OTP login.
"""

import time
import streamlit as st
from auth import (
    login_with_email, login_with_username,
    generate_and_send_otp, verify_otp_code,
    generate_remember_token, MOCK_GOOGLE_USER,
    hash_password,
)
from database import (
    update_last_login, save_remember_token,
    get_user_by_email, create_user,
)


def _set_session(user: dict, remember: bool, navigate):
    """Populate session state after successful auth."""
    st.session_state.authenticated = True
    st.session_state.user_id  = user["id"]
    st.session_state.username = user["username"]
    st.session_state.email    = user["email"]
    st.session_state.full_name = user["full_name"]
    st.session_state.avatar_color = user.get("avatar_color", "#6C63FF")
    st.session_state.remember_me = remember
    update_last_login(user["id"])
    if remember:
        token = generate_remember_token()
        save_remember_token(user["id"], token)
        st.session_state.remember_token = token
    navigate("dashboard")


def show_signin(navigate):
    st.markdown('<div class="auth-card">', unsafe_allow_html=True)

    # Brand
    st.markdown("""
        <div class="brand-logo">
            <h1>🔐 AuthFlow</h1>
            <p>Secure Authentication System</p>
        </div>
    """, unsafe_allow_html=True)

    # ── Tab selector ─────────────────────────────────────────────────────────
    tab_email, tab_username, tab_otp = st.tabs(["📧 Email", "👤 Username", "🔑 OTP"])

    # ═══════════════════════════════════════════════
    # Tab 1 — Email & Password
    # ═══════════════════════════════════════════════
    with tab_email:
        st.markdown("<br>", unsafe_allow_html=True)
        email = st.text_input("Email Address", placeholder="you@example.com", key="si_email")
        password = st.text_input("Password", type="password", placeholder="••••••••", key="si_pass")
        col1, col2 = st.columns([1, 1])
        with col1:
            remember = st.checkbox("Remember me", key="si_rem")
        with col2:
            if st.button("Forgot password?", key="si_fp", use_container_width=True):
                navigate("forgot_password")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Sign In", key="si_email_btn", use_container_width=True):
            if not email or not password:
                st.error("Please fill in all fields.")
            else:
                with st.spinner("Authenticating…"):
                    time.sleep(0.6)
                    user, err = login_with_email(email, password)
                if user:
                    st.success("✅ Signed in successfully!")
                    time.sleep(0.4)
                    _set_session(user, remember, navigate)
                else:
                    st.error(f"❌ {err}")

        # Google OAuth (mock)
        st.markdown('<div class="divider">or continue with</div>', unsafe_allow_html=True)
        if st.button("🌐  Sign in with Google", key="google_btn", use_container_width=True):
            with st.spinner("Connecting to Google…"):
                time.sleep(1)
            # Ensure mock Google user exists in DB
            existing = get_user_by_email(MOCK_GOOGLE_USER["email"])
            if not existing:
                create_user(
                    MOCK_GOOGLE_USER["full_name"],
                    MOCK_GOOGLE_USER["username"],
                    MOCK_GOOGLE_USER["email"],
                    hash_password("GoogleOAuth!1"),  # placeholder hash
                    MOCK_GOOGLE_USER["avatar_color"],
                )
            user = get_user_by_email(MOCK_GOOGLE_USER["email"])
            st.success("✅ Google sign-in successful!")
            time.sleep(0.3)
            _set_session(user, False, navigate)

    # ═══════════════════════════════════════════════
    # Tab 2 — Username & Password
    # ═══════════════════════════════════════════════
    with tab_username:
        st.markdown("<br>", unsafe_allow_html=True)
        uname = st.text_input("Username", placeholder="john_doe", key="si_uname")
        upass = st.text_input("Password", type="password", placeholder="••••••••", key="si_upass")
        urem  = st.checkbox("Remember me", key="si_urem")

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Sign In", key="si_uname_btn", use_container_width=True):
            if not uname or not upass:
                st.error("Please fill in all fields.")
            else:
                with st.spinner("Authenticating…"):
                    time.sleep(0.6)
                    user, err = login_with_username(uname, upass)
                if user:
                    st.success("✅ Signed in successfully!")
                    time.sleep(0.4)
                    _set_session(user, urem, navigate)
                else:
                    st.error(f"❌ {err}")

    # ═══════════════════════════════════════════════
    # Tab 3 — OTP Login
    # ═══════════════════════════════════════════════
    with tab_otp:
        st.markdown("<br>", unsafe_allow_html=True)
        if "otp_email_sent" not in st.session_state:
            st.session_state.otp_email_sent = False
        if "otp_dev_code" not in st.session_state:
            st.session_state.otp_dev_code = ""

        otp_email = st.text_input("Email Address", placeholder="you@example.com", key="otp_email")

        if not st.session_state.otp_email_sent:
            if st.button("Send OTP", key="send_otp_btn", use_container_width=True):
                if not otp_email:
                    st.error("Enter your email first.")
                elif not get_user_by_email(otp_email):
                    st.error("No account found with that email.")
                else:
                    with st.spinner("Sending OTP…"):
                        code = generate_and_send_otp(otp_email)
                        st.session_state.otp_email_sent = True
                        st.session_state.otp_target_email = otp_email
                        st.session_state.otp_dev_code = code
                        time.sleep(0.8)
                    st.rerun()
        else:
            st.markdown(f"""
                <div class="otp-hint">
                    🔑 <strong>Dev mode:</strong> OTP sent to console.<br>
                    Your code: <strong>{st.session_state.otp_dev_code}</strong>
                </div>
            """, unsafe_allow_html=True)
            otp_input = st.text_input("Enter OTP", placeholder="6-digit code", max_chars=6, key="otp_input")

            col_v, col_r = st.columns(2)
            with col_v:
                if st.button("Verify OTP", key="verify_otp_btn", use_container_width=True):
                    if not otp_input:
                        st.error("Enter the OTP.")
                    else:
                        with st.spinner("Verifying…"):
                            time.sleep(0.5)
                            valid = verify_otp_code(st.session_state.otp_target_email, otp_input)
                        if valid:
                            user = get_user_by_email(st.session_state.otp_target_email)
                            st.success("✅ OTP verified!")
                            time.sleep(0.4)
                            st.session_state.otp_email_sent = False
                            _set_session(user, False, navigate)
                        else:
                            st.error("❌ Invalid or expired OTP.")
            with col_r:
                if st.button("Resend", key="resend_otp_btn", use_container_width=True):
                    st.session_state.otp_email_sent = False
                    st.rerun()

    # ── Footer nav ────────────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    col_l, col_r = st.columns([3, 2])
    with col_l:
        st.markdown("Don't have an account?")
    with col_r:
        if st.button("Create Account →", key="goto_signup"):
            navigate("signup")

    st.markdown('</div>', unsafe_allow_html=True)