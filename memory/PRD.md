# SURAI-NTT — Product Requirements Document

## Problem Statement (verbatim)
"Lanjutkan project SURAI NTT dari repo GitHub ini: https://github.com/subhanaristiadi/surai-ntt/tree/main.
Fokusnya adalah buat akses login untuk admin, namun form survei dan dashboard bisa diakses umum."

Original project: "Buatkan saya web app untuk survei literasi penggunaan AI masyarakat NTT (SURAI-NTT)"
Sumber: Rancangan Aktualisasi Latsar CPNS — Subhan Aristiadi Rachman, S.T.P., Instruktur UPTD Latihan Kerja Provinsi NTT.

## User Choices (this iteration)
- Lanjutkan dari repo GitHub (cloned ke /app)
- Autentikasi admin: **Emergent-managed Google Social Login**
- Admin email default: `admin@surai-ntt.id` (env `ADMIN_EMAILS`)
- Halaman admin: CRUD pertanyaan + lihat/hapus respons + export CSV
- Form survei & dashboard: tetap publik dengan statistik agregat

## User Personas
1. **Masyarakat Umum NTT** — pelajar, mahasiswa, ASN, karyawan, IRT, petani/nelayan
2. **Pelaku UMKM/Industri NTT** — kuliner, fashion/tenun, pariwisata, pertanian
3. **Pimpinan UPTD & Stakeholder** — Dinas Nakertrans, BPSDMD (akses dashboard publik)
4. **Admin SURAI-NTT** — instruktur/pengelola, login via Google untuk kelola survei

## Core Requirements (static)
- Form survei multi-step (umum 5 step, UMKM 6 step), validasi, semua input type
- Dashboard publik dengan Pie/Bar charts (Recharts), tabs Umum/UMKM, recommendations
- Admin auth-gated: CRUD pertanyaan, kelola responden, export CSV, policy brief PDF
- Login admin via Emergent Google OAuth (cookie session_token httpOnly secure samesite=none)
- Mobile responsive, data-testid pada semua interaksi

## Architecture
- **Backend**: FastAPI + MongoDB (motor async). Auth via Emergent OAuth (`/api/auth/session`, `/api/auth/me`, `/api/auth/logout`). `require_admin` dependency on admin routes. ADMIN_EMAILS env allowlist controls role assignment.
- **Frontend**: React 19 + React Router + Shadcn UI + Recharts + Tailwind. `AuthContext` + `ProtectedRoute` gate `/admin`. AuthCallback exchanges `session_id` URL fragment → backend cookie. Fonts: Outfit + IBM Plex Sans. Palet: #0F4C81 Gov Blue + #C84B31 Terracotta.
- **Public routes**: `/`, `/survei/:type`, `/terima-kasih`, `/dashboard`, `/tentang`, `/login`, `/auth/callback`
- **Admin routes**: `/admin` (protected)

## What's been implemented
### 2026-02 — Iteration 1 (original commit, before this session)
- Backend: 28 default questions, all CRUD, analytics, recommendations, policy-brief PDF
- Frontend: Landing, multi-step Survey, Dashboard, AdminPanel, About, ThankYou
- All public, no auth

### 2026-06 — Iteration 2 (this session)
- ✅ Cloned repo from GitHub to /app
- ✅ Backend auth: `/api/auth/session` (Emergent OAuth exchange), `/api/auth/me`, `/api/auth/logout`
- ✅ `require_admin` dependency guards POST/PUT/DELETE /questions, POST /questions/reseed, GET/DELETE /responses, GET /responses/export
- ✅ ADMIN_EMAILS env-driven allowlist with role=admin auto-assignment
- ✅ Frontend AuthContext + ProtectedRoute + AuthCallback + Login page
- ✅ Navbar shows login/logout state + admin link only for admins
- ✅ AdminPanel header shows current admin email + Keluar button
- ✅ Testing subagent: 100% backend (19/19) + 100% frontend (6/6)
- ✅ Public routes (Landing, Survey, Dashboard, About) remain unauthenticated

## Prioritized Backlog
### P1
- Real Google account allowlist (replace placeholder admin@surai-ntt.id with actual emails)
- Silence 401 console noise from /auth/me on public pages (minor UX polish)
- Bulk delete responses, search/filter in admin responses table

### P2
- Dashboard filters by kabupaten + date range
- Split server.py into routers (auth/survey/analytics/pdf)
- Tightening CORS to specific origins for production

### P3
- Distribusi link survei via QR code
- Halaman publik "Lihat Saran/Komentar" (kurasi)
- Mode offline-first untuk daerah dengan internet terbatas
