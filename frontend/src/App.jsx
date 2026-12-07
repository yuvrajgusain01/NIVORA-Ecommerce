
import { Routes, Route, Navigate } from "react-router-dom";

import Layout from "./components/Layout";

import Home from "./pages/Home";
import Shop from "./pages/Shop";
import ProductDetails from "./pages/ProductDetails";

import Login from "./pages/Login";
import Register from "./pages/Register";

import Cart from "./pages/Cart";
import Checkout from "./pages/Checkout";
import Account from "./pages/Account";
import Orders from "./pages/Orders";

import Admin from "./pages/Admin";
import AdminDashboard from "./pages/AdminDashboard";

import ForgotPassword from "./pages/ForgotPassword";
import ResetPassword from "./pages/ResetPassword";

import { useAuth } from "./context/AuthContext";

// Protected Route
function Protected({ children, admin = false }) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="page-loader">
        Loading NIVORA...
      </div>
    );
  }

  // User must be logged in
  if (!user) {
    return <Navigate to="/login" replace />;
  }

  // Only admin can access admin pages
  if (admin && user.role !== "admin") {
    return <Navigate to="/" replace />;
  }

  return children;
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>

        {/* PUBLIC ROUTES */}

        <Route
          index
          element={<Home />}
        />

        <Route
          path="shop"
          element={<Shop />}
        />

        <Route
          path="product/:id"
          element={<ProductDetails />}
        />

        <Route
          path="login"
          element={<Login />}
        />

        <Route
          path="register"
          element={<Register />}
        />

        <Route
          path="forgot-password"
          element={<ForgotPassword />}
        />

        <Route
          path="reset-password"
          element={<ResetPassword />}
        />


        {/* CUSTOMER ROUTES */}

        <Route
          path="cart"
          element={<Cart />}
        />

        <Route
          path="checkout"
          element={
            <Protected>
              <Checkout />
            </Protected>
          }
        />

        <Route
          path="account"
          element={
            <Protected>
              <Account />
            </Protected>
          }
        />

        <Route
          path="orders"
          element={
            <Protected>
              <Orders />
            </Protected>
          }
        />


        {/* ADMIN ROUTES */}

        {/* Admin Dashboard */}
        <Route
          path="admin/dashboard"
          element={
            <Protected admin>
              <AdminDashboard />
            </Protected>
          }
        />

        {/* Admin Management */}
        <Route
          path="admin"
          element={
            <Protected admin>
              <Admin />
            </Protected>
          }
        />


        {/* FALLBACK ROUTE */}

        <Route
          path="*"
          element={<Navigate to="/" replace />}
        />

      </Route>
    </Routes>
  );
}
