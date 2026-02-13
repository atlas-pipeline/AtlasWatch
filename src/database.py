#!/usr/bin/env python3
"""
AtlasWatch - Core Database Module
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'atlaswatch.db')

def init_db():
    """Initialize database with schema"""
    schema_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'schema.sql')
    
    with sqlite3.connect(DATABASE_PATH) as conn:
        with open(schema_path, 'r') as f:
            conn.executescript(f.read())
        conn.commit()
    print(f"✓ Database initialized at {DATABASE_PATH}")

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

class MonitorDB:
    """Database operations for monitors"""
    
    @staticmethod
    def create_monitor(user_id: int, name: str, url: str, interval: int = 60, 
                       expected_status: int = 200) -> int:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO monitors (user_id, name, url, interval_seconds, expected_status)
                   VALUES (?, ?, ?, ?, ?)""",
                (user_id, name, url, interval, expected_status)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def get_active_monitors() -> List[Dict[str, Any]]:
        """Get all active monitors that need checking"""
        with get_db() as conn:
            cursor = conn.execute(
                """SELECT m.*, u.telegram_chat_id, u.email 
                   FROM monitors m 
                   JOIN users u ON m.user_id = u.id 
                   WHERE m.is_active = 1 AND u.is_active = 1"""
            )
            return [dict(row) for row in cursor.fetchall()]
    
    @staticmethod
    def update_monitor_status(monitor_id: int, status: str, response_time_ms: int,
                              consecutive_failures: int = 0):
        with get_db() as conn:
            conn.execute(
                """UPDATE monitors 
                   SET last_status = ?, last_response_time_ms = ?, 
                       consecutive_failures = ?, last_checked_at = ?
                   WHERE id = ?""",
                (status, response_time_ms, consecutive_failures, 
                 datetime.now().isoformat(), monitor_id)
            )
            conn.commit()
    
    @staticmethod
    def record_check_result(monitor_id: int, status: str, response_time_ms: int,
                           status_code: Optional[int] = None, error_message: Optional[str] = None):
        with get_db() as conn:
            conn.execute(
                """INSERT INTO check_results (monitor_id, status, response_time_ms, status_code, error_message)
                   VALUES (?, ?, ?, ?, ?)""",
                (monitor_id, status, response_time_ms, status_code, error_message)
            )
            conn.commit()

class UserDB:
    """Database operations for users"""
    
    @staticmethod
    def create_user(email: str, telegram_chat_id: Optional[str] = None, 
                    plan: str = 'free') -> int:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO users (email, telegram_chat_id, plan)
                   VALUES (?, ?, ?)""",
                (email, telegram_chat_id, plan)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def get_user(user_id: int) -> Optional[Dict[str, Any]]:
        with get_db() as conn:
            cursor = conn.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

class AlertDB:
    """Database operations for alerts"""
    
    @staticmethod
    def create_alert(monitor_id: int, alert_type: str, message: str, 
                     channel: str = 'telegram') -> int:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO alerts (monitor_id, alert_type, message, channel)
                   VALUES (?, ?, ?, ?)""",
                (monitor_id, alert_type, message, channel)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def create_incident(monitor_id: int, severity: str = 'minor', 
                       description: Optional[str] = None) -> int:
        with get_db() as conn:
            cursor = conn.execute(
                """INSERT INTO incidents (monitor_id, severity, description)
                   VALUES (?, ?, ?)""",
                (monitor_id, severity, description)
            )
            conn.commit()
            return cursor.lastrowid
    
    @staticmethod
    def resolve_incident(incident_id: int):
        with get_db() as conn:
            conn.execute(
                """UPDATE incidents 
                   SET resolved_at = ?, duration_seconds = 
                       (strftime('%s', 'now') - strftime('%s', started_at))
                   WHERE id = ? AND resolved_at IS NULL""",
                (datetime.now().isoformat(), incident_id)
            )
            conn.commit()

if __name__ == '__main__':
    init_db()
    print("Database setup complete!")
