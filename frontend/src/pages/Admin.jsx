
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../services/api";

const tabs = ["Products", "Categories", "Orders", "Payments"];

const sizes = ["S", "M", "L", "XL", "XXL", "XXXL", "FREE"];

const orderStatuses = [
  "Pending",
  "Confirmed",
  "Shipped",
  "Delivered",
  "Cancelled"
];

const currency = (amount) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR"
  }).format(Number(amount || 0));

const inputStyle = {
  width: "100%",
  padding: "11px",
  border: "1px solid #ddd",
  borderRadius: "6px",
  marginTop: "6px",
  boxSizing: "border-box"
};

const buttonStyle = {
  padding: "9px 15px",
  border: "none",
  borderRadius: "5px",
  cursor: "pointer",
  background: "#222",
  color: "white"
};

const panelStyle = {
  background: "#fff",
  border: "1px solid #e5e5e5",
  borderRadius: "9px",
  padding: "20px",
  marginBottom: "20px"
};

function Field({ label, value, onChange, type = "text", required = true }) {
  return (
    <label style={{ display: "block", marginBottom: "14px" }}>
      {label}
      <input
        style={inputStyle}
        type={type}
        value={value ?? ""}
        required={required}
        onChange={(e) => onChange(e.target.value)}
      />
    </label>
  );
}

function SelectField({ label, value, onChange, options }) {
  return (
    <label style={{ display: "block", marginBottom: "14px" }}>
      {label}
      <select
        style={inputStyle}
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {options.map((option) => (
          <option key={option.value} value={option.value}>
            {option.label}
          </option>
        ))}
      </select>
    </label>
  );
}

function Table({ headings, children }) {
  return (
    <div style={{ overflowX: "auto" }}>
      <table
        style={{
          width: "100%",
          borderCollapse: "collapse",
          minWidth: "650px"
        }}
      >
        <thead>
          <tr>
            {headings.map((heading) => (
              <th
                key={heading}
                style={{
                  textAlign: "left",
                  padding: "12px",
                  borderBottom: "1px solid #ddd"
                }}
              >
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>{children}</tbody>
      </table>
    </div>
  );
}

function Cell({ children }) {
  return (
    <td
      style={{
        padding: "12px",
        borderBottom: "1px solid #eee",
        verticalAlign: "middle"
      }}
    >
      {children}
    </td>
  );
}

export default function Admin() {
  const [activeTab, setActiveTab] = useState("Products");
  const [message, setMessage] = useState("");
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(false);

  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [orders, setOrders] = useState([]);
  const [payments, setPayments] = useState([]);

  const [page, setPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);

  const [editingProduct, setEditingProduct] = useState(null);
  const [editingCategory, setEditingCategory] = useState(null);

  const [selectedProduct, setSelectedProduct] = useState(null);
  const [variants, setVariants] = useState([]);

  const [productForm, setProductForm] = useState({
    product_name: "",
    description: "",
    image_url: "",
    gender: "Male",
    season: "Summer",
    category_id: ""
  });

  const [categoryForm, setCategoryForm] = useState({
    category_name: "",
    description: ""
  });

  const [variantForm, setVariantForm] = useState({
    size: "M",
    sku: "",
    stock: 10,
    price: ""
  });

  const [orderForms, setOrderForms] = useState({});

  const notify = (text, isError = false) => {
    setMessage(text);
    setError(isError);
  };

  const clearMessage = () => setMessage("");

  // ---------------- LOAD DATA ----------------

  const loadCategories = async () => {
    const { data } = await api.get("/categories");
    setCategories(data);
  };

  const loadProducts = async (currentPage = 1, append = false) => {
    const { data } = await api.get("/products", {
      params: {
        page: currentPage
      }
    });

    setProducts((previous) =>
      append ? [...previous, ...data] : data
    );

    setHasMore(data.length === 12);
    setPage(currentPage);
  };

  const loadOrders = async () => {
    const { data } = await api.get("/admin/orders");
    setOrders(data);
  };

  const loadPayments = async () => {
    const { data } = await api.get("/admin/payments");
    setPayments(data);
  };

  const loadAll = async () => {
    setLoading(true);
    clearMessage();

    try {
      await Promise.all([
        loadCategories(),
        loadProducts(1),
        loadOrders(),
        loadPayments()
      ]);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Unable to load admin data.",
        true
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
  }, []);

  // ---------------- PRODUCT OPERATIONS ----------------

  const resetProductForm = () => {
    setEditingProduct(null);

    setProductForm({
      product_name: "",
      description: "",
      image_url: "",
      gender: "Male",
      season: "Summer",
      category_id: ""
    });
  };

  const saveProduct = async (e) => {
    e.preventDefault();
    clearMessage();

    try {
      const payload = {
        ...productForm,
        category_id: Number(productForm.category_id)
      };

      if (editingProduct) {
        await api.put(
          `/products/${editingProduct}`,
          payload
        );

        notify("Product updated successfully.");
      } else {
        const { data } = await api.post("/products", payload);

        notify(`Product created successfully. ID: ${data.product_id}`);
      }

      resetProductForm();
      await loadProducts(1);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Product operation failed.",
        true
      );
    }
  };

  const editProduct = (product) => {
    setEditingProduct(product.product_id);

    setProductForm({
      product_name: product.product_name || "",
      description: product.description || "",
      image_url: product.image_url || "",
      gender: product.gender || "Male",
      season: product.season || "Summer",
      category_id: String(product.category_id || "")
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const removeProduct = async (productId) => {
    if (!window.confirm("Are you sure you want to delete this product?")) {
      return;
    }

    try {
      await api.delete(`/products/${productId}`);
      notify("Product deleted successfully.");
      await loadProducts(1);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Unable to delete product.",
        true
      );
    }
  };

  // ---------------- VARIANT OPERATIONS ----------------

  const loadVariants = async (productId) => {
    try {
      const { data } = await api.get(
        `/products/${productId}/variants`
      );

      setVariants(data);
      setSelectedProduct(productId);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Unable to load variants.",
        true
      );
    }
  };

  const createVariant = async (e) => {
    e.preventDefault();
    clearMessage();

    try {
      await api.post(
        `/products/${selectedProduct}/variants`,
        {
          ...variantForm,
          stock: Number(variantForm.stock),
          price: Number(variantForm.price)
        }
      );

      notify("Product variant created successfully.");

      setVariantForm({
        size: "M",
        sku: "",
        stock: 10,
        price: ""
      });

      await loadVariants(selectedProduct);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Variant creation failed.",
        true
      );
    }
  };

  const removeVariant = async (variantId) => {
    if (!window.confirm("Delete this product variant?")) {
      return;
    }

    try {
      await api.delete(`/variants/${variantId}`);

      notify("Variant deleted successfully.");
      await loadVariants(selectedProduct);
    } catch (err) {
      notify(
        err.response?.data?.detail || "Unable to delete variant.",
        true
      );
    }
  };

  // ---------------- CATEGORY OPERATIONS ----------------

  const resetCategoryForm = () => {
    setEditingCategory(null);
    setCategoryForm({
      category_name: "",
      description: ""
    });
  };

  const saveCategory = async (e) => {
    e.preventDefault();
    clearMessage();

    try {
      if (editingCategory) {
        await api.put(
          `/categories/${editingCategory}`,
          categoryForm
        );

        notify("Category updated successfully.");
      } else {
        await api.post("/categories", categoryForm);
        notify("Category created successfully.");
      }

      resetCategoryForm();
      await loadCategories();
    } catch (err) {
      notify(
        err.response?.data?.detail || "Category operation failed.",
        true
      );
    }
  };

  const editCategory = (category) => {
    setEditingCategory(category.category_id);

    setCategoryForm({
      category_name: category.category_name || "",
      description: category.description || ""
    });
  };

  const removeCategory = async (categoryId) => {
    if (!window.confirm("Delete this category?")) {
      return;
    }

    try {
      await api.delete(`/categories/${categoryId}`);

      notify("Category deleted successfully.");
      await loadCategories();
    } catch (err) {
      notify(
        err.response?.data?.detail ||
          "Unable to delete category. It may contain products.",
        true
      );
    }
  };

  // ---------------- ORDER OPERATIONS ----------------

  const updateOrder = async (orderId) => {
    const form = orderForms[orderId];

    if (!form?.status) {
      notify("Select an order status.", true);
      return;
    }

    try {
      await api.put(
        `/admin/orders/${orderId}/status`,
        {
          status: form.status,
          description: form.description || `Order status changed to ${form.status}`,
          location: form.location || "NIVORA",
          tracking_number: form.tracking_number || null,
          courier_name: form.courier_name || null,
          expected_delivery_date: form.expected_delivery_date || null
        }
      );

      notify("Order status updated successfully.");
      await loadOrders();
    } catch (err) {
      notify(
        err.response?.data?.detail || "Unable to update order.",
        true
      );
    }
  };

  const changeOrderForm = (orderId, key, value) => {
    setOrderForms((previous) => ({
      ...previous,
      [orderId]: {
        ...previous[orderId],
        [key]: value
      }
    }));
  };

  // ---------------- PAYMENT OPERATIONS ----------------

  const refundPayment = async (paymentId) => {
    if (
      !window.confirm(
        "Are you sure you want to refund this payment? This sends a real refund request to Razorpay."
      )
    ) {
      return;
    }

    try {
      const { data } = await api.post(
        `/admin/payments/${paymentId}/refund`
      );

      notify(
        `Refund submitted. Refund status: ${data.refund_status}`
      );

      await loadPayments();
    } catch (err) {
      notify(
        err.response?.data?.detail || "Refund request failed.",
        true
      );
    }
  };

  // ---------------- UI ----------------

  return (
    <section className="container page-section">

      <div className="page-title">
        <span className="eyebrow">STORE CONTROL</span>
        <h1>
          NIVORA <em>Management.</em>
        </h1>
        <p>Manage your store operations from one place.</p>
      </div>

      <nav
        style={{
          display: "flex",
          gap: "18px",
          flexWrap: "wrap",
          marginBottom: "25px"
        }}
      >
        <Link to="/admin/dashboard">Dashboard Overview</Link>
      </nav>

      {/* ADMIN TABS */}
      <div
        style={{
          display: "flex",
          gap: "10px",
          flexWrap: "wrap",
          marginBottom: "25px"
        }}
      >
        {tabs.map((tab) => (
          <button
            key={tab}
            type="button"
            onClick={() => {
              setActiveTab(tab);
              clearMessage();
            }}
            style={{
              ...buttonStyle,
              background: activeTab === tab ? "#222" : "#eee",
              color: activeTab === tab ? "#fff" : "#222"
            }}
          >
            {tab}
          </button>
        ))}

        <button
          type="button"
          style={{ ...buttonStyle, marginLeft: "auto" }}
          onClick={loadAll}
        >
          Refresh Data
        </button>
      </div>

      {message && (
        <div
          style={{
            ...panelStyle,
            color: error ? "#b42318" : "#16733b"
          }}
        >
          {message}
        </div>
      )}

      {loading && <p>Loading admin data...</p>}

      {!loading && (
        <>
          {/* ================= PRODUCTS ================= */}
          {activeTab === "Products" && (
            <>
              <div style={panelStyle}>
                <h2>{editingProduct ? "Edit Product" : "Add Product"}</h2>

                {categories.length === 0 ? (
                  <p>Create a category first before adding products.</p>
                ) : (
                  <form onSubmit={saveProduct}>
                    <Field
                      label="Product Name"
                      value={productForm.product_name}
                      onChange={(v) =>
                        setProductForm({ ...productForm, product_name: v })
                      }
                    />

                    <label style={{ display: "block", marginBottom: "14px" }}>
                      Description
                      <textarea
                        required
                        rows="3"
                        style={inputStyle}
                        value={productForm.description}
                        onChange={(e) =>
                          setProductForm({
                            ...productForm,
                            description: e.target.value
                          })
                        }
                      />
                    </label>

                    <Field
                      label="Image URL"
                      value={productForm.image_url}
                      onChange={(v) =>
                        setProductForm({ ...productForm, image_url: v })
                      }
                    />

                    <SelectField
                      label="Category"
                      value={productForm.category_id}
                      onChange={(v) =>
                        setProductForm({ ...productForm, category_id: v })
                      }
                      options={[
                        { value: "", label: "Select category" },
                        ...categories.map((category) => ({
                          value: String(category.category_id),
                          label: category.category_name
                        }))
                      ]}
                    />

                    <SelectField
                      label="Gender"
                      value={productForm.gender}
                      onChange={(v) =>
                        setProductForm({ ...productForm, gender: v })
                      }
                      options={[
                        { value: "Male", label: "Male" },
                        { value: "Female", label: "Female" }
                      ]}
                    />

                    <SelectField
                      label="Season"
                      value={productForm.season}
                      onChange={(v) =>
                        setProductForm({ ...productForm, season: v })
                      }
                      options={[
                        { value: "Summer", label: "Summer" },
                        { value: "Winter", label: "Winter" }
                      ]}
                    />

                    <button style={buttonStyle} type="submit">
                      {editingProduct ? "Update Product" : "Create Product"}
                    </button>

                    {editingProduct && (
                      <button
                        type="button"
                        style={{ ...buttonStyle, marginLeft: "10px" }}
                        onClick={resetProductForm}
                      >
                        Cancel Edit
                      </button>
                    )}
                  </form>
                )}
              </div>

              <div style={panelStyle}>
                <h2>Products</h2>

                <Table headings={["ID", "Product", "Gender", "Season", "Category ID", "Actions"]}>
                  {products.map((product) => (
                    <tr key={product.product_id}>
                      <Cell>{product.product_id}</Cell>
                      <Cell>{product.product_name}</Cell>
                      <Cell>{product.gender}</Cell>
                      <Cell>{product.season}</Cell>
                      <Cell>{product.category_id}</Cell>
                      <Cell>
                        <div style={{ display: "flex", gap: "7px", flexWrap: "wrap" }}>
                          <button
                            style={buttonStyle}
                            onClick={() => editProduct(product)}
                          >
                            Edit
                          </button>

                          <button
                            style={buttonStyle}
                            onClick={() => loadVariants(product.product_id)}
                          >
                            Variants
                          </button>

                          <button
                            style={{ ...buttonStyle, background: "#a52a2a" }}
                            onClick={() => removeProduct(product.product_id)}
                          >
                            Delete
                          </button>
                        </div>
                      </Cell>
                    </tr>
                  ))}
                </Table>

                {products.length === 0 && <p>No active products found.</p>}

                {hasMore && (
                  <button
                    style={{ ...buttonStyle, marginTop: "18px" }}
                    onClick={() => loadProducts(page + 1, true)}
                  >
                    Load More Products
                  </button>
                )}
              </div>

              {selectedProduct !== null && (
                <div style={panelStyle}>
                  <h2>Variants for Product #{selectedProduct}</h2>

                  <form onSubmit={createVariant}>
                    <SelectField
                      label="Size"
                      value={variantForm.size}
                      onChange={(v) =>
                        setVariantForm({ ...variantForm, size: v })
                      }
                      options={sizes.map((size) => ({
                        value: size,
                        label: size
                      }))}
                    />

                    <Field
                      label="SKU"
                      value={variantForm.sku}
                      onChange={(v) =>
                        setVariantForm({ ...variantForm, sku: v })
                      }
                    />

                    <Field
                      label="Stock"
                      type="number"
                      value={variantForm.stock}
                      onChange={(v) =>
                        setVariantForm({ ...variantForm, stock: v })
                      }
                    />

                    <Field
                      label="Price"
                      type="number"
                      value={variantForm.price}
                      onChange={(v) =>
                        setVariantForm({ ...variantForm, price: v })
                      }
                    />

                    <button style={buttonStyle} type="submit">
                      Add Variant
                    </button>

                    <button
                      type="button"
                      style={{ ...buttonStyle, marginLeft: "10px" }}
                      onClick={() => {
                        setSelectedProduct(null);
                        setVariants([]);
                      }}
                    >
                      Close
                    </button>
                  </form>

                  <h3>Existing Variants</h3>

                  <Table headings={["Variant ID", "Size", "SKU", "Stock", "Price", "Action"]}>
                    {variants.map((variant) => (
                      <tr key={variant.variant_id}>
                        <Cell>{variant.variant_id}</Cell>
                        <Cell>{variant.size}</Cell>
                        <Cell>{variant.sku}</Cell>
                        <Cell>{variant.stock}</Cell>
                        <Cell>{currency(variant.price)}</Cell>
                        <Cell>
                          <button
                            style={{ ...buttonStyle, background: "#a52a2a" }}
                            onClick={() => removeVariant(variant.variant_id)}
                          >
                            Delete
                          </button>
                        </Cell>
                      </tr>
                    ))}
                  </Table>

                  {variants.length === 0 && <p>No variants found.</p>}
                </div>
              )}
            </>
          )}

          {/* ================= CATEGORIES ================= */}
          {activeTab === "Categories" && (
            <>
              <div style={panelStyle}>
                <h2>{editingCategory ? "Edit Category" : "Create Category"}</h2>

                <form onSubmit={saveCategory}>
                  <Field
                    label="Category Name"
                    value={categoryForm.category_name}
                    onChange={(v) =>
                      setCategoryForm({ ...categoryForm, category_name: v })
                    }
                  />

                  <label style={{ display: "block", marginBottom: "14px" }}>
                    Description
                    <textarea
                      rows="3"
                      style={inputStyle}
                      value={categoryForm.description}
                      onChange={(e) =>
                        setCategoryForm({
                          ...categoryForm,
                          description: e.target.value
                        })
                      }
                    />
                  </label>

                  <button style={buttonStyle} type="submit">
                    {editingCategory ? "Update Category" : "Create Category"}
                  </button>

                  {editingCategory && (
                    <button
                      type="button"
                      style={{ ...buttonStyle, marginLeft: "10px" }}
                      onClick={resetCategoryForm}
                    >
                      Cancel
                    </button>
                  )}
                </form>
              </div>

              <div style={panelStyle}>
                <h2>All Categories</h2>

                <Table headings={["ID", "Name", "Description", "Actions"]}>
                  {categories.map((category) => (
                    <tr key={category.category_id}>
                      <Cell>{category.category_id}</Cell>
                      <Cell>{category.category_name}</Cell>
                      <Cell>{category.description}</Cell>
                      <Cell>
                        <div style={{ display: "flex", gap: "7px" }}>
                          <button
                            style={buttonStyle}
                            onClick={() => editCategory(category)}
                          >
                            Edit
                          </button>

                          <button
                            style={{ ...buttonStyle, background: "#a52a2a" }}
                            onClick={() => removeCategory(category.category_id)}
                          >
                            Delete
                          </button>
                        </div>
                      </Cell>
                    </tr>
                  ))}
                </Table>

                {categories.length === 0 && <p>No categories found.</p>}
              </div>
            </>
          )}

          {/* ================= ORDERS ================= */}
          {activeTab === "Orders" && (
            <div style={panelStyle}>
              <h2>Manage Orders</h2>

              <Table headings={["Order", "Customer ID", "Amount", "Current Status", "Update Status"]}>
                {orders.map((order) => {
                  const form = orderForms[order.order_id] || {
                    status: order.status,
                    description: "",
                    location: "NIVORA",
                    tracking_number: order.tracking_number || "",
                    courier_name: order.courier_name || "",
                    expected_delivery_date: order.expected_delivery_date
                      ? String(order.expected_delivery_date).slice(0, 10)
                      : ""
                  };

                  return (
                    <tr key={order.order_id}>
                      <Cell>
                        <strong>#{order.order_number}</strong>
                        <br />
                        <small>ID: {order.order_id}</small>
                      </Cell>

                      <Cell>{order.user_id}</Cell>

                      <Cell>{currency(order.total_amount)}</Cell>

                      <Cell>{order.status}</Cell>

                      <Cell>
                        <div style={{ minWidth: "230px" }}>
                          <SelectField
                            label="Status"
                            value={form.status}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "status", v)
                            }
                            options={orderStatuses.map((status) => ({
                              value: status,
                              label: status
                            }))}
                          />

                          <Field
                            label="Tracking Number"
                            required={false}
                            value={form.tracking_number}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "tracking_number", v)
                            }
                          />

                          <Field
                            label="Courier Name"
                            required={false}
                            value={form.courier_name}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "courier_name", v)
                            }
                          />

                          <Field
                            label="Expected Delivery"
                            type="date"
                            required={false}
                            value={form.expected_delivery_date}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "expected_delivery_date", v)
                            }
                          />

                          <Field
                            label="Location"
                            required={false}
                            value={form.location}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "location", v)
                            }
                          />

                          <Field
                            label="Tracking Description"
                            required={false}
                            value={form.description}
                            onChange={(v) =>
                              changeOrderForm(order.order_id, "description", v)
                            }
                          />

                          <button
                            style={buttonStyle}
                            disabled={["Cancelled", "Delivered"].includes(order.status)}
                            onClick={() => updateOrder(order.order_id)}
                          >
                            Update Order
                          </button>
                        </div>
                      </Cell>
                    </tr>
                  );
                })}
              </Table>

              {orders.length === 0 && <p>No orders found.</p>}
            </div>
          )}

          {/* ================= PAYMENTS ================= */}
          {activeTab === "Payments" && (
            <div style={panelStyle}>
              <h2>Payment Management</h2>

              <Table headings={["Payment ID", "Order ID", "Gateway", "Payment ID", "Amount", "Status", "Date", "Action"]}>
                {payments.map((payment) => (
                  <tr key={payment.payment_id}>
                    <Cell>{payment.payment_id}</Cell>
                    <Cell>{payment.order_id}</Cell>
                    <Cell>{payment.gateway}</Cell>
                    <Cell>{payment.gateway_payment_id || "Not available"}</Cell>
                    <Cell>{currency(payment.amount)}</Cell>
                    <Cell>{payment.status}</Cell>
                    <Cell>
                      {payment.created_at
                        ? new Date(payment.created_at).toLocaleDateString("en-IN")
                        : "-"}
                    </Cell>
                    <Cell>
                      <button
                        style={{
                          ...buttonStyle,
                          background: payment.status === "Paid" ? "#a52a2a" : "#999"
                        }}
                        disabled={payment.status !== "Paid"}
                        onClick={() => refundPayment(payment.payment_id)}
                      >
                        Refund
                      </button>
                    </Cell>
                  </tr>
                ))}
              </Table>

              {payments.length === 0 && <p>No payment records found.</p>}
            </div>
          )}
        </>
      )}
    </section>
  );
}
