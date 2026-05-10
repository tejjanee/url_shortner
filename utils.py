"""
Utility functions for URL shortener
"""
import random
import string
import re
from urllib.parse import urlparse
from config import SHORT_CODE_LENGTH


def generate_short_code(length: int = SHORT_CODE_LENGTH) -> str:
    """
    Generate a random short code
    
    Args:
        length: Length of the short code (default: 6)
    
    Returns:
        Random alphanumeric string
    """
    # Use URL-safe characters (alphanumeric)
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def is_valid_url(url: str) -> bool:
    """
    Validate if a string is a valid URL
    
    Args:
        url: URL string to validate
    
    Returns:
        True if valid, False otherwise
    """
    try:
        result = urlparse(url)
        # Must have a scheme (http/https) and netloc (domain)
        return all([result.scheme in ('http', 'https'), result.netloc])
    except Exception:
        return False


def is_valid_short_code(code: str) -> bool:
    """
    Validate if a string is a valid short code format
    
    Args:
        code: Short code to validate
    
    Returns:
        True if valid, False otherwise
    """
    # Must be alphanumeric, 3-20 characters
    return bool(re.match(r'^[a-zA-Z0-9]{3,20}$', code))


def extract_request_body(body_bytes: bytes) -> dict:
    """
    Parse JSON request body
    
    Args:
        body_bytes: Raw request body
    
    Returns:
        Parsed JSON dict
    """
    import json
    try:
        return json.loads(body_bytes.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def get_client_ip(request_headers: dict, default: str = '0.0.0.0') -> str:
    """
    Extract client IP from request headers
    Handles X-Forwarded-For header for proxied requests
    
    Args:
        request_headers: Request headers dict
        default: Default IP if not found
    
    Returns:
        Client IP address
    """
    # Check for proxy headers first
    forwarded = request_headers.get('X-Forwarded-For', '')
    if forwarded:
        # X-Forwarded-For can contain multiple IPs, take the first one
        return forwarded.split(',')[0].strip()
    
    return request_headers.get('X-Real-IP', default)


def format_json_response(data: dict, status_code: int = 200) -> tuple:
    """
    Format response as JSON
    
    Args:
        data: Data to return
        status_code: HTTP status code
    
    Returns:
        tuple of (json_string, status_code)
    """
    import json
    return json.dumps(data), status_code


def sanitize_url(url: str) -> str:
    """
    Sanitize URL input (trim whitespace, handle common issues)
    
    Args:
        url: URL to sanitize
    
    Returns:
        Sanitized URL string
    """
    url = url.strip()
    
    # Add https:// if no scheme provided
    if not re.match(r'^https?://', url):
        url = 'https://' + url
    
    return url


def truncate_string(s: str, max_length: int = 50) -> str:
    """
    Truncate string for safe logging/display
    
    Args:
        s: String to truncate
        max_length: Maximum length
    
    Returns:
        Truncated string
    """
    if len(s) > max_length:
        return s[:max_length] + '...'
    return s
