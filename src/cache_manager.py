import sqlite3
import hashlib
import logging
from datetime import datetime
from src.config import CACHE_DB

logger = logging.getLogger(__name__)

class ResponseCache:
    def __init__(self, db_path=CACHE_DB):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """Initialize the SQLite database and create cache tables if they do not exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS response_cache (
                        query_hash TEXT PRIMARY KEY,
                        query_text TEXT,
                        response_text TEXT,
                        timestamp TEXT
                    )
                """)
                conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Error initializing cache database: {e}")

    def _hash_query(self, query: str) -> str:
        """Create a SHA-256 hash of the query text to use as a primary key."""
        # Normalize by stripping whitespace and converting to lowercase
        normalized = query.strip().lower()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def get(self, query: str) -> str | None:
        """Retrieve a cached response for the query. Returns None if cache miss or error."""
        if not query or not query.strip():
            return None
            
        q_hash = self._hash_query(query)
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT response_text FROM response_cache WHERE query_hash = ?",
                    (q_hash,)
                )
                row = cursor.fetchone()
                if row:
                    return row[0]
        except sqlite3.Error as e:
            logger.error(f"Database error during cache lookup: {e}")
        return None

    def set(self, query: str, response: str) -> bool:
        """Store a query and its response in the cache. Returns True if successful."""
        if not query or not query.strip() or not response:
            return False
            
        q_hash = self._hash_query(query)
        timestamp = datetime.now().isoformat()
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    INSERT OR REPLACE INTO response_cache (query_hash, query_text, response_text, timestamp)
                    VALUES (?, ?, ?, ?)
                    """,
                    (q_hash, query.strip(), response, timestamp)
                )
                conn.commit()
                return True
        except sqlite3.Error as e:
            logger.error(f"Database error during cache insert: {e}")
        return False

    def clear(self) -> bool:
        """Delete all cached queries. Returns True if successful."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("DELETE FROM response_cache")
                conn.commit()
                return True
        except sqlite3.Error as e:
            logger.error(f"Database error during cache clear: {e}")
        return False

    def get_stats(self) -> dict:
        """Retrieve cache database statistics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM response_cache")
                count = cursor.fetchone()[0]
                return {"cached_queries_count": count}
        except sqlite3.Error as e:
            logger.error(f"Database error during cache stats fetch: {e}")
            return {"cached_queries_count": 0, "error": str(e)}
