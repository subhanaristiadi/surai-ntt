"""Default survey questions for SURAI-NTT (seeded on startup if collection empty)."""

NTT_KABUPATEN = [
    "Kota Kupang", "Kabupaten Kupang", "Kabupaten Belu", "Kabupaten Malaka",
    "Kabupaten Timor Tengah Utara", "Kabupaten Timor Tengah Selatan",
    "Kabupaten Sabu Raijua", "Kabupaten Rote Ndao", "Kabupaten Alor",
    "Kabupaten Lembata", "Kabupaten Flores Timur", "Kabupaten Sikka",
    "Kabupaten Ende", "Kabupaten Nagekeo", "Kabupaten Ngada",
    "Kabupaten Manggarai Timur", "Kabupaten Manggarai",
    "Kabupaten Manggarai Barat", "Kabupaten Sumba Timur",
    "Kabupaten Sumba Tengah", "Kabupaten Sumba Barat",
    "Kabupaten Sumba Barat Daya",
]

DEFAULT_QUESTIONS_UMUM = [
    # Step 1 — Demografi
    {"step": 1, "step_label": "Demografi", "order": 1, "key": "nama", "label": "Nama (opsional)", "input_type": "text", "required": False, "options": []},
    {"step": 1, "step_label": "Demografi", "order": 2, "key": "usia", "label": "Kelompok usia Anda", "input_type": "radio", "required": True,
     "options": ["< 17 tahun", "17–25 tahun", "26–35 tahun", "36–45 tahun", "46–55 tahun", "> 55 tahun"]},
    {"step": 1, "step_label": "Demografi", "order": 3, "key": "jenis_kelamin", "label": "Jenis kelamin", "input_type": "radio", "required": True,
     "options": ["Laki-laki", "Perempuan"]},
    {"step": 1, "step_label": "Demografi", "order": 4, "key": "kabupaten", "label": "Kabupaten/Kota domisili di NTT", "input_type": "select", "required": True,
     "options": NTT_KABUPATEN},
    {"step": 1, "step_label": "Demografi", "order": 5, "key": "pendidikan", "label": "Pendidikan terakhir", "input_type": "select", "required": True,
     "options": ["SD/Sederajat", "SMP/Sederajat", "SMA/SMK/Sederajat", "Diploma (D1–D3)", "Sarjana (S1/D4)", "Pascasarjana (S2/S3)"]},
    {"step": 1, "step_label": "Demografi", "order": 6, "key": "profesi", "label": "Profesi/pekerjaan utama", "input_type": "select", "required": True,
     "options": ["Pelajar", "Mahasiswa", "ASN/PNS", "Karyawan Swasta", "Wirausaha/UMKM", "Ibu Rumah Tangga", "Petani/Nelayan", "Guru/Dosen", "Belum bekerja", "Lainnya"]},

    # Step 2 — Kesadaran AI
    {"step": 2, "step_label": "Kesadaran & Penggunaan AI", "order": 1, "key": "pernah_dengar_ai", "label": "Apakah Anda pernah mendengar tentang Kecerdasan Buatan (AI)?", "input_type": "radio", "required": True,
     "options": ["Ya, paham dengan baik", "Ya, sekilas saja", "Tidak pernah"]},
    {"step": 2, "step_label": "Kesadaran & Penggunaan AI", "order": 2, "key": "tools_digunakan", "label": "Tools AI yang pernah Anda gunakan (boleh pilih lebih dari satu)", "input_type": "checkbox", "required": False,
     "options": ["ChatGPT", "Google Gemini", "Microsoft Copilot", "Claude", "Meta AI", "Midjourney / DALL·E", "Belum pernah menggunakan"]},
    {"step": 2, "step_label": "Kesadaran & Penggunaan AI", "order": 3, "key": "frekuensi", "label": "Seberapa sering Anda menggunakan AI?", "input_type": "radio", "required": True,
     "options": ["Setiap hari", "Beberapa kali seminggu", "Beberapa kali sebulan", "Jarang", "Belum pernah"]},
    {"step": 2, "step_label": "Kesadaran & Penggunaan AI", "order": 4, "key": "persepsi_manfaat", "label": "Menurut Anda, apakah AI akan membantu karier/pekerjaan Anda?", "input_type": "radio", "required": True,
     "options": ["Sangat membantu", "Cukup membantu", "Netral", "Kurang membantu", "Tidak membantu"]},

    # Step 3 — Minat & Hambatan
    {"step": 3, "step_label": "Minat Belajar & Hambatan", "order": 1, "key": "minat_belajar", "label": "Apakah Anda tertarik mempelajari AI lebih lanjut?", "input_type": "radio", "required": True,
     "options": ["Sangat tertarik", "Tertarik", "Ragu-ragu", "Tidak tertarik"]},
    {"step": 3, "step_label": "Minat Belajar & Hambatan", "order": 2, "key": "topik_prioritas", "label": "Topik AI yang paling ingin Anda pelajari (boleh pilih lebih dari satu)", "input_type": "checkbox", "required": True,
     "options": ["AI Dasar untuk Pemula", "Prompt Engineering", "AI untuk UMKM & Bisnis", "AI untuk Pendidikan", "Etika & Keamanan AI", "AI untuk Konten Kreatif", "Data Analytics dengan AI", "AI untuk Pertanian/Perikanan"]},
    {"step": 3, "step_label": "Minat Belajar & Hambatan", "order": 3, "key": "hambatan", "label": "Hambatan utama Anda dalam belajar AI (boleh pilih lebih dari satu)", "input_type": "checkbox", "required": True,
     "options": ["Akses internet terbatas", "Biaya pelatihan", "Kurang pengetahuan dasar", "Kendala bahasa (banyak konten berbahasa Inggris)", "Tidak punya waktu", "Tidak punya perangkat memadai", "Tidak tahu harus mulai dari mana"]},
    {"step": 3, "step_label": "Minat Belajar & Hambatan", "order": 4, "key": "metode_belajar", "label": "Metode pelatihan yang Anda sukai", "input_type": "radio", "required": True,
     "options": ["Tatap muka langsung", "Online live (Zoom/GMeet)", "Video on-demand", "Hybrid (campuran)"]},
    {"step": 3, "step_label": "Minat Belajar & Hambatan", "order": 5, "key": "saran", "label": "Saran/harapan Anda untuk program pelatihan AI di NTT (opsional)", "input_type": "textarea", "required": False, "options": []},
]

DEFAULT_QUESTIONS_UMKM = [
    # Step 1 — Data Usaha
    {"step": 1, "step_label": "Data Usaha", "order": 1, "key": "nama_usaha", "label": "Nama usaha", "input_type": "text", "required": True, "options": []},
    {"step": 1, "step_label": "Data Usaha", "order": 2, "key": "sektor", "label": "Sektor usaha", "input_type": "select", "required": True,
     "options": ["Kuliner/F&B", "Fashion & Tenun", "Pertanian", "Perikanan & Kelautan", "Kerajinan Tangan", "Jasa", "Pariwisata", "Perdagangan/Retail", "Teknologi", "Lainnya"]},
    {"step": 1, "step_label": "Data Usaha", "order": 3, "key": "kabupaten", "label": "Lokasi usaha (Kabupaten/Kota di NTT)", "input_type": "select", "required": True, "options": NTT_KABUPATEN},
    {"step": 1, "step_label": "Data Usaha", "order": 4, "key": "lama_usaha", "label": "Lama usaha berjalan", "input_type": "radio", "required": True,
     "options": ["< 1 tahun", "1–3 tahun", "3–5 tahun", "> 5 tahun"]},
    {"step": 1, "step_label": "Data Usaha", "order": 5, "key": "jumlah_karyawan", "label": "Jumlah karyawan", "input_type": "radio", "required": True,
     "options": ["Hanya saya sendiri", "2–5 orang", "6–10 orang", "11–50 orang", "> 50 orang"]},
    {"step": 1, "step_label": "Data Usaha", "order": 6, "key": "sudah_online", "label": "Apakah usaha Anda sudah hadir secara online?", "input_type": "radio", "required": True,
     "options": ["Ya, marketplace & medsos", "Hanya medsos", "Hanya marketplace", "Belum sama sekali"]},

    # Step 2 — Kebutuhan AI
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 1, "key": "sudah_pakai_ai", "label": "Apakah usaha Anda sudah memanfaatkan AI?", "input_type": "radio", "required": True,
     "options": ["Ya, rutin", "Ya, kadang-kadang", "Pernah coba", "Belum pernah"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 2, "key": "tools_bisnis", "label": "AI yang sudah digunakan untuk bisnis (boleh pilih lebih dari satu)", "input_type": "checkbox", "required": False,
     "options": ["ChatGPT", "Google Gemini", "Canva AI / Magic Studio", "Meta AI (WA/IG)", "Midjourney/DALL·E", "Belum ada"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 3, "key": "aspek_bantuan", "label": "Aspek bisnis yang ingin Anda bantu dengan AI", "input_type": "checkbox", "required": True,
     "options": ["Pemasaran & promosi", "Pembuatan konten medsos", "Analisis pelanggan", "Customer service / chatbot", "Akuntansi & laporan", "Operasional & inventaris", "Riset pasar", "Desain produk"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 4, "key": "hambatan_umkm", "label": "Hambatan adopsi AI di usaha Anda", "input_type": "checkbox", "required": True,
     "options": ["Kurang SDM yang paham", "Biaya implementasi", "Kurang pengetahuan", "Infrastruktur internet", "Kendala bahasa", "Tidak yakin manfaatnya"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 5, "key": "topik_pelatihan_umkm", "label": "Topik pelatihan AI yang paling dibutuhkan", "input_type": "checkbox", "required": True,
     "options": ["AI untuk Marketing & Copywriting", "AI untuk Desain Konten Visual", "Chatbot & Customer Service AI", "AI untuk Analisis Penjualan", "AI untuk Akuntansi & Keuangan", "Prompt Engineering Praktis"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 6, "key": "anggaran", "label": "Kesediaan investasi untuk pelatihan AI", "input_type": "radio", "required": True,
     "options": ["Hanya jika gratis", "< Rp 100.000", "Rp 100.000 – Rp 500.000", "Rp 500.000 – Rp 1.000.000", "> Rp 1.000.000"]},
    {"step": 2, "step_label": "Kebutuhan AI Bisnis", "order": 7, "key": "saran_umkm", "label": "Saran/harapan untuk program pelatihan AI UMKM NTT (opsional)", "input_type": "textarea", "required": False, "options": []},
]
