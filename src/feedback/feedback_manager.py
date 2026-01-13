"""
Supply Chain AI Platform - Feedback Manager

Handles saving and retrieving user feedback on AI chat responses.
Implements RLHF Lite pattern for continuous improvement.
"""

import uuid
from datetime import datetime
from typing import Optional, Dict, Any, List
import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import settings
from src.utils.helpers import logger


class FeedbackManager:
    """Manages AI feedback storage and retrieval."""
    
    def __init__(self):
        """Initialize feedback manager with database connection."""
        self.conn_params = {
            "host": settings.postgres.host,
            "port": settings.postgres.port,
            "database": settings.postgres.db,
            "user": settings.postgres.user,
            "password": settings.postgres.password,
        }
        self._ensure_table_exists()
    
    def _get_connection(self):
        """Get database connection."""
        return psycopg2.connect(**self.conn_params)
    
    def _ensure_table_exists(self):
        """Create feedback table if it doesn't exist."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS ai_feedback (
            id SERIAL PRIMARY KEY,
            user_question TEXT NOT NULL,
            ai_response TEXT NOT NULL,
            feedback_type VARCHAR(10) NOT NULL CHECK (feedback_type IN ('positive', 'negative')),
            user_role VARCHAR(50),
            session_id VARCHAR(100),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE INDEX IF NOT EXISTS idx_ai_feedback_type ON ai_feedback(feedback_type);
        CREATE INDEX IF NOT EXISTS idx_ai_feedback_created ON ai_feedback(created_at);
        """
        
        try:
            with self._get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(create_table_sql)
                conn.commit()
            logger.info("✓ AI feedback table ready")
        except Exception as e:
            logger.warning(f"Could not create feedback table: {e}")
    
    def save_feedback(
        self,
        user_question: str,
        ai_response: str,
        feedback_type: str,
        user_role: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> bool:
        """
        Save user feedback on AI response.
        
        Args:
            user_question: The question the user asked
            ai_response: The AI's response
            feedback_type: 'positive' or 'negative'
            user_role: The user's role (admin, manager, viewer)
            session_id: Session identifier for tracking
            
        Returns:
            True if saved successfully, False otherwise
        """
        if feedback_type not in ('positive', 'negative'):
            logger.error(f"Invalid feedback type: {feedback_type}")
            return False
        
        insert_sql = """
        INSERT INTO ai_feedback (user_question, ai_response, feedback_type, user_role, session_id)
        VALUES (%s, %s, %s, %s, %s)
        """
        
        try:
            with self._get_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute(insert_sql, (
                        user_question,
                        ai_response,
                        feedback_type,
                        user_role,
                        session_id or str(uuid.uuid4())[:8]
                    ))
                conn.commit()
            
            emoji = "👍" if feedback_type == "positive" else "👎"
            logger.info(f"{emoji} Feedback saved: {feedback_type}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save feedback: {e}")
            return False
    
    def get_feedback_stats(self) -> Dict[str, Any]:
        """
        Get feedback statistics for monitoring.
        
        Returns:
            Dictionary with feedback counts and percentages
        """
        stats_sql = """
        SELECT 
            COUNT(*) as total,
            COUNT(CASE WHEN feedback_type = 'positive' THEN 1 END) as positive,
            COUNT(CASE WHEN feedback_type = 'negative' THEN 1 END) as negative
        FROM ai_feedback
        """
        
        try:
            with self._get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute(stats_sql)
                    row = cur.fetchone()
                    
            if row:
                total = row['total'] or 0
                positive = row['positive'] or 0
                negative = row['negative'] or 0
                
                return {
                    "total": total,
                    "positive": positive,
                    "negative": negative,
                    "positive_rate": round(positive / total * 100, 1) if total > 0 else 0,
                    "negative_rate": round(negative / total * 100, 1) if total > 0 else 0,
                }
            
            return {"total": 0, "positive": 0, "negative": 0, "positive_rate": 0, "negative_rate": 0}
            
        except Exception as e:
            logger.error(f"Failed to get feedback stats: {e}")
            return {"total": 0, "positive": 0, "negative": 0, "positive_rate": 0, "negative_rate": 0, "error": str(e)}
    
    def get_negative_feedback(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get negative feedback for review and improvement.
        
        Args:
            limit: Maximum number of records to return
            
        Returns:
            List of negative feedback records
        """
        query_sql = """
        SELECT id, user_question, ai_response, user_role, created_at
        FROM ai_feedback
        WHERE feedback_type = 'negative'
        ORDER BY created_at DESC
        LIMIT %s
        """
        
        try:
            with self._get_connection() as conn:
                with conn.cursor(cursor_factory=RealDictCursor) as cur:
                    cur.execute(query_sql, (limit,))
                    rows = cur.fetchall()
            
            return [dict(row) for row in rows]
            
        except Exception as e:
            logger.error(f"Failed to get negative feedback: {e}")
            return []


# Singleton instance
_feedback_manager: Optional[FeedbackManager] = None


def get_feedback_manager() -> FeedbackManager:
    """Get or create the feedback manager singleton."""
    global _feedback_manager
    if _feedback_manager is None:
        _feedback_manager = FeedbackManager()
    return _feedback_manager


def save_feedback(
    user_question: str,
    ai_response: str,
    feedback_type: str,
    user_role: Optional[str] = None,
    session_id: Optional[str] = None,
) -> bool:
    """Convenience function to save feedback."""
    return get_feedback_manager().save_feedback(
        user_question, ai_response, feedback_type, user_role, session_id
    )


def get_feedback_stats() -> Dict[str, Any]:
    """Convenience function to get feedback stats."""
    return get_feedback_manager().get_feedback_stats()
