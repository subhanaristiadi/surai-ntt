import { Link, NavLink, useNavigate } from "react-router-dom";
import { LogIn, LogOut, Menu, ShieldCheck, X } from "lucide-react";
import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";

const publicLinks = [
  { to: "/", label: "Beranda" },
  { to: "/survei/umum", label: "Survei Umum" },
  { to: "/survei/umkm", label: "Survei UMKM" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/tentang", label: "Tentang" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <header
      className="sticky top-0 z-50 bg-white/90 backdrop-blur border-b border-border"
      data-testid="main-navbar"
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3" data-testid="nav-logo-link">
          <div className="w-9 h-9 rounded-md bg-primary text-primary-foreground grid place-items-center font-display font-bold">
            S
          </div>
          <div className="leading-tight">
            <div className="font-display font-semibold text-base text-foreground">SURAI-NTT</div>
            <div className="text-[10px] uppercase tracking-[0.18em] text-muted-foreground">
              Survei Literasi AI
            </div>
          </div>
        </Link>

        <nav className="hidden md:flex items-center gap-1">
          {publicLinks.map((l) => (
            <NavLink
              key={l.to}
              to={l.to}
              end={l.to === "/"}
              data-testid={`nav-link-${l.to.replace(/\//g, "-") || "home"}`}
              className={({ isActive }) =>
                `px-3 py-2 rounded-md text-sm transition-colors ${
                  isActive
                    ? "text-primary font-semibold bg-primary/5"
                    : "text-foreground/70 hover:text-primary hover:bg-primary/5"
                }`
              }
            >
              {l.label}
            </NavLink>
          ))}

          {user?.role === "admin" && (
            <NavLink
              to="/admin"
              data-testid="nav-link-admin"
              className={({ isActive }) =>
                `px-3 py-2 rounded-md text-sm transition-colors inline-flex items-center gap-1.5 ${
                  isActive
                    ? "text-secondary font-semibold bg-secondary/10"
                    : "text-secondary/80 hover:text-secondary hover:bg-secondary/10"
                }`
              }
            >
              <ShieldCheck size={14} /> Admin
            </NavLink>
          )}

          <div className="ml-2 pl-3 border-l border-border flex items-center gap-2">
            {user ? (
              <>
                <span className="text-xs text-muted-foreground hidden lg:inline" data-testid="nav-user-email">
                  {user.email}
                </span>
                <button
                  onClick={handleLogout}
                  data-testid="nav-logout-btn"
                  className="inline-flex items-center gap-1.5 px-3 py-2 text-sm rounded-md text-foreground/70 hover:text-destructive hover:bg-destructive/5 transition-colors"
                >
                  <LogOut size={14} /> Keluar
                </button>
              </>
            ) : (
              <NavLink
                to="/login"
                data-testid="nav-login-btn"
                className="inline-flex items-center gap-1.5 px-3 py-2 text-sm rounded-md text-foreground/70 hover:text-primary hover:bg-primary/5 transition-colors"
              >
                <LogIn size={14} /> Login Admin
              </NavLink>
            )}
          </div>
        </nav>

        <button
          className="md:hidden p-2 rounded-md hover:bg-muted"
          onClick={() => setOpen((o) => !o)}
          data-testid="nav-mobile-toggle"
          aria-label="Toggle menu"
        >
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
      </div>

      {open && (
        <div className="md:hidden border-t border-border bg-white" data-testid="nav-mobile-menu">
          <div className="px-4 py-2 flex flex-col">
            {publicLinks.map((l) => (
              <NavLink
                key={l.to}
                to={l.to}
                end={l.to === "/"}
                onClick={() => setOpen(false)}
                data-testid={`nav-mobile-link-${l.to.replace(/\//g, "-") || "home"}`}
                className={({ isActive }) =>
                  `px-3 py-3 rounded-md text-sm ${
                    isActive ? "text-primary font-semibold bg-primary/5" : "text-foreground/80"
                  }`
                }
              >
                {l.label}
              </NavLink>
            ))}
            {user?.role === "admin" && (
              <NavLink
                to="/admin"
                onClick={() => setOpen(false)}
                data-testid="nav-mobile-link-admin"
                className="px-3 py-3 rounded-md text-sm text-secondary font-semibold"
              >
                Admin
              </NavLink>
            )}
            {user ? (
              <button
                onClick={() => { setOpen(false); handleLogout(); }}
                data-testid="nav-mobile-logout-btn"
                className="text-left px-3 py-3 rounded-md text-sm text-destructive"
              >
                Keluar ({user.email})
              </button>
            ) : (
              <NavLink
                to="/login"
                onClick={() => setOpen(false)}
                data-testid="nav-mobile-login-btn"
                className="px-3 py-3 rounded-md text-sm text-primary font-semibold"
              >
                Login Admin
              </NavLink>
            )}
          </div>
        </div>
      )}
      <div className="ikat-divider" aria-hidden="true" />
    </header>
  );
}
