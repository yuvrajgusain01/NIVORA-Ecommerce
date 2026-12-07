import { Outlet } from "react-router-dom";
import Navbar from "./Navbar";
import Footer from "./Footer";
export default function Layout() {
  return <><div className="announcement">COMPLIMENTARY SHIPPING ON ORDERS ABOVE ₹1,999</div><Navbar /><main><Outlet /></main><Footer /></>;
}
