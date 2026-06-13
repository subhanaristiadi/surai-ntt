"""Backend tests for SURAI-NTT API"""
import os
import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://ntt-ai-assessment.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"


@pytest.fixture(scope="module")
def s():
    sess = requests.Session()
    sess.headers.update({"Content-Type": "application/json"})
    return sess


def test_root(s):
    r = s.get(f"{API}/")
    assert r.status_code == 200
    assert "SURAI" in r.json().get("message", "")


def test_questions_umum(s):
    r = s.get(f"{API}/questions", params={"survey_type": "umum"})
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 15
    # check sorted by step,order
    steps = [(q["step"], q["order"]) for q in data]
    assert steps == sorted(steps)
    assert all(q["survey_type"] == "umum" for q in data)


def test_questions_umkm(s):
    r = s.get(f"{API}/questions", params={"survey_type": "umkm"})
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 13


def test_submit_umum_and_analytics(s):
    payload = {
        "survey_type": "umum",
        "answers": {
            "nama": "TEST_user",
            "usia": "26–35 tahun",
            "jenis_kelamin": "Laki-laki",
            "kabupaten": "Kota Kupang",
            "pendidikan": "Sarjana (S1/D4)",
            "profesi": "ASN/PNS",
            "pernah_dengar_ai": "Ya, paham dengan baik",
            "tools_digunakan": ["ChatGPT", "Google Gemini"],
            "frekuensi": "Setiap hari",
            "persepsi_manfaat": "Sangat membantu",
            "minat_belajar": "Sangat tertarik",
            "topik_prioritas": ["Prompt Engineering"],
            "hambatan": ["Biaya pelatihan"],
            "metode_belajar": "Hybrid (campuran)",
            "saran": "TEST"
        }
    }
    r = s.post(f"{API}/responses", json=payload)
    assert r.status_code == 200
    rid = r.json()["id"]
    assert isinstance(rid, str) and len(rid) > 0

    # verify GET list
    lst = s.get(f"{API}/responses", params={"survey_type": "umum"}).json()
    assert any(x["id"] == rid for x in lst)

    # analytics
    a = s.get(f"{API}/analytics").json()
    assert a["totals"]["umum"] >= 1
    assert isinstance(a["umum"]["usia"], list)

    # cleanup
    d = s.delete(f"{API}/responses/{rid}")
    assert d.status_code == 200


def test_submit_umkm(s):
    payload = {
        "survey_type": "umkm",
        "answers": {
            "nama_usaha": "TEST_UMKM",
            "sektor": "Kuliner/F&B",
            "kabupaten": "Kota Kupang",
            "lama_usaha": "1–3 tahun",
            "jumlah_karyawan": "2–5 orang",
            "sudah_online": "Hanya medsos",
            "sudah_pakai_ai": "Pernah coba",
            "aspek_bantuan": ["Pemasaran & promosi"],
            "hambatan_umkm": ["Kurang pengetahuan"],
            "topik_pelatihan_umkm": ["AI untuk Marketing & Copywriting"],
            "anggaran": "Hanya jika gratis",
        }
    }
    r = s.post(f"{API}/responses", json=payload)
    assert r.status_code == 200
    rid = r.json()["id"]
    s.delete(f"{API}/responses/{rid}")


def test_question_crud(s):
    payload = {
        "survey_type": "umum", "step": 99, "step_label": "TEST", "order": 1,
        "key": "test_key_zz", "label": "TEST Q", "input_type": "text",
        "required": False, "options": []
    }
    r = s.post(f"{API}/questions", json=payload)
    assert r.status_code == 200
    qid = r.json()["id"]

    u = s.put(f"{API}/questions/{qid}", json={"label": "TEST Q UPDATED"})
    assert u.status_code == 200
    assert u.json()["label"] == "TEST Q UPDATED"

    d = s.delete(f"{API}/questions/{qid}")
    assert d.status_code == 200

    d2 = s.delete(f"{API}/questions/{qid}")
    assert d2.status_code == 404


def test_export_csv(s):
    r = s.get(f"{API}/responses/export", params={"survey_type": "umum"})
    assert r.status_code == 200
    cd = r.headers.get("content-disposition", "")
    assert "attachment" in cd.lower()
    assert ".csv" in cd.lower()
    assert "ID Respons" in r.text


def test_reseed(s):
    r = s.post(f"{API}/questions/reseed")
    assert r.status_code == 200
    assert r.json()["total"] == 28
