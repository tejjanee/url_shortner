"""
Database utility functions for PostgreSQL operations
"""
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from config import DATABASE_URL
import logging

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Manage PostgreSQL database connections"""
    
    def __init__(self, database_url):
        self.database_url = database_url
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = None
        try:
            conn = psycopg2.connect(self.database_url)
            yield conn
            conn.commit()
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    @contextmanager
    def get_cursor(self, commit=True):
        """Context manager for database cursors"""
        with self.get_connection() as conn:
            cursor = conn.cursor(cursor_factory=RealDictCursor)
            try:
                yield cursor
                if commit:
                    conn.commit()
                    logger.info("Database transaction committed")
            except psycopg2.Error as e:
                conn.rollback()
                logger.error(f"Database error: {e}")
                raise
            finally:
                cursor.close()


# Initialize database connection
db = DatabaseConnection(DATABASE_URL)


# ============= URL Operations =============

def create_url(short_code: str, original_url: str) -> dict:
    """
    Create a new short URL
    
    Args:
        short_code: The shortened code (e.g., 'abc123')
        original_url: The full URL to shorten
    
    Returns:
        dict with url_id and short_code
    """
    with db.get_cursor() as cursor:
        try:
            cursor.execute(
                """
                INSERT INTO urls (short_code, original_url)
                VALUES (%s, %s)
                RETURNING id, short_code, original_url, created_at
                """,
                (short_code, original_url)
            )
            result = cursor.fetchone()
            return dict(result) if result else None
        except psycopg2.IntegrityError:
            raise ValueError(f"Short code '{short_code}' already exists")


def get_url_by_short_code(short_code: str) -> dict:
    """
    Retrieve original URL by short code
    
    Args:
        short_code: The shortened code
    
    Returns:
        dict with url details or None
    """
    with db.get_cursor(commit=False) as cursor:
        cursor.execute(
            "SELECT id, short_code, original_url, created_at FROM urls WHERE short_code = %s",
            (short_code,)
        )
        result = cursor.fetchone()
        return dict(result) if result else None


def get_url_by_id(url_id: int) -> dict:
    """
    Retrieve URL details by ID
    
    Args:
        url_id: The URL ID
    
    Returns:
        dict with url details or None
    """
    with db.get_cursor(commit=False) as cursor:
        cursor.execute(
            "SELECT id, short_code, original_url, created_at FROM urls WHERE id = %s",
            (url_id,)
        )
        result = cursor.fetchone()
        return dict(result) if result else None


def url_exists(short_code: str) -> bool:
    """Check if a short code already exists"""
    result = get_url_by_short_code(short_code)
    return result is not None


# ============= Click/Analytics Operations =============

def record_click(url_id: int, ip_address: str, user_agent: str, referer: str = None) -> dict:
    """
    Record a click on a short URL
    
    Args:
        url_id: The URL ID that was clicked
        ip_address: IP address of the visitor
        user_agent: User agent string from the request
        referer: HTTP referer header
    
    Returns:
        dict with click details
    """
    with db.get_cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO clicks (url_id, ip_address, user_agent, referer)
            VALUES (%s, %s, %s, %s)
            RETURNING id, url_id, clicked_at, ip_address, user_agent, referer
            """,
            (url_id, ip_address, user_agent, referer)
        )
        result = cursor.fetchone()
        return dict(result) if result else None


def get_analytics(url_id: int) -> dict:
    """
    Get analytics for a short URL
    
    Args:
        url_id: The URL ID
    
    Returns:
        dict with analytics data
    """
    with db.get_cursor(commit=False) as cursor:
        # Get total clicks
        cursor.execute(
            "SELECT COUNT(*) as total_clicks FROM clicks WHERE url_id = %s",
            (url_id,)
        )
        total_clicks = cursor.fetchone()['total_clicks']
        
        # Get unique IPs
        cursor.execute(
            "SELECT COUNT(DISTINCT ip_address) as unique_visitors FROM clicks WHERE url_id = %s",
            (url_id,)
        )
        unique_visitors = cursor.fetchone()['unique_visitors']
        
        # Get top referrers
        cursor.execute(
            """
            SELECT referer, COUNT(*) as count 
            FROM clicks 
            WHERE url_id = %s AND referer IS NOT NULL
            GROUP BY referer
            ORDER BY count DESC
            LIMIT 10
            """,
            (url_id,)
        )
        top_referrers = [dict(row) for row in cursor.fetchall()]
        
        # Get clicks by day (last 30 days)
        cursor.execute(
            """
            SELECT DATE(clicked_at) as day, COUNT(*) as clicks
            FROM clicks
            WHERE url_id = %s AND clicked_at > NOW() - INTERVAL '30 days'
            GROUP BY DATE(clicked_at)
            ORDER BY day DESC
            """,
            (url_id,)
        )
        clicks_over_time = [dict(row) for row in cursor.fetchall()]
        
        return {
            'url_id': url_id,
            'total_clicks': total_clicks,
            'unique_visitors': unique_visitors,
            'top_referrers': top_referrers,
            'clicks_over_time': clicks_over_time
        }


def get_all_urls_for_user(limit: int = 50, offset: int = 0) -> list:
    """
    Get all short URLs with their click counts
    (For future: add user authentication)
    
    Args:
        limit: Number of results
        offset: Offset for pagination
    
    Returns:
        list of url dicts with click counts
    """
    with db.get_cursor(commit=False) as cursor:
        cursor.execute(
            """
            SELECT u.id, u.short_code, u.original_url, u.created_at,
                   COUNT(c.id) as click_count
            FROM urls u
            LEFT JOIN clicks c ON u.id = c.url_id
            GROUP BY u.id
            ORDER BY u.created_at DESC
            LIMIT %s OFFSET %s
            """,
            (limit, offset)
        )
        results = cursor.fetchall()
        return [dict(row) for row in results]


def get_health_check() -> dict:
    """Check database connectivity"""
    with db.get_cursor(commit=False) as cursor:
        cursor.execute("SELECT NOW() as current_time")
        result = cursor.fetchone()
        return {
            'status': 'healthy',
            'database_time': str(result['current_time']) if result else None
        }
