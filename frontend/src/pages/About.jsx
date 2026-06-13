import { BookOpen, Target, Users2, ShieldCheck, MapPin, Mail } from "lucide-react";

export default function About() {
  return (
    <div className="py-16 sm:py-20" data-testid="about-page">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
          Tentang
        </div>
        <h1 className="font-display font-bold text-3xl sm:text-4xl lg:text-5xl mt-2 tracking-tight text-balance">
          Tentang SURAI-NTT
        </h1>
        <p className="text-muted-foreground mt-4 max-w-3xl leading-relaxed">
          SURAI-NTT (Survei dan Analisis Kebutuhan Literasi AI) adalah inisiatif aktualisasi
          Pelatihan Dasar CPNS yang dikembangkan oleh <strong>Subhan Aristiadi Rachman, S.T.P.</strong>{" "}
          — Instruktur UPTD Latihan Kerja Provinsi NTT. Aplikasi ini dibangun untuk menjawab
          kekosongan data mengenai tingkat literasi AI masyarakat NTT, sebagai dasar perancangan
          program pelatihan AI yang relevan, terjangkau, dan tepat sasaran.
        </p>

        <div className="grid sm:grid-cols-2 gap-4 mt-10">
          {[
            { icon: Target, title: "Tujuan", desc: "Memetakan kebutuhan & hambatan literasi AI masyarakat dan UMKM di 22 kabupaten/kota NTT." },
            { icon: Users2, title: "Sasaran", desc: "200–300 responden umum dan 30–50 pelaku UMKM/industri dari seluruh wilayah NTT." },
            { icon: BookOpen, title: "Output", desc: "Dataset bersih, laporan analisis, dashboard publik, dan dokumen rekomendasi program pelatihan AI." },
            { icon: ShieldCheck, title: "Privasi", desc: "Jawaban Anda dianalisis secara agregat. Tidak ada data pribadi yang dipublikasi tanpa izin." },
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="p-6 border border-border rounded-lg bg-card" data-testid={`about-card-${title.toLowerCase()}`}>
              <div className="w-10 h-10 rounded-md bg-primary/10 text-primary grid place-items-center">
                <Icon size={20} />
              </div>
              <div className="font-display font-semibold mt-4 text-lg">{title}</div>
              <p className="text-sm text-muted-foreground mt-1.5 leading-relaxed">{desc}</p>
            </div>
          ))}
        </div>

        <div className="mt-12">
          <h2 className="font-display font-semibold text-2xl tracking-tight">Metodologi singkat</h2>
          <ol className="mt-5 space-y-3 text-sm text-foreground/80 list-decimal list-inside leading-relaxed">
            <li>Penyusunan dua kuesioner: masyarakat umum & UMKM/industri.</li>
            <li>Pilot test untuk perbaikan pertanyaan & alur.</li>
            <li>Distribusi online via tautan SURAI-NTT dan offline untuk UMKM.</li>
            <li>Pembersihan & analisis data (deskriptif + segmentasi).</li>
            <li>Penyusunan dokumen rekomendasi program & policy brief.</li>
            <li>Sosialisasi hasil ke pimpinan UPTD, Dinas Nakertrans, dan stakeholder.</li>
          </ol>
        </div>

        <div className="mt-12 p-6 bg-primary text-primary-foreground rounded-xl">
          <div className="text-xs uppercase tracking-[0.2em] opacity-80">Penyelenggara</div>
          <div className="font-display font-semibold text-xl mt-1">UPTD Latihan Kerja — Provinsi NTT</div>
          <div className="text-sm opacity-90 mt-4 flex items-start gap-3"><MapPin size={16} className="mt-0.5" /> Dinas Ketenagakerjaan & Transmigrasi Provinsi Nusa Tenggara Timur</div>
          <div className="text-sm opacity-90 mt-2 flex items-start gap-3"><Mail size={16} className="mt-0.5" /> Hubungi via instruktur UPTD setempat untuk informasi lebih lanjut.</div>
        </div>
      </div>
    </div>
  );
}
