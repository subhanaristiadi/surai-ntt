import { Link } from "react-router-dom";
import { ArrowRight, BarChart3, Brain, ClipboardList, Compass, Sparkles, Users } from "lucide-react";
import { Button } from "../components/ui/button";

const HERO_IMG =
  "https://images.unsplash.com/photo-1707468975557-18997a6fdf98?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2NzB8MHwxfHNlYXJjaHwyfHxsYWJ1YW4lMjBiYWpvJTIwbGFuZHNjYXBlfGVufDB8fHx8MTc4MTM2NzM3NXww&ixlib=rb-4.1.0&q=85";
const UMUM_IMG =
  "https://images.unsplash.com/photo-1521942011370-ea5ba7be90f1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA1MDV8MHwxfHNlYXJjaHwxfHxhc2lhbiUyMHBlcnNvbiUyMHVzaW5nJTIwc21hcnRwaG9uZXxlbnwwfHx8fDE3ODEzNjczNzV8MA&ixlib=rb-4.1.0&q=85";
const UMKM_IMG =
  "https://images.pexels.com/photos/37682130/pexels-photo-37682130.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940";

export default function Landing() {
  return (
    <div data-testid="landing-page">
      {/* HERO */}
      <section className="relative overflow-hidden">
        <img
          src={HERO_IMG}
          alt="Pemandangan Nusa Tenggara Timur"
          className="absolute inset-0 w-full h-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-br from-primary/90 via-primary/75 to-foreground/60" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24 sm:py-32 lg:py-40">
          <div className="max-w-3xl text-white">
            <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-white/10 backdrop-blur border border-white/20 text-xs uppercase tracking-[0.2em]">
              <Sparkles size={14} /> Aktualisasi Latsar CPNS Provinsi NTT
            </div>
            <h1 className="font-display font-bold mt-6 text-4xl sm:text-5xl lg:text-6xl tracking-tight text-balance">
              Pemetaan Literasi AI Masyarakat Nusa Tenggara Timur
            </h1>
            <p className="mt-5 text-base sm:text-lg text-white/85 max-w-2xl leading-relaxed">
              SURAI-NTT adalah survei resmi untuk memahami kesiapan, kebutuhan, dan hambatan
              masyarakat serta UMKM NTT dalam memanfaatkan Kecerdasan Buatan. Hasilnya menjadi
              dasar perancangan program pelatihan AI di UPTD Latihan Kerja Provinsi NTT.
            </p>
            <div className="mt-8 flex flex-col sm:flex-row gap-3">
              <Button
                asChild
                size="lg"
                className="bg-secondary hover:bg-secondary/90 text-secondary-foreground"
                data-testid="hero-cta-survei-umum"
              >
                <Link to="/survei/umum">
                  Isi Survei Masyarakat Umum <ArrowRight className="ml-1" size={18} />
                </Link>
              </Button>
              <Button
                asChild
                size="lg"
                variant="outline"
                className="bg-white/10 text-white border-white/30 hover:bg-white hover:text-primary backdrop-blur"
                data-testid="hero-cta-survei-umkm"
              >
                <Link to="/survei/umkm">
                  Isi Survei UMKM/Industri <ArrowRight className="ml-1" size={18} />
                </Link>
              </Button>
            </div>
            <div className="mt-10 flex flex-wrap gap-x-8 gap-y-3 text-sm text-white/80">
              <div className="flex items-center gap-2"><Users size={16} /> Target 200–300 responden umum</div>
              <div className="flex items-center gap-2"><ClipboardList size={16} /> 30–50 pelaku UMKM</div>
              <div className="flex items-center gap-2"><Compass size={16} /> 22 Kabupaten/Kota di NTT</div>
            </div>
          </div>
        </div>
      </section>

      {/* WHY */}
      <section className="py-20 sm:py-24 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-start">
            <div className="lg:col-span-5">
              <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
                Mengapa survei ini penting
              </div>
              <h2 className="font-display font-semibold mt-3 text-2xl sm:text-3xl lg:text-4xl tracking-tight text-foreground text-balance">
                Suara Anda menentukan arah pelatihan AI di Nusa Tenggara Timur.
              </h2>
              <p className="text-muted-foreground mt-5 leading-relaxed">
                Saat ini program pelatihan AI di NTT belum berbasis kebutuhan nyata masyarakat.
                Dengan partisipasi Anda — masyarakat umum maupun pelaku UMKM — pemerintah dapat
                merancang kurikulum yang relevan, terjangkau, dan benar-benar berdampak bagi
                pekerjaan dan usaha Anda.
              </p>
            </div>
            <div className="lg:col-span-7 grid sm:grid-cols-2 gap-4">
              {[
                { icon: Brain, title: "Berbasis Data", desc: "Setiap rekomendasi pelatihan dirumuskan dari hasil survei nyata." },
                { icon: Users, title: "Inklusif", desc: "Menjangkau pelajar, pekerja, ASN, ibu rumah tangga, hingga UMKM." },
                { icon: BarChart3, title: "Transparan", desc: "Hasil ditampilkan terbuka di dashboard publik SURAI-NTT." },
                { icon: Compass, title: "Khas NTT", desc: "Mengakomodir konteks lokal: tenun, perikanan, pariwisata, pertanian." },
              ].map(({ icon: Icon, title, desc }) => (
                <div
                  key={title}
                  className="p-6 border border-border rounded-lg bg-card hover:shadow-sm hover:-translate-y-0.5 transition-all duration-200"
                  data-testid={`why-card-${title.toLowerCase().replace(/\s/g, "-")}`}
                >
                  <div className="w-10 h-10 rounded-md bg-primary/10 text-primary grid place-items-center">
                    <Icon size={20} />
                  </div>
                  <div className="font-display font-semibold mt-4 text-lg">{title}</div>
                  <p className="text-sm text-muted-foreground mt-1.5 leading-relaxed">{desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* CHOOSE SURVEY */}
      <section className="py-20 sm:py-24 bg-muted/40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
              Mulai partisipasi
            </div>
            <h2 className="font-display font-semibold mt-3 text-2xl sm:text-3xl lg:text-4xl tracking-tight text-balance">
              Pilih jenis survei yang sesuai dengan profil Anda
            </h2>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-10">
            <Link
              to="/survei/umum"
              data-testid="card-survei-umum"
              className="group rounded-xl overflow-hidden border border-border bg-white hover:-translate-y-1 hover:shadow-lg transition-all duration-200"
            >
              <div className="aspect-[16/9] relative overflow-hidden">
                <img src={UMUM_IMG} alt="Survei Masyarakat Umum" className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                <div className="absolute inset-0 bg-gradient-to-t from-primary/80 via-primary/30 to-transparent" />
                <div className="absolute bottom-4 left-4 right-4 text-white">
                  <div className="text-xs uppercase tracking-[0.2em] opacity-80">Untuk semua warga</div>
                  <div className="font-display font-semibold text-2xl mt-1">Survei Masyarakat Umum</div>
                </div>
              </div>
              <div className="p-6">
                <p className="text-sm text-muted-foreground leading-relaxed">
                  3 langkah singkat (±4 menit). Cocok untuk pelajar, mahasiswa, pekerja, ASN,
                  ibu rumah tangga, dan masyarakat umum.
                </p>
                <div className="mt-4 inline-flex items-center text-primary font-medium text-sm group-hover:gap-2 gap-1 transition-all">
                  Mulai survei <ArrowRight size={16} />
                </div>
              </div>
            </Link>

            <Link
              to="/survei/umkm"
              data-testid="card-survei-umkm"
              className="group rounded-xl overflow-hidden border border-border bg-white hover:-translate-y-1 hover:shadow-lg transition-all duration-200"
            >
              <div className="aspect-[16/9] relative overflow-hidden">
                <img src={UMKM_IMG} alt="Survei UMKM" className="absolute inset-0 w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
                <div className="absolute inset-0 bg-gradient-to-t from-secondary/80 via-secondary/30 to-transparent" />
                <div className="absolute bottom-4 left-4 right-4 text-white">
                  <div className="text-xs uppercase tracking-[0.2em] opacity-80">Pelaku usaha</div>
                  <div className="font-display font-semibold text-2xl mt-1">Survei UMKM & Industri</div>
                </div>
              </div>
              <div className="p-6">
                <p className="text-sm text-muted-foreground leading-relaxed">
                  2 langkah (±5 menit). Bagi pemilik usaha kuliner, fashion/tenun, pertanian,
                  perikanan, kerajinan, jasa, dan pariwisata di NTT.
                </p>
                <div className="mt-4 inline-flex items-center text-secondary font-medium text-sm group-hover:gap-2 gap-1 transition-all">
                  Mulai survei <ArrowRight size={16} />
                </div>
              </div>
            </Link>
          </div>
        </div>
      </section>
    </div>
  );
}
