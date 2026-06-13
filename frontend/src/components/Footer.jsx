export default function Footer() {
  return (
    <footer className="bg-foreground text-white mt-20" data-testid="main-footer">
      <div className="ikat-divider" aria-hidden="true" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 grid grid-cols-1 md:grid-cols-3 gap-8">
        <div>
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-md bg-secondary text-secondary-foreground grid place-items-center font-display font-bold">
              S
            </div>
            <div>
              <div className="font-display font-semibold">SURAI-NTT</div>
              <div className="text-xs text-white/60">Survei & Analisis Kebutuhan Literasi AI</div>
            </div>
          </div>
          <p className="text-sm text-white/70 mt-4 leading-relaxed">
            Inisiatif aktualisasi pelatihan dasar CPNS untuk pemetaan kebutuhan literasi AI
            masyarakat Provinsi Nusa Tenggara Timur.
          </p>
        </div>
        <div>
          <div className="text-xs uppercase tracking-[0.2em] text-white/60 mb-3">Penyelenggara</div>
          <ul className="text-sm text-white/80 space-y-1.5">
            <li>UPTD Latihan Kerja Provinsi NTT</li>
            <li>Dinas Ketenagakerjaan & Transmigrasi NTT</li>
            <li>BPSDMD Provinsi Nusa Tenggara Timur</li>
          </ul>
        </div>
        <div>
          <div className="text-xs uppercase tracking-[0.2em] text-white/60 mb-3">Tautan</div>
          <ul className="text-sm text-white/80 space-y-1.5">
            <li>Beranda</li>
            <li>Dashboard Hasil Survei</li>
            <li>Tentang SURAI-NTT</li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-5 flex flex-col sm:flex-row items-center justify-between gap-2">
          <div className="text-xs text-white/60">
            © {new Date().getFullYear()} SURAI-NTT — Subhan Aristiadi Rachman, S.T.P.
          </div>
          <div className="text-xs text-white/60">
            Dibangun untuk Aktualisasi Latsar CPNS Provinsi NTT
          </div>
        </div>
      </div>
    </footer>
  );
}
