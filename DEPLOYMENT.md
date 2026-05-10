# VPS Deployment Guide - $5 Linode/DigitalOcean/Vultr

Complete step-by-step guide for deploying URL Shortener on a $5/month VPS.

## Prerequisites

- VPS with 1GB RAM, 1 CPU (e.g., Linode Nanode, DigitalOcean Droplet, Vultr Regular)
- Ubuntu 22.04 LTS (recommended)
- SSH access to VPS
- Domain name (optional but recommended)

---

## Step 1: Initial VPS Setup

### 1.1 SSH into VPS

```bash
ssh root@your_vps_ip
```

### 1.2 Update System

```bash
apt update
apt upgrade -y
apt install -y build-essential curl wget git
```

### 1.3 Disable Root Login (Security)

```bash
# Create new user
adduser deploy
usermod -aG sudo deploy

# Setup SSH key (on local machine, generate key first if needed)
ssh-copy-id -i ~/.ssh/id_rsa.pub deploy@your_vps_ip

# Edit SSH config
sudo nano /etc/ssh/sshd_config

# Change these lines:
# PermitRootLogin no
# PasswordAuthentication no
# PubkeyAuthentication yes

sudo systemctl restart sshd
```

Now use: `ssh deploy@your_vps_ip`

---

## Step 2: Install Python and PostgreSQL

### 2.1 Install Python

```bash
sudo apt install -y python3 python3-pip python3-venv python3-dev
python3 --version
pip3 --version
```

### 2.2 Install PostgreSQL

```bash
sudo apt install -y postgresql postgresql-contrib libpq-dev

# Start and enable PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Check status
sudo systemctl status postgresql
```

---

## Step 3: Setup PostgreSQL Database

### 3.1 Create Database

```bash
# Switch to postgres user
sudo -u postgres psql

# In psql prompt:
CREATE DATABASE url_shortener;

# Create dedicated user (more secure than using postgres)
CREATE USER url_user WITH PASSWORD 'your_secure_password_here';

# Grant privileges
ALTER ROLE url_user SET client_encoding TO 'utf8';
ALTER ROLE url_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE url_user SET default_transaction_deferrable TO on;
ALTER ROLE url_user SET default_transaction_deferrable TO on;
GRANT ALL PRIVILEGES ON DATABASE url_shortener TO url_user;

# Exit psql
\q
```

### 3.2 Create Tables

Connect to database and create tables:

```bash
sudo -u postgres psql url_shortener
```

Then run:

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

\q
```

### 3.3 Verify Connection

```bash
psql -U url_user -h localhost -d url_shortener -c "SELECT NOW();"
```

Should return current timestamp without errors.

---

## Step 4: Deploy URL Shortener

### 4.1 Clone/Copy Application

```bash
# Create app directory
sudo mkdir -p /opt/url-shortener
sudo chown deploy:deploy /opt/url-shortener
cd /opt/url-shortener

# Option A: Clone from Git (if you have a repo)
# git clone git@github.com:yourusername/url-shortener.git .

# Option B: Copy files manually
# scp -r local/path/* deploy@vps:/opt/url-shortener/
```

### 4.2 Create Virtual Environment

```bash
cd /opt/url-shortener
python3 -m venv venv
source venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
```

### 4.3 Configure Environment

```bash
# Create .env from template
cp .env.example .env

# Edit .env
nano .env
```

Set these values:

```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=url_shortener
DB_USER=url_user
DB_PASSWORD=your_secure_password_here
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
BASE_DOMAIN=https://your_domain.com
```

### 4.4 Test Application

```bash
source venv/bin/activate
python server.py

# In another SSH session:
curl http://localhost:8000/api/health
```

Should return: `{"status": "healthy", ...}`

Stop with Ctrl+C

---

## Step 5: Setup Systemd Service

### 5.1 Create Service File

```bash
sudo nano /etc/systemd/system/url-shortener.service
```

Paste:

```ini
[Unit]
Description=URL Shortener Service
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=deploy
WorkingDirectory=/opt/url-shortener
Environment="PATH=/opt/url-shortener/venv/bin"
ExecStart=/opt/url-shortener/venv/bin/python server.py
Restart=always
RestartSec=5
StandardOutput=journal
StandardError=journal

# Increase performance
CPUAccounting=true
MemoryAccounting=true

[Install]
WantedBy=multi-user.target
```

### 5.2 Enable and Start Service

```bash
sudo systemctl daemon-reload
sudo systemctl enable url-shortener
sudo systemctl start url-shortener

# Check status
sudo systemctl status url-shortener

# View logs
sudo journalctl -u url-shortener -f
```

To stop: `sudo systemctl stop url-shortener`
To restart: `sudo systemctl restart url-shortener`

---

## Step 6: Install and Configure Nginx

### 6.1 Install Nginx

```bash
sudo apt install -y nginx

sudo systemctl start nginx
sudo systemctl enable nginx
```

### 6.2 Create Nginx Configuration

```bash
sudo nano /etc/nginx/sites-available/url-shortener
```

Paste:

```nginx
server {
    listen 80;
    server_name your_domain.com www.your_domain.com;
    client_max_body_size 10M;

    # Redirect to HTTPS (after SSL setup)
    # return 301 https://$server_name$request_uri;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 10s;
        proxy_send_timeout 15s;
        proxy_read_timeout 15s;
    }

    # Logging
    access_log /var/log/nginx/url-shortener.access.log;
    error_log /var/log/nginx/url-shortener.error.log;
}
```

### 6.3 Enable Site

```bash
sudo ln -s /etc/nginx/sites-available/url-shortener /etc/nginx/sites-enabled/

# Test config
sudo nginx -t

# Reload
sudo systemctl reload nginx
```

Test: Visit `http://your_domain.com`

---

## Step 7: Setup HTTPS with Let's Encrypt

### 7.1 Install Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

### 7.2 Get Certificate

```bash
sudo certbot --nginx -d your_domain.com -d www.your_domain.com
```

Says yes to all prompts:
- Agree to terms
- Share email
- Redirect HTTP to HTTPS: **Yes**

### 7.3 Verify Auto-Renewal

```bash
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer

# Test renewal (dry run)
sudo certbot renew --dry-run
```

---

## Step 8: Firewall Configuration

```bash
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw status
```

---

## Step 9: Monitoring and Logs

### View Application Logs

```bash
# Real-time
sudo journalctl -u url-shortener -f

# Last 50 lines
sudo journalctl -u url-shortener -n 50

# Today's logs
sudo journalctl -u url-shortener --since today

# Specific time range
sudo journalctl -u url-shortener --since "2024-05-10" --until "2024-05-11"
```

### View Nginx Logs

```bash
# Access logs
tail -f /var/log/nginx/url-shortener.access.log

# Error logs
tail -f /var/log/nginx/url-shortener.error.log
```

### Database Stats

```bash
sudo -u postgres psql url_shortener << EOF
SELECT 
    'd'::text as table_name, 
    pg_size_pretty(pg_total_relation_size('urls')) as size
UNION ALL
SELECT 
    'clicks', 
    pg_size_pretty(pg_total_relation_size('clicks'));
EOF
```

---

## Step 10: Performance Tuning

### 10.1 PostgreSQL Connection Pooling (pgBouncer)

For high traffic (optional):

```bash
sudo apt install -y pgbouncer

# Configure /etc/pgbouncer/pgbouncer.ini
# Update your .env to use: DB_HOST=127.0.0.1:6432
```

### 10.2 Nginx Caching

Add to Nginx config:

```nginx
# Add after server_name line
proxy_cache_path /var/cache/nginx levels=1:2 keys_zone=url_cache:10m 
    max_size=1g inactive=60m use_temp_path=off;

# In location block:
proxy_cache url_cache;
proxy_cache_valid 200 2h;
proxy_cache_use_stale error timeout updating http_500 http_502 http_503 http_504;
```

### 10.3 Limits

Add to server block (Nginx config):

```nginx
# Rate limiting (max 100 requests per 10 seconds per IP)
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/s;
limit_req zone=api_limit burst=200 nodelay;
```

---

## Step 11: Backup Strategy

### 11.1 PostgreSQL Incremental Backup

```bash
# Create backups directory
mkdir -p /backups
cd /backups

# Weekly full backup
sudo -u postgres pg_dump url_shortener > url_shortener_$(date +%Y%m%d).sql

# Add to crontab:
sudo nano /etc/cron.d/url-shortener-backup
```

Add:
```
# Weekly database backup (Sunday at 3 AM)
0 3 * * 0 postgres /usr/bin/pg_dump url_shortener > /backups/url_shortener_$(date +\%Y\%m\%d).sql

# Keep only last 4 backups
0 4 * * 0 /usr/bin/find /backups -name "*.sql" -mtime +30 -delete
```

### 11.2 remote Backup (Optional)

```bash
# Install rclone for cloud backup
# Copy backups to S3/Google Drive/Dropbox

sudo apt install -y rclone
```

---

## Troubleshooting

### Service won't start

```bash
# Check for errors
sudo systemctl status url-shortener
sudo journalctl -u url-shortener -n 20

# Try running manually to see errors
cd /opt/url-shortener
source venv/bin/activate
python server.py
```

### Database connection errors

```bash
# Test connection
psql -U url_user -h localhost -d url_shortener -c "SELECT 1;"

# Check PostgreSQL is running
sudo systemctl status postgresql

# Check firewall
sudo ufw show added
```

### Nginx not proxying

```bash
# Test Nginx config
sudo nginx -t

# Check if app is running
curl http://127.0.0.1:8000/api/health

# Check Nginx error logs
sudo tail -f /var/log/nginx/url-shortener.error.log
```

### Out of memory

```bash
# Check memory usage
free -h
ps aux | sort -k 3 -r | head -5

# Increase swap if needed
sudo fallocate -l 1G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## Checklist

- [ ] VPS running Ubuntu 22.04 LTS
- [ ] SSH key authentication configured
- [ ] Python 3.8+ installed
- [ ] PostgreSQL installed and running
- [ ] Database and user created
- [ ] URL Shortener code deployed
- [ ] Virtual environment and dependencies installed
- [ ] .env file configured
- [ ] Systemd service created and running
- [ ] Nginx installed and configured
- [ ] SSL certificate installed (Let's Encrypt)
- [ ] Firewall configured
- [ ] Backup strategy in place
- [ ] Logs accessible and monitored
- [ ] Health check returns healthy status

---

## Cost Analysis

**Monthly cost for $5 VPS:**
- Compute: $5/month
- Storage: Included (typically 25GB SSD)
- Bandwidth: Typically 1TB included (unlimited on some providers)
- Domain: ~$10/year (~$0.83/month)
- SSL Certificate: FREE (Let's Encrypt)

**Total: ~$6/month**

Capacity:
- Handles 50+ concurrent connections
- Supports millions of short URLs
- Can handle thousands of clicks per day

---

## Scale Beyond $5

When you need to scale:

1. **Increase VPS size** (~$10-15/month)
2. **Add Redis cache** (separate $3-5 instance)
3. **Use managed PostgreSQL** ($15+/month)
4. **Add CDN** (Cloudflare Free tier included)
5. **Load balancing** (multiple VPS instances)

---

## Resources

- Nginx Docs: https://nginx.org/en/docs/
- PostgreSQL Docs: https://www.postgresql.org/docs/
- Certbot Guide: https://certbot.eff.org/
- Linux Performance: https://linux.die.net/

---

**Congratulations! Your URL Shortener is now live on the internet! 🚀**
