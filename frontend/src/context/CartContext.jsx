import { createContext, useContext, useEffect, useState } from "react";
import { cartApi } from "../services/api";
import { useAuth } from "./AuthContext";

const CartContext = createContext(null);
export const useCart = () => useContext(CartContext);

export function CartProvider({ children }) {
  const { user } = useAuth();
  const [items, setItems] = useState([]);
  const [busy, setBusy] = useState(false);

  const refresh = async () => {
    if (!user) { setItems([]); return; }
    try {
      const { data } = await cartApi.get();
      setItems(Array.isArray(data) ? data : data.items || []);
    } catch { /* Keep the UI usable until cart response mapping is confirmed. */ }
  };

  useEffect(() => { refresh(); }, [user]);

 const add = async (productId, variantId, quantity = 1) => {
  setBusy(true);
  try {
    await cartApi.add({
      variant_id: variantId,
      quantity
    });
    await refresh();
  } finally {
    setBusy(false);
  }
};

  const update = async (itemId, quantity) => {
    if (quantity < 1) return remove(itemId);
    await cartApi.update(itemId, { quantity });
    await refresh();
  };

  const remove = async (itemId) => {
    await cartApi.remove(itemId);
    await refresh();
  };

  const count = items.reduce((sum, item) => sum + Number(item.quantity || 0), 0);
  return <CartContext.Provider value={{ items, count, busy, add, update, remove, refresh }}>
    {children}
  </CartContext.Provider>;
}
