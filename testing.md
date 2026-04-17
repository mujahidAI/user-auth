# 🧪 API Testing Guide

Make sure the server is running before executing any requests:

```bash
uvicorn app.main:app --reload
# Server starts at http://127.0.0.1:8000
```

---

## Table of Contents

- [GET / — Health Check](#1-get----health-check)
- [POST /register — Register User](#2-post-register--register-user)
- [POST /login — Login](#3-post-login--login)
- [GET /users/me — Protected Profile](#4-get-usersme--protected-profile)
- [Swagger UI](#5-swagger-ui)
- [Full Flow (copy-paste)](#6-full-flow-copy-paste)
- [Error Cases](#7-error-cases)

---

## 1. `GET /` — Health Check

Confirms the server is alive. No authentication required.

### curl
```bash
curl http://127.0.0.1:8000/
```

### PowerShell
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/"
```

### Expected response — `200 OK`
```json
{
  "status": "ok",
  "message": "User Auth API is running."
}
```

---

## 2. `POST /register` — Register User

Creates a new account. Hashes the password before storage. Returns the user **without** the password.

### curl
```bash
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "supersecret"}'
```

### PowerShell
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/register" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email": "alice@example.com", "password": "supersecret"}'
```

### Expected response — `201 Created`
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "email": "alice@example.com"
}
```

### Error — duplicate email — `409 Conflict`
```json
{
  "detail": "A user with this email already exists."
}
```

### Error — invalid email format — `422 Unprocessable Entity`
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "email"],
      "msg": "value is not a valid email address"
    }
  ]
}
```

---

## 3. `POST /login` — Login

Verifies credentials and returns a signed JWT (valid for 30 minutes).

### curl
```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "alice@example.com", "password": "supersecret"}'
```

### PowerShell
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/login" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email": "alice@example.com", "password": "supersecret"}'
```

### Expected response — `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Error — wrong email or password — `401 Unauthorized`
```json
{
  "detail": "Invalid credentials"
}
```

> **Note:** Both "user not found" and "wrong password" return the same generic message to prevent email enumeration.

---

## 4. `GET /users/me` — Protected Profile

Returns the currently authenticated user. Requires a valid Bearer JWT in the `Authorization` header.

### curl
```bash
# Replace <TOKEN> with the access_token from /login
curl http://127.0.0.1:8000/users/me \
  -H "Authorization: Bearer <TOKEN>"
```

### PowerShell
```powershell
$token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."   # paste your token here

Invoke-RestMethod -Uri "http://127.0.0.1:8000/users/me" `
  -Headers @{ Authorization = "Bearer $token" }
```

### Expected response — `200 OK`
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "email": "alice@example.com"
}
```

### Error — missing or malformed token — `403 Forbidden`
```json
{
  "detail": "Not authenticated"
}
```

### Error — invalid/expired token — `401 Unauthorized`
```json
{
  "detail": "Invalid or expired token"
}
```

---

## 5. Swagger UI

FastAPI auto-generates interactive docs. Open in a browser:

| UI | URL |
|---|---|
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |
| OpenAPI JSON | http://127.0.0.1:8000/openapi.json |

To test protected routes via Swagger UI:
1. Click **POST /login** → **Try it out** → enter credentials → **Execute**
2. Copy the `access_token` from the response
3. Click the **Authorize 🔒** button (top right)
4. Enter: `Bearer <your_token>` → **Authorize**
5. All subsequent requests will include the token automatically

---

## 6. Full Flow (copy-paste)

Run these commands **in order** in a single PowerShell session:

```powershell
# Step 1 — Register
$reg = Invoke-RestMethod -Uri "http://127.0.0.1:8000/register" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email": "bob@example.com", "password": "mypassword"}'

Write-Host "Registered:" $reg.email

# Step 2 — Login
$login = Invoke-RestMethod -Uri "http://127.0.0.1:8000/login" `
  -Method POST `
  -ContentType "application/json" `
  -Body '{"email": "bob@example.com", "password": "mypassword"}'

$token = $login.access_token
Write-Host "Token:" $token

# Step 3 — Access protected route
$me = Invoke-RestMethod -Uri "http://127.0.0.1:8000/users/me" `
  -Headers @{ Authorization = "Bearer $token" }

Write-Host "Logged in as:" $me.email
```

---

## 7. Error Cases

| Scenario | Endpoint | Expected Status |
|---|---|---|
| Register with invalid email | `POST /register` | `422` |
| Register same email twice | `POST /register` | `409` |
| Login with wrong password | `POST /login` | `401` |
| Login with unknown email | `POST /login` | `401` |
| Access `/users/me` without token | `GET /users/me` | `403` |
| Access `/users/me` with expired token | `GET /users/me` | `401` |
| Access `/users/me` with tampered token | `GET /users/me` | `401` |

### Test a bad token (curl)
```bash
curl http://127.0.0.1:8000/users/me \
  -H "Authorization: Bearer this.is.not.a.real.token"
```

### Test duplicate registration (curl)
```bash
# Run twice — second call should return 409
curl -X POST http://127.0.0.1:8000/register \
  -H "Content-Type: application/json" \
  -d '{"email": "duplicate@example.com", "password": "pass"}'
```
