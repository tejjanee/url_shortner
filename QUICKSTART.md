# Quick Start Guide

## 5-Minute Setup (Windows)

### 1. Have PostgreSQL Running

- PostgreSQL service should be running
- Database `url_shortener` created
- Tables created (you already did this ✓)

### 2. Run Setup Script

```bash
cd "C:\Users\tejar\Desktop\System design,Back-end,aws,python\URL_SHORTNER"
setup.bat
```

This will:
- Create Python virtual environment
- Install dependencies
- Create `.env` file

### 3. Configure Database

Edit `.env`:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=url_shortener
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here
```

### 4. Start Server

```bash
python server.py
```

You should see:
```
INFO - URL Shortener Server starting on 0.0.0.0:8000
INFO - Visit http://localhost:8000/ for API documentation
```

### 5. Test It

Open new terminal:
```bash
python test_api.py
```

This runs automated tests and shows results.

---

## Manual API Testing

### Test 1: Create Short URL

```bash
curl -X POST http://localhost:8000/api/shorten ^
  -H "Content-Type: application/json" ^
  -d "{\"url\": \"https://www.example.com/very/long/url\"}"
```

**Response**:
```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456"
}
```

### Test 2: Redirect

```bash
# Using curl -L to follow redirect
curl -L http://localhost:8000/abc123
```

This should take you to the original URL and record a click.

### Test 3: Check Analytics

```bash
curl http://localhost:8000/api/analytics/abc123
```

**Response**:
```json
{
  "total_clicks": 1,
  "unique_visitors": 1,
  "top_referrers": [...],
  "clicks_over_time": [...]
}
```

---

## Troubleshooting

### Error: "connection refused"

```bash
# Check if PostgreSQL is running
# Open Services app and look for "postgresql-x64-15" or similar

# Or check from command line:
netstat -an | find "5432"
```

### Error: "could not connect to server"

Edit `.env` and verify:
```
DB_USER=postgres
DB_PASSWORD=<your actual password>
```

Test PostgreSQL connection:
```bash
psql -U postgres -h localhost -d url_shortener
```

### Error: "relation 'urls' does not exist"

Tables weren't created. Run these in pgAdmin:

```sql
CREATE TABLE urls(
    id SERIAL PRIMARY KEY,
    short_code VARCHAR(10) UNIQUE NOT NULL,
    original_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE clicks(
    id SERIAL PRIMARY KEY,
    url_id INTEGER REFERENCES urls(id),
    clicked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(50),
    user_agent TEXT,
    referer TEXT
);

CREATE INDEX idx_short_code ON urls(short_code);
```

---

## Common Curl Commands

### Create with custom code

```bash
curl -X POST http://localhost:8000/api/shorten ^
  -H "Content-Type: application/json" ^
  -d "{\"url\": \"https://example.com\", \"custom_code\": \"mycode\"}"
```

### Get URL info

```bash
curl http://localhost:8000/api/info/abc123
```

### List URLs with pagination

```bash
curl "http://localhost:8000/api/urls?limit=10&offset=0"
```

### Health check

```bash
curl http://localhost:8000/api/health
```

---

## Next: Deploy to VPS

Once working locally, see the **deployment section** in [README.md](README.md#deployment-on-5-vps)

Key steps:
1. SSH into VPS
2. Install Python and PostgreSQL
3. Copy files
4. Configure systemd service
5. Setup Nginx reverse proxy
6. Get HTTPS certificate from Let's Encrypt

---

## Need Help?

1. Check server logs: Look at terminal where `python server.py` is running
2. Test database: Run `psql -U postgres -d url_shortener` in command line
3. Check firewall: Make sure port 8000 is accessible
4. Read detailed docs: See [README.md](README.md)
