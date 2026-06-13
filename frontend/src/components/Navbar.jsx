import { Link, NavLink } from "react-router-dom";
import { Menu, X } from "lucide-react";
import { useState } from "react";

const links = [
  { to: "/", label: "Beranda" },
  { to: "/survei/umum", label: "Survei Umum" },
  { to: "/survei/umkm", label: "Survei UMKM" },
  { to: "/dashboard", label: "Dashboard" },
  { to: "/tentang", label: "Tentang" },
  { to: "/admin", label: "Admin" },
];

export default function Navbar() {
  const [open, setOpen] = useState(false);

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
          {links.map((l) => (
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
            {links.map((l) => (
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
          </div>
        </div>
      )}
      <div className="ikat-divider" aria-hidden="true" />
    </header>
  );
}
