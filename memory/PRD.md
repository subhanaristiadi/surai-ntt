# SURAI-NTT — Product Requirements Document

## Problem Statement (verbatim)
"Buatkan saya web app untuk survei literasi penggunaan AI masyarakat NTT (SURAI-NTT) sesuai dengan rancangan aktualisasi latsar terlampir"

Sumber: Rancangan Aktualisasi Latsar CPNS — Subhan Aristiadi Rachman, S.T.P., Instruktur UPTD Latihan Kerja Provinsi NTT.

## User Choices (dari ask_human)
- Fitur: Form survei (umum + UMKM) + Dashboard analitik visual + Admin panel (CRUD pertanyaan, lihat responden, export CSV)
- Autentikasi: **Tanpa login** (dashboard & admin publik)
- AI/LLM: Tidak digunakan
- Warna: Default (palet NTT — Government Blue + Terracotta Tenun Ikat)
- Bahasa: Bahasa Indonesia penuh

## User Personas
1. **Masyarakat Umum NTT** — pelajar, mahasiswa, ASN, karyawan, IRT, petani/nelayan. Mengisi survei via web di 22 kabupaten/kota NTT.
2. **Pelaku UMKM/Industri NTT** — kuliner, fashion/tenun, pariwisata, pertanian, perikanan, jasa. Mengisi survei UMKM.
3. **Pimpinan UPTD & Stakeholder** — Dinas Nakertrans, BPSDMD, instruktur. Mengakses dashboard publik & admin untuk insight.

## Core Requirements (static)
- Form survei multi-step (3 step untuk umum, 2 step untuk UMKM) dengan validasi field wajib
- Dashboard publik dengan visualisasi Pie + Bar chart (Recharts), tabs Umum/UMKM
- Admin CRUD pertanyaan (tambah/edit/hapus/reset default), kelola responden (lihat/hapus), export CSV per jenis survei
- Mobile responsive, semua interaksi ber-data-testid

## Architecture
- **Backend**: FastAPI + MongoDB (motor async). Auto-seed 28 pertanyaan default saat startup jika kosong. Endpoints: `/api/questions`, `/api/responses`, `/api/responses/export`, `/api/analytics`, `/api/questions/reseed`.
- **Frontend**: React 19 + React Router + TanStack Query + Shadcn UI + Recharts + Tailwind. Fonts: Outfit (heading) + IBM Plex Sans (body). Palet: #0F4C81 (Gov Blue), #C84B31 (Terracotta), background #FAFAFA.
- **Routes**: `/`, `/survei/:type` (umum|umkm), `/terima-kasih`, `/dashboard`, `/admin`, `/tentang`

## What's been implemented (2026-02 — Iteration 1)
- ✅ Backend lengkap dengan 28 pertanyaan default (15 umum + 13 UMKM) yang ter-seed otomatis
- ✅ Landing page dengan hero NTT, why-section, dual-CTA card pilihan survei
- ✅ Form survei multi-step dengan progress bar, validasi, semua tipe input (text/textarea/radio/checkbox/select/number)
- ✅ Dashboard analitik 22 chart (Pie + Bar) + tabs Umum/UMKM + stat cards
- ✅ Admin panel: CRUD pertanyaan via dialog, daftar responden + detail view, export CSV per jenis
- ✅ Halaman terima kasih + halaman tentang
- ✅ Navbar dengan mobile toggle, footer institusional, ikat-divider sebagai aksen NTT
- ✅ Testing subagent: 100% backend & frontend lulus

## Prioritized Backlog
### P1
- Distribusi link survei via QR code untuk akses offline UMKM
- Filter dashboard by kabupaten/kota & rentang waktu
- Login admin sederhana (jika nanti perlu proteksi)

### P2
- Indeks MongoDB untuk skala produksi (responses, questions)
- CSV sanitization (escape leading `=`, `+`, `-`, `@`)
- Export PDF laporan analisis ringkas
- Halaman policy brief & rekomendasi otomatis

### P3
- Halaman publik "Lihat Saran/Komentar" (kurasi)
- Mode offline-first untuk daerah dengan internet terbatas
- Migrasi FastAPI on_event → lifespan handler
