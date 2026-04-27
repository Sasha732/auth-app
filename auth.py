"""
Authentication helpers — password hashing, validation, OTP generation.
"""

import re
import random
import string
import secrets
from passlib.context import CryptContext
from database import (
    get_user_by_email, get_user_by_username,
    save_otp, verify_otp, update_password,
)

# ── Password hashing context ──────────────────────────────────────────────────
pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:
    return pwd_ctx.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)


# ── Input validation ──────────────────────────────────────────────────────────

def validate_email(email: str) -> tuple[bool, str]:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w{2,}$"
    if re.match(pattern, email):
        return True, ""
    return False, "Invalid email address format."


def validate_password_strength(password: str) -> tuple[bool, str]:
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False, "Password must contain at least one special character."
    return True, ""


def validate_username(username: str) -> tuple[bool, str]:
    if len(username) < 3:
        return False, "Username must be at least 3 characters."
    if len(username) > 20:
        return False, "Username must be 20 characters or fewer."
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Username may only contain letters, digits, and underscores."
    return True, ""


def password_strength_label(password: str) -> tuple[str, str]:
    """Returns (label, colour) for a visual strength indicator."""
    score = 0
    checks = [
        len(password) >= 8,
        bool(re.search(r"[A-Z]", password)),
        bool(re.search(r"[a-z]", password)),
        bool(re.search(r"\d", password)),
        bool(re.search(r"[!@#$%^&*(),.?\":{}|<>]", password)),
    ]
    score = sum(checks)
    if score <= 2:
        return "Weak", "#ef4444"
    if score <= 3:
        return "Fair", "#f59e0b"
    if score == 4:
        return "Good", "#3b82f6"
    return "Strong", "#10b981"


# ── Auth flows ────────────────────────────────────────────────────────────────

def login_with_email(email: str, password: str):
    """Returns (user_dict | None, error_message)."""
    user = get_user_by_email(email)
    if not user:
        return None, "No account found with that email."
    if not verify_password(password, user["password_hash"]):
        return None, "Incorrect password."
    return user, ""


def login_with_username(username: str, password: str):
    user = get_user_by_username(username)
    if not user:
        return None, "No account found with that username."
    if not verify_password(password, user["password_hash"]):
        return None, "Incorrect password."
    return user, ""


# ── OTP ───────────────────────────────────────────────────────────────────────

def generate_and_send_otp(email: str) -> str:
    """Generates a 6-digit OTP, stores it, and 'sends' it (prints to console)."""
    otp = "".join(random.choices(string.digits, k=6))
    save_otp(email, otp, ttl_minutes=10)
    # --- Simulate email / SMS delivery ---
    print(f"\n{'='*50}")
    print(f"  📧  OTP for {email}: {otp}  (valid 10 min)")
    print(f"{'='*50}\n")
    return otp  # returned so callers can display it in dev mode


def verify_otp_code(email: str, code: str) -> bool:
    return verify_otp(email, code)


# ── Password reset ────────────────────────────────────────────────────────────

def reset_password(email: str, new_password: str) -> tuple[bool, str]:
    ok, msg = validate_password_strength(new_password)
    if not ok:
        return False, msg
    update_password(email, hash_password(new_password))
    return True, "Password updated successfully."


# ── Remember-me token ─────────────────────────────────────────────────────────

def generate_remember_token() -> str:
    return secrets.token_urlsafe(32)


# ── Google OAuth simulation ───────────────────────────────────────────────────
MOCK_GOOGLE_USER = {
    "email": "demo.google@gmail.com",
    "full_name": "Google Demo User",
    "username": "google_demo",
    "avatar_color": "#EA4335",
}