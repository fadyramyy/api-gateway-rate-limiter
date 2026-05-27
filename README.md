# API Gateway Rate Limiter

A FastAPI project that works as a small API gateway. It protects upstream API calls using API keys, applies rate limits per key, logs requests, and exposes admin usage statistics.

## Why I built this

This project was built to practice backend API concepts that are common in real systems:

- API key authentication
- Per-client rate limiting
- Request logging
- Admin-only endpoints
- Usage statistics
- Proxying requests to upstream APIs
- Clean FastAPI project structure

## Tech Stack

- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- HTTPX
- Uvicorn
- Pytest

## Project Structure

```txt
api-gateway-rate-limiter/
├── app/
│   ├── routers/
│   │   ├── api_keys.py
│   │   ├── gateway.py
│   │   └── stats.py
│   ├── services/
│   │   ├── logger.py
│   │   └── rate_limiter.py
│   ├── config.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
├── tests/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Features

### 1. Admin API key management

Admins can create API keys for clients. The raw API key is shown only once when created. The database stores a SHA-256 hash instead of the raw key.

### 2. API key authentication

Clients must send their key using the `X-API-Key` header.

### 3. Rate limiting

Each API key has its own rate limit. If the client exceeds the allowed number of requests within the configured time window, the API returns `429 Too Many Requests`.

### 4. Gateway proxy endpoint

Clients send a request to the gateway. The gateway calls the target upstream API and returns the response.

### 5. Request logging and usage statistics

Every proxied request is logged with method, path, status code, client IP, and user agent. Admins can view usage summaries and request logs.

## Installation

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/api-gateway-rate-limiter.git
cd api-gateway-rate-limiter
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

Activate it:

```bash
# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create environment file

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Then edit `.env` if needed:

```env
APP_NAME="API Gateway Rate Limiter"
DATABASE_URL="sqlite:///./gateway.db"
ADMIN_TOKEN="change-this-admin-token"
DEFAULT_RATE_LIMIT=10
RATE_LIMIT_WINDOW_SECONDS=60
```

### 5. Run the app

```bash
uvicorn app.main:app --reload
```

Open Swagger docs:

```txt
http://127.0.0.1:8000/docs
```

## Example Usage

### Health check

```bash
curl http://127.0.0.1:8000/health
```

### Create an API key

```bash
curl -X POST "http://127.0.0.1:8000/api-keys" \
  -H "Content-Type: application/json" \
  -H "X-Admin-Token: change-this-admin-token" \
  -d '{"owner_name":"demo-client","rate_limit":5}'
```

Example response:

```json
{
  "id": 1,
  "owner_name": "demo-client",
  "api_key": "ak_example_key_shown_once",
  "key_prefix": "ak_example",
  "rate_limit": 5,
  "is_active": true,
  "created_at": "2026-01-01T10:00:00"
}
```

Save the returned `api_key`. You need it for gateway requests.

### Call an upstream API through the gateway

```bash
curl -X POST "http://127.0.0.1:8000/gateway/proxy" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: YOUR_API_KEY_HERE" \
  -d '{
    "target_url": "https://httpbin.org/get",
    "method": "GET"
  }'
```

### View usage summary

```bash
curl "http://127.0.0.1:8000/stats/summary" \
  -H "X-Admin-Token: change-this-admin-token"
```

### View request logs

```bash
curl "http://127.0.0.1:8000/stats/logs" \
  -H "X-Admin-Token: change-this-admin-token"
```

## Main Endpoints

| Method | Endpoint | Description | Auth |
|---|---|---|---|
| GET | `/health` | Check service health | None |
| POST | `/api-keys` | Create new API key | Admin token |
| GET | `/api-keys` | List API keys | Admin token |
| PATCH | `/api-keys/{id}/disable` | Disable API key | Admin token |
| PATCH | `/api-keys/{id}/enable` | Enable API key | Admin token |
| POST | `/gateway/proxy` | Proxy a request to an upstream API | API key |
| GET | `/stats/summary` | View usage summary | Admin token |
| GET | `/stats/logs` | View request logs | Admin token |

## Interview Explanation

I built a small API gateway that protects access to upstream APIs. Clients authenticate using API keys, and each key has its own rate limit. The gateway logs every request and gives the admin usage statistics. This helped me understand how APIs are exposed safely, how rate limiting works, and how backend services track client usage.

## Possible Improvements

- Replace SQLite with PostgreSQL
- Add Redis-based rate limiting
- Add Docker support
- Add user accounts and JWT authentication
- Add a small frontend dashboard
- Add async background cleanup for old logs
