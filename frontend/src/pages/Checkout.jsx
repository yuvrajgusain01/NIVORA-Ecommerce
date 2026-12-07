
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { orderApi, paymentApi } from "../services/api";
import { useCart } from "../context/CartContext";
import { useAuth } from "../context/AuthContext";

export default function Checkout() {
  const [form, setForm] = useState({
    shipping_address: "",
    city: "",
    state: "",
    postal_code: "",
    phone: "",
  });

  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const { items, refresh } = useCart();
  const { user } = useAuth();
  const nav = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;

    if (name === "phone") {
      // Allow digits only and maximum 10 digits
      const digits = value.replace(/\D/g, "").slice(0, 10);

      setForm((prev) => ({
        ...prev,
        phone: digits,
      }));

      setError("");
      return;
    }

    setForm((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const submit = async (e) => {
    e.preventDefault();
    setError("");

    // Phone validation:
    // 1. Exactly 10 digits
    // 2. Starts with 6, 7, 8, or 9
    // 3. Must not contain three consecutive zeros
    // 4. All 10 digits must not be identical
    const phoneRegex =
      /^(?!.*000)(?!([0-9])\1{9})[6-9][0-9]{9}$/;

    if (!phoneRegex.test(form.phone)) {
      setError(
        "Enter a valid 10-digit phone number starting with 6, 7, 8, or 9. Three consecutive zeros and all-identical digits are not allowed."
      );
      return;
    }

    setBusy(true);

    try {
      // Step 1: Create order
      const orderRes = await orderApi.create({
        shipping_address: `${form.shipping_address}, ${form.city}, ${form.state} - ${form.postal_code}, Phone: ${form.phone}`,
      });

      const order = orderRes.data;

      // Step 2: Create Razorpay payment order
      const paymentRes = await paymentApi.create(order.order_id);
      const payment = paymentRes.data;

      // Step 3: Check Razorpay SDK
      if (!window.Razorpay) {
        throw new Error(
          "Razorpay SDK not loaded. Check the script in index.html."
        );
      }

      // Step 4: Configure Razorpay Checkout
      const options = {
        key: payment.razorpay_key_id,
        amount: payment.amount,
        currency: payment.currency,
        name: "NIVORA",
        description: `Payment for Order ${order.order_number || order.order_id}`,
        order_id: payment.razorpay_order_id,

        prefill: {
          name: user?.user_name || "",
          email: user?.user_email || "",
          contact: form.phone,
        },

        handler: async function (response) {
          try {
            // Step 5: Verify payment on backend
            await paymentApi.verify({
              razorpay_order_id: response.razorpay_order_id,
              razorpay_payment_id: response.razorpay_payment_id,
              razorpay_signature: response.razorpay_signature,
            });

            await refresh();
            nav("/orders");
          } catch (err) {
            setError(
              err.response?.data?.detail ||
                "Payment verification failed. Contact support with your payment ID."
            );
          }
        },

        modal: {
          ondismiss: function () {
            setError(
              "Payment window closed. Your order may still be pending."
            );
          },
        },

        theme: {
          color: "#171717",
        },
      };

      // Step 6: Open Razorpay popup
      const razorpay = new window.Razorpay(options);

      razorpay.on("payment.failed", function (response) {
        setError(
          response.error?.description || "Payment failed. Please try again."
        );
      });

      razorpay.open();

      await refresh();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          err.message ||
          "Checkout failed. Please try again."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="container page-section">
      <div className="page-title">
        <span className="eyebrow">ALMOST YOURS</span>
        <h1>
          Check <em>out.</em>
        </h1>
      </div>

      <form className="checkout-form" onSubmit={submit}>
        <div>
          <h3>Delivery details</h3>

          {Object.entries({
            shipping_address: "Address",
            city: "City",
            state: "State",
            postal_code: "PIN code",
          }).map(([name, label]) => (
            <label key={name}>
              {label}
              <input
                required
                name={name}
                value={form[name]}
                onChange={handleChange}
              />
            </label>
          ))}

          <label>
            Phone number
            <input
              type="tel"
              name="phone"
              value={form.phone}
              onChange={handleChange}
              placeholder="10-digit mobile number"
              inputMode="numeric"
              pattern="[6-9][0-9]{9}"
              maxLength={10}
              minLength={10}
              required
            />
          </label>

          {error && <p className="error">{error}</p>}

          <button
            className="btn btn-dark full-btn"
            type="submit"
            disabled={busy || !items.length}
          >
            {busy ? "Processing..." : "Place order & continue"}
          </button>
        </div>

        <aside className="summary">
          <h3>In your bag</h3>

          <p>
            {items.reduce(
              (total, item) => total + Number(item.quantity || 0),
              0
            )}{" "}
            item(s)
          </p>

          <p className="muted">
            Final amount and payment status are confirmed by the backend.
          </p>
        </aside>
      </form>
    </section>
  );
}
