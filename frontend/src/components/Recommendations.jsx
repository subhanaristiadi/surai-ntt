import { useEffect, useState } from "react";
import { Loader2, Lightbulb, Clock, Target as TargetIcon, BookOpen, ChevronDown, ChevronUp, Sparkles, FileDown } from "lucide-react";
import { fetchRecommendations, API } from "../lib/api";

const PRIORITAS_STYLE = {
  Tinggi: "bg-secondary text-secondary-foreground",
  Sedang: "bg-primary text-primary-foreground",
  Reguler: "bg-muted text-foreground",
};

export default function Recommendations() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [open, setOpen] = useState({});

  useEffect(() => {
    fetchRecommendations()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-12 text-center bg-white border border-border rounded-xl" data-testid="rec-loading">
        <Loader2 className="animate-spin mx-auto text-primary" />
      </div>
    );
  }
  if (!data) return null;

  return (
    <section className="mt-16" data-testid="recommendations-section">
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-md bg-secondary/10 text-secondary grid place-items-center shrink-0">
          <Sparkles size={20} />
        </div>
        <div>
          <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
            Rekomendasi otomatis
          </div>
          <h2 className="font-display font-semibold text-2xl sm:text-3xl tracking-tight mt-1 text-balance">
            Program Pelatihan AI yang Disarankan
          </h2>
          <p className="text-sm text-muted-foreground mt-2 max-w-2xl">
            Dihitung otomatis dari respons survei (topik prioritas, hambatan, metode disukai,
            anggaran UMKM). Diperbarui setiap kali ada respons baru.
          </p>
          <a
            href={`${API}/policy-brief/pdf`}
            target="_blank"
            rel="noreferrer"
            className="mt-4 inline-flex items-center gap-2 px-4 py-2 rounded-md bg-primary text-primary-foreground text-sm font-semibold hover:bg-primary/90 transition-colors"
            data-testid="download-policy-brief-btn"
          >
            <FileDown size={16} /> Unduh Policy Brief PDF
          </a>
        </div>
      </div>

      {!data.ready && (
        <div className="mt-6 p-5 bg-amber-50 border border-amber-200 text-amber-900 rounded-lg text-sm" data-testid="rec-not-ready">
          Data masih minim ({data.total_responden} responden). Rekomendasi akan lebih akurat
          setelah minimal 5 responden masuk.
        </div>
      )}

      {data.insights?.length > 0 && (
        <div className="mt-6 p-6 bg-primary/5 border border-primary/15 rounded-xl" data-testid="rec-insights">
          <div className="flex items-center gap-2 text-primary font-semibold text-sm">
            <Lightbulb size={16} /> Temuan kunci
          </div>
          <ul className="mt-3 space-y-2 text-sm text-foreground/85 leading-relaxed">
            {data.insights.map((s, i) => (
              <li key={i} className="flex gap-2" data-testid={`rec-insight-${i}`}>
                <span className="text-secondary">•</span>
                <span>{s}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-4">
        {data.programs.map((p) => {
          const isOpen = open[p.rank];
          return (
            <div
              key={p.rank}
              className="p-6 bg-white border border-border rounded-xl hover:shadow-sm transition-shadow"
              data-testid={`rec-program-${p.rank}`}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono font-semibold text-muted-foreground">#{p.rank}</span>
                    <span className={`text-[10px] uppercase tracking-wider px-2 py-0.5 rounded font-semibold ${PRIORITAS_STYLE[p.prioritas]}`}>
                      Prioritas {p.prioritas}
                    </span>
                  </div>
                  <div className="font-display font-semibold text-lg mt-2 leading-tight">{p.topik}</div>
                  <div className="text-xs text-muted-foreground mt-1">
                    Skor: {p.skor} ({p.persentase}% dari total minat)
                  </div>
                </div>
                <div className="w-12 h-12 rounded-full bg-primary/10 text-primary grid place-items-center font-display font-bold text-lg shrink-0">
                  {p.rank}
                </div>
              </div>

              <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
                <div className="flex items-start gap-2">
                  <Clock size={14} className="text-muted-foreground mt-0.5" />
                  <div>
                    <div className="text-muted-foreground">Durasi</div>
                    <div className="font-medium text-foreground">{p.durasi}</div>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <TargetIcon size={14} className="text-muted-foreground mt-0.5" />
                  <div>
                    <div className="text-muted-foreground">Target</div>
                    <div className="font-medium text-foreground">{p.target}</div>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <BookOpen size={14} className="text-muted-foreground mt-0.5" />
                  <div>
                    <div className="text-muted-foreground">Format</div>
                    <div className="font-medium text-foreground">{p.format}</div>
                  </div>
                </div>
                <div className="flex items-start gap-2">
                  <Sparkles size={14} className="text-muted-foreground mt-0.5" />
                  <div>
                    <div className="text-muted-foreground">Level</div>
                    <div className="font-medium text-foreground">{p.level}</div>
                  </div>
                </div>
              </div>

              <button
                className="mt-4 text-xs text-primary font-semibold inline-flex items-center gap-1 hover:underline"
                onClick={() => setOpen((o) => ({ ...o, [p.rank]: !o[p.rank] }))}
                data-testid={`rec-toggle-${p.rank}`}
              >
                {isOpen ? "Sembunyikan kurikulum" : "Lihat kurikulum & deliverable"}
                {isOpen ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
              </button>

              {isOpen && (
                <div className="mt-4 pt-4 border-t border-border" data-testid={`rec-detail-${p.rank}`}>
                  <div className="text-xs uppercase tracking-wider text-muted-foreground font-semibold">Kurikulum inti</div>
                  <ul className="mt-2 grid grid-cols-1 sm:grid-cols-2 gap-1.5 text-sm">
                    {p.kurikulum.map((k, i) => (
                      <li key={i} className="flex gap-2 text-foreground/85">
                        <span className="text-secondary">▸</span>
                        <span>{k}</span>
                      </li>
                    ))}
                  </ul>
                  <div className="mt-4">
                    <div className="text-xs uppercase tracking-wider text-muted-foreground font-semibold">Deliverable peserta</div>
                    <div className="text-sm mt-1 text-foreground/85">{p.deliverable}</div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
