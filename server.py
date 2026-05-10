"""
URL Shortener HTTP Server - Pure Python, no framework
Uses standard library http.server
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import logging
import sys
from config import SERVER_HOST, SERVER_PORT
from handlers import URLShortenerHandlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class URLShortenerHandler(BaseHTTPRequestHandler):
    """Handle HTTP requests for URL shortener"""
    
    def log_message(self, format, *args):
        """Override to use our logger"""
        logger.info(f"{self.client_address[0]} - {format % args}")
    
    # Suppress default logging for now, we'll use our logger
    def log_request(self, code='-', size='-'):
        pass
    
    def do_GET(self):
        """Handle GET requests"""
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        query_params = parse_qs(parsed_url.query)
        
        # Convert headers to dict (lowercase keys for consistency)
        headers = {k.lower(): v for k, v in self.headers.items()}
        
        try:
            # API Routes
            if path == '/api/health':
                response_body, status_code = URLShortenerHandlers.health_check(headers)
                self.send_json_response(response_body, status_code)
            
            elif path.startswith('/api/analytics/'):
                short_code = path.split('/')[-1]
                response_body, status_code = URLShortenerHandlers.get_analytics_endpoint(
                    short_code, headers
                )
                self.send_json_response(response_body, status_code)
            
            elif path.startswith('/api/info/'):
                short_code = path.split('/')[-1]
                response_body, status_code = URLShortenerHandlers.get_url_info(
                    short_code, headers
                )
                self.send_json_response(response_body, status_code)
            
            elif path == '/api/urls':
                response_body, status_code = URLShortenerHandlers.list_urls_endpoint(
                    headers, query_params
                )
                self.send_json_response(response_body, status_code)
            
            # Root endpoint - welcome message
            elif path == '/':
                welcome_data = {
                    'name': 'URL Shortener API',
                    'version': '1.0.0',
                    'endpoints': {
                        'POST /api/shorten': 'Create a short URL',
                        'GET /{short_code}': 'Redirect to original URL',
                        'GET /api/info/{short_code}': 'Get short URL info',
                        'GET /api/analytics/{short_code}': 'Get analytics for a short URL',
                        'GET /api/urls': 'List all short URLs',
                        'GET /api/health': 'Health check'
                    }
                }
                response_body = json.dumps(welcome_data)
                self.send_json_response(response_body, 200)
            
            # Redirect short codes (/{short_code})
            elif len(path) > 1 and not path.startswith('/api'):
                short_code = path.lstrip('/')
                response_body, status_code, redirect_headers = URLShortenerHandlers.get_redirect(
                    short_code, headers
                )
                self.send_response(status_code)
                self.send_header('Content-type', redirect_headers.get('Content-Type', 'text/html'))
                if 'Location' in redirect_headers:
                    self.send_header('Location', redirect_headers['Location'])
                self.end_headers()
                self.wfile.write(response_body.encode())
            
            else:
                self.send_error_response('Not found', 404)
        
        except Exception as e:
            logger.error(f"Error handling GET request: {e}", exc_info=True)
            self.send_error_response('Internal server error', 500)
    
    def do_POST(self):
        """Handle POST requests"""
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        # Convert headers to dict
        headers = {k.lower(): v for k, v in self.headers.items()}
        
        try:
            # Read request body
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            # API Routes
            if path == '/api/shorten':
                response_body, status_code = URLShortenerHandlers.create_short_url(body, headers)
                self.send_json_response(response_body, status_code)
            
            else:
                self.send_error_response('Not found', 404)
        
        except Exception as e:
            logger.error(f"Error handling POST request: {e}", exc_info=True)
            self.send_error_response('Internal server error', 500)
    
    def do_OPTIONS(self):
        """Handle OPTIONS requests (CORS preflight)"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def send_json_response(self, response_body: str, status_code: int):
        """Send JSON response"""
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(response_body.encode())
    
    def send_error_response(self, message: str, status_code: int):
        """Send error response"""
        response = json.dumps({'error': message})
        self.send_json_response(response, status_code)


class URLShortenerServer:
    """Manage the HTTP server"""
    
    def __init__(self, host: str = SERVER_HOST, port: int = SERVER_PORT):
        self.host = host
        self.port = port
        self.server = None
    
    def start(self):
        """Start the HTTP server"""
        self.server = HTTPServer((self.host, self.port), URLShortenerHandler)
        
        logger.info(f"URL Shortener Server starting on {self.host}:{self.port}")
        logger.info(f"Visit http://localhost:{self.port}/ for API documentation")
        
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            logger.info("Server shutting down...")
            self.server.shutdown()
            sys.exit(0)


if __name__ == '__main__':
    server = URLShortenerServer()
    server.start()
