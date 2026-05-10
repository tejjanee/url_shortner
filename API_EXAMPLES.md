# API Request Examples

Complete examples of all API endpoints in multiple formats.

## Table of Contents

1. [Create Short URL](#create-short-url)
2. [Redirect (with click tracking)](#redirect)
3. [Get URL Info](#get-url-info)
4. [Get Analytics](#get-analytics)
5. [List URLs](#list-urls)
6. [Health Check](#health-check)

---

## Create Short URL

Generate a new short URL for a long original URL.

### cURL

```bash
# Basic - auto-generate short code
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.example.com/very/long/path/with/many/parameters?foo=bar&baz=qux"
  }'

# With custom short code
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://www.example.com/another/long/url",
    "custom_code": "mycode123"
  }'
```

### Python (requests)

```python
import requests

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

# Auto-generate short code
response = requests.post(
    f"{API_URL}/shorten",
    json={"url": "https://www.example.com/very/long/url"}
)

if response.status_code == 201:
    data = response.json()
    print(f"Short URL: {data['short_url']}")
    print(f"Short Code: {data['short_code']}")
else:
    print(f"Error: {response.json()}")

# With custom code
response = requests.post(
    f"{API_URL}/shorten",
    json={
        "url": "https://www.example.com/long/url",
        "custom_code": "mycustom"
    }
)
```

### JavaScript (Fetch API)

```javascript
const BASE_URL = "http://localhost:8000";
const API_URL = `${BASE_URL}/api`;

// Auto-generate short code
async function createShortURL(originalURL) {
  const response = await fetch(`${API_URL}/shorten`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ url: originalURL })
  });

  if (response.ok) {
    const data = await response.json();
    console.log(`Short URL: ${data.short_url}`);
    return data;
  } else {
    const error = await response.json();
    console.error(`Error: ${error.error}`);
  }
}

// Usage
createShortURL("https://www.example.com/very/long/url");

// With custom code
async function createCustomShortURL(originalURL, customCode) {
  const response = await fetch(`${API_URL}/shorten`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      url: originalURL,
      custom_code: customCode
    })
  });
  return await response.json();
}
```

### JavaScript (Axios)

```javascript
import axios from 'axios';

const API_URL = "http://localhost:8000/api";

async function createShortURL(originalURL, customCode = null) {
  try {
    const response = await axios.post(`${API_URL}/shorten`, {
      url: originalURL,
      ...(customCode && { custom_code: customCode })
    });
    console.log(response.data);
  } catch (error) {
    console.error(error.response.data);
  }
}

// Usage
createShortURL("https://www.example.com/long/url");
```

### Python (built-in urllib)

```python
import json
import urllib.request

url = 'http://localhost:8000/api/shorten'
data = json.dumps({
    'url': 'https://www.example.com/very/long/url',
    'custom_code': 'optional'
}).encode('utf-8')

request = urllib.request.Request(
    url,
    data=data,
    headers={'Content-Type': 'application/json'},
    method='POST'
)

try:
    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read().decode())
        print(result)
except urllib.error.HTTPError as e:
    print(f"Error: {e.read().decode()}")
```

### PHP

```php
<?php
$url = 'http://localhost:8000/api/shorten';
$data = json_encode([
    'url' => 'https://www.example.com/very/long/url'
]);

$options = [
    'http' => [
        'method' => 'POST',
        'header' => 'Content-Type: application/json',
        'content' => $data
    ]
];

$context = stream_context_create($options);
$response = file_get_contents($url, false, $context);
$result = json_decode($response, true);

if (isset($result['short_url'])) {
    echo "Short URL: " . $result['short_url'];
} else {
    echo "Error: " . $result['error'];
}
?>
```

### Response

```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456"
}
```

---

## Redirect

Follow a short URL and automatically record click.

### cURL

```bash
# Follow redirect (-L flag)
curl -L http://localhost:8000/abc123

# Show headers only (no actual redirect)
curl -i http://localhost:8000/abc123

# With custom headers (simulating browser)
curl -L http://localhost:8000/abc123 \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)" \
  -H "Referer: https://twitter.com"
```

### Python

```python
import requests

# Follow redirect
response = requests.get('http://localhost:8000/abc123', allow_redirects=True)
print(f"Final URL: {response.url}")
print(f"Click recorded from: {response.request.headers.get('User-Agent')}")

# Don't follow redirect (just get Location header)
response = requests.head('http://localhost:8000/abc123', allow_redirects=False)
location = response.headers.get('Location')
print(f"Redirects to: {location}")
```

### JavaScript

```javascript
// In a browser, simply use:
window.location.href = 'http://localhost:8000/abc123';

// Or with fetch (won't actually redirect in browser due to CORS):
async function followShortURL(shortCode) {
  const response = await fetch(`http://localhost:8000/${shortCode}`, 
  { 
    redirect: 'follow'
  });
  console.log(response.url);
}
```

---

## Get URL Info

Retrieve information about a short URL without redirecting.

### cURL

```bash
curl http://localhost:8000/api/info/abc123
```

### Python

```python
import requests

response = requests.get('http://localhost:8000/api/info/abc123')
data = response.json()

print(f"Short Code: {data['short_code']}")
print(f"Original URL: {data['original_url']}")
print(f"Created: {data['created_at']}")
```

### JavaScript

```javascript
fetch('http://localhost:8000/api/info/abc123')
  .then(res => res.json())
  .then(data => {
    console.log(`Original URL: ${data.original_url}`);
    console.log(`Created: ${data.created_at}`);
  });
```

### Response

```json
{
  "short_code": "abc123",
  "short_url": "http://localhost:8000/abc123",
  "original_url": "https://www.example.com/very/long/url",
  "created_at": "2024-05-10 14:30:45.123456"
}
```

---

## Get Analytics

Retrieve click statistics and visitor information.

### cURL

```bash
curl http://localhost:8000/api/analytics/abc123

# Pretty print (with jq)
curl http://localhost:8000/api/analytics/abc123 | jq '.'
```

### Python

```python
import requests
from datetime import datetime

response = requests.get('http://localhost:8000/api/analytics/abc123')
analytics = response.json()

print(f"Total Clicks: {analytics['total_clicks']}")
print(f"Unique Visitors: {analytics['unique_visitors']}")

print("\nTop Referrers:")
for ref in analytics['top_referrers'][:5]:
    source = ref['referer'] or 'Direct'
    print(f"  {source}: {ref['count']} clicks")

print("\nClicks Over Time (Last 7 days):")
for day_data in analytics['clicks_over_time'][:7]:
    print(f"  {day_data['day']}: {day_data['clicks']} clicks")
```

### JavaScript

```javascript
async function getAnalytics(shortCode) {
  const response = await fetch(`http://localhost:8000/api/analytics/${shortCode}`);
  const data = await response.json();

  console.log(`Total: ${data.total_clicks}, Unique: ${data.unique_visitors}`);
  
  // Display chart data (can use Chart.js, D3, etc)
  const chartData = data.clicks_over_time.map(d => ({
    date: d.day,
    clicks: d.clicks
  }));
  
  return chartData;
}
```

### HTML/Display Example

```html
<div id="analytics">
  <h3>Analytics for <span id="shortCode"></span></h3>
  <div class="stats">
    <div class="stat">
      <label>Total Clicks</label>
      <p id="totalClicks">0</p>
    </div>
    <div class="stat">
      <label>Unique Visitors</label>
      <p id="uniqueVisitors">0</p>
    </div>
  </div>
  <h4>Top Referrers</h4>
  <ul id="referrersList"></ul>
</div>

<script>
async function displayAnalytics(shortCode) {
  const response = await fetch(`/api/analytics/${shortCode}`);
  const data = await response.json();
  
  document.getElementById('shortCode').textContent = shortCode;
  document.getElementById('totalClicks').textContent = data.total_clicks;
  document.getElementById('uniqueVisitors').textContent = data.unique_visitors;
  
  const list = document.getElementById('referrersList');
  data.top_referrers.forEach(ref => {
    const li = document.createElement('li');
    li.textContent = `${ref.referer || 'Direct'}: ${ref.count}`;
    list.appendChild(li);
  });
}

displayAnalytics('abc123');
</script>
```

### Response

```json
{
  "url_id": 1,
  "short_code": "abc123",
  "total_clicks": 156,
  "unique_visitors": 89,
  "top_referrers": [
    {"referer": "https://twitter.com", "count": 45},
    {"referer": "https://reddit.com", "count": 32},
    {"referer": "https://facebook.com", "count": 20},
    {"referer": null, "count": 59}
  ],
  "clicks_over_time": [
    {"day": "2024-05-10", "clicks": 25},
    {"day": "2024-05-09", "clicks": 18},
    {"day": "2024-05-08", "clicks": 12}
  ]
}
```

---

## List URLs

Retrieve all short URLs with pagination.

### cURL

```bash
# Default: limit 50
curl http://localhost:8000/api/urls

# With pagination
curl "http://localhost:8000/api/urls?limit=20&offset=0"

# Next page
curl "http://localhost:8000/api/urls?limit=20&offset=20"
```

### Python

```python
import requests

def get_all_urls(limit=50):
    """Fetch all URLs with automatic pagination"""
    offset = 0
    all_urls = []
    
    while True:
        response = requests.get(
            'http://localhost:8000/api/urls',
            params={'limit': limit, 'offset': offset}
        )
        data = response.json()
        
        all_urls.extend(data['urls'])
        
        if len(data['urls']) < limit:
            break  # No more pages
        
        offset += limit
    
    return all_urls

# Usage
urls = get_all_urls()
for url in urls:
    print(f"{url['short_code']}: {url['click_count']} clicks")
```

### JavaScript

```javascript
async function getAllURLs(limit = 50) {
  const urls = [];
  let offset = 0;
  
  while (true) {
    const response = await fetch(
      `http://localhost:8000/api/urls?limit=${limit}&offset=${offset}`
    );
    const data = await response.json();
    
    urls.push(...data.urls);
    
    if (data.urls.length < limit) break;
    offset += limit;
  }
  
  return urls;
}

// Display in table
async function displayURLsTable() {
  const urls = await getAllURLs();
  
  let html = '<table>';
  html += '<tr><th>Code</th><th>URL</th><th>Clicks</th></tr>';
  
  urls.forEach(url => {
    html += `<tr>
      <td>${url.short_code}</td>
      <td>${url.original_url.substring(0, 50)}...</td>
      <td>${url.click_count}</td>
    </tr>`;
  });
  
  html += '</table>';
  document.getElementById('urls-container').innerHTML = html;
}
```

### Response

```json
{
  "urls": [
    {
      "id": 1,
      "short_code": "abc123",
      "short_url": "http://localhost:8000/abc123",
      "original_url": "https://www.example.com/url1",
      "created_at": "2024-05-10 14:30:45.123456",
      "click_count": 156
    },
    {
      "id": 2,
      "short_code": "xyz789",
      "short_url": "http://localhost:8000/xyz789",
      "original_url": "https://www.example.com/url2",
      "created_at": "2024-05-09 10:15:20.654321",
      "click_count": 89
    }
  ],
  "limit": 50,
  "offset": 0,
  "count": 2
}
```

---

## Health Check

Check API and database connectivity.

### cURL

```bash
curl http://localhost:8000/api/health

# With verbose output
curl -v http://localhost:8000/api/health

# With timeout
curl --max-time 5 http://localhost:8000/api/health
```

### Python

```python
import requests
import sys

def check_health(url='http://localhost:8000/api/health', timeout=5):
    try:
        response = requests.get(url, timeout=timeout)
        
        if response.status_code == 200:
            data = response.json()
            print("✓ API is healthy")
            print(f"  Database time: {data['database_time']}")
            return True
        else:
            print(f"✗ API returned: {response.status_code}")
            return False
    
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

# Use in monitoring script
if not check_health():
    sys.exit(1)  # Non-zero exit code for error
```

### Bash Script (Monitoring)

```bash
#!/bin/bash

HEALTH_URL="http://localhost:8000/api/health"
ALERT_EMAIL="admin@example.com"

response=$(curl -s -w "\n%{http_code}" "$HEALTH_URL")
http_code=$(echo "$response" | tail -n1)
body=$(echo "$response" | head -n1)

if [ "$http_code" != "200" ]; then
    echo "ALERT: URL Shortener API is down (HTTP $http_code)" | \
      mail -s "URL Shortener Alert" "$ALERT_EMAIL"
else
    echo "OK: API is healthy at $(date)"
fi
```

Add to crontab:
```bash
# Check every 5 minutes
*/5 * * * * /path/to/health_check.sh
```

### Response

```json
{
  "status": "healthy",
  "database_time": "2024-05-10 14:30:45.123456"
}
```

---

## Error Examples

### Bad Request (400)

```bash
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "not-a-valid-url"}'
```

Response:
```json
{
  "error": "Invalid URL format"
}
```

### Conflict (409)

```bash
curl -X POST http://localhost:8000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "custom_code": "existing-code"}'
```

Response:
```json
{
  "error": "Short code \"existing-code\" already taken"
}
```

### Not Found (404)

```bash
curl http://localhost:8000/api/info/nonexistent
```

Response:
```json
{
  "error": "Short URL not found"
}
```

---

## Tips & Tricks

### Use jq for Pretty JSON

```bash
curl http://localhost:8000/api/analytics/abc123 | jq '.'

# Extract specific field
curl http://localhost:8000/api/analytics/abc123 | jq '.total_clicks'

# Format table
curl http://localhost:8000/api/urls | jq -r '.urls[] | "\(.short_code)\t\(.click_count)"'
```

### Save to File

```bash
# Save JSON response
curl http://localhost:8000/api/analytics/abc123 > analytics_backup.json

# Load and process
cat analytics_backup.json | jq '.'
```

### Create Batch URLs

```bash
#!/bin/bash
URLS=(
  "https://www.google.com"
  "https://www.github.com"
  "https://www.stackoverflow.com"
)

for url in "${URLS[@]}"; do
  response=$(curl -s -X POST http://localhost:8000/api/shorten \
    -H "Content-Type: application/json" \
    -d "{\"url\": \"$url\"}")
  
  echo "$url -> $(echo $response | jq -r '.short_code')"
done
```

### Python Batch Processing

```python
import requests
import concurrent.futures

urls = [
    "https://www.example1.com",
    "https://www.example2.com",
    "https://www.example3.com",
]

def shorten(url):
    response = requests.post(
        'http://localhost:8000/api/shorten',
        json={'url': url}
    )
    return response.json()

# Process concurrently
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(shorten, urls))

for result in results:
    print(f"{result['original_url']} -> {result['short_url']}")
```

---

## Performance Testing

### Load Testing with Apache Bench

```bash
# 1000 requests, 10 concurrent
ab -n 1000 -c 10 http://localhost:8000/api/health

# Results show requests/second, latency, etc.
```

### Load Testing with wrk

```bash
# 4 threads, 100 concurrent connections, 30 seconds
wrk -t 4 -c 100 -d 30s http://localhost:8000/api/health
```

### Python Load Test

```python
import time
import requests
import concurrent.futures

def test_redirect(short_code='abc123', num_requests=100):
    url = f'http://localhost:8000/{short_code}'
    
    def make_request():
        start = time.time()
        response = requests.get(url, allow_redirects=False)
        return time.time() - start
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        times = list(executor.map(lambda _: make_request(), range(num_requests)))
    
    print(f"Avg: {sum(times)/len(times):.3f}s")
    print(f"Min: {min(times):.3f}s")
    print(f"Max: {max(times):.3f}s")
    print(f"Total: {sum(times):.1f}s")
```

---

Happy testing! 🚀
