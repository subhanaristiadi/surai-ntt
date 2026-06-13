# Auth Testing Playbook (Emergent Google OAuth)

## Step 1: Create Test User & Session
```bash
mongosh --eval "
use('test_database');
var userId = 'test-user-' + Date.now();
var sessionToken = 'test_session_' + Date.now();
db.users.insertOne({
  user_id: userId,
  email: 'admin@surai-ntt.id',
  name: 'Test Admin',
  picture: 'https://via.placeholder.com/150',
  role: 'admin',
  created_at: new Date()
});
db.user_sessions.insertOne({
  user_id: userId,
  session_token: sessionToken,
  expires_at: new Date(Date.now() + 7*24*60*60*1000),
  created_at: new Date()
});
print('Session token: ' + sessionToken);
print('User ID: ' + userId);
"
```

## Step 2: Test Backend API
```bash
# Public endpoint - should work without auth
curl -s "$REACT_APP_BACKEND_URL/api/questions?survey_type=umum"

# Auth endpoint
curl -X GET "$REACT_APP_BACKEND_URL/api/auth/me" \
  -H "Authorization: Bearer YOUR_SESSION_TOKEN"

# Admin endpoint - should require auth
curl -X POST "$REACT_APP_BACKEND_URL/api/questions/reseed" \
  -H "Authorization: Bearer YOUR_SESSION_TOKEN"
```

## Step 3: Browser Testing
- Visit `/` (Landing): no auth required
- Visit `/survei/umum`: no auth required
- Visit `/dashboard`: no auth required
- Visit `/admin`: should redirect to /login if no session_token cookie
- After Google OAuth, lands on `/admin#session_id=...` → exchanges → cookie set → admin loads

## Allowlist
- ADMIN_EMAILS env in backend/.env (comma-separated)
- Default allowlist: any email — but with role=admin only if in ADMIN_EMAILS
