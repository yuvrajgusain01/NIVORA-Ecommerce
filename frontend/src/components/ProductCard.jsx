import { Link } from "react-router-dom";
import { imageUrl } from "../services/api";
export default function ProductCard({ product }) {
  const variantPrices = (product.variants || []).map(v => Number(v.price)).filter(Number.isFinite);
  const price = Number(product.price ?? product.min_price ?? (variantPrices.length ? Math.min(...variantPrices) : 0));
  return <Link className="product-card" to={`/product/${product.product_id ?? product.id}`}>
    <div className="product-image"><img src={imageUrl(product.image_url || product.imageUrl)} alt={product.product_name || product.name} loading="lazy"/><span className="quick-label">DISCOVER</span></div>
    <div className="product-meta"><div><h3>{product.product_name || product.name}</h3><p>{product.gender || "NIVORA EDIT"}</p></div><strong>₹{price.toLocaleString("en-IN")}</strong></div>
  </Link>;
}
