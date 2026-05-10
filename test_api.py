#!/usr/bin/env python3
"""
Test suite for URL Shortener API
Run this after starting the server: python test_api.py
"""
import requests
import json
import time
from typing import Dict, Any

# Configuration
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

# ANSI color codes for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

# Test results
passed = 0
failed = 0
test_urls = []


def print_section(title: str):
    """Print a section header"""
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{title:^60}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}")


def print_success(message: str):
    """Print success message"""
    global passed
    passed += 1
    print(f"{GREEN}✓ {message}{RESET}")


def print_error(message: str):
    """Print error message"""
    global failed
    failed += 1
    print(f"{RED}✗ {message}{RESET}")


def print_info(message: str):
    """Print info message"""
    print(f"{BLUE}ℹ {message}{RESET}")


def print_json(data: Dict[Any, Any]):
    """Pretty print JSON"""
    print(json.dumps(data, indent=2, default=str))


def test_health_check():
    """Test 1: Health check"""
    print_section("Test 1: Health Check")
    
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("Health check passed")
            print_json(data)
        else:
            print_error(f"Health check failed: {response.status_code}")
            print(response.text)
    except Exception as e:
        print_error(f"Connection error: {e}")
        print_info("Make sure the server is running: python server.py")


def test_root_endpoint():
    """Test 2: Root endpoint"""
    print_section("Test 2: Root Endpoint (/)")
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success("Root endpoint accessible")
            print_info(f"API Version: {data.get('version')}")
            print(f"\n{YELLOW}Available endpoints:{RESET}")
            for endpoint, description in data.get('endpoints', {}).items():
                print(f"  {BLUE}{endpoint:35}{RESET} {description}")
        else:
            print_error(f"Root endpoint failed: {response.status_code}")
    except Exception as e:
        print_error(f"Connection error: {e}")


def test_create_short_url():
    """Test 3: Create short URL"""
    print_section("Test 3: Create Short URL (POST /api/shorten)")
    
    test_cases = [
        {
            'name': 'Valid URL',
            'data': {'url': 'https://www.google.com/search?q=python+programming'},
            'expect_status': 201
        },
        {
            'name': 'Valid URL with custom code',
            'data': {'url': 'https://www.github.com', 'custom_code': 'github123'},
            'expect_status': 201
        },
        {
            'name': 'Invalid URL format',
            'data': {'url': 'not-a-valid-url'},
            'expect_status': 400
        },
        {
            'name': 'Missing URL',
            'data': {},
            'expect_status': 400
        },
    ]
    
    for test in test_cases:
        try:
            response = requests.post(
                f"{API_URL}/shorten",
                json=test['data'],
                timeout=5
            )
            
            if response.status_code == test['expect_status']:
                print_success(f"{test['name']} (Status: {response.status_code})")
                data = response.json()
                
                if response.status_code == 201:
                    print_json(data)
                    test_urls.append({
                        'short_code': data.get('short_code'),
                        'url': test['data'].get('url')
                    })
                elif response.status_code == 400:
                    print_info(f"Expected error: {data.get('error')}")
            else:
                print_error(
                    f"{test['name']}: Expected {test['expect_status']}, "
                    f"got {response.status_code}"
                )
                print_json(response.json())
        
        except Exception as e:
            print_error(f"{test['name']}: {e}")


def test_get_url_info():
    """Test 4: Get URL info"""
    print_section("Test 4: Get URL Info (GET /api/info/{short_code})")
    
    if not test_urls:
        print_error("No test URLs created. Skipping test.")
        return
    
    short_code = test_urls[0]['short_code']
    
    try:
        response = requests.get(f"{API_URL}/info/{short_code}", timeout=5)
        
        if response.status_code == 200:
            print_success(f"Retrieved info for {short_code}")
            print_json(response.json())
        else:
            print_error(f"Failed to get info: {response.status_code}")
            print(response.text)
    
    except Exception as e:
        print_error(f"Error: {e}")


def test_redirect():
    """Test 5: Redirect"""
    print_section("Test 5: Redirect (GET /{short_code})")
    
    if not test_urls:
        print_error("No test URLs created. Skipping test.")
        return
    
    short_code = test_urls[0]['short_code']
    
    try:
        response = requests.head(
            f"{BASE_URL}/{short_code}",
            timeout=5,
            allow_redirects=False
        )
        
        if response.status_code == 302:
            location = response.headers.get('Location')
            print_success(f"Redirect found for {short_code}")
            print_info(f"Redirects to: {location}")
        else:
            print_error(f"Expected redirect (302), got {response.status_code}")
    
    except Exception as e:
        print_error(f"Error: {e}")


def test_analytics():
    """Test 6: Analytics endpoint"""
    print_section("Test 6: Analytics (GET /api/analytics/{short_code})")
    
    if not test_urls:
        print_error("No test URLs created. Skipping test.")
        return
    
    short_code = test_urls[0]['short_code']
    
    try:
        response = requests.get(f"{API_URL}/analytics/{short_code}", timeout=5)
        
        if response.status_code == 200:
            print_success(f"Analytics for {short_code}")
            data = response.json()
            
            print_info(f"Total clicks: {data.get('total_clicks')}")
            print_info(f"Unique visitors: {data.get('unique_visitors')}")
            
            top_referrers = data.get('top_referrers', [])
            if top_referrers:
                print(f"\n{YELLOW}Top Referrers:{RESET}")
                for referrer in top_referrers[:3]:
                    print(f"  {referrer.get('referer', 'Direct')}: {referrer.get('count')} clicks")
            
            print_json(data)
        else:
            print_error(f"Failed to get analytics: {response.status_code}")
    
    except Exception as e:
        print_error(f"Error: {e}")


def test_list_urls():
    """Test 7: List URLs"""
    print_section("Test 7: List URLs (GET /api/urls)")
    
    try:
        response = requests.get(f"{API_URL}/urls?limit=10&offset=0", timeout=5)
        
        if response.status_code == 200:
            print_success("Listed URLs")
            data = response.json()
            
            urls = data.get('urls', [])
            print_info(f"Found {len(urls)} URLs")
            
            if urls:
                print(f"\n{YELLOW}First URL:{RESET}")
                print_json(urls[0])
        else:
            print_error(f"Failed to list URLs: {response.status_code}")
    
    except Exception as e:
        print_error(f"Error: {e}")


def test_duplicate_short_code():
    """Test 8: Duplicate short code handling"""
    print_section("Test 8: Duplicate Short Code Handling")
    
    try:
        # Create first URL with custom code
        payload = {
            'url': 'https://example.com/first',
            'custom_code': f'testdup{int(time.time())}'
        }
        
        response1 = requests.post(f"{API_URL}/shorten", json=payload, timeout=5)
        
        if response1.status_code == 201:
            short_code = response1.json()['short_code']
            print_success(f"Created URL with code: {short_code}")
            
            # Try to create duplicate
            payload['url'] = 'https://example.com/second'
            response2 = requests.post(f"{API_URL}/shorten", json=payload, timeout=5)
            
            if response2.status_code == 409:
                print_success("Duplicate code correctly rejected (409 Conflict)")
                print_info(f"Error: {response2.json().get('error')}")
            else:
                print_error(f"Expected 409, got {response2.status_code}")
        else:
            print_error("Failed to create initial URL")
    
    except Exception as e:
        print_error(f"Error: {e}")


def test_not_found():
    """Test 9: Not found handling"""
    print_section("Test 9: Not Found Handling")
    
    try:
        response = requests.get(f"{API_URL}/info/nonexistent123", timeout=5)
        
        if response.status_code == 404:
            print_success("Non-existent URL correctly returned 404")
            print_info(f"Error: {response.json().get('error')}")
        else:
            print_error(f"Expected 404, got {response.status_code}")
    
    except Exception as e:
        print_error(f"Error: {e}")


def simulate_clicks():
    """Test 10: Simulate clicks and check analytics"""
    print_section("Test 10: Simulate Clicks")
    
    if not test_urls:
        print_error("No test URLs created. Skipping test.")
        return
    
    short_code = test_urls[0]['short_code']
    
    try:
        print_info(f"Simulating 3 clicks on {short_code}...")
        
        for i in range(3):
            response = requests.head(
                f"{BASE_URL}/{short_code}",
                timeout=5,
                allow_redirects=False,
                headers={'User-Agent': f'TestClient-{i}'}
            )
            
            if response.status_code == 302:
                print_success(f"Click {i+1} recorded")
            time.sleep(0.5)
        
        # Check analytics after clicks
        print_info("Checking analytics...")
        response = requests.get(f"{API_URL}/analytics/{short_code}", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print_success(f"Total clicks: {data.get('total_clicks')}")
        else:
            print_error("Failed to retrieve analytics")
    
    except Exception as e:
        print_error(f"Error: {e}")


def print_summary():
    """Print test summary"""
    print_section("Test Summary")
    
    total = passed + failed
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n{GREEN}Passed: {passed}{RESET}")
    print(f"{RED}Failed: {failed}{RESET}")
    print(f"Total: {total}")
    print(f"Success Rate: {percentage:.1f}%")
    
    if failed == 0:
        print(f"\n{GREEN}{BOLD}All tests passed! 🎉{RESET}")
    else:
        print(f"\n{YELLOW}{BOLD}Some tests failed. Check the errors above.{RESET}")


def main():
    """Run all tests"""
    print(f"\n{BOLD}{BLUE}URL Shortener API Test Suite{RESET}")
    print(f"{BLUE}Testing: {BASE_URL}{RESET}\n")
    
    # Run all tests
    test_health_check()
    time.sleep(0.5)
    
    test_root_endpoint()
    time.sleep(0.5)
    
    test_create_short_url()
    time.sleep(1)
    
    test_get_url_info()
    time.sleep(0.5)
    
    test_redirect()
    time.sleep(0.5)
    
    test_list_urls()
    time.sleep(0.5)
    
    test_duplicate_short_code()
    time.sleep(0.5)
    
    test_not_found()
    time.sleep(0.5)
    
    test_simulate_clicks()
    time.sleep(1)
    
    test_analytics()
    
    # Print summary
    print_summary()
    print()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Tests interrupted by user{RESET}")
    except Exception as e:
        print(f"\n{RED}Unexpected error: {e}{RESET}")
