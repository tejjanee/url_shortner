"""
Request handlers for URL shortener endpoints
"""
import json
import logging
from utils import (
    generate_short_code, is_valid_url, is_valid_short_code,
    extract_request_body, get_client_ip, format_json_response,
    sanitize_url, truncate_string
)
from db import (
    create_url, get_url_by_short_code, record_click,
    get_analytics, get_all_urls_for_user, url_exists, get_health_check
)
from config import BASE_DOMAIN

logger = logging.getLogger(__name__)


class URLShortenerHandlers:
    """Handle all URL shortener endpoints"""
    
    @staticmethod
    def create_short_url(body: bytes, headers: dict) -> tuple:
        """
        POST /api/shorten
        Create a new short URL
        
        Request body:
        {
            "url": "https://example.com/very/long/url",
            "custom_code": "optional-custom-code"  // Optional
        }
        
        Returns: (response_body, status_code)
        """
        try:
            data = extract_request_body(body)
            
            # Validate input
            original_url = data.get('url', '').strip()
            if not original_url:
                return format_json_response(
                    {'error': 'URL is required'},
                    400
                )
            
            # Sanitize and validate URL
            original_url = sanitize_url(original_url)
            if not is_valid_url(original_url):
                return format_json_response(
                    {'error': 'Invalid URL format'},
                    400
                )
            
            # Check if URL is too long
            if len(original_url) > 2048:
                return format_json_response(
                    {'error': 'URL is too long (max 2048 characters)'},
                    400
                )
            
            # Handle custom short code
            custom_code = data.get('custom_code', '').strip()
            if custom_code:
                if not is_valid_short_code(custom_code):
                    return format_json_response(
                        {'error': 'Invalid short code format (alphanumeric, 3-20 chars)'},
                        400
                    )
                if url_exists(custom_code):
                    return format_json_response(
                        {'error': f'Short code "{custom_code}" already taken'},
                        409  # Conflict
                    )
                short_code = custom_code
            else:
                # Generate unique short code
                short_code = generate_short_code()
                # Ensure uniqueness
                while url_exists(short_code):
                    short_code = generate_short_code()
            
            # Create in database
            result = create_url(short_code, original_url)
            
            if result:
                short_url = f"{BASE_DOMAIN}/{result['short_code']}"
                
                logger.info(f"Created short URL: {result['short_code']} -> {truncate_string(original_url)}")
                
                return format_json_response({
                    'short_code': result['short_code'],
                    'short_url': short_url,
                    'original_url': original_url,
                    'created_at': str(result['created_at'])
                }, 201)  # Created
            else:
                return format_json_response(
                    {'error': 'Failed to create short URL'},
                    500
                )
        
        except ValueError as e:
            # This is from duplicate short code
            return format_json_response(
                {'error': str(e)},
                409  # Conflict
            )
        except Exception as e:
            logger.error(f"Error creating short URL: {e}", exc_info=True)
            return format_json_response(
                {'error': 'Internal server error'},
                500
            )
    
    @staticmethod
    def get_redirect(short_code: str, headers: dict) -> tuple:
        """
        GET /{short_code}
        Redirect to original URL and record click
        
        Returns: (response_body, status_code, headers)
        """
        try:
            if not short_code or len(short_code) > 50:
                return (json.dumps({'error': 'Invalid short code'}), 400, {})
            
            # Get URL from database
            url_data = get_url_by_short_code(short_code)
            
            if not url_data:
                logger.info(f"Short code not found: {short_code}")
                return (json.dumps({'error': 'Short URL not found'}), 404, {})
            
            # Record the click
            try:
                ip_address = get_client_ip(headers)
                user_agent = headers.get('User-Agent', 'Unknown')
                referer = headers.get('Referer', None)
                
                record_click(
                    url_id=url_data['id'],
                    ip_address=ip_address,
                    user_agent=truncate_string(user_agent, 500),
                    referer=referer
                )
                logger.debug(f"Recorded click for {short_code} from {ip_address}")
            except Exception as e:
                logger.warning(f"Failed to record click: {e}")
                # Don't fail the redirect if analytics fails
            
            # Return redirect response
            redirect_headers = {
                'Location': url_data['original_url'],
                'Content-Type': 'text/html'
            }
            
            return (
                '<html><body>Redirecting...</body></html>',
                302,  # Found - temporary redirect
                redirect_headers
            )
        
        except Exception as e:
            logger.error(f"Error processing redirect: {e}", exc_info=True)
            return (json.dumps({'error': 'Internal server error'}), 500, {})
    
    @staticmethod
    def get_url_info(short_code: str, headers: dict) -> tuple:
        """
        GET /api/info/{short_code}
        Get information about a short URL (without redirecting)
        
        Returns: (response_body, status_code)
        """
        try:
            url_data = get_url_by_short_code(short_code)
            
            if not url_data:
                return format_json_response(
                    {'error': 'Short URL not found'},
                    404
                )
            
            short_url = f"{BASE_DOMAIN}/{url_data['short_code']}"
            
            return format_json_response({
                'short_code': url_data['short_code'],
                'short_url': short_url,
                'original_url': url_data['original_url'],
                'created_at': str(url_data['created_at'])
            }, 200)
        
        except Exception as e:
            logger.error(f"Error getting URL info: {e}", exc_info=True)
            return format_json_response(
                {'error': 'Internal server error'},
                500
            )
    
    @staticmethod
    def get_analytics_endpoint(short_code: str, headers: dict) -> tuple:
        """
        GET /api/analytics/{short_code}
        Get analytics for a short URL
        
        Returns: (response_body, status_code)
        """
        try:
            url_data = get_url_by_short_code(short_code)
            
            if not url_data:
                return format_json_response(
                    {'error': 'Short URL not found'},
                    404
                )
            
            # Get analytics
            analytics = get_analytics(url_data['id'])
            
            # Add short URL info
            analytics['short_code'] = short_code
            analytics['short_url'] = f"{BASE_DOMAIN}/{short_code}"
            analytics['original_url'] = url_data['original_url']
            analytics['created_at'] = str(url_data['created_at'])
            
            return format_json_response(analytics, 200)
        
        except Exception as e:
            logger.error(f"Error getting analytics: {e}", exc_info=True)
            return format_json_response(
                {'error': 'Internal server error'},
                500
            )
    
    @staticmethod
    def list_urls_endpoint(headers: dict, query_params: dict) -> tuple:
        """
        GET /api/urls
        List all short URLs with pagination
        
        Query params:
        - limit: Number of results (default: 50, max: 100)
        - offset: Pagination offset (default: 0)
        
        Returns: (response_body, status_code)
        """
        try:
            limit = int(query_params.get('limit', [50])[0])
            offset = int(query_params.get('offset', [0])[0])
            
            # Validate params
            if limit < 1 or limit > 100:
                limit = 50
            if offset < 0:
                offset = 0
            
            urls = get_all_urls_for_user(limit=limit, offset=offset)
            
            # Format response
            formatted_urls = []
            for url in urls:
                formatted_urls.append({
                    'id': url['id'],
                    'short_code': url['short_code'],
                    'short_url': f"{BASE_DOMAIN}/{url['short_code']}",
                    'original_url': url['original_url'],
                    'created_at': str(url['created_at']),
                    'click_count': url['click_count']
                })
            
            return format_json_response({
                'urls': formatted_urls,
                'limit': limit,
                'offset': offset,
                'count': len(formatted_urls)
            }, 200)
        
        except ValueError:
            return format_json_response(
                {'error': 'Invalid pagination parameters'},
                400
            )
        except Exception as e:
            logger.error(f"Error listing URLs: {e}", exc_info=True)
            return format_json_response(
                {'error': 'Internal server error'},
                500
            )
    
    @staticmethod
    def health_check(headers: dict) -> tuple:
        """
        GET /api/health
        Check API and database health
        
        Returns: (response_body, status_code)
        """
        try:
            health_data = get_health_check()
            return format_json_response(health_data, 200)
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return format_json_response(
                {'status': 'unhealthy', 'error': str(e)},
                500
            )
