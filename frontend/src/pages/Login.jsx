
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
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
    <section className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <span className="eyebrow">WELCOME BACK</span>

        <h1>
          Good to see
          <br />
          <em>you again.</em>
        </h1>

        <label>
          Email address
          <input
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            placeholder="Enter your email"
          />
        </label>

        <label>
          Password
          <input
            type="password"
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter your password"
          />
        </label>

        <div className="auth-help">
          <Link to="/forgot-password">Forgot password?</Link>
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
          <Link to="/register">Create an account</Link>
        </p>
      </form>
    </section>
  );
}
