import { Link, useLocation, useNavigate } from "react-router-dom";
import { FaCompass, FaHistory, FaShieldAlt, FaSignOutAlt, FaUserCircle } from "react-icons/fa";
import { useAuth } from "../context/AuthContext";

function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, isAuthenticated, logout } = useAuth();

  const linkClass = (path) =>
    `px-3 py-2 rounded-lg text-sm font-medium transition flex items-center gap-2 ${
      location.pathname === path
        ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
        : "text-slate-300 hover:text-white hover:bg-slate-800/70"
    }`;

  return (
    <nav className="sticky top-0 z-50 bg-slate-950/85 backdrop-blur-md border-b border-slate-800">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
          <FaCompass className="text-cyan-400" />
          <span>
            Veri<span className="text-cyan-400">Nexus</span> AI
          </span>
        </Link>

        <div className="flex items-center gap-2 sm:gap-3">
          <Link to="/" className={linkClass("/")}>
            Home
          </Link>
          <Link to="/plan" className={linkClass("/plan")}>
            Plan Trip
          </Link>
          <Link to="/history" className={linkClass("/history")}>
            <FaHistory className="text-xs" />
            Saved Trips
          </Link>
          <Link to="/verify" className={linkClass("/verify")}>
            <FaShieldAlt className="text-xs" />
            Fact Check
          </Link>

          {isAuthenticated ? (
            <div className="flex items-center gap-2 ml-2 pl-3 border-l border-slate-700">
              <span className="hidden md:flex items-center gap-1.5 text-sm text-cyan-300">
                <FaUserCircle />
                {user?.name}
              </span>
              <button
                onClick={() => {
                  logout();
                  navigate("/");
                }}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium flex items-center gap-1.5 cursor-pointer"
              >
                <FaSignOutAlt />
                Logout
              </button>
            </div>
          ) : (
            <Link
              to="/auth"
              className="ml-2 px-4 py-2 rounded-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-semibold text-sm transition"
            >
              Sign In
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
}

export default Navbar;
