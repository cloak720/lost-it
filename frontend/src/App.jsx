import { Link, Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./AuthContext.jsx";
import Navbar from "./components/Navbar.jsx";
import Home from "./pages/Home.jsx";
import FoundRoom from "./pages/FoundRoom.jsx";
import FoundBox from "./pages/FoundBox.jsx";
import WantedBoard from "./pages/WantedBoard.jsx";
import ItemDetail from "./pages/ItemDetail.jsx";
import PostItem from "./pages/PostItem.jsx";
import MyItems from "./pages/MyItems.jsx";
import Messages from "./pages/Messages.jsx";
import Admin from "./pages/Admin.jsx";
import Login from "./pages/Login.jsx";
import Register from "./pages/Register.jsx";
import ForgotPassword from "./pages/ForgotPassword.jsx";

function RequireLogin({ children, admin = false }) {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <p className="center muted">Checking your pass…</p>;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname + location.search }} />;
  if (admin && user.role !== "admin") {
    return <div className="empty"><span>🚫</span>Staff only. This door is for admins.</div>;
  }
  return children;
}

export default function App() {
  return (
    <>
      <Navbar />
      <main className="container page-main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/found" element={<FoundRoom />} />
          <Route path="/found/:cat" element={<FoundBox />} />
          <Route path="/wanted" element={<WantedBoard />} />
          <Route path="/browse" element={<Navigate to="/wanted" replace />} />
          <Route path="/items/:id" element={<ItemDetail />} />
          <Route path="/post" element={<RequireLogin><PostItem /></RequireLogin>} />
          <Route path="/my-items" element={<RequireLogin><MyItems /></RequireLogin>} />
          <Route path="/messages" element={<RequireLogin><Messages /></RequireLogin>} />
          <Route path="/admin" element={<RequireLogin admin><Admin /></RequireLogin>} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/forgot" element={<ForgotPassword />} />
          <Route path="*" element={<div className="empty"><span>🗺️</span>This page got lost too. <Link to="/found">Check the Found Room?</Link></div>} />
        </Routes>
      </main>
      <footer className="footer">
        <div className="container footer-inner">
          <Link to="/" className="logo"><span className="logo-tape">Lost-It</span></Link>
          <span>Made by students, for students who lose stuff (so… everyone).</span>
          <span className="sticker mint">no phone numbers shared ✌️</span>
        </div>
      </footer>
    </>
  );
}
