"""SURAI-NTT backend tests: public routes, admin-protected routes, auth flows."""
import os
import pytest
import requests

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/") if os.environ.get("REACT_APP_BACKEND_URL") else "https://surai-login-portal.preview.emergentagent.com"
ADMIN_TOKEN = "test_admin_session_token_123"


@pytest.fixture
def client():
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})
    return s


@pytest.fixture
def admin_client():
    s = requests.Session()
    s.headers.update({
        "Content-Type": "application/json",
        "Authorization": f"Bearer {ADMIN_TOKEN}",
    })
    return s


# ---------- Public endpoints (no auth) ----------
class TestPublicEndpoints:
    def test_questions_umum_public(self, client):
        r = client.get(f"{BASE_URL}/api/questions", params={"survey_type": "umum"}, timeout=20)
        assert r.status_code == 200, r.text
        data = r.json()
        assert isinstance(data, list)
        assert len(data) > 0, "Expected seeded questions for umum"
        assert all("key" in q and "label" in q and q["survey_type"] == "umum" for q in data)

    def test_questions_umkm_public(self, client):
        r = client.get(f"{BASE_URL}/api/questions", params={"survey_type": "umkm"}, timeout=20)
        assert r.status_code == 200
        assert len(r.json()) > 0

    def test_analytics_public(self, client):
        r = client.get(f"{BASE_URL}/api/analytics", timeout=20)
        assert r.status_code == 200
        data = r.json()
        assert "totals" in data and "umum" in data and "umkm" in data

    def test_recommendations_public(self, client):
        r = client.get(f"{BASE_URL}/api/recommendations", timeout=30)
        assert r.status_code == 200
        data = r.json()
        assert "programs" in data and "total_responden" in data

    def test_submit_response_public(self, client, admin_client):
        payload = {
            "survey_type": "umum",
            "answers": {
                "consent": "Setuju",
                "usia": "25-34",
                "jenis_kelamin": "Laki-laki",
                "TEST_marker": "TEST_public_submit",
            },
        }
        r = client.post(f"{BASE_URL}/api/responses", json=payload, timeout=20)
        assert r.status_code == 200, r.text
        data = r.json()
        assert "id" in data and data["survey_type"] == "umum"
        rid = data["id"]
        # Verify persistence via admin list endpoint
        lr = admin_client.get(f"{BASE_URL}/api/responses", params={"survey_type": "umum", "limit": 100}, timeout=20)
        assert lr.status_code == 200
        ids = [x["id"] for x in lr.json()]
        assert rid in ids
        # Cleanup
        admin_client.delete(f"{BASE_URL}/api/responses/{rid}", timeout=20)


# ---------- Admin endpoints WITHOUT auth (should 401) ----------
class TestAdminEndpointsUnauth:
    def test_list_responses_unauth(self, client):
        r = client.get(f"{BASE_URL}/api/responses", timeout=20)
        assert r.status_code == 401

    def test_export_csv_unauth(self, client):
        r = client.get(f"{BASE_URL}/api/responses/export", params={"survey_type": "umum"}, timeout=20)
        assert r.status_code == 401

    def test_delete_response_unauth(self, client):
        r = client.delete(f"{BASE_URL}/api/responses/some-id", timeout=20)
        assert r.status_code == 401

    def test_create_question_unauth(self, client):
        r = client.post(f"{BASE_URL}/api/questions", json={
            "survey_type": "umum", "step": 1, "step_label": "T", "key": "TEST_k",
            "label": "TEST", "input_type": "text"
        }, timeout=20)
        assert r.status_code == 401

    def test_update_question_unauth(self, client):
        r = client.put(f"{BASE_URL}/api/questions/some-id", json={"label": "x"}, timeout=20)
        assert r.status_code == 401

    def test_delete_question_unauth(self, client):
        r = client.delete(f"{BASE_URL}/api/questions/some-id", timeout=20)
        assert r.status_code == 401

    def test_reseed_unauth(self, client):
        r = client.post(f"{BASE_URL}/api/questions/reseed", timeout=20)
        assert r.status_code == 401


# ---------- Admin endpoints WITH auth ----------
class TestAdminEndpointsAuthed:
    def test_list_responses_auth(self, admin_client):
        r = admin_client.get(f"{BASE_URL}/api/responses", timeout=20)
        assert r.status_code == 200
        assert isinstance(r.json(), list)

    def test_export_csv_auth(self, admin_client):
        r = admin_client.get(f"{BASE_URL}/api/responses/export", params={"survey_type": "umum"}, timeout=30)
        assert r.status_code == 200
        assert "text/csv" in r.headers.get("Content-Type", "")
        assert "attachment" in r.headers.get("Content-Disposition", "")

    def test_question_crud_auth(self, admin_client):
        # Create
        payload = {
            "survey_type": "umum", "step": 99, "step_label": "TEST_step",
            "order": 99, "key": "TEST_temp_key",
            "label": "TEST temp question", "input_type": "text",
            "required": False, "options": []
        }
        cr = admin_client.post(f"{BASE_URL}/api/questions", json=payload, timeout=20)
        assert cr.status_code == 200, cr.text
        qid = cr.json()["id"]
        assert cr.json()["label"] == "TEST temp question"

        # Update
        ur = admin_client.put(f"{BASE_URL}/api/questions/{qid}", json={"label": "TEST updated"}, timeout=20)
        assert ur.status_code == 200
        assert ur.json()["label"] == "TEST updated"

        # Verify via GET list
        lr = admin_client.get(f"{BASE_URL}/api/questions", params={"survey_type": "umum"}, timeout=20)
        assert lr.status_code == 200
        found = next((q for q in lr.json() if q["id"] == qid), None)
        assert found and found["label"] == "TEST updated"

        # Delete
        dr = admin_client.delete(f"{BASE_URL}/api/questions/{qid}", timeout=20)
        assert dr.status_code == 200
        assert dr.json().get("success") is True

    def test_reseed_auth(self, admin_client):
        r = admin_client.post(f"{BASE_URL}/api/questions/reseed", timeout=30)
        assert r.status_code == 200
        data = r.json()
        assert data.get("success") is True
        assert data.get("total", 0) > 0


# ---------- Auth: /auth/me & /auth/logout ----------
class TestAuthMeLogout:
    def test_auth_me_unauth(self, client):
        r = client.get(f"{BASE_URL}/api/auth/me", timeout=20)
        assert r.status_code == 401

    def test_auth_me_authed(self, admin_client):
        r = admin_client.get(f"{BASE_URL}/api/auth/me", timeout=20)
        assert r.status_code == 200
        data = r.json()
        assert data["email"] == "admin@surai-ntt.id"
        assert data["role"] == "admin"
        assert data["user_id"] == "test-admin"

    def test_logout_creates_clears_session(self, client):
        """Create a temporary session, logout, then verify /auth/me returns 401."""
        from pymongo import MongoClient
        from datetime import datetime, timezone, timedelta
        mc = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))
        dbn = os.environ.get("DB_NAME", "test_database")
        d = mc[dbn]
        temp_token = "TEST_temp_logout_token_xyz"
        d.users.update_one(
            {"user_id": "test-admin"},
            {"$setOnInsert": {
                "user_id": "test-admin",
                "email": "admin@surai-ntt.id",
                "name": "Test Admin",
                "role": "admin",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }},
            upsert=True,
        )
        d.user_sessions.insert_one({
            "user_id": "test-admin",
            "session_token": temp_token,
            "expires_at": (datetime.now(timezone.utc) + timedelta(days=1)).isoformat(),
            "created_at": datetime.now(timezone.utc).isoformat(),
        })

        # Verify session works
        h = {"Authorization": f"Bearer {temp_token}"}
        r = client.get(f"{BASE_URL}/api/auth/me", headers=h, timeout=20)
        assert r.status_code == 200

        # Logout
        lo = client.post(f"{BASE_URL}/api/auth/logout", headers=h, timeout=20)
        assert lo.status_code == 200
        assert lo.json().get("success") is True

        # After logout, /auth/me should be 401
        r2 = client.get(f"{BASE_URL}/api/auth/me", headers=h, timeout=20)
        assert r2.status_code == 401
        mc.close()
