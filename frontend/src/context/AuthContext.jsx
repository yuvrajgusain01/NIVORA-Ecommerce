import { createContext, useContext, useEffect, useState } from "react";
import { authApi } from "../services/api";

const AuthContext = createContext(null);

export const useAuth = () => useContext(AuthContext);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initializeAuth = async () => {
      const accessToken = localStorage.getItem("nivora_token");

      if (!accessToken) {
        setLoading(false);
        return;
      }

      try {
        const { data } = await authApi.me();
        setUser(data);
      } catch (error) {
        localStorage.removeItem("nivora_token");
        localStorage.removeItem("nivora_refresh_token");
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    initializeAuth();
  }, []);

  const login = async (credentials) => {
    const { data } = await authApi.login(credentials);

    if (!data.access_token) {
      throw new Error("Login response did not contain an access token.");
    }

    localStorage.setItem("nivora_token", data.access_token);

    if (data.refresh_token) {
      localStorage.setItem("nivora_refresh_token", data.refresh_token);
    }

    try {
      const current = await authApi.me();
      setUser(current.data);
      return current.data;
    } catch (error) {
      localStorage.removeItem("nivora_token");
      localStorage.removeItem("nivora_refresh_token");
      throw error;
    }
  };

  const register = async (details) => {
    return await authApi.register(details);
  };

  const logout = () => {
    localStorage.removeItem("nivora_token");
    localStorage.removeItem("nivora_refresh_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, login, register, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}