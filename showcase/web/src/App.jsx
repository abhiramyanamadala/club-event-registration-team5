import { useEffect, useState } from "react";
import { Link, NavLink, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { money } from "./api.js";
import { RequireRole, useAuth } from "./auth.jsx";
import { ClaudeMark } from "./ui.jsx";
import Landing from "./pages/Landing.jsx";
import Explore from "./pages/Explore.jsx";
import EventPage from "./pages/EventPage.jsx";
import Login from "./pages/Login.jsx";
import Clubs from "./pages/Clubs.jsx";
import StudentHome from "./pages/student/StudentHome.jsx";
import MyEvents from "./pages/student/MyEvents.jsx";
import Wallet from "./pages/student/Wallet.jsx";
import Profile from "./pages/student/Profile.jsx";
import ClubHome from "./pages/club/ClubHome.jsx";
import ClubEvents from "./pages/club/ClubEvents.jsx";
import EventEditor from "./pages/club/EventEditor.jsx";
import Manage from "./pages/club/Manage.jsx";
import Revenue from "./pages/club/Revenue.jsx";

function Nav() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const loc = useLocation();
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);
  useEffect(() => setOpen(false), [loc.pathname]);
  useEffect(() => {
    const f = () => setScrolled(window.scrollY > 10);
    window.addEventListener("scroll", f);
    return () => window.removeEventListener("scroll", f);
  }, []);
  const links =
    user?.role === "student"
      ? [["/student", "Home"], ["/events", "Explore"], ["/student/events", "My tickets"], ["/student/wallet", "Wallet"], ["/student/profile", "Profile"]]
      : user?.role === "club"
      ? [["/club", "Dashboard"], ["/club/events", "Events"], ["/club/revenue", "Revenue"], ["/events", "Public view"]]
      : [["/events", "Events"], ["/clubs", "Clubs"], ["/#how", "How it works"]];
  return (
    <header className={`nav ${scrolled ? "nav-solid" : ""}`}>
      <div className="nav-inner">
        <Link to="/" className="brand">
          <span className="brand-mark">▲</span>
          <span>
            VIT <b>EventHub</b>
          </span>
          <span className="brand-tag">student project</span>
        </Link>
        <button className="icon-btn nav-burger" onClick={() => setOpen(!open)} aria-label="Menu">☰</button>
        <nav className={`nav-links ${open ? "open" : ""}`}>
          {links.map(([to, label]) =>
            to.includes("#") ? (
              <Link key={to} to={to}>{label}</Link>
            ) : (
              <NavLink key={to} to={to} end={to === "/student" || to === "/club"}>
                {label}
              </NavLink>
            )
          )}
          {user ? (
            <div className="nav-user">
              {user.role === "student" && (
                <Link to="/student/wallet" className="wallet-pill" title="Wallet balance">
                  👛 {money(user.wallet)}
                </Link>
              )}
              <span className="avatar" style={{ "--c": user.club_color || "#ff8a3d" }} title={user.name}>
                {user.name.split(" ").map((w) => w[0]).slice(0, 2).join("")}
              </span>
              <button
                className="btn btn-ghost btn-sm"
                onClick={async () => {
                  await logout();
                  nav("/");
                }}
              >
                Sign out
              </button>
            </div>
          ) : (
            <div className="nav-user">
              <Link to="/login/student" className="btn btn-ghost btn-sm">Student sign in</Link>
              <Link to="/login/club" className="btn btn-primary btn-sm">Club sign in</Link>
            </div>
          )}
        </nav>
      </div>
    </header>
  );
}

function Footer() {
  return (
    <footer className="footer">
      <div className="footer-inner">
        <div>
          <div className="brand">
            <span className="brand-mark">▲</span>
            <span>VIT <b>EventHub</b></span>
          </div>
          <p className="muted small footer-note">
            An unofficial student project by Team 5 (BCSE301P Software Engineering Lab). Not affiliated with or endorsed by
            VIT or Riviera. Event names are used as sample data; every person, payment and result here is made up.
          </p>
        </div>
        <a className="claude-credit" href="https://claude.ai" target="_blank" rel="noreferrer">
          <span className="claude-credit-icon"><ClaudeMark size={18} /></span>
          <span>
            <small>Designed &amp; built with</small>
            <b>Claude Pro</b>
          </span>
        </a>
      </div>
    </footer>
  );
}

function ScrollTop() {
  const { pathname, hash } = useLocation();
  useEffect(() => {
    if (hash) document.querySelector(hash)?.scrollIntoView({ behavior: "smooth" });
    else window.scrollTo(0, 0);
  }, [pathname, hash]);
  return null;
}

export default function App() {
  return (
    <>
      <ScrollTop />
      <Nav />
      <main>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/events" element={<Explore />} />
          <Route path="/events/:id" element={<EventPage />} />
          <Route path="/clubs" element={<Clubs />} />
          <Route path="/login/:role" element={<Login />} />
          <Route path="/student" element={<RequireRole role="student"><StudentHome /></RequireRole>} />
          <Route path="/student/events" element={<RequireRole role="student"><MyEvents /></RequireRole>} />
          <Route path="/student/wallet" element={<RequireRole role="student"><Wallet /></RequireRole>} />
          <Route path="/student/profile" element={<RequireRole role="student"><Profile /></RequireRole>} />
          <Route path="/club" element={<RequireRole role="club"><ClubHome /></RequireRole>} />
          <Route path="/club/events" element={<RequireRole role="club"><ClubEvents /></RequireRole>} />
          <Route path="/club/events/new" element={<RequireRole role="club"><EventEditor /></RequireRole>} />
          <Route path="/club/events/:id/edit" element={<RequireRole role="club"><EventEditor /></RequireRole>} />
          <Route path="/club/events/:id" element={<RequireRole role="club"><Manage /></RequireRole>} />
          <Route path="/club/revenue" element={<RequireRole role="club"><Revenue /></RequireRole>} />
          <Route path="*" element={<div className="container section"><h2>Page not found</h2><Link to="/">Go home</Link></div>} />
        </Routes>
      </main>
      <Footer />
    </>
  );
}
