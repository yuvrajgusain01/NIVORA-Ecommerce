
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Register() {
  const [form, setForm] = useState({
    user_name: "",
    user_email: "",
    password: "",
  });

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
  };

  const submit = async (e) => {
    e.preventDefault();

    setError("");
    setBusy(true);

    try {
      await register(form);

      navigate("/login", {
        state: { registered: true },
      });
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Could not create your account."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <span className="eyebrow">JOIN THE NIVORA EDIT</span>

        <h1>
          Your style.
          <br />
          <em>Your story.</em>
        </h1>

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
          Password
          <input
            type="password"
            name="password"
            minLength={8}
            required
            value={form.password}
            onChange={change}
            placeholder="Create a password"
          />
        </label>

        {error && <p className="error">{error}</p>}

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
    </section>
  );
}
