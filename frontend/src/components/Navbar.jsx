import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const LINKS = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/analyze", label: "Analyze" },
  { to: "/interview", label: "Interview Prep" },
];

export default function Navbar() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();

  return (
    <header className="border-b border-line bg-panel/80 backdrop-blur sticky top-0 z-40">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 py-3 flex flex-wrap items-center justify-between gap-2">
        <Link to="/dashboard" className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-amber shadow-[0_0_8px_2px_rgba(255,176,32,0.6)]" />
          <span className="font-display font-semibold text-fog tracking-tight">CareerPilot AI</span>
        </Link>
        <nav className="flex flex-wrap items-center gap-1 order-last w-full md:order-none md:w-auto">
          {LINKS.map((link) => (
            <Link
              key={link.to}
              to={link.to}
              className={`px-3 py-2 text-sm rounded-md transition-colors ${
                location.pathname === link.to
                  ? "text-amber bg-amber/10"
                  : "text-mist hover:text-fog"
              }`}
            >
              {link.label}
            </Link>
          ))}
        </nav>
        <div className="flex items-center gap-3">
          <span className="hidden sm:block text-sm text-mist font-mono">{user?.name}</span>
          <button
            onClick={() => { logout(); navigate("/"); }}
            className="text-sm px-3 py-1.5 rounded-md border border-line text-mist hover:text-fog hover:border-mist transition-colors"
          >
            Sign out
          </button>
        </div>
      </div>
    </header>
  );
}
