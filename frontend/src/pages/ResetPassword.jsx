
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { authApi } from "../services/api";

export default function ResetPassword() {
  const [params] = useSearchParams();

  // Read token from URL. Never display it in the UI.
  const token = params.get("token_hash") || "";

  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    if (!token) {
      setError("Reset token is missing. Please request a new reset link.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    try {
      setLoading(true);

      const { data } = await authApi.resetPassword({
        token,
        new_password: password,
      });

      setMessage(data.message || "Password updated successfully.");

      setPassword("");
      setConfirmPassword("");
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Password reset failed. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <section className="auth-wrap">
      <form className="auth-card" onSubmit={submit}>
        <span className="eyebrow">ONE LAST STEP</span>

        <h1>
          Choose a new
          <br />
          <em>password.</em>
        </h1>

        <label>
          New password
          <input
            type="password"
            placeholder="Enter new password"
            autoComplete="new-password"
            minLength={8}
            required
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </label>

        <label>
          Confirm new password
          <input
            type="password"
            placeholder="Confirm new password"
            autoComplete="new-password"
            minLength={8}
            required
            value={confirmPassword}
            onChange={(e) => setConfirmPassword(e.target.value)}
          />
        </label>

        <button
          type="submit"
          className="btn btn-dark full-btn"
          disabled={loading}
        >
          {loading ? "Updating..." : "Update password"}
        </button>

        {message && (
          <p className="notice">{message}</p>
        )}

        {error && (
          <p className="error">{error}</p>
        )}

        <p className="auth-switch">
          <Link to="/login">Back to sign in</Link>
        </p>
      </form>
    </section>
  );
}
