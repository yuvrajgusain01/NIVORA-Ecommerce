
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

function EyeIcon({ visible }) {
  return visible ? (
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M3 3l18 18" />
      <path d="M10.6 10.6a2 2 0 002.8 2.8" />
      <path d="M9.9 5.2A10.8 10.8 0 0112 5c5 0 9 5 9 7a10.5 10.5 0 01-3 3.7" />
      <path d="M6.6 6.6C4.3 8 3 10.5 3 12c0 2 4 7 9 7 1 0 2-.3 3-.7" />
    </svg>
  ) : (
    <svg
      width="20"
      height="20"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z" />
      <circle cx="12" cy="12" r="3" />
    </svg>
  );
}

export default function Register() {
  const [form, setForm] = useState({
    user_name: "",
    user_email: "",
    phone_number: "",
    password: "",
  });

  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const { register } = useAuth();
  const navigate = useNavigate();

  const change = (e) => {
    const { name, value } = e.target;

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    if (error) {
      setError("");
    }
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    if (form.password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setBusy(true);

    try {
      await register({
        ...form,
        phone_number: form.phone_number.trim() || null,
      });

      navigate("/login", {
        state: { registered: true },
      });

    } catch (err) {
      console.error("Registration error:", err);

      const detail = err.response?.data?.detail;

      let errorMessage = "Could not create your account. Please try again.";

      if (Array.isArray(detail)) {
        errorMessage = detail
          .map((item) => item.msg || "Invalid input")
          .join(". ");
      } else if (typeof detail === "string") {
        errorMessage = detail;
      } else if (err.message) {
        errorMessage = err.message;
      }

      setError(errorMessage);

    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="auth-wrap register-page">

      <div className="register-layout">

        {/* LEFT SIDE - BRAND SECTION */}
        <div className="register-story">

          <span className="register-tag">
            THE NIVORA EXPERIENCE
          </span>

          <h1>
            Dress beyond
            <br />
            <em>ordinary.</em>
          </h1>

          <p className="register-description">
            Discover a collection designed around effortless
            style, timeless details and the confidence to
            express yourself.
          </p>

          <div className="register-divider"></div>

          <div className="register-benefits">

            <div className="register-benefit">
              <span>01</span>
              <div>
                <h3>Curated Collections</h3>
                <p>Pieces selected for your everyday style.</p>
              </div>
            </div>

            <div className="register-benefit">
              <span>02</span>
              <div>
                <h3>Easy Shopping</h3>
                <p>A simple and seamless shopping experience.</p>
              </div>
            </div>

            <div className="register-benefit">
              <span>03</span>
              <div>
                <h3>Made for You</h3>
                <p>Find styles that tell your story.</p>
              </div>
            </div>

          </div>

          <div className="register-bottom-text">
            <span>YOUR STYLE. YOUR STORY.</span>
            <span>NIVORA ©</span>
          </div>

        </div>

        {/* RIGHT SIDE - REGISTRATION FORM */}
        <form className="auth-card register-form" onSubmit={submit}>

          <span className="eyebrow">JOIN THE NIVORA EDIT</span>

          <h2>
            Your style.
            <br />
            <em>Your story.</em>
          </h2>

          <label>
            Your name
            <input
              type="text"
              name="user_name"
              required
              value={form.user_name}
              onChange={change}
              placeholder="Enter your name"
            />
          </label>

          <label>
            Email address
            <input
              type="email"
              name="user_email"
              required
              value={form.user_email}
              onChange={change}
              placeholder="Enter your email"
            />
          </label>

          <label>
            Phone Number (Optional)
            <input
              type="tel"
              name="phone_number"
              value={form.phone_number}
              onChange={change}
              placeholder="Enter your phone number"
              maxLength={16}
            />
          </label>

          <label>
            Password

            <div className="password-wrapper">
              <input
                type={showPassword ? "text" : "password"}
                name="password"
                minLength={8}
                required
                value={form.password}
                onChange={change}
                placeholder="Create a password"
                autoComplete="new-password"
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? "Hide password" : "Show password"}
              >
                <EyeIcon visible={showPassword} />
              </button>
            </div>
          </label>

          <label>
            Confirm Password

            <div className="password-wrapper">
              <input
                type={showConfirmPassword ? "text" : "password"}
                minLength={8}
                required
                value={confirmPassword}
                onChange={(e) => {
                  setConfirmPassword(e.target.value);
                  if (error) setError("");
                }}
                placeholder="Confirm your password"
                autoComplete="new-password"
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                aria-label={showConfirmPassword ? "Hide password" : "Show password"}
              >
                <EyeIcon visible={showConfirmPassword} />
              </button>
            </div>
          </label>

          {error && (
            <p className="error" role="alert">
              {error}
            </p>
          )}

          <button
            type="submit"
            className="btn btn-dark full-btn"
            disabled={busy}
          >
            {busy ? "Creating account..." : "Create account"}
          </button>

          <p className="auth-switch">
            Already a member?{" "}
            <Link to="/login">Sign in</Link>
          </p>

        </form>

      </div>

    </section>
  );
}
