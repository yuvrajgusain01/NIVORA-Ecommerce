
import axios from "axios";

export const API_BASE_URL =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Attach Supabase access token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("nivora_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// Convert relative image paths into complete URLs
export const imageUrl = (path) => {
  if (!path) return "";

  if (/^https?:\/\//i.test(path)) {
    return path;
  }

  return `${API_BASE_URL}${path.startsWith("/") ? "" : "/"}${path}`;
};

// API endpoints
export const endpoints = {
  // Authentication
  register: "/register",
  login: "/login",
  me: "/me",
  refreshToken: "/refresh-token",

  // Categories
  categories: "/categories",

  // Products
  products: "/products",
  productCount: "/products/count",
  product: (id) => `/products/${id}`,
  addVariant: (id) => `/products/${id}/variants`,

  // Cart
  cart: "/cart",
  addCartItem: "/cart/items",
  cartItem: (id) => `/cart/items/${id}`,

  // Orders
  orders: "/orders",
  myOrders: "/orders",

  // Payments
  createPaymentOrder: "/payments/create-order",
  verifyPayment: "/payments/verify",

  // Password
  forgotPassword: "/forgot-password",
  resetPassword: "/reset-password",
};

// Authentication API
export const authApi = {
  register: (data) => api.post(endpoints.register, data),

  login: (data) => api.post(endpoints.login, data),

  me: () => api.get(endpoints.me),

  refresh: (data) => api.post(endpoints.refreshToken, data),

  forgotPassword: (data) =>
    api.post(endpoints.forgotPassword, data),

  resetPassword: (data) =>
    api.post(endpoints.resetPassword, data),
};

// Categories and Products API
export const catalogApi = {
  categories: () => api.get(endpoints.categories),

  products: (params = {}) =>
    api.get(endpoints.products, { params }),

  productCount: (params = {}) =>
    api.get(endpoints.productCount, { params }),

  product: (id) =>
    api.get(endpoints.product(id)),
};

// Cart API
export const cartApi = {
  get: () => api.get(endpoints.cart),

  add: (data) =>
    api.post(endpoints.addCartItem, data),

  update: (id, data) =>
    api.put(endpoints.cartItem(id), data),

  remove: (id) =>
    api.delete(endpoints.cartItem(id)),

  clear: () =>
    api.delete(endpoints.cart),
};

// Orders API
export const orderApi = {
  create: (data) =>
    api.post(endpoints.orders, data),

  mine: () =>
    api.get(endpoints.myOrders),
};

// Razorpay Payment API
export const paymentApi = {
  create: (orderId) =>
    api.post(endpoints.createPaymentOrder, null, {
      params: {
        order_id: orderId,
      },
    }),

  verify: (data) =>
    api.post(endpoints.verifyPayment, data),
};

export default api;
