from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import io
import csv
import logging
import uuid
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, timezone

from seed_data import DEFAULT_QUESTIONS_UMUM, DEFAULT_QUESTIONS_UMKM

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

app = FastAPI(title="SURAI-NTT API")
api_router = APIRouter(prefix="/api")


# ------------------------ MODELS ------------------------
SurveyType = Literal["umum", "umkm"]
InputType = Literal["text", "textarea", "radio", "checkbox", "select", "number"]


class Question(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    survey_type: SurveyType
    step: int
    step_label: str
    order: int
    key: str
    label: str
    input_type: InputType
    required: bool = True
    options: List[str] = Field(default_factory=list)


class QuestionCreate(BaseModel):
    survey_type: SurveyType
    step: int
    step_label: str
    order: int = 0
    key: str
    label: str
    input_type: InputType
    required: bool = True
    options: List[str] = Field(default_factory=list)


class QuestionUpdate(BaseModel):
    step: Optional[int] = None
    step_label: Optional[str] = None
    order: Optional[int] = None
    key: Optional[str] = None
    label: Optional[str] = None
    input_type: Optional[InputType] = None
    required: Optional[bool] = None
    options: Optional[List[str]] = None


class SurveyResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    survey_type: SurveyType
    answers: Dict[str, Any]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SurveyResponseCreate(BaseModel):
    survey_type: SurveyType
    answers: Dict[str, Any]


# ------------------------ HELPERS ------------------------
def _strip_id(doc: dict) -> dict:
    doc.pop("_id", None)
    return doc


async def _seed_questions_if_empty():
    count = await db.questions.count_documents({})
    if count > 0:
        return
    docs = []
    for q in DEFAULT_QUESTIONS_UMUM:
        docs.append(Question(survey_type="umum", **q).model_dump())
    for q in DEFAULT_QUESTIONS_UMKM:
        docs.append(Question(survey_type="umkm", **q).model_dump())
    if docs:
        await db.questions.insert_many(docs)
        logger.info("Seeded %d default questions", len(docs))


# ------------------------ ROUTES ------------------------
@api_router.get("/")
async def root():
    return {"message": "SURAI-NTT API aktif", "version": "1.0.0"}


# ---- Questions ----
@api_router.get("/questions", response_model=List[Question])
async def list_questions(survey_type: Optional[SurveyType] = None):
    query = {"survey_type": survey_type} if survey_type else {}
    cursor = db.questions.find(query, {"_id": 0}).sort([("step", 1), ("order", 1)])
    items = await cursor.to_list(length=500)
    return items


@api_router.post("/questions", response_model=Question)
async def create_question(payload: QuestionCreate):
    q = Question(**payload.model_dump())
    await db.questions.insert_one(q.model_dump())
    return q


@api_router.put("/questions/{question_id}", response_model=Question)
async def update_question(question_id: str, payload: QuestionUpdate):
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(400, "Tidak ada field yang diubah")
    result = await db.questions.update_one({"id": question_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(404, "Pertanyaan tidak ditemukan")
    doc = await db.questions.find_one({"id": question_id}, {"_id": 0})
    return doc


@api_router.delete("/questions/{question_id}")
async def delete_question(question_id: str):
    result = await db.questions.delete_one({"id": question_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Pertanyaan tidak ditemukan")
    return {"success": True}


@api_router.post("/questions/reseed")
async def reseed_questions():
    """Hapus semua pertanyaan dan seed ulang dari default."""
    await db.questions.delete_many({})
    await _seed_questions_if_empty()
    total = await db.questions.count_documents({})
    return {"success": True, "total": total}


# ---- Responses ----
@api_router.post("/responses", response_model=SurveyResponse)
async def submit_response(payload: SurveyResponseCreate):
    resp = SurveyResponse(**payload.model_dump())
    doc = resp.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.responses.insert_one(doc)
    return resp


@api_router.get("/responses")
async def list_responses(survey_type: Optional[SurveyType] = None, limit: int = Query(500, le=2000)):
    query = {"survey_type": survey_type} if survey_type else {}
    cursor = db.responses.find(query, {"_id": 0}).sort("created_at", -1).limit(limit)
    items = await cursor.to_list(length=limit)
    return items


@api_router.delete("/responses/{response_id}")
async def delete_response(response_id: str):
    result = await db.responses.delete_one({"id": response_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Respons tidak ditemukan")
    return {"success": True}


@api_router.get("/responses/export")
async def export_csv(survey_type: SurveyType):
    """Export survey responses as CSV."""
    questions = await db.questions.find(
        {"survey_type": survey_type}, {"_id": 0}
    ).sort([("step", 1), ("order", 1)]).to_list(length=500)
    keys = [q["key"] for q in questions]
    labels = {q["key"]: q["label"] for q in questions}

    responses = await db.responses.find(
        {"survey_type": survey_type}, {"_id": 0}
    ).sort("created_at", 1).to_list(length=5000)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    header = ["ID Respons", "Waktu Submit"] + [labels[k] for k in keys]
    writer.writerow(header)
    for r in responses:
        row = [r.get("id", ""), r.get("created_at", "")]
        ans = r.get("answers", {})
        for k in keys:
            v = ans.get(k, "")
            if isinstance(v, list):
                v = "; ".join(str(x) for x in v)
            row.append(v)
        writer.writerow(row)

    buffer.seek(0)
    filename = f"surai-ntt-{survey_type}-{datetime.now().strftime('%Y%m%d-%H%M%S')}.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---- Analytics ----
def _count_field(responses: List[dict], key: str) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for r in responses:
        v = r.get("answers", {}).get(key)
        if v is None or v == "":
            continue
        if isinstance(v, list):
            for item in v:
                counts[item] = counts.get(item, 0) + 1
        else:
            counts[str(v)] = counts.get(str(v), 0) + 1
    return counts


# Mapping topik survei → modul pelatihan terstruktur
MODULE_CATALOG = {
    "AI Dasar untuk Pemula": {
        "durasi": "16 JP (2 hari)", "target": "Pemula, semua kalangan", "level": "Pemula",
        "format": "Tatap muka / Hybrid", "deliverable": "Sertifikat dasar literasi AI",
        "kurikulum": ["Konsep & sejarah AI", "Demo ChatGPT/Gemini/Copilot", "Etika penggunaan AI", "Studi kasus harian"]},
    "Prompt Engineering": {
        "durasi": "24 JP (3 hari)", "target": "Pengguna AI menengah", "level": "Menengah",
        "format": "Hybrid", "deliverable": "Portofolio 10+ prompt produktif",
        "kurikulum": ["Anatomi prompt", "Few-shot & chain-of-thought", "Prompt untuk konten, riset, kode", "Evaluasi output"]},
    "AI untuk UMKM & Bisnis": {
        "durasi": "32 JP (4 hari)", "target": "Pelaku UMKM NTT", "level": "Praktis",
        "format": "Tatap muka di sentra UMKM", "deliverable": "Aksi nyata: konten medsos, chatbot WA",
        "kurikulum": ["AI untuk marketing", "Canva AI & konten visual", "Chatbot WhatsApp/Meta AI", "Analisis penjualan sederhana"]},
    "AI untuk Marketing & Copywriting": {
        "durasi": "16 JP (2 hari)", "target": "Pemasar UMKM, content creator", "level": "Praktis",
        "format": "Tatap muka", "deliverable": "30 hari kalender konten",
        "kurikulum": ["Copywriting AI", "Hashtag & SEO dasar", "A/B testing caption", "Storytelling produk lokal"]},
    "AI untuk Desain Konten Visual": {
        "durasi": "16 JP (2 hari)", "target": "UMKM, content creator", "level": "Praktis",
        "format": "Tatap muka", "deliverable": "10 desain feed + 5 video pendek",
        "kurikulum": ["Canva Magic Studio", "Midjourney/DALL·E dasar", "Branding visual NTT", "Konsistensi feed"]},
    "Chatbot & Customer Service AI": {
        "durasi": "20 JP (2.5 hari)", "target": "UMKM dengan layanan pelanggan", "level": "Menengah",
        "format": "Hybrid", "deliverable": "1 chatbot WA aktif",
        "kurikulum": ["Meta AI for Business", "Template balasan otomatis", "FAQ pintar", "Eskalasi ke manusia"]},
    "AI untuk Analisis Penjualan": {
        "durasi": "16 JP (2 hari)", "target": "Pemilik UMKM", "level": "Menengah",
        "format": "Hybrid", "deliverable": "Dashboard penjualan sederhana",
        "kurikulum": ["Spreadsheet + AI", "Pola pembelian", "Forecasting dasar", "Rekomendasi stok"]},
    "AI untuk Akuntansi & Keuangan": {
        "durasi": "20 JP", "target": "UMKM, bendahara", "level": "Menengah",
        "format": "Tatap muka", "deliverable": "Pembukuan otomatis 1 bulan",
        "kurikulum": ["Pencatatan AI-assisted", "Laporan laba-rugi", "Cash flow", "Pajak UMKM dasar"]},
    "AI untuk Pendidikan": {
        "durasi": "24 JP (3 hari)", "target": "Guru, dosen, instruktur", "level": "Menengah",
        "format": "Hybrid", "deliverable": "RPP & soal AI-assisted",
        "kurikulum": ["Lesson plan generator", "Soal HOTS otomatis", "Plagiarisme & integritas", "AI dalam asesmen"]},
    "Etika & Keamanan AI": {
        "durasi": "8 JP (1 hari)", "target": "Semua kalangan", "level": "Pemula",
        "format": "Tatap muka / Webinar", "deliverable": "Pemahaman tata kelola AI",
        "kurikulum": ["Bias & halusinasi", "Privasi data", "Hak cipta konten AI", "UU PDP"]},
    "AI untuk Konten Kreatif": {
        "durasi": "20 JP", "target": "Content creator, seniman", "level": "Praktis",
        "format": "Tatap muka", "deliverable": "1 portofolio konten kreatif",
        "kurikulum": ["Image generation", "Video AI", "Musik AI", "Storyboard otomatis"]},
    "Data Analytics dengan AI": {
        "durasi": "32 JP (4 hari)", "target": "ASN, analis", "level": "Lanjutan",
        "format": "Tatap muka", "deliverable": "1 mini-dashboard data",
        "kurikulum": ["Excel + AI", "Code interpreter", "Visualisasi", "Insight otomatis"]},
    "AI untuk Pertanian/Perikanan": {
        "durasi": "24 JP", "target": "Petani, nelayan, penyuluh NTT", "level": "Praktis",
        "format": "Tatap muka di sentra", "deliverable": "Aksi: cek cuaca + rekomendasi tanam",
        "kurikulum": ["AI prakiraan cuaca", "Identifikasi hama via foto", "Harga pasar real-time", "Pencatatan hasil panen"]},
    "Prompt Engineering Praktis": {
        "durasi": "16 JP", "target": "UMKM, profesional", "level": "Praktis",
        "format": "Tatap muka", "deliverable": "Library prompt bisnis",
        "kurikulum": ["Prompt untuk caption", "Prompt riset pelanggan", "Prompt operasional", "Prompt evaluasi"]},
}


@api_router.get("/recommendations")
async def get_recommendations():
    """Generate rekomendasi program pelatihan AI berbasis statistik agregat survei."""
    umum = await db.responses.find({"survey_type": "umum"}, {"_id": 0}).to_list(length=10000)
    umkm = await db.responses.find({"survey_type": "umkm"}, {"_id": 0}).to_list(length=10000)
    total = len(umum) + len(umkm)

    topics_umum = _count_field(umum, "topik_prioritas")
    topics_umkm = _count_field(umkm, "topik_pelatihan_umkm")
    hambatan_umum = _count_field(umum, "hambatan")
    hambatan_umkm = _count_field(umkm, "hambatan_umkm")
    metode = _count_field(umum, "metode_belajar")
    anggaran = _count_field(umkm, "anggaran")
    profesi = _count_field(umum, "profesi")

    # Gabungkan topik dengan bobot (umum 1x, umkm 1.2x untuk prioritaskan kebutuhan bisnis)
    combined: Dict[str, float] = {}
    for k, v in topics_umum.items():
        combined[k] = combined.get(k, 0) + v
    for k, v in topics_umkm.items():
        combined[k] = combined.get(k, 0) + v * 1.2

    ranked = sorted(combined.items(), key=lambda x: -x[1])[:6]
    total_score = sum(v for _, v in ranked) or 1

    programs = []
    for idx, (topic, score) in enumerate(ranked):
        catalog = MODULE_CATALOG.get(topic, {
            "durasi": "16 JP", "target": "Umum", "level": "Pemula",
            "format": "Tatap muka", "deliverable": "Sertifikat",
            "kurikulum": ["Konsep dasar", "Praktik", "Studi kasus", "Evaluasi"]})
        programs.append({
            "rank": idx + 1,
            "topik": topic,
            "skor": round(score, 1),
            "persentase": round((score / total_score) * 100, 1),
            "prioritas": "Tinggi" if idx < 2 else ("Sedang" if idx < 4 else "Reguler"),
            **catalog,
        })

    # Insight hambatan utama
    top_hambatan = sorted(
        {**hambatan_umum, **{k: hambatan_umkm.get(k, 0) + v for k, v in hambatan_umum.items()}}.items(),
        key=lambda x: -x[1])[:3]
    top_metode = sorted(metode.items(), key=lambda x: -x[1])[:1]
    top_anggaran = sorted(anggaran.items(), key=lambda x: -x[1])[:1]

    insights = []
    if top_hambatan:
        insights.append(f"Hambatan dominan: {', '.join(h[0] for h in top_hambatan)} → desain pelatihan harus murah/gratis, akses materi offline, dan bahasa Indonesia penuh.")
    if top_metode:
        insights.append(f"Mayoritas responden menyukai metode '{top_metode[0][0]}' → utamakan format ini di angkatan awal.")
    if top_anggaran:
        insights.append(f"Anggaran UMKM dominan: '{top_anggaran[0][0]}' → siapkan skema subsidi/gratis untuk pelaku UMKM mikro.")
    if profesi:
        top_profesi = sorted(profesi.items(), key=lambda x: -x[1])[:2]
        insights.append(f"Profesi terbanyak: {', '.join(p[0] for p in top_profesi)} → target sasaran pelatihan tahap pertama.")

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_responden": total,
        "ready": total >= 5,  # butuh minimal 5 responden agar bermakna
        "programs": programs,
        "insights": insights,
        "ringkasan": {
            "hambatan_utama": [{"name": k, "value": v} for k, v in top_hambatan],
            "metode_disukai": [{"name": k, "value": v} for k, v in metode.items()],
            "anggaran_umkm": [{"name": k, "value": v} for k, v in anggaran.items()],
        }
    }


@api_router.get("/analytics")
async def analytics():
    umum = await db.responses.find({"survey_type": "umum"}, {"_id": 0}).to_list(length=10000)
    umkm = await db.responses.find({"survey_type": "umkm"}, {"_id": 0}).to_list(length=10000)

    def to_pairs(counts: Dict[str, int]) -> List[Dict[str, Any]]:
        return [{"name": k, "value": v} for k, v in sorted(counts.items(), key=lambda x: -x[1])]

    return {
        "totals": {
            "umum": len(umum),
            "umkm": len(umkm),
            "total": len(umum) + len(umkm),
        },
        "umum": {
            "usia": to_pairs(_count_field(umum, "usia")),
            "jenis_kelamin": to_pairs(_count_field(umum, "jenis_kelamin")),
            "pendidikan": to_pairs(_count_field(umum, "pendidikan")),
            "profesi": to_pairs(_count_field(umum, "profesi")),
            "kabupaten": to_pairs(_count_field(umum, "kabupaten")),
            "pernah_dengar_ai": to_pairs(_count_field(umum, "pernah_dengar_ai")),
            "tools_digunakan": to_pairs(_count_field(umum, "tools_digunakan")),
            "frekuensi": to_pairs(_count_field(umum, "frekuensi")),
            "persepsi_manfaat": to_pairs(_count_field(umum, "persepsi_manfaat")),
            "minat_belajar": to_pairs(_count_field(umum, "minat_belajar")),
            "topik_prioritas": to_pairs(_count_field(umum, "topik_prioritas")),
            "hambatan": to_pairs(_count_field(umum, "hambatan")),
            "metode_belajar": to_pairs(_count_field(umum, "metode_belajar")),
        },
        "umkm": {
            "sektor": to_pairs(_count_field(umkm, "sektor")),
            "kabupaten": to_pairs(_count_field(umkm, "kabupaten")),
            "lama_usaha": to_pairs(_count_field(umkm, "lama_usaha")),
            "jumlah_karyawan": to_pairs(_count_field(umkm, "jumlah_karyawan")),
            "sudah_online": to_pairs(_count_field(umkm, "sudah_online")),
            "sudah_pakai_ai": to_pairs(_count_field(umkm, "sudah_pakai_ai")),
            "aspek_bantuan": to_pairs(_count_field(umkm, "aspek_bantuan")),
            "hambatan_umkm": to_pairs(_count_field(umkm, "hambatan_umkm")),
            "topik_pelatihan_umkm": to_pairs(_count_field(umkm, "topik_pelatihan_umkm")),
            "anggaran": to_pairs(_count_field(umkm, "anggaran")),
        },
    }


# ------------------------ APP SETUP ------------------------
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


@app.on_event("startup")
async def on_startup():
    await _seed_questions_if_empty()


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
