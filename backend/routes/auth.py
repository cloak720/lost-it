"""Register, log in, fetch the current user, and reset a forgotten password."""
import re
import secrets

from flask import Blueprint, current_app, g, jsonify, request
from flask_jwt_extended import create_access_token
from werkzeug.security import check_password_hash, generate_password_hash

from auth_utils import user_required
from db import execute, query
from mailer import mail_configured, send_email

bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
CODE_MINUTES = 15       # how long a reset code stays valid
MAX_ATTEMPTS = 5        # wrong guesses allowed per code
RESEND_SECONDS = 60     # wait this long before another code can be sent


def public_user(user):
    return {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "phone": user["phone"],
        "role": user["role"],
    }


def token_response(user, status=200):
    token = create_access_token(identity=str(user["id"]), additional_claims={"role": user["role"]})
    return jsonify(token=token, user=public_user(user)), status


@bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    phone = (data.get("phone") or "").strip() or None

    if len(name) < 2:
        return jsonify(error="Please enter your name"), 400
    if not EMAIL_RE.match(email):
        return jsonify(error="Please enter a valid email"), 400
    if len(password) < 6:
        return jsonify(error="Password must be at least 6 characters"), 400
    if query("SELECT id FROM users WHERE email = %s", (email,), one=True):
        return jsonify(error="An account with this email already exists"), 409

    # New accounts are always normal users. Admins are created with make_admin.py.
    user_id = execute(
        "INSERT INTO users (name, email, password_hash, phone) VALUES (%s, %s, %s, %s)",
        (name, email, generate_password_hash(password), phone),
    )
    user = query("SELECT * FROM users WHERE id = %s", (user_id,), one=True)
    return token_response(user, 201)


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = query("SELECT * FROM users WHERE email = %s", (email,), one=True)
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify(error="Wrong email or password"), 401
    if not user["is_active"]:
        return jsonify(error="Your account has been blocked by an admin"), 403
    return token_response(user)


@bp.get("/me")
@user_required
def me():
    return jsonify(user=public_user(g.user))


# ---------- Forgot password: step 1, email a 6-digit code ----------

@bp.post("/forgot")
def forgot_password():
    email = ((request.get_json(silent=True) or {}).get("email") or "").strip().lower()
    if not EMAIL_RE.match(email):
        return jsonify(error="Please enter a valid email"), 400

    # Same answer whether or not the account exists, so nobody can test which emails are registered.
    answer = jsonify(
        ok=True,
        message="If that email has a Lost-It account, a 6-digit code is on its way. It expires in 15 minutes.",
        dev_mode=not mail_configured(),
    )

    user = query("SELECT id, name, email, is_active FROM users WHERE email = %s", (email,), one=True)
    if not user or not user["is_active"]:
        return answer

    recent = query(
        "SELECT id FROM password_resets WHERE user_id = %s AND created_at > NOW() - INTERVAL %s SECOND",
        (user["id"], RESEND_SECONDS), one=True,
    )
    if recent:
        return answer  # a code was sent less than a minute ago

    code = f"{secrets.randbelow(10**6):06d}"
    execute("UPDATE password_resets SET used = TRUE WHERE user_id = %s AND used = FALSE", (user["id"],))
    execute(
        """INSERT INTO password_resets (user_id, code_hash, expires_at)
           VALUES (%s, %s, NOW() + INTERVAL %s MINUTE)""",
        (user["id"], generate_password_hash(code), CODE_MINUTES),
    )

    try:
        send_email(
            user["email"],
            "Your Lost-It password reset code",
            f"Hi {user['name']},\n\n"
            f"Your Lost-It verification code is: {code}\n\n"
            f"It expires in {CODE_MINUTES} minutes. If you didn't ask to reset your password, "
            f"you can ignore this email.\n\n- Lost-It, Campus Lost & Found",
        )
    except Exception:  # noqa: BLE001 - any SMTP problem
        current_app.logger.exception("Could not send reset email")
        return jsonify(error="We couldn't send the email right now. Please try again in a minute."), 502
    return answer


# ---------- Forgot password: step 2, check the code and set a new password ----------

@bp.post("/reset")
def reset_password():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    code = (data.get("code") or "").strip()
    password = data.get("password") or ""

    if len(password) < 6:
        return jsonify(error="New password must be at least 6 characters"), 400

    user = query("SELECT * FROM users WHERE email = %s", (email,), one=True)
    reset = user and query(
        """SELECT id, code_hash, attempts FROM password_resets
           WHERE user_id = %s AND used = FALSE AND expires_at > NOW()
           ORDER BY id DESC LIMIT 1""",
        (user["id"],), one=True,
    )
    if not reset:
        return jsonify(error="That code has expired or is invalid. Please request a new one."), 400

    if not check_password_hash(reset["code_hash"], code):
        attempts = reset["attempts"] + 1
        if attempts >= MAX_ATTEMPTS:
            execute("UPDATE password_resets SET attempts = %s, used = TRUE WHERE id = %s", (attempts, reset["id"]))
            return jsonify(error="Too many wrong tries. Please request a new code."), 400
        execute("UPDATE password_resets SET attempts = %s WHERE id = %s", (attempts, reset["id"]))
        return jsonify(error=f"Wrong code. {MAX_ATTEMPTS - attempts} tries left."), 400

    execute("UPDATE users SET password_hash = %s WHERE id = %s", (generate_password_hash(password), user["id"]))
    execute("UPDATE password_resets SET used = TRUE WHERE user_id = %s", (user["id"],))

    try:
        send_email(
            user["email"],
            "Your Lost-It password was changed",
            f"Hi {user['name']},\n\nYour Lost-It password was just changed. "
            f"If this wasn't you, reset it again right away.\n\n- Lost-It, Campus Lost & Found",
        )
    except Exception:  # noqa: BLE001 - the reset already worked; the notice is a bonus
        current_app.logger.exception("Could not send password-changed email")

    if not user["is_active"]:
        return jsonify(error="Password changed, but this account is blocked by an admin."), 403
    return token_response(user)
