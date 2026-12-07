
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Account() {
  const { user } = useAuth();

  return (
    <section className="container page-section">
      <div className="page-title">
        <span className="eyebrow">YOUR NIVORA</span>

        <h1>
          Hello, <em>{user?.user_name || user?.name || "there"}.</em>
        </h1>
      </div>

      <div className="account-links">
        <Link to="/orders">
          <strong>Your orders</strong>
          <span>Track your recent purchases ↗</span>
        </Link>

        <Link to="/shop">
          <strong>Explore the collection</strong>
          <span>Find your next favourite ↗</span>
        </Link>

        {user?.role === "admin" && (
          <Link to="/admin">
            <strong>Admin dashboard</strong>
            <span>Manage the store ↗</span>
          </Link>
        )}
      </div>

      <p className="muted">
        Email: {user?.user_email || user?.email || "—"}
      </p>
    </section>
  );
}
