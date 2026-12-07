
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

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  const submit = async (e) => {
    e.preventDefault();

    setError("");
    setBusy(true);

    try {
      await login({
        user_email: email,
        password: password,
      });

      navigate("/");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to sign in. Check your email and password."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="auth-wrap login-page">

      <div className="login-layout">

        {/* LEFT SIDE - BRAND SECTION */}

        <div className="login-story">

          <span className="register-tag">
            WELCOME TO NIVORA
          </span>

          <h1 className="login-hero-title">
            Discover your
            <br />
            <em>signature style.</em>
          </h1>

          <p className="register-description">
            Your next favourite look is waiting.
            Sign in to explore collections, manage your
            orders and enjoy a seamless shopping experience.
          </p>

          <div className="register-divider"></div>

          <div className="register-benefits">

            <div className="register-benefit">
              <span>01</span>
              <div>
                <h3>Your Personal Collection</h3>
                <p>Explore styles that match your taste.</p>
              </div>
            </div>

            <div className="register-benefit">
              <span>02</span>
              <div>
                <h3>Track Your Orders</h3>
                <p>Keep an eye on your purchases.</p>
              </div>
            </div>

            <div className="register-benefit">
              <span>03</span>
              <div>
                <h3>Easy Shopping</h3>
                <p>Pick up right where you left off.</p>
              </div>
            </div>

          </div>

          <div className="register-bottom-text">
            <span>YOUR STYLE. YOUR STORY.</span>
            <span>NIVORA ©</span>
          </div>

        </div>

        {/* RIGHT SIDE - LOGIN FORM */}

        <form className="auth-card login-form" onSubmit={submit}>

          <span className="eyebrow">WELCOME BACK</span>

          <h2>
            Good to see
            <br />
            <em>you again.</em>
          </h2>

          <label>
            Email address

            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              autoComplete="email"
            />
          </label>

          <label>
            Password

            <div className="password-wrapper">

              <input
                type={showPassword ? "text" : "password"}
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                autoComplete="current-password"
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={
                  showPassword ? "Hide password" : "Show password"
                }
                title={
                  showPassword ? "Hide password" : "Show password"
                }
              >
                <EyeIcon visible={showPassword} />
              </button>

            </div>
          </label>

          <div className="auth-help">
            <Link to="/forgot-password">
              Forgot password?
            </Link>
          </div>

          {error && <p className="error">{error}</p>}

          <button
            type="submit"
            className="btn btn-dark full-btn"
            disabled={busy}
          >
            {busy ? "Signing in..." : "Sign in"}
          </button>

          <p className="auth-switch">
            New to NIVORA?{" "}
            <Link to="/register">
              Create an account
            </Link>
          </p>

        </form>

      </div>

    </section>
  );
}
