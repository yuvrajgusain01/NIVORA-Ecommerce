
import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ShoppingBag } from "lucide-react";

import { catalogApi, imageUrl } from "../services/api";
import { demoProducts } from "../data/demo";
import { useCart } from "../context/CartContext";

export default function ProductDetails() {
  const { id } = useParams();
  const navigate = useNavigate();

  const { add, busy } = useCart();

  const [product, setProduct] = useState(null);
  const [variant, setVariant] = useState("");
  const [qty, setQty] = useState(1);
  const [message, setMessage] = useState("");

  // Fetch product details
  useEffect(() => {
    setProduct(null);

    catalogApi
      .product(id)
      .then(({ data }) => {
        setProduct(data);
      })
      .catch(() => {
        const demoProduct = demoProducts.find(
          (p) => String(p.product_id) === String(id)
        );

        setProduct(demoProduct || null);
      });
  }, [id]);

  if (!product) {
    return (
      <div className="container page-section">
        <h2>Product not found</h2>
      </div>
    );
  }

  const variants =
    product.variants || product.product_variants || [];

  const selected =
    variants.find(
      (v) =>
        String(v.variant_id || v.id) === String(variant)
    ) || variants[0];

  const price = Number(
    selected?.price ?? product.price ?? 0
  );

  // Add product to cart
  const addToBag = async () => {
    if (!selected) {
      setMessage("No available size/variant for this product.");
      return;
    }

    try {
      await add(
        product.product_id || product.id,
        selected.variant_id || selected.id,
        qty
      );

      setMessage("Added to your bag.");
    } catch (e) {
      setMessage(
        e.response?.data?.detail ||
          "Please sign in and try again."
      );
    }
  };

  return (
    <section className="container product-detail">
      <div className="detail-image">
        <img
          src={imageUrl(product.image_url || product.imageUrl)}
          alt={product.product_name || product.name}
        />
      </div>

      <div className="detail-copy">
        <span className="eyebrow">
          {product.gender || "NIVORA"} /{" "}
          {product.season || "ESSENTIAL"}
        </span>

        <h1>{product.product_name || product.name}</h1>

        <strong className="detail-price">
          ₹{price.toLocaleString("en-IN")}
        </strong>

        <p>
          {product.description ||
            "A considered piece for your everyday wardrobe."}
        </p>

        {/* Size selection */}
        <div className="field-label">SELECT SIZE</div>

        <div className="size-options">
          {variants.map((v) => (
            <button
              type="button"
              key={v.variant_id || v.id}
              className={
                String(
                  variant ||
                    variants[0]?.variant_id ||
                    variants[0]?.id
                ) === String(v.variant_id || v.id)
                  ? "size active"
                  : "size"
              }
              disabled={Number(v.stock) === 0}
              onClick={() => {
                setVariant(v.variant_id || v.id);
                setMessage("");
              }}
            >
              {v.size}
            </button>
          ))}
        </div>

        {/* Quantity selection */}
        <div className="field-label">QUANTITY</div>

        <div className="quantity">
          <button
            type="button"
            onClick={() =>
              setQty((current) => Math.max(1, current - 1))
            }
          >
            −
          </button>

          <span>{qty}</span>

          <button
            type="button"
            onClick={() =>
              setQty((current) => current + 1)
            }
          >
            +
          </button>
        </div>

        {/* Add to cart */}
        <button
          type="button"
          className="btn btn-dark full-btn"
          onClick={addToBag}
          disabled={busy}
        >
          <ShoppingBag size={17} />

          {busy ? "Adding…" : "Add to bag"}
        </button>

        {message && (
          <p className="notice">{message}</p>
        )}

        <div className="detail-note">
          Thoughtfully selected. Made for repeat wear.
        </div>
      </div>
    </section>
  );
}
