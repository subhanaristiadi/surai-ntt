import { Link } from "react-router-dom";
import { CheckCircle2, BarChart3, Home } from "lucide-react";
import { Button } from "../components/ui/button";

export default function ThankYou() {
  return (
    <div className="min-h-[70vh] grid place-items-center px-6 py-16" data-testid="thank-you-page">
      <div className="max-w-xl text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-primary/10 text-primary grid place-items-center">
          <CheckCircle2 size={36} />
        </div>
        <h1 className="font-display font-bold text-3xl sm:text-4xl mt-6 tracking-tight">
          Terima kasih atas partisipasi Anda!
        </h1>
        <p className="text-muted-foreground mt-3 leading-relaxed">
          Jawaban Anda telah tersimpan dan akan menjadi bagian dari rumusan program pelatihan AI
          UPTD Latihan Kerja Provinsi NTT. Sebarkan tautan SURAI-NTT kepada keluarga, rekan kerja,
          dan komunitas Anda agar suara NTT semakin lengkap.
        </p>
        <div className="mt-8 flex flex-col sm:flex-row gap-3 justify-center">
          <Button asChild data-testid="thanks-cta-home">
            <Link to="/"><Home size={16} className="mr-1.5" /> Kembali ke Beranda</Link>
          </Button>
          <Button asChild variant="outline" data-testid="thanks-cta-dashboard">
            <Link to="/dashboard"><BarChart3 size={16} className="mr-1.5" /> Lihat Hasil Sementara</Link>
          </Button>
        </div>
      </div>
    </div>
  );
}
