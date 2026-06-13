import { useEffect, useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
  CartesianGrid,
  Legend,
} from "recharts";
import { Users, Building2, BarChart3, Loader2, TrendingUp } from "lucide-react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import { fetchAnalytics } from "../lib/api";
import Recommendations from "../components/Recommendations";

const COLORS = ["#0F4C81", "#C84B31", "#2E86AB", "#F18F01", "#5B8A72", "#8E44AD", "#3DBDB5", "#E76F51"];

function StatCard({ icon: Icon, label, value, accent, testid }) {
  return (
    <div className="p-6 bg-white border border-border rounded-xl" data-testid={testid}>
      <div className={`w-10 h-10 rounded-md grid place-items-center ${accent}`}>
        <Icon size={20} />
      </div>
      <div className="mt-4 text-3xl font-display font-bold tracking-tight">{value}</div>
      <div className="text-sm text-muted-foreground mt-1">{label}</div>
    </div>
  );
}

function ChartCard({ title, subtitle, children, testid }) {
  return (
    <div className="p-6 bg-white border border-border rounded-xl" data-testid={testid}>
      <div className="font-display font-semibold text-base">{title}</div>
      {subtitle && <div className="text-xs text-muted-foreground mt-0.5">{subtitle}</div>}
      <div className="mt-5 h-64">{children}</div>
    </div>
  );
}

function BarBlock({ data, color = "#0F4C81" }) {
  if (!data?.length) return <EmptyChart />;
  return (
    <ResponsiveContainer width="100%" height="100%">
      <BarChart data={data} layout="vertical" margin={{ left: 8, right: 12 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#eee" horizontal={false} />
        <XAxis type="number" tick={{ fontSize: 11 }} />
        <YAxis dataKey="name" type="category" tick={{ fontSize: 11 }} width={140} />
        <Tooltip cursor={{ fill: "rgba(15,76,129,0.06)" }} />
        <Bar dataKey="value" fill={color} radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}

function PieBlock({ data }) {
  if (!data?.length) return <EmptyChart />;
  return (
    <ResponsiveContainer width="100%" height="100%">
      <PieChart>
        <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} innerRadius={45} paddingAngle={2}>
          {data.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip />
        <Legend wrapperStyle={{ fontSize: 11 }} />
      </PieChart>
    </ResponsiveContainer>
  );
}

function EmptyChart() {
  return (
    <div className="h-full grid place-items-center text-sm text-muted-foreground">
      Belum ada data
    </div>
  );
}

export default function Dashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAnalytics()
      .then(setData)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="py-32 text-center" data-testid="dashboard-loading">
        <Loader2 className="animate-spin mx-auto text-primary" size={32} />
        <div className="mt-4 text-muted-foreground">Memuat data dashboard…</div>
      </div>
    );
  }

  if (!data) return <div className="py-32 text-center text-muted-foreground">Gagal memuat data.</div>;

  return (
    <div className="py-12 sm:py-16" data-testid="dashboard-page">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-xs uppercase tracking-[0.2em] text-secondary font-semibold">
          Dashboard publik
        </div>
        <h1 className="font-display font-bold text-3xl sm:text-4xl lg:text-5xl mt-2 tracking-tight text-balance">
          Hasil Survei SURAI-NTT
        </h1>
        <p className="text-muted-foreground mt-3 max-w-2xl">
          Visualisasi agregat dari respons masyarakat umum dan UMKM di Provinsi NTT. Data
          diperbarui secara langsung mengikuti respons yang masuk.
        </p>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-8">
          <StatCard icon={BarChart3} label="Total Respons" value={data.totals.total} accent="bg-primary/10 text-primary" testid="stat-total" />
          <StatCard icon={Users} label="Responden Masyarakat Umum" value={data.totals.umum} accent="bg-primary/10 text-primary" testid="stat-umum" />
          <StatCard icon={Building2} label="Responden UMKM" value={data.totals.umkm} accent="bg-secondary/10 text-secondary" testid="stat-umkm" />
        </div>

        <Tabs defaultValue="umum" className="mt-10" data-testid="dashboard-tabs">
          <TabsList>
            <TabsTrigger value="umum" data-testid="tab-umum">Masyarakat Umum</TabsTrigger>
            <TabsTrigger value="umkm" data-testid="tab-umkm">UMKM & Industri</TabsTrigger>
          </TabsList>

          <TabsContent value="umum" className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-5">
            <ChartCard title="Pemahaman tentang AI (Skala 1–5)" testid="chart-pemahaman">
              <BarBlock data={data.umum.pemahaman_ai} color="#0F4C81" />
            </ChartCard>
            <ChartCard title="Tingkat Ketergantungan terhadap AI (Skala 1–10)" testid="chart-ketergantungan">
              <BarBlock data={data.umum.ketergantungan} color="#C84B31" />
            </ChartCard>
            <ChartCard title="Tools AI yang Pernah Digunakan" testid="chart-tools">
              <BarBlock data={data.umum.tools_digunakan} color="#0F4C81" />
            </ChartCard>
            <ChartCard title="Frekuensi Penggunaan Tools AI" testid="chart-frekuensi-tools">
              <PieBlock data={data.umum.frekuensi_tools} />
            </ChartCard>
            <ChartCard title="Frekuensi AI dalam Kehidupan Sehari-hari" testid="chart-frekuensi-harian">
              <PieBlock data={data.umum.frekuensi_harian} />
            </ChartCard>
            <ChartCard title="Tujuan Utama Menggunakan AI" testid="chart-tujuan">
              <BarBlock data={data.umum.tujuan_ai} color="#2E86AB" />
            </ChartCard>
            <ChartCard title="Topik Literasi AI Prioritas" subtitle="Dasar rekomendasi kurikulum" testid="chart-topik">
              <BarBlock data={data.umum.topik_prioritas} color="#C84B31" />
            </ChartCard>
            <ChartCard title="Hambatan Belajar AI" testid="chart-hambatan">
              <BarBlock data={data.umum.hambatan} color="#F18F01" />
            </ChartCard>
            <ChartCard title="Minat Ikut Pelatihan AI UPTD (1–5)" testid="chart-minat">
              <BarBlock data={data.umum.minat_pelatihan} color="#5B8A72" />
            </ChartCard>
            <ChartCard title="Format Pelatihan Disukai" testid="chart-format">
              <PieBlock data={data.umum.format_pelatihan} />
            </ChartCard>
            <ChartCard title="Waktu Pelatihan yang Sesuai" testid="chart-waktu">
              <PieBlock data={data.umum.waktu_pelatihan} />
            </ChartCard>
            <ChartCard title="Pekerjaan / Status Responden" testid="chart-pekerjaan">
              <BarBlock data={data.umum.pekerjaan} color="#8E44AD" />
            </ChartCard>
            <ChartCard title="Distribusi Usia" testid="chart-usia">
              <BarBlock data={data.umum.usia} color="#5B8A72" />
            </ChartCard>
            <ChartCard title="Pendidikan Terakhir" testid="chart-pendidikan">
              <BarBlock data={data.umum.pendidikan} color="#0F4C81" />
            </ChartCard>
            <ChartCard title="Sebaran Kabupaten/Kota" testid="chart-kabupaten">
              <BarBlock data={data.umum.kabupaten} color="#2E86AB" />
            </ChartCard>
            <ChartCard title="Pernah Ikut Pelatihan UPTD?" testid="chart-pernah-pelatihan">
              <PieBlock data={data.umum.pernah_pelatihan} />
            </ChartCard>
          </TabsContent>

          <TabsContent value="umkm" className="mt-6 grid grid-cols-1 lg:grid-cols-2 gap-5">
            <ChartCard title="Sektor Usaha" testid="chart-sektor">
              <BarBlock data={data.umkm.sektor} color="#C84B31" />
            </ChartCard>
            <ChartCard title="Skala Usaha" testid="chart-skala">
              <PieBlock data={data.umkm.skala_usaha} />
            </ChartCard>
            <ChartCard title="Adopsi AI di UMKM" testid="chart-adopsi-ai">
              <PieBlock data={data.umkm.pernah_pakai_ai} />
            </ChartCard>
            <ChartCard title="Frekuensi Penggunaan AI di Usaha" testid="chart-frek-ai-usaha">
              <PieBlock data={data.umkm.frekuensi_ai_usaha} />
            </ChartCard>
            <ChartCard title="Ketergantungan Usaha terhadap AI (1–10)" testid="chart-ketergantungan-umkm">
              <BarBlock data={data.umkm.ketergantungan_usaha} color="#C84B31" />
            </ChartCard>
            <ChartCard title="Tools Digital yang Digunakan" testid="chart-tools-digital">
              <BarBlock data={data.umkm.tools_digital} color="#2E86AB" />
            </ChartCard>
            <ChartCard title="Topik Pelatihan AI Dibutuhkan" testid="chart-topik-umkm">
              <BarBlock data={data.umkm.topik_pelatihan_umkm} color="#0F4C81" />
            </ChartCard>
            <ChartCard title="Aspek Bisnis yang Ingin Dibantu AI" testid="chart-aspek">
              <BarBlock data={data.umkm.aspek_bantuan} color="#F18F01" />
            </ChartCard>
            <ChartCard title="Hambatan Adopsi AI" testid="chart-hambatan-umkm">
              <BarBlock data={data.umkm.hambatan_umkm} color="#5B8A72" />
            </ChartCard>
            <ChartCard title="Minat Ikut Pelatihan Gratis (1–5)" testid="chart-minat-umkm">
              <BarBlock data={data.umkm.minat_pelatihan_umkm} color="#8E44AD" />
            </ChartCard>
            <ChartCard title="Format Pelatihan Disukai" testid="chart-format-umkm">
              <PieBlock data={data.umkm.format_pelatihan_umkm} />
            </ChartCard>
            <ChartCard title="Sudah Pakai Teknologi Digital?" testid="chart-digital">
              <PieBlock data={data.umkm.sudah_digital} />
            </ChartCard>
            <ChartCard title="Sebaran Kabupaten/Kota UMKM" testid="chart-kabupaten-umkm">
              <BarBlock data={data.umkm.kabupaten} color="#2E86AB" />
            </ChartCard>
            <ChartCard title="Lama Usaha Berjalan" testid="chart-lama">
              <PieBlock data={data.umkm.lama_usaha} />
            </ChartCard>
          </TabsContent>
        </Tabs>

        <div className="mt-12 p-6 bg-primary/5 border border-primary/15 rounded-xl flex items-start gap-4" data-testid="dashboard-note">
          <TrendingUp className="text-primary mt-0.5" />
          <div className="text-sm text-foreground/80 leading-relaxed">
            <strong>Catatan:</strong> Data agregat di atas dipakai sebagai dasar penyusunan
            dokumen rekomendasi program pelatihan AI di UPTD Latihan Kerja Provinsi NTT.
            Semakin banyak responden, semakin akurat rekomendasi yang dapat dihasilkan.
          </div>
        </div>

        <Recommendations />
      </div>
    </div>
  );
}
