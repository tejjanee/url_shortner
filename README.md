# URL Shortener - Phase Project

A production-ready URL shortener built with pure Python (no framework) and PostgreSQL, with click tracking and analytics. Designed for deployment on a $5 VPS.

## Features

✅ **URL Shortening**

- Create short, memorable URLs from long original URLs
- Custom short codes support
- Alphanumeric short codes (6 characters by default)

✅ **Redirect Tracking**

- Track every click on shortened URLs
- Capture IP address, user agent, and referrer
- Timestamp for each click

✅ **Analytics**

- Total click count per URL
- Unique visitor count
- Top referrers
- Click history over last 30 days

✅ **Pure Python HTTP Server**

- No framework (Flask/Django) - direct http.server
- Lightweight, minimal dependencies
- Full REST API

✅ **PostgreSQL Backend**

- Efficient indexing on short codes
- Proper foreign key relationships
- Normalized schema

---

## Project Structure

```
URL_SHORTNER/
├── config.py              # Configuration & environment variables
├── db.py                  # Database operations & queries
├── utils.py               # Helper functions
├── handlers.py            # Request handlers & business logic
├── server.py              # HTTP server (no framework)
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

---

## Setup Instructions

### Prerequisites

1. **PostgreSQL** installed and running
2. **Python 3.7+**
3. **pip** (Python package manager)

### Step 1: Database Setup

You've already created the tables:

```sql
-- Table 1: urls
CREATE TABLE urls(
    id SERIAL PRIMARY KEY,
    short_code VARCHAR(10) UNIQUE NOT NULL,
    original_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table 2: clicks
CREATE TABLE clicks(
    id SERIAL PRIMARY KEY,
    url_id INTEGER REFERENCES urls(id),
    clicked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(50),
    user_agent TEXT,
    referer TEXT
);

-- Create index for fast lookups
CREATE INDEX idx_short_code ON urls(short_code);
```

✅ **Status**: Database ready!

### Step 2: Python Environment Setup

```bash
# Navigate to project directory
cd "C:\Users\tejar\Desktop\System design,Back-end,aws,python\URL_SHORTNER"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Environment Configuration

```bash
# Copy example to .env
copy .env.example .env

# Edit .env with your PostgreSQL credentials
# Update these values:
DB_HOST=localhost
DB_PORT=5432
DB_NAME=url_shortener
DB_USER=postgres
DB_PASSWORD=your_actual_password_here
```

### Step 4: Start the Server

```bash
python server.py
```

You should see:

```
INFO - URL Shortener Server starting on 0.0.0.0:8000
INFO - Visit http://localhost:8000/ for API documentation
```

---

## API Documentation

### 1. Create Short URL

**Endpoint**: `POST /api/shorten`

**Request**:

```json
{
  "url": "https://example.com/very/long/url/that/is/annoying"
}
```

**With Custom Short Code**:

```json
{
  "url": "https://example.com/very/long/url",
  "custom_code": "mycode123"
}
```

**Response** (201 Created):

```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456"
}
```

**cURL Example**:

```bash
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/very/long/url"}'
```

---

### 2. Redirect to Original URL

**Endpoint**: `GET /{short_code}`

**Example**:

```
GET /abc123
```

**Response**:

- 302 redirect to original URL
- Automatically records click with visitor info

**cURL Example**:

```bash
curl -L http://localhost:8000/abc123
```

---

### 3. Get URL Information

**Endpoint**: `GET /api/info/{short_code}`

**Response** (200 OK):

```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456"
}
```

**cURL Example**:

```bash
curl http://localhost:8000/api/info/abc123
```

---

### 4. Get Analytics

**Endpoint**: `GET /api/analytics/{short_code}`

**Response** (200 OK):

```json
{
  "url_id": 1,
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456",
  "total_clicks": 156,
  "unique_visitors": 89,
  "top_referrers": [
    { "referer": "https://twitter.com", "count": 45 },
    { "referer": "https://reddit.com", "count": 32 },
    { "referer": null, "count": 79 }
  ],
  "clicks_over_time": [
    { "day": "2024-05-10", "clicks": 25 },
    { "day": "2024-05-09", "clicks": 18 },
    { "day": "2024-05-08", "clicks": 12 }
  ]
}
```

**cURL Example**:

```bash
curl http://localhost:8000/api/analytics/abc123
```

---

### 5. List All Short URLs

**Endpoint**: `GET /api/urls`

**Query Parameters**:

- `limit`: Number of results (default: 50, max: 100)
- `offset`: Pagination offset (default: 0)

**Response** (200 OK):

```json
{
  "urls": [
    {
      "id": 1,
      "short_code": "abc123",
      "short_url": "http://localhost:8000/abc123",
      "original_url": "https://example.com/url1",
      "created_at": "2024-05-10 14:30:45.123456",
      "click_count": 156
    },
    {
      "id": 2,
      "short_code": "xyz789",
      "short_url": "http://localhost:8000/xyz789",
      "original_url": "https://example.com/url2",
      "created_at": "2024-05-09 10:15:20.654321",
      "click_count": 89
    }
  ],
  "limit": 50,
  "offset": 0,
  "count": 2
}
```

**cURL Example**:

```bash
curl "http://localhost:8000/api/urls?limit=20&offset=0"
```

---

### 6. Health Check

**Endpoint**: `GET /api/health`

**Response** (200 OK):

```json
{
  "status": "healthy",
  "database_time": "2024-05-10 14:30:45.123456"
}
```

**cURL Example**:

```bash
curl http://localhost:8000/api/health
```

---

## Testing with cURL

### Test 1: Create a short URL

```bash
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.google.com/search?q=python+programming"}'
```

### Test 2: Get the short URL info

```bash
curl http://localhost:8000/api/info/abc123
```

### Test 3: Redirect and record click

```bash
curl -L http://localhost:8000/abc123
```

### Test 4: Check analytics

```bash
curl http://localhost:8000/api/analytics/abc123
```

### Test 5: List all URLs

```bash
curl http://localhost:8000/api/urls
```

---

## Error Handling

### Response Codes

| Code | Meaning      | Example                   |
| ---- | ------------ | ------------------------- |
| 200  | OK           | GET requests successful   |
| 201  | Created      | URL successfully created  |
| 302  | Redirect     | Redirect to original URL  |
| 400  | Bad Request  | Invalid URL format        |
| 404  | Not Found    | Short code doesn't exist  |
| 409  | Conflict     | Short code already exists |
| 500  | Server Error | Database error            |

### Common Errors

**Invalid URL**:

```json
{
  "error": "Invalid URL format"
}
```

**Short code exists**:

```json
{
  "error": "Short code \"mycode\" already taken"
}
```

**Short code not found**:

```json
{
  "error": "Short URL not found"
}
```

---

## Deployment on $5 VPS

### Step 1: VPS Setup (e.g., DigitalOcean, Linode, Vultr)

```bash
# SSH into your VPS
ssh root@your_vps_ip

# Update system
apt update && apt upgrade -y

# Install Python and PostgreSQL
apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib

# Start PostgreSQL
systemctl start postgresql
systemctl enable postgresql
```

### Step 2: Create PostgreSQL Database

```bash
# Switch to postgres user
sudo -i -u postgres

# Create database
createdb url_shortener

# Create postgres user (if not exists)
# sudo -u postgres createuser your_username

# Exit back to root
exit
```

### Step 3: Configure PostgreSQL

```bash
# Edit PostgreSQL config to allow local connections
sudo nano /etc/postgresql/*/main/postgresql.conf

# Make sure listen_addresses = 'localhost'

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Step 4: Deploy URL Shortener

```bash
# Create app directory
mkdir -p /opt/url-shortener
cd /opt/url-shortener

# Clone or copy your files here
# (Use SCP or git clone)

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 5: Configure Environment

```bash
# Create .env file
nano .env

# Add these settings:
DB_HOST=localhost
DB_PORT=5432
DB_NAME=url_shortener
DB_USER=postgres
DB_PASSWORD=your_secure_password
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
BASE_DOMAIN=http://your_domain.com
```

### Step 6: Run with Systemd (Auto-start)

Create `/etc/systemd/system/url-shortener.service`:

```bash
sudo nano /etc/systemd/system/url-shortener.service
```

Add:

```ini
[Unit]
Description=URL Shortener Service
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/url-shortener
Environment="PATH=/opt/url-shortener/venv/bin"
ExecStart=/opt/url-shortener/venv/bin/python server.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Then:

```bash
# Enable and start service
sudo systemctl enable url-shortener
sudo systemctl start url-shortener

# Check status
sudo systemctl status url-shortener
```

### Step 7: Setup Nginx Reverse Proxy

```bash
# Install Nginx
apt install -y nginx

# Create Nginx config
sudo nano /etc/nginx/sites-available/url-shortener
```

Add:

```nginx
server {
    listen 80;
    server_name your_domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable:

```bash
sudo ln -s /etc/nginx/sites-available/url-shortener /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 8: Setup HTTPS (Let's Encrypt)

```bash
# Install certbot
apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d your_domain.com

# Auto-renewal is enabled by default
```

---

## Monitoring and Logs

### View Application Logs

```bash
# Real-time logs
sudo journalctl -u url-shortener -f

# Last 100 lines
sudo journalctl -u url-shortener -n 100

# Specific time range
sudo journalctl -u url-shortener --since "2024-05-10" --until "2024-05-11"
```

### Database Health

```bash
# Check database size
sudo -u postgres psql -c "
SELECT datname, pg_size_pretty(pg_database_size(datname))
FROM pg_database
WHERE datname = 'url_shortener';"

# Check table statistics
sudo -u postgres psql url_shortener -c "
SELECT tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename))
FROM pg_tables
WHERE schemaname = 'public';"
```

---

## Performance Tips

1. **Index Optimization**: The `idx_short_code` index on `urls(short_code)` is crucial for fast redirects

2. **Connection Pooling** (for future enhancement):
   - Consider `pgBouncer` for connection pooling on VPS

3. **Database Queries**:
   - Most queries use proper indexing
   - Analytics queries are optimized with GROUP BY

4. **Caching** (future):
   - Add Redis for frequently accessed URLs
   - Cache analytics for 5 minutes

---

## Security Considerations

1. **PostgreSQL User**:
   - Create dedicated user (not postgres root)
   - Restrict permissions to url_shortener database only

2. **Environment Variables**:
   - Never commit `.env` to version control
   - Use strong DATABASE passwords
   - Regenerate in production

3. **SQL Injection**:
   - All queries use parameterized statements
   - No string concatenation in SQL

4. **Input Validation**:
   - URL format validation
   - Short code alphanumeric only
   - Length limits enforced

5. **CORS**:
   - Currently allows all origins (`*`)
   - Production: Restrict to specific domains

---

## Troubleshooting

### Issue: "Connection refused" error

```bash
# Check if PostgreSQL is running
sudo systemctl status postgresql

# Check if Python server is running
ps aux | grep server.py

# Check port 8000 is available
sudo lsof -i :8000
```

### Issue: "Short code already exists"

```bash
# Check database for duplicates
sudo -u postgres psql url_shortener -c "SELECT * FROM urls WHERE short_code = 'abc123';"
```

### Issue: Analytics not showing clicks

```bash
# Check clicks table
sudo -u postgres psql url_shortener -c "SELECT COUNT(*) FROM clicks;"

# Check for errors in logs
sudo journalctl -u url-shortener -f
```

---

## Next Steps & Enhancements

### Phase 2 Enhancements:

- [ ] User authentication & API keys
- [ ] Redis caching layer for high traffic
- [ ] Custom expiration dates for URLs
- [ ] QR code generation for short URLs
- [ ] Admin dashboard
- [ ] Rate limiting
- [ ] Bulk URL import/export
- [ ] URL preview before redirect
- [ ] Integration with Slack/Discord webhooks

### Phase 3:

- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Geo-location tracking in analytics
- [ ] Direct S3 integration for large-scale analytics

---

## File Descriptions

### `config.py`

- Loads environment variables from `.env`
- Centralized configuration management
- Database connection string construction

### `db.py`

- Database connection management with context managers
- CRUD operations for URLs
- Click recording
- Analytics queries
- Health check function

### `utils.py`

- Short code generation (random alphanumeric)
- URL validation
- Request header parsing
- JSON response formatting
- Client IP extraction (handles proxies)

### `handlers.py`

- Business logic for all endpoints
- Input validation & error handling
- Response formatting
- Analytics aggregation

### `server.py`

- Pure Python HTTP server (http.server)
- Route parsing and dispatching
- Request/response handling
- No external web framework

---

## Support & Issues

For debugging:

1. Check logs: `sudo journalctl -u url-shortener -f`
2. Test database: `sudo -u postgres psql url_shortener`
3. Test API: `curl http://localhost:8000/api/health`
4. Check firewall: `sudo ufw allow 80` and `sudo ufw allow 443`

---

## License

This project is open source. Feel free to modify and deploy!

---

**Happy URL Shortening! 🚀**
