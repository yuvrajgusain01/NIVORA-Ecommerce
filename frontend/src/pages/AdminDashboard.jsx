
import { useEffect, useState } from "react";
import api from "../services/api";

const formatCurrency = (amount) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount || 0);

const cardStyle = {
  background: "#fff",
  padding: "22px",
  border: "1px solid #e8e8e8",
  borderRadius: "10px",
};

export default function AdminDashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const fetchDashboard = async () => {
      try {
        const { data } = await api.get("/admin/dashboard");
        setDashboard(data);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
            "Unable to load dashboard data."
        );
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, []);

  if (loading) {
    return (
      <section className="container page-section">
        <h2>Loading dashboard...</h2>
      </section>
    );
  }

  if (error) {
    return (
      <section className="container page-section">
        <h2>Dashboard Error</h2>
        <p style={{ color: "red" }}>{error}</p>
      </section>
    );
  }

  if (!dashboard) return null;

  const stats = [
    {
      title: "Total Revenue",
      value: formatCurrency(dashboard.total_revenue),
    },
    {
      title: "Total Orders",
      value: dashboard.total_orders,
    },
    {
      title: "Total Customers",
      value: dashboard.total_customers,
    },
    {
      title: "Active Products",
      value: dashboard.total_products,
    },
    {
      title: "Pending Orders",
      value: dashboard.pending_orders,
    },
    {
      title: "Low Stock Variants",
      value: dashboard.low_stock_count,
    },
  ];

  const sales = dashboard.monthly_sales || [];
  const maxRevenue = Math.max(
    ...sales.map((item) => item.revenue),
    1
  );

  const chartPoints = sales.map((item, index) => {
    const x = sales.length <= 1
      ? 50
      : 40 + (index * 520) / (sales.length - 1);

    const y = 165 - (item.revenue / maxRevenue) * 130;

    return { x, y, ...item };
  });

  const chartLine = chartPoints
    .map((point) => `${point.x},${point.y}`)
    .join(" ");

  return (
    <section className="container page-section">
      <div className="page-title">
        <span className="eyebrow">STORE OVERVIEW</span>
        <h1>
          Admin <em>Dashboard.</em>
        </h1>
        <p>Monitor your NIVORA store performance.</p>
      </div>

      {/* STATISTICS */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
          gap: "16px",
          marginBottom: "30px",
        }}
      >
        {stats.map((item) => (
          <div key={item.title} style={cardStyle}>
            <p style={{ color: "#777", margin: "0 0 12px" }}>
              {item.title}
            </p>
            <h2 style={{ margin: 0, fontSize: "25px" }}>
              {item.value}
            </h2>
          </div>
        ))}
      </div>

      {/* MONTHLY SALES */}
      <div style={{ ...cardStyle, marginBottom: "30px" }}>
        <h2>Monthly Sales</h2>
        <p style={{ color: "#777" }}>
          Paid revenue for the last 6 calendar months
        </p>

        {sales.every((item) => item.revenue === 0) ? (
          <p>No paid sales recorded in this period.</p>
        ) : (
          <>
            <svg
              viewBox="0 0 600 200"
              width="100%"
              role="img"
              aria-label="Monthly paid sales chart"
            >
              {[35, 75, 115, 165].map((y) => (
                <line
                  key={y}
                  x1="35"
                  y1={y}
                  x2="565"
                  y2={y}
                  stroke="#e8e8e8"
                  strokeWidth="1"
                />
              ))}

              <polyline
                points={chartLine}
                fill="none"
                stroke="#222"
                strokeWidth="3"
                strokeLinejoin="round"
                strokeLinecap="round"
              />

              {chartPoints.map((point) => (
                <g key={point.month}>
                  <circle
                    cx={point.x}
                    cy={point.y}
                    r="5"
                    fill="#222"
                  />
                  <text
                    x={point.x}
                    y="190"
                    textAnchor="middle"
                    fontSize="11"
                    fill="#666"
                  >
                    {point.month}
                  </text>
                </g>
              ))}
            </svg>

            <div
              style={{
                display: "flex",
                flexWrap: "wrap",
                gap: "20px",
              }}
            >
              {sales.map((item) => (
                <p key={item.month} style={{ margin: 0 }}>
                  <strong>{item.month}:</strong>{" "}
                  {formatCurrency(item.revenue)}
                </p>
              ))}
            </div>
          </>
        )}
      </div>

      {/* RECENT ORDERS */}
      <div style={{ ...cardStyle, marginBottom: "30px" }}>
        <h2>Recent Orders</h2>

        {dashboard.recent_orders.length === 0 ? (
          <p>No orders found.</p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  {[
                    "Order Number",
                    "Customer",
                    "Amount",
                    "Status",
                    "Date",
                  ].map((heading) => (
                    <th
                      key={heading}
                      style={{
                        textAlign: "left",
                        padding: "12px",
                        borderBottom: "1px solid #ddd",
                      }}
                    >
                      {heading}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {dashboard.recent_orders.map((order) => (
                  <tr key={order.order_id}>
                    <td style={{ padding: "12px" }}>
                      {order.order_number}
                    </td>
                    <td style={{ padding: "12px" }}>
                      {order.customer_name}
                      <br />
                      <small>{order.customer_email}</small>
                    </td>
                    <td style={{ padding: "12px" }}>
                      {formatCurrency(order.total_amount)}
                    </td>
                    <td style={{ padding: "12px" }}>
                      {order.status}
                    </td>
                    <td style={{ padding: "12px" }}>
                      {new Date(order.created_at).toLocaleDateString(
                        "en-IN"
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* LOW STOCK */}
      <div style={cardStyle}>
        <h2>Low Stock Variants</h2>
        <p style={{ color: "#777" }}>
          Variants with 5 or fewer units remaining
        </p>

        {dashboard.low_stock_products.length === 0 ? (
          <p>No low-stock variants.</p>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={{ width: "100%", borderCollapse: "collapse" }}>
              <thead>
                <tr>
                  <th style={{ textAlign: "left", padding: "12px" }}>
                    Product
                  </th>
                  <th style={{ textAlign: "left", padding: "12px" }}>
                    Size
                  </th>
                  <th style={{ textAlign: "left", padding: "12px" }}>
                    Remaining Stock
                  </th>
                </tr>
              </thead>

              <tbody>
                {dashboard.low_stock_products.map((item) => (
                  <tr key={item.variant_id}>
                    <td style={{ padding: "12px" }}>
                      {item.product_name}
                    </td>
                    <td style={{ padding: "12px" }}>
                      {item.size}
                    </td>
                    <td style={{ padding: "12px", color: "#c0392b" }}>
                      {item.stock}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </section>
  );
}
