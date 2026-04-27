"""
Forgot Password page — email OTP verification then password reset.
"""

import time
import streamlit as st
from auth import (
    generate_and_send_otp, verify_otp_code,
    reset_password, validate_email,
    password_strength_label,
)
from database import get_user_by_email


def show_forgot_password(navigate):
    st.markdown('<div class="auth-card">', unsafe_allow_html=True)

    st.markdown("""
        <div class="brand-logo">
            <h1>🔐 AuthFlow</h1>
            <p>Reset your password</p>
        </div>
    """, unsafe_allow_html=True)

    # ── Step tracking ─────────────────────────────────────────────────────────
    if "fp_step" not in st.session_state:
        st.session_state.fp_step = 1        # 1=email, 2=otp, 3=new password
    if "fp_email" not in st.session_state:
        st.session_state.fp_email = ""
    if "fp_dev_otp" not in st.session_state:
        st.session_state.fp_dev_otp = ""

    step = st.session_state.fp_step

    # ── Step indicator ────────────────────────────────────────────────────────
    cols = st.columns(3)
    labels = ["1 Email", "2 OTP", "3 Reset"]
    for i, (c, lbl) in enumerate(zip(cols, labels), start=1):
        clr = "#6C63FF" if i == step else ("rgba(255,255,255,0.5)" if i < step else "rgba(255,255,255,0.2)")
        c.markdown(f"<div style='text-align:center;color:{clr};font-weight:600;font-size:0.85rem;'>{lbl}</div>", unsafe_allow_html=True)
    st.markdown("---")

    # ══════════════════════════════════════════
    # Step 1 — Enter email
    # ══════════════════════════════════════════
    if step == 1:
        fp_email_input = st.text_input("Registered Email", placeholder="you@example.com", key="fp_email_field")
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Send Reset OTP", key="fp_send_otp", use_container_width=True):
            ok, msg = validate_email(fp_email_input)
            if not ok:
                st.error(f"❌ {msg}")
            elif not get_user_by_email(fp_email_input):
                st.error("❌ No account found with that email.")
            else:
                with st.spinner("Sending OTP…"):
                    code = generate_and_send_otp(fp_email_input)
                    st.session_state.fp_email   = fp_email_input
                    st.session_state.fp_dev_otp = code
                    st.session_state.fp_step    = 2
                    time.sleep(0.8)
                st.rerun()

    # ══════════════════════════════════════════
    # Step 2 — Verify OTP
    # ══════════════════════════════════════════
    elif step == 2:
        st.markdown(f"""
            <div class="otp-hint">
                📨 OTP sent to <strong>{st.session_state.fp_email}</strong><br>
                Dev code: <strong>{st.session_state.fp_dev_otp}</strong> (valid 10 min)
            </div>
        """, unsafe_allow_html=True)

        otp_val = st.text_input("Enter OTP", placeholder="6-digit code", max_chars=6, key="fp_otp_val")
        st.markdown("<br>", unsafe_allow_html=True)

        col_v, col_b = st.columns(2)
        with col_v:
            if st.button("Verify OTP", key="fp_verify", use_container_width=True):
                with st.spinner("Verifying…"):
                    time.sleep(0.5)
                    valid = verify_otp_code(st.session_state.fp_email, otp_val)
                if valid:
                    st.success("✅ OTP verified!")
                    st.session_state.fp_step = 3
                    time.sleep(0.4)
                    st.rerun()
                else:
                    st.error("❌ Invalid or expired OTP.")
        with col_b:
            if st.button("← Back", key="fp_back2", use_container_width=True):
                st.session_state.fp_step = 1
                st.rerun()

    # ══════════════════════════════════════════
    # Step 3 — Set new password
    # ══════════════════════════════════════════
    elif step == 3:
        new_pass = st.text_input("New Password", type="password", placeholder="Strong password", key="fp_newp")
        if new_pass:
            label, color = password_strength_label(new_pass)
            pct = {"Weak": 25, "Fair": 50, "Good": 75, "Strong": 100}[label]
            st.markdown(f"""
                <div style="margin-top:-8px; margin-bottom:10px;">
                    <div style="background:rgba(255,255,255,0.08); border-radius:4px; height:5px;">
                        <div class="strength-bar" style="width:{pct}%; background:{color}; height:5px;"></div>
                    </div>
                    <span style="color:{color}; font-size:0.78rem;">{label}</span>
                </div>
            """, unsafe_allow_html=True)

        conf_pass = st.text_input("Confirm Password", type="password", placeholder="Re-enter", key="fp_conf")
        st.markdown("<br>", unsafe_allow_html=True)

        if st.button("Reset Password", key="fp_reset_btn", use_container_width=True):
            if new_pass != conf_pass:
                st.error("❌ Passwords do not match.")
            else:
                with st.spinner("Updating password…"):
                    time.sleep(0.6)
                    ok, msg = reset_password(st.session_state.fp_email, new_pass)
                if ok:
                    st.success(f"✅ {msg}")
                    # Clear fp state
                    for k in ["fp_step", "fp_email", "fp_dev_otp"]:
                        st.session_state.pop(k, None)
                    time.sleep(1.2)
                    navigate("signin")
                else:
                    st.error(f"❌ {msg}")

    # ── Footer ────────────────────────────────────────────────────────────────
    st.markdown("<br>")
    st.markdown("---")
    if st.button("← Back to Sign In", key="fp_to_signin"):
        for k in ["fp_step", "fp_email", "fp_dev_otp"]:
            st.session_state.pop(k, None)
        navigate("signin")

    st.markdown('</div>', unsafe_allow_html=True)