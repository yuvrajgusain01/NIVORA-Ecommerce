
import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="footer-main">
        <div>
          <Link className="brand footer-brand" to="/">
            NIVORA<span>.</span>
          </Link>
          <p>
            Considered style.
            <br />
            Everyday expression.
          </p>
        </div>

        <div>
          <h4>Explore</h4>
          <Link to="/shop">Shop all</Link>
          <Link to="/shop?gender=Male">Men</Link>
          <Link to="/shop?gender=Female">Women</Link>
          <Link to="/shop?category=Accessories">Accessories</Link>
        </div>

        <div>
          <h4>Help</h4>
          <Link to="/account">My account</Link>
          <Link to="/cart">Your bag</Link>
        </div>

        <div>
          <h4>Stay in the loop</h4>
          <p>New edits, thoughtful essentials and more.</p>
          <a
            href="https://instagram.com"
            target="_blank"
            rel="noreferrer"
          >
            Instagram <ArrowUpRight size={14} />
          </a>
        </div>
      </div>

      <div className="footer-bottom">
        <span>© {new Date().getFullYear()} NIVORA</span>
        <span>Made for your everyday.</span>
      </div>
    </footer>
  );
}
