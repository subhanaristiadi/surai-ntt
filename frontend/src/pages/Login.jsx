import { Link, useLocation, useNavigate } from "react-router-dom";
import { LogIn, ShieldAlert, ShieldCheck } from "lucide-react";
import { useEffect } from "react";
import { Button } from "../components/ui/button";
import { useAuth } from "../contexts/AuthContext";

export default function Login() {
  const { user, loading } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const notAdmin = location.state?.notAdmin;

  useEffect(() => {
    if (!loading && user?.role === "admin") {
      navigate("/admin", { replace: true });
    }
  }, [user, loading, navigate]);

  const handleLogin = () => {
    // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    const redirectUrl = window.location.origin + "/auth/callback";
    window.location.href =
      "https://auth.emergentagent.com/?redirect=" + encodeURIComponent(redirectUrl);
  };

  return (
    <div className="min-h-[80vh] grid place-items-center px-4" data-testid="login-page">
      <div className="w-full max-w-md bg-white border border-border rounded-2xl shadow-sm p-8">
        <div className="w-12 h-12 rounded-xl bg-primary/10 text-primary grid place-items-center">
          <ShieldCheck size={24} />
        </div>
        <h1 className="font-display font-bold text-2xl mt-5 tracking-tight">Masuk sebagai Admin</h1>
        <p className="text-sm text-muted-foreground mt-2 leading-relaxed">
          Halaman admin SURAI-NTT dilindungi. Form survei dan dashboard publik tetap bisa diakses
          tanpa login.
        </p>

        {notAdmin && (
          <div
            className="mt-5 p-3 rounded-md border border-amber-300 bg-amber-50 text-amber-900 text-sm flex gap-2"
            data-testid="login-not-admin-alert"
          >
            <ShieldAlert size={18} className="shrink-0 mt-0.5" />
            <div>
              Akun Anda berhasil login, tetapi tidak terdaftar sebagai admin. Hubungi pengelola
              SURAI-NTT untuk meminta akses.
            </div>
          </div>
        )}

        <Button
          onClick={handleLogin}
          size="lg"
          className="w-full mt-6"
          data-testid="google-login-btn"
        >
          <LogIn size={18} className="mr-2" /> Masuk dengan Google
        </Button>

        <div className="mt-4 text-center">
          <Link to="/" className="text-sm text-muted-foreground hover:text-primary" data-testid="login-back-home">
            ← Kembali ke beranda
          </Link>
        </div>
      </div>
    </div>
  );
}
