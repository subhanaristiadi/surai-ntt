from fastapi import FastAPI, APIRouter, HTTPException, Query, Depends, Request, Response
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import io
import csv
import logging
import uuid
import bcrypt
import jwt as pyjwt
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Dict, Any, Literal
from datetime import datetime, timezone, timedelta

from seed_data import DEFAULT_QUESTIONS_UMUM, DEFAULT_QUESTIONS_UMKM

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@surai-ntt.id").strip().lower()
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")
JWT_SECRET = os.environ.get("JWT_SECRET", "")
JWT_ALGORITHM = "HS256"
JWT_EXPIRES_HOURS = 24 * 7  # 7 days

app = FastAPI(title="SURAI-NTT API")
api_router = APIRouter(prefix="/api")


# ------------------------ MODELS ------------------------
SurveyType = Literal["umum", "umkm"]
InputType = Literal["text", "textarea", "radio", "checkbox", "select", "number", "scale", "consent"]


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
    max_select: Optional[int] = None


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
    max_select: Optional[int] = None


class QuestionUpdate(BaseModel):
    step: Optional[int] = None
    step_label: Optional[str] = None
    order: Optional[int] = None
    key: Optional[str] = None
    label: Optional[str] = None
    input_type: Optional[InputType] = None
    required: Optional[bool] = None
    options: Optional[List[str]] = None
    max_select: Optional[int] = None


class SurveyResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    survey_type: SurveyType
    answers: Dict[str, Any]
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SurveyResponseCreate(BaseModel):
    survey_type: SurveyType
    answers: Dict[str, Any]


# ------------------------ AUTH MODELS ------------------------
class User(BaseModel):
    user_id: str
    email: str
    name: str
    role: str = "user"  # "admin" or "user"


class LoginPayload(BaseModel):
    email: str
    password: str


# ------------------------ HELPERS ------------------------
def _strip_id(doc: dict) -> dict:
    doc.pop("_id", None)
    return doc


def _hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def _verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


def _create_access_token(user_id: str, email: str, role: str) -> str:
    payload = {
        "sub": user_id,
        "email": email,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=JWT_EXPIRES_HOURS),
        "iat": datetime.now(timezone.utc),
        "type": "access",
    }
    return pyjwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def get_current_user(request: Request) -> Optional[User]:
    """Read JWT from access_token cookie OR Authorization: Bearer header."""
    token = request.cookies.get("access_token")
    if not token:
        auth = request.headers.get("Authorization") or request.headers.get("authorization")
        if auth and auth.lower().startswith("bearer "):
            token = auth.split(None, 1)[1].strip()
    if not token:
        return None
    try:
        payload = pyjwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except pyjwt.PyJWTError:
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0, "password_hash": 0})
    if not user_doc:
        return None
    return User(**{k: user_doc.get(k) for k in ["user_id", "email", "name", "role"]})


async def require_admin(user: Optional[User] = Depends(get_current_user)) -> User:
    if not user:
        raise HTTPException(status_code=401, detail="Tidak terautentikasi")
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Akses ditolak — bukan admin")
    return user


async def _seed_admin():
    """Idempotent admin seeding from env."""
    if not ADMIN_EMAIL or not ADMIN_PASSWORD:
        logger.warning("ADMIN_EMAIL or ADMIN_PASSWORD missing — skipping admin seed")
        return
    existing = await db.users.find_one({"email": ADMIN_EMAIL})
    if existing is None:
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        await db.users.insert_one({
            "user_id": user_id,
            "email": ADMIN_EMAIL,
            "name": "Admin SURAI-NTT",
            "role": "admin",
            "password_hash": _hash_password(ADMIN_PASSWORD),
            "created_at": datetime.now(timezone.utc).isoformat(),
        })
        logger.info("Seeded admin user: %s", ADMIN_EMAIL)
    else:
        # Refresh password if env changed; ensure role=admin
        updates = {}
        if existing.get("role") != "admin":
            updates["role"] = "admin"
        if not _verify_password(ADMIN_PASSWORD, existing.get("password_hash", "")):
            updates["password_hash"] = _hash_password(ADMIN_PASSWORD)
        if updates:
            await db.users.update_one({"email": ADMIN_EMAIL}, {"$set": updates})
            logger.info("Admin %s synced from env (%s)", ADMIN_EMAIL, list(updates.keys()))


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


# ---- Auth ----
class SessionExchange(BaseModel):
    session_id: str


@api_router.post("/auth/session")
async def auth_session(payload: SessionExchange, response: Response):
    """Exchange session_id from Emergent Auth for our session_token cookie."""
    try:
        async with httpx.AsyncClient(timeout=15.0) as client_:
            r = await client_.get(
                "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
                headers={"X-Session-ID": payload.session_id},
            )
        if r.status_code != 200:
            raise HTTPException(401, "session_id tidak valid atau kedaluwarsa")
        data = r.json()
    except httpx.HTTPError as e:
        logger.exception("Auth exchange error")
        raise HTTPException(502, f"Gagal menghubungi auth server: {e}")

    email = (data.get("email") or "").strip()
    if not email:
        raise HTTPException(400, "Email tidak ditemukan dari provider")

    # Upsert user
    existing = await db.users.find_one({"email": email}, {"_id": 0})
    role = "admin" if _is_admin_email(email) else "user"
    if existing:
        user_id = existing["user_id"]
        await db.users.update_one(
            {"user_id": user_id},
            {"$set": {
                "name": data.get("name", existing.get("name", "")),
                "picture": data.get("picture", existing.get("picture", "")),
                "role": role,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }},
        )
    else:
        user_id = f"user_{uuid.uuid4().hex[:12]}"
        await db.users.insert_one({
            "user_id": user_id,
            "email": email,
            "name": data.get("name", ""),
            "picture": data.get("picture", ""),
            "role": role,
            "created_at": datetime.now(timezone.utc).isoformat(),
        })

    session_token = data.get("session_token") or uuid.uuid4().hex
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    await db.user_sessions.insert_one({
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": expires_at.isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat(),
    })

    # Set httpOnly cookie (cross-site, secure, none for emergent preview)
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 3600,
    )

    return {
        "user_id": user_id,
        "email": email,
        "name": data.get("name", ""),
        "picture": data.get("picture", ""),
        "role": role,
        "session_token": session_token,
    }


@api_router.get("/auth/me")
async def auth_me(user: Optional[User] = Depends(get_current_user)):
    if not user:
        raise HTTPException(401, "Tidak terautentikasi")
    return user.model_dump()


@api_router.post("/auth/logout")
async def auth_logout(
    response: Response,
    request: Request,
    session_token: Optional[str] = Cookie(default=None),
):
    token = session_token
    if not token:
        auth = request.headers.get("Authorization") or ""
        if auth.lower().startswith("bearer "):
            token = auth.split(None, 1)[1].strip()
    if token:
        await db.user_sessions.delete_one({"session_token": token})
    response.delete_cookie("session_token", path="/", samesite="none", secure=True)
    return {"success": True}


# ---- Questions ----
@api_router.get("/questions", response_model=List[Question])
async def list_questions(survey_type: Optional[SurveyType] = None):
    query = {"survey_type": survey_type} if survey_type else {}
    cursor = db.questions.find(query, {"_id": 0}).sort([("step", 1), ("order", 1)])
    items = await cursor.to_list(length=500)
    return items


@api_router.post("/questions", response_model=Question)
async def create_question(payload: QuestionCreate, _admin: User = Depends(require_admin)):
    q = Question(**payload.model_dump())
    await db.questions.insert_one(q.model_dump())
    return q


@api_router.put("/questions/{question_id}", response_model=Question)
async def update_question(question_id: str, payload: QuestionUpdate, _admin: User = Depends(require_admin)):
    update_data = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not update_data:
        raise HTTPException(400, "Tidak ada field yang diubah")
    result = await db.questions.update_one({"id": question_id}, {"$set": update_data})
    if result.matched_count == 0:
        raise HTTPException(404, "Pertanyaan tidak ditemukan")
    doc = await db.questions.find_one({"id": question_id}, {"_id": 0})
    return doc


@api_router.delete("/questions/{question_id}")
async def delete_question(question_id: str, _admin: User = Depends(require_admin)):
    result = await db.questions.delete_one({"id": question_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Pertanyaan tidak ditemukan")
    return {"success": True}


@api_router.post("/questions/reseed")
async def reseed_questions(_admin: User = Depends(require_admin)):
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
async def list_responses(
    survey_type: Optional[SurveyType] = None,
    limit: int = Query(500, le=2000),
    _admin: User = Depends(require_admin),
):
    query = {"survey_type": survey_type} if survey_type else {}
    cursor = db.responses.find(query, {"_id": 0}).sort("created_at", -1).limit(limit)
    items = await cursor.to_list(length=limit)
    return items


@api_router.delete("/responses/{response_id}")
async def delete_response(response_id: str, _admin: User = Depends(require_admin)):
    result = await db.responses.delete_one({"id": response_id})
    if result.deleted_count == 0:
        raise HTTPException(404, "Respons tidak ditemukan")
    return {"success": True}


@api_router.get("/responses/export")
async def export_csv(survey_type: SurveyType, _admin: User = Depends(require_admin)):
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
    "Pengenalan Dasar AI dan Machine Learning": {
        "durasi": "16 JP (2 hari)", "target": "Pemula, semua kalangan", "level": "Pemula",
        "format": "Tatap muka / Hybrid", "deliverable": "Sertifikat dasar literasi AI",
        "kurikulum": ["Konsep & sejarah AI", "Machine Learning sederhana", "Demo tools populer", "Studi kasus harian"]},
    "Teknik Prompt Engineering yang Efektif": {
        "durasi": "24 JP (3 hari)", "target": "Pengguna AI menengah", "level": "Menengah",
        "format": "Hybrid", "deliverable": "Portofolio 10+ prompt produktif",
        "kurikulum": ["Anatomi prompt", "Few-shot & chain-of-thought", "Prompt untuk konten, riset, kode", "Evaluasi output"]},
    "Penggunaan AI untuk Produktivitas Pribadi & Kerja": {
        "durasi": "20 JP (2.5 hari)", "target": "Karyawan, ASN, profesional", "level": "Praktis",
        "format": "Hybrid", "deliverable": "Workflow harian terotomasi",
        "kurikulum": ["AI untuk email & laporan", "Ringkasan dokumen", "Manajemen kalender AI", "Otomasi tugas rutin"]},
    "AI untuk Pengembangan Usaha / UMKM": {
        "durasi": "32 JP (4 hari)", "target": "Pelaku UMKM NTT", "level": "Praktis",
        "format": "Tatap muka di sentra UMKM", "deliverable": "Aksi nyata: konten medsos + chatbot WA",
        "kurikulum": ["AI untuk marketing", "Canva AI & konten visual", "Chatbot WhatsApp", "Analisis penjualan"]},
    "Etika, Privasi, dan Risiko Penggunaan AI": {
        "durasi": "8 JP (1 hari)", "target": "Semua kalangan", "level": "Pemula",
        "format": "Webinar / Tatap muka", "deliverable": "Pemahaman tata kelola AI",
        "kurikulum": ["Bias & halusinasi", "Privasi data", "Hak cipta konten AI", "UU PDP"]},
    "AI dalam Dunia Kerja dan Kesiapan Karir": {
        "durasi": "16 JP (2 hari)", "target": "Pelajar, fresh graduate, pencari kerja", "level": "Pemula",
        "format": "Hybrid", "deliverable": "CV & portofolio AI-ready",
        "kurikulum": ["Profesi masa depan", "Skill AI yang dibutuhkan", "CV dengan AI", "Wawancara kerja"]},
    "Tools AI untuk Desain Grafis dan Konten Digital": {
        "durasi": "20 JP (2.5 hari)", "target": "Content creator, UMKM", "level": "Praktis",
        "format": "Tatap muka", "deliverable": "10 desain feed + 5 video pendek",
        "kurikulum": ["Canva Magic Studio", "Midjourney/DALL·E", "CapCut AI", "Branding visual NTT"]},
    "AI untuk Analisis Penjualan & Prediksi Permintaan": {
        "durasi": "16 JP (2 hari)", "target": "Pemilik UMKM, analis", "level": "Menengah",
        "format": "Hybrid", "deliverable": "Dashboard penjualan sederhana",
        "kurikulum": ["Spreadsheet + AI", "Pola pembelian", "Forecasting dasar", "Rekomendasi stok"]},
    "Chatbot & Layanan Pelanggan dengan AI": {
        "durasi": "20 JP (2.5 hari)", "target": "UMKM dengan layanan pelanggan", "level": "Menengah",
        "format": "Hybrid", "deliverable": "1 chatbot WA aktif",
        "kurikulum": ["Meta AI for Business", "Template balasan otomatis", "FAQ pintar", "Eskalasi ke manusia"]},
    "AI untuk Administrasi & Akuntansi": {
        "durasi": "20 JP", "target": "UMKM, bendahara", "level": "Menengah",
        "format": "Tatap muka", "deliverable": "Pembukuan otomatis 1 bulan",
        "kurikulum": ["Pencatatan AI-assisted", "Invoice otomatis", "Laporan laba-rugi", "Pajak UMKM dasar"]},
    "Pengenalan Dasar AI untuk Dunia Usaha": {
        "durasi": "16 JP (2 hari)", "target": "Pemilik & pimpinan usaha", "level": "Pemula",
        "format": "Tatap muka / Hybrid", "deliverable": "Peta peluang AI untuk usaha",
        "kurikulum": ["Konsep AI & ML", "Studi kasus bisnis", "ROI investasi AI", "Roadmap adopsi"]},
    "AI untuk Pemasaran Digital dan Konten": {
        "durasi": "20 JP (2.5 hari)", "target": "Marketing, content creator", "level": "Praktis",
        "format": "Tatap muka / Hybrid", "deliverable": "30 hari kalender konten + iklan",
        "kurikulum": ["Copywriting AI", "Canva Magic & visual", "Iklan AI-optimized", "Analitik kampanye"]},
    "AI untuk Analisis Data dan Business Intelligence": {
        "durasi": "24 JP (3 hari)", "target": "Analis, manajer", "level": "Menengah",
        "format": "Hybrid", "deliverable": "1 dashboard BI operasional",
        "kurikulum": ["Spreadsheet + AI", "Code interpreter", "Visualisasi data", "Insight bisnis"]},
    "AI untuk Otomatisasi Proses Bisnis": {
        "durasi": "24 JP (3 hari)", "target": "Operasional, manajer", "level": "Menengah",
        "format": "Hybrid", "deliverable": "2 workflow otomatis",
        "kurikulum": ["Identifikasi proses repetitif", "Tools otomasi AI", "Integrasi data", "Monitoring"]},
    "AI untuk Customer Service dan Chatbot": {
        "durasi": "20 JP (2.5 hari)", "target": "Tim layanan pelanggan", "level": "Menengah",
        "format": "Hybrid", "deliverable": "1 chatbot WA aktif + SOP",
        "kurikulum": ["Meta AI for Business", "Knowledge base", "Eskalasi ke manusia", "Evaluasi kepuasan"]},
    "Etika dan Risiko Penggunaan AI di Perusahaan": {
        "durasi": "8 JP (1 hari)", "target": "Pimpinan, manajer", "level": "Pemula",
        "format": "Webinar / Tatap muka", "deliverable": "Draft kebijakan AI internal",
        "kurikulum": ["Bias & halusinasi", "Privasi data pelanggan", "Hak cipta", "UU PDP & kepatuhan"]},
    "AI untuk Manajemen dan Pengambilan Keputusan": {
        "durasi": "16 JP (2 hari)", "target": "Pimpinan, direktur", "level": "Menengah",
        "format": "Tatap muka", "deliverable": "Framework keputusan AI-assisted",
        "kurikulum": ["Decision intelligence", "Skenario & forecasting", "Risk analysis AI", "Studi kasus"]},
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
    metode = _count_field(umum, "format_pelatihan")
    metode_umkm = _count_field(umkm, "format_pelatihan_umkm")
    pekerjaan = _count_field(umum, "pekerjaan")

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

    insights = []
    if top_hambatan:
        insights.append(f"Hambatan dominan: {', '.join(h[0] for h in top_hambatan)} → desain pelatihan harus murah/gratis, akses materi offline, dan bahasa Indonesia penuh.")
    if top_metode:
        insights.append(f"Mayoritas responden menyukai format '{top_metode[0][0]}' → utamakan format ini di angkatan awal.")
    if pekerjaan:
        top_pek = sorted(pekerjaan.items(), key=lambda x: -x[1])[:2]
        insights.append(f"Profil terbanyak: {', '.join(p[0] for p in top_pek)} → target sasaran pelatihan tahap pertama.")

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_responden": total,
        "ready": total >= 5,
        "programs": programs,
        "insights": insights,
        "ringkasan": {
            "hambatan_utama": [{"name": k, "value": v} for k, v in top_hambatan],
            "metode_disukai": [{"name": k, "value": v} for k, v in metode.items()],
            "metode_umkm": [{"name": k, "value": v} for k, v in metode_umkm.items()],
        }
    }


@api_router.get("/policy-brief/pdf")
async def policy_brief_pdf():
    """Generate Policy Brief PDF untuk pimpinan UPTD Latihan Kerja Provinsi NTT."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
    )

    rec = await get_recommendations()
    anal = await analytics()

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=2*cm, rightMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)
    styles = getSampleStyleSheet()
    PRIMARY = colors.HexColor("#0F4C81")
    SECONDARY = colors.HexColor("#C84B31")

    h1 = ParagraphStyle("h1", parent=styles["Title"], textColor=PRIMARY, fontSize=20, spaceAfter=6)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], textColor=PRIMARY, fontSize=13, spaceBefore=14, spaceAfter=6)
    h3 = ParagraphStyle("h3", parent=styles["Heading3"], textColor=SECONDARY, fontSize=11, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=10, leading=14)
    small = ParagraphStyle("small", parent=styles["BodyText"], fontSize=9, textColor=colors.grey)

    story = []
    story.append(Paragraph("POLICY BRIEF SURAI-NTT", h1))
    story.append(Paragraph("Survei dan Analisis Kebutuhan Literasi Artificial Intelligence Masyarakat NTT", body))
    story.append(Paragraph(
        f"UPTD Latihan Kerja Provinsi Nusa Tenggara Timur &mdash; "
        f"Diterbitkan: {datetime.now().strftime('%d %B %Y, %H:%M WITA')}", small))
    story.append(Spacer(1, 12))

    # Ringkasan Eksekutif
    story.append(Paragraph("Ringkasan Eksekutif", h2))
    total = rec["total_responden"]
    summary_text = (
        f"Dokumen ini merangkum temuan agregat dari <b>{total} responden</b> survei SURAI-NTT "
        f"(masyarakat umum + pelaku UMKM) di Provinsi Nusa Tenggara Timur. Hasil survei menjadi "
        f"dasar perencanaan program pelatihan literasi AI yang relevan, terjangkau, dan tepat sasaran "
        f"di UPTD Latihan Kerja Provinsi NTT."
    )
    story.append(Paragraph(summary_text, body))

    totals = anal["totals"]
    t = Table(
        [["Total Responden", "Masyarakat Umum", "UMKM/Industri"],
         [str(totals["total"]), str(totals["umum"]), str(totals["umkm"])]],
        colWidths=[5.5*cm, 5.5*cm, 5.5*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), PRIMARY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTSIZE", (0, 0), (-1, 0), 9),
        ("FONTSIZE", (0, 1), (-1, 1), 16),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E5E7EB")),
    ]))
    story.append(Spacer(1, 8))
    story.append(t)

    # Temuan Kunci
    story.append(Paragraph("Temuan Kunci", h2))
    if rec["insights"]:
        for s in rec["insights"]:
            story.append(Paragraph(f"&bull; {s}", body))
    else:
        story.append(Paragraph("Data responden masih minim untuk memberikan temuan yang signifikan.", body))

    # Rekomendasi Program
    story.append(Paragraph("Rekomendasi Program Pelatihan AI", h2))
    if not rec["ready"]:
        story.append(Paragraph(
            f"<i>Catatan: Total responden ({total}) masih di bawah ambang signifikansi (5). "
            f"Rekomendasi di bawah ini akan menjadi lebih akurat seiring bertambahnya respons.</i>", small))
        story.append(Spacer(1, 6))

    for p in rec["programs"]:
        story.append(Paragraph(
            f"#{p['rank']} &mdash; {p['topik']} "
            f"<font color='#C84B31'>[Prioritas {p['prioritas']}]</font>", h3))
        info = Table(
            [["Durasi", p["durasi"], "Target", p["target"]],
             ["Format", p["format"], "Level", p["level"]]],
            colWidths=[2.2*cm, 5.5*cm, 2.2*cm, 6.6*cm])
        info.setStyle(TableStyle([
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.grey),
            ("TEXTCOLOR", (2, 0), (2, -1), colors.grey),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#E5E7EB")),
        ]))
        story.append(info)
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>Kurikulum inti:</b> {' | '.join(p['kurikulum'])}", body))
        story.append(Paragraph(f"<b>Deliverable peserta:</b> {p['deliverable']}", body))
        story.append(Paragraph(f"<i>Skor minat: {p['skor']} ({p['persentase']}% dari total)</i>", small))

    # Rekomendasi Kebijakan
    story.append(PageBreak())
    story.append(Paragraph("Rekomendasi Kebijakan", h2))
    policy_items = [
        "Prioritaskan pelaksanaan program peringkat 1&ndash;2 (Prioritas Tinggi) pada Triwulan berikutnya.",
        "Sediakan skema <b>subsidi/gratis</b> untuk pelaku UMKM mikro yang dominan menyatakan kendala biaya.",
        "Gunakan format pelatihan yang paling diminati responden untuk memaksimalkan kehadiran.",
        "Sediakan materi <b>bahasa Indonesia</b> dan dapat diakses <i>offline</i> untuk daerah dengan internet terbatas.",
        "Lakukan sosialisasi melalui kanal pemerintah desa, komunitas UMKM, dan kampus untuk meningkatkan respons survei.",
        "Bentuk <b>cohort pertama</b> dengan 25&ndash;30 peserta berdasarkan profesi terbanyak sebagai pilot program.",
        "Evaluasi setiap angkatan dan publikasikan dashboard hasil secara terbuka di portal SURAI-NTT.",
    ]
    for item in policy_items:
        story.append(Paragraph(f"&bull; {item}", body))

    # Penutup
    story.append(Paragraph("Penutup", h2))
    story.append(Paragraph(
        "Policy brief ini disusun otomatis dari hasil agregasi data Survei SURAI-NTT. Dokumen ini "
        "bersifat hidup &mdash; akan terus diperbarui seiring bertambahnya respons. Untuk informasi "
        "lebih lanjut, hubungi UPTD Latihan Kerja Provinsi Nusa Tenggara Timur.", body))
    story.append(Spacer(1, 12))
    story.append(Paragraph("&mdash; Subhan Aristiadi Rachman, S.T.P., Instruktur UPTD Latihan Kerja Provinsi NTT", small))

    doc.build(story)
    buf.seek(0)
    filename = f"policy-brief-surai-ntt-{datetime.now().strftime('%Y%m%d')}.pdf"
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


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
            "pekerjaan": to_pairs(_count_field(umum, "pekerjaan")),
            "kabupaten": to_pairs(_count_field(umum, "kabupaten")),
            "pernah_pelatihan": to_pairs(_count_field(umum, "pernah_pelatihan")),
            "pemahaman_ai": to_pairs(_count_field(umum, "pemahaman_ai")),
            "tools_digunakan": to_pairs(_count_field(umum, "tools_digunakan")),
            "frekuensi_tools": to_pairs(_count_field(umum, "frekuensi_tools")),
            "frekuensi_harian": to_pairs(_count_field(umum, "frekuensi_harian")),
            "ketergantungan": to_pairs(_count_field(umum, "ketergantungan")),
            "tujuan_ai": to_pairs(_count_field(umum, "tujuan_ai")),
            "topik_prioritas": to_pairs(_count_field(umum, "topik_prioritas")),
            "hambatan": to_pairs(_count_field(umum, "hambatan")),
            "minat_pelatihan": to_pairs(_count_field(umum, "minat_pelatihan")),
            "format_pelatihan": to_pairs(_count_field(umum, "format_pelatihan")),
        },
        "umkm": {
            "sektor": to_pairs(_count_field(umkm, "sektor")),
            "kabupaten": to_pairs(_count_field(umkm, "kabupaten")),
            "skala_usaha": to_pairs(_count_field(umkm, "skala_usaha")),
            "lama_usaha": to_pairs(_count_field(umkm, "lama_usaha")),
            "sudah_digital": to_pairs(_count_field(umkm, "sudah_digital")),
            "tools_digital": to_pairs(_count_field(umkm, "tools_digital")),
            "frekuensi_ai_usaha": to_pairs(_count_field(umkm, "frekuensi_ai_usaha")),
            "ketergantungan_usaha": to_pairs(_count_field(umkm, "ketergantungan_usaha")),
            "pernah_pakai_ai": to_pairs(_count_field(umkm, "pernah_pakai_ai")),
            "aspek_bantuan": to_pairs(_count_field(umkm, "aspek_bantuan")),
            "topik_pelatihan_umkm": to_pairs(_count_field(umkm, "topik_pelatihan_umkm")),
            "hambatan_umkm": to_pairs(_count_field(umkm, "hambatan_umkm")),
            "minat_pelatihan_umkm": to_pairs(_count_field(umkm, "minat_pelatihan_umkm")),
            "format_pelatihan_umkm": to_pairs(_count_field(umkm, "format_pelatihan_umkm")),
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
