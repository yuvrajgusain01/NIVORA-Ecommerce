
import { Link, NavLink, useNavigate } from "react-router-dom";
import {
  Search,
  ShoppingBag,
  UserRound,
  Menu,
  X,
  LogOut,
  Package,
} from "lucide-react";
import { useState } from "react";
import { useCart } from "../context/CartContext";
import { useAuth } from "../context/AuthContext";

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const [search, setSearch] = useState("");

  const { count } = useCart();
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const closeMenu = () => setOpen(false);

  const submit = (e) => {
    e.preventDefault();

    navigate(`/shop?search=${encodeURIComponent(search)}`);
    closeMenu();
  };

  const handleLogout = () => {
    const confirmed = window.confirm(
      "Are you sure you want to sign out?"
    );

    if (!confirmed) return;

    logout();
    closeMenu();
    navigate("/");
  };

  return (
    <header className="navbar">
      <button
        className="icon-btn menu-toggle"
        onClick={() => setOpen(!open)}
        aria-label="Toggle menu"
      >
        {open ? <X size={23} /> : <Menu size={23} />}
      </button>

      <Link className="brand" to="/" onClick={closeMenu}>
        NIVORA<span>.</span>
      </Link>

      <nav className="nav-links">
        <NavLink to="/shop">Shop</NavLink>
        <NavLink to="/shop?gender=Male">Men</NavLink>
        <NavLink to="/shop?gender=Female">Women</NavLink>
        <NavLink to="/shop?category=Accessories">
          Accessories
        </NavLink>
      </nav>

      <div className="nav-actions">
        <form className="nav-search" onSubmit={submit}>
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search pieces"
          />

          <button type="submit" aria-label="Search">
            <Search size={17} />
          </button>
        </form>

        {user ? (
          <button
            className="icon-btn"
            title="Sign out"
            aria-label="Sign out"
            onClick={handleLogout}
          >
            <LogOut size={19} />
          </button>
        ) : (
          <Link
            className="icon-btn"
            to="/login"
            aria-label="Account"
          >
            <UserRound size={20} />
          </Link>
        )}

        <Link className="icon-btn bag-link" to="/cart">
          <ShoppingBag size={20} />
          <span>{count}</span>
        </Link>
      </div>

      {open && (
        <>
          <div
            className="menu-overlay"
            onClick={closeMenu}
          />

          <aside className="side-menu">
            <div className="side-menu-header">
              <span>MENU</span>

              <button
                className="icon-btn"
                onClick={closeMenu}
                aria-label="Close menu"
              >
                <X size={21} />
              </button>
            </div>

            <div className="side-menu-links">
              <NavLink to="/shop" onClick={closeMenu}>
                Shop all
              </NavLink>

              <NavLink
                to="/shop?gender=Male"
                onClick={closeMenu}
              >
                Men
              </NavLink>

              <NavLink
                to="/shop?gender=Female"
                onClick={closeMenu}
              >
                Women
              </NavLink>

              <NavLink
                to="/shop?category=Accessories"
                onClick={closeMenu}
              >
                Accessories
              </NavLink>
            </div>

            <div className="side-menu-divider" />

            <div className="side-menu-links">
              {user ? (
                <>
                  <Link to="/account" onClick={closeMenu}>
                    <UserRound size={17} />
                    My Account
                  </Link>

                  <Link to="/orders" onClick={closeMenu}>
                    <Package size={17} />
                    My Orders
                  </Link>

                  <button onClick={handleLogout}>
                    <LogOut size={17} />
                    Sign Out
                  </button>
                </>
              ) : (
                <>
                  <Link to="/login" onClick={closeMenu}>
                    <UserRound size={17} />
                    Sign In
                  </Link>

                  <Link to="/register" onClick={closeMenu}>
                    Create Account
                  </Link>
                </>
              )}

              <Link to="/cart" onClick={closeMenu}>
                <ShoppingBag size={17} />
                Your Bag
              </Link>
            </div>
          </aside>
        </>
      )}
    </header>
  );
}
