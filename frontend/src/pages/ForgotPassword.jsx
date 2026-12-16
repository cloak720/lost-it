import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api.js";
import { useAuth } from "../AuthContext.jsx";
import { confetti } from "../confetti.js";

// Step 1: ask for the email → a 6-digit code is emailed.
// Step 2: enter the code + a new password → logged straight in.
export default function ForgotPassword() {
  const { acceptSession } = useAuth();
  const navigate = useNavigate();
  const [step, setStep] = useState("email");
  const [email, setEmail] = useState("");
  const [code, setCode] = useState("");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [notice, setNotice] = useState("");
  const [devMode, setDevMode] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function sendCode(e) {
    e?.preventDefault();
    setError("");
    setBusy(true);
    try {
      const d = await api("/auth/forgot", { method: "POST", body: { email } });
      setNotice(d.message);
      setDevMode(d.dev_mode);
      setStep("code");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  async function resetPassword(e) {
    e.preventDefault();
    setError("");
    if (password !== confirm) return setError("The two passwords don't match");
    setBusy(true);
    try {
      const d = await api("/auth/reset", { method: "POST", body: { email, code, password } });
      acceptSession(d);
      confetti();
      navigate("/");
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }

  return (
    <div className="pass-wrap">
      <form className="pass" onSubmit={step === "email" ? sendCode : resetPassword}>
        <span className="pass-clip" aria-hidden="true" />
        <div className="pass-head">
          <span>Lost-It · Campus</span>
          <b>{step === "email" ? "Lost your password?" : "Check your email"}</b>
        </div>

        <div className="pass-body">
          <div className="pass-photo" aria-hidden="true">{step === "email" ? "🔑" : "📬"}</div>

          {step === "email" ? (
            <>
              <p className="pass-text">Happens to the best of us. Enter your college email and we'll send you a 6-digit code.</p>
              <label>College email
                <input type="email" required autoComplete="email" value={email} onChange={(e) => setEmail(e.target.value)} />
              </label>
              {error && <p className="error">{error}</p>}
              <button className="btn btn-block" disabled={busy}>{busy ? "Sending…" : "Email me a code →"}</button>
            </>
          ) : (
            <>
              <p className="pass-text">{notice}</p>
              {devMode && (
                <p className="pass-note">
                  🛠 Dev mode: email isn't set up yet, so the code is printed in the <b>backend terminal</b> instead.
                </p>
              )}
              <label>6-digit code
                <input className="code-input" required inputMode="numeric" autoComplete="one-time-code"
                  pattern="\d{6}" maxLength={6} placeholder="••••••" value={code}
                  onChange={(e) => setCode(e.target.value.replace(/\D/g, ""))} />
              </label>
              <label>New password
                <input type="password" required minLength={6} autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} />
              </label>
              <label>Repeat new password
                <input type="password" required minLength={6} autoComplete="new-password" value={confirm} onChange={(e) => setConfirm(e.target.value)} />
              </label>
              {error && <p className="error">{error}</p>}
              <button className="btn btn-block" disabled={busy}>{busy ? "Checking…" : "Reset password & log in →"}</button>
              <button type="button" className="btn btn-outline btn-xs pass-demo" onClick={sendCode} disabled={busy}>
                Didn't get it? Send a new code
              </button>
            </>
          )}

          <p className="pass-foot">
            Remembered it? <Link to="/login">Back to log in</Link>
          </p>
        </div>
        <div className="pass-barcode" aria-hidden="true" />
      </form>
    </div>
  );
}
