import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Loader2 } from "lucide-react";
import { exchangeSession } from "../lib/api";
import { useAuth } from "../contexts/AuthContext";

export default function AuthCallback() {
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const hasProcessed = useRef(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const run = async () => {
      const hash = window.location.hash || "";
      const match = hash.match(/session_id=([^&]+)/);
      if (!match) {
        navigate("/login", { replace: true });
        return;
      }
      const session_id = decodeURIComponent(match[1]);
      try {
        const me = await exchangeSession(session_id);
        setUser(me);
        // Clear hash and redirect
        window.history.replaceState(null, "", window.location.pathname);
        if (me.role === "admin") {
          navigate("/admin", { replace: true, state: { user: me } });
        } else {
          // Logged in but not admin
          navigate("/", { replace: true, state: { notAdmin: true } });
        }
      } catch (e) {
        setError(e?.response?.data?.detail || "Gagal memproses sesi login");
      }
    };
    run();
  }, [navigate, setUser]);

  return (
    <div className="min-h-[60vh] grid place-items-center" data-testid="auth-callback-page">
      <div className="text-center">
        {error ? (
          <>
            <div className="text-destructive font-semibold">Gagal login</div>
            <div className="text-sm text-muted-foreground mt-1">{error}</div>
            <button
              className="mt-4 text-primary underline text-sm"
              onClick={() => (window.location.href = "/login")}
              data-testid="auth-callback-retry"
            >
              Kembali ke halaman login
            </button>
          </>
        ) : (
          <>
            <Loader2 className="animate-spin mx-auto text-primary" size={32} />
            <div className="mt-3 text-sm text-muted-foreground">Memproses sesi login…</div>
          </>
        )}
      </div>
    </div>
  );
}
