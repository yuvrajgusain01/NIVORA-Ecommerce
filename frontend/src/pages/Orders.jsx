
import { useEffect, useState } from "react";
import { orderApi } from "../services/api";

export default function Orders() {
  const [orders, setOrders] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    orderApi
      .mine()
      .then(({ data }) => {
        setOrders(Array.isArray(data) ? data : data.orders || []);
      })
      .catch((e) => {
        setError(
          e.response?.data?.detail || "Could not load orders."
        );
      })
      .finally(() => setLoading(false));
  }, []);

  const formatDate = (date) => {
    if (!date) return "N/A";

    return new Date(date).toLocaleDateString("en-IN", {
      day: "numeric",
      month: "long",
      year: "numeric",
    });
  };

  return (
    <section className="container page-section">
      <div className="page-title">
        <span className="eyebrow">YOUR PURCHASES</span>
        <h1>
          Order <em>history.</em>
        </h1>
      </div>

      {loading && <p className="muted">Loading your orders...</p>}

      {error && <p className="error">{error}</p>}

      {!loading && !error && orders.length === 0 && (
        <p className="muted">No orders to show yet.</p>
      )}

      <div className="orders-list">
        {orders.map((order) => (
          <article
            className="order-card"
            key={order.order_id}
          >
            {/* Order Header */}
            <div className="order-header">
              <div>
                <span className="eyebrow">
                  ORDER #{order.order_number || order.order_id}
                </span>

                <h3>{order.status}</h3>

                <p className="muted">
                  Placed on {formatDate(order.created_at)}
                </p>
              </div>

              <strong>
                ₹{Number(order.total_amount || 0).toLocaleString("en-IN")}
              </strong>
            </div>

            {/* Ordered Products */}
            <div className="order-items">
              <h4>Items ordered</h4>

              {order.items?.length > 0 ? (
                order.items.map((item) => (
                  <div
                    className="order-item"
                    key={item.order_item_id}
                  >
                    <div>
                      <strong>{item.product_name}</strong>
                      <p className="muted">
                        Quantity: {item.quantity}
                      </p>
                    </div>

                    <span>
                      ₹{Number(item.unit_price).toLocaleString("en-IN")}
                    </span>
                  </div>
                ))
              ) : (
                <p className="muted">
                  No product details available.
                </p>
              )}
            </div>

            {/* Shipping Details */}
            <div className="order-shipping">
              <h4>Shipping address</h4>
              <p>{order.shipping_address || "Not available"}</p>

              {order.courier_name && (
                <p>Courier: {order.courier_name}</p>
              )}

              {order.tracking_number && (
                <p>Tracking number: {order.tracking_number}</p>
              )}

              {order.expected_delivery_date && (
                <p>
                  Expected delivery:{" "}
                  {formatDate(order.expected_delivery_date)}
                </p>
              )}
            </div>

            {/* Tracking Timeline */}
            <div className="order-tracking">
              <h4>Track your order</h4>

              {order.tracking_updates?.length > 0 ? (
                <div className="tracking-timeline">
                  {order.tracking_updates.map((update) => (
                    <div
                      className="tracking-event"
                      key={update.tracking_id}
                    >
                      <div className="tracking-dot"></div>

                      <div>
                        <strong>{update.status}</strong>

                        <p>{update.description}</p>

                        {update.location && (
                          <p className="muted">
                            Location: {update.location}
                          </p>
                        )}

                        <span className="muted">
                          {formatDate(update.created_at)}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="muted">
                  Tracking updates are not available yet.
                </p>
              )}
            </div>
          </article>
        ))}
      </div>
    </section>
  );
}
