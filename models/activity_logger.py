"""
Advanced User Activity Logging and Monitoring Module

This module provides comprehensive logging functionality for user activities,
including authentication events, API access tracking, and admin monitoring capabilities.
"""

import os
import json
import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from functools import wraps
from flask import request, session, g
import logging

# Set up logging for this module
logger = logging.getLogger(__name__)


class ActivityLogger:
    """
    Main class for handling user activity logging and monitoring.
    
    Features:
    - User authentication event logging (login, logout, registration)
    - API and critical page access tracking
    - Database storage with SQLite backend
    - Admin query and filtering capabilities
    - Export functionality for activity logs
    """
    
    def __init__(self, db_path: str = "data/activity_logs.db"):
        """
        Initialize the ActivityLogger with database connection.
        
        Args:
            db_path (str): Path to SQLite database file
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self):
        """Ensure the database directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _init_database(self):
        """Initialize the database with required tables."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create activity_logs table for general activity tracking
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS activity_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id TEXT,
                        session_id TEXT,
                        activity_type TEXT NOT NULL,
                        endpoint TEXT,
                        method TEXT,
                        ip_address TEXT,
                        user_agent TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        details TEXT,
                        status_code INTEGER,
                        response_time_ms REAL
                    )
                ''')
                
                # Create auth_events table for authentication-specific events
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS auth_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id TEXT,
                        session_id TEXT,
                        event_type TEXT NOT NULL,
                        ip_address TEXT NOT NULL,
                        user_agent TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                        success BOOLEAN,
                        failure_reason TEXT,
                        additional_data TEXT
                    )
                ''')
                
                # Create indexes for better query performance
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_activity_logs_timestamp 
                    ON activity_logs(timestamp)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id 
                    ON activity_logs(user_id)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_auth_events_timestamp 
                    ON auth_events(timestamp)
                ''')
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_auth_events_user_id 
                    ON auth_events(user_id)
                ''')
                
                conn.commit()
                logger.info("Activity logging database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing activity logging database: {e}")
            raise
    
    def log_activity(self, 
                    user_id: Optional[str] = None,
                    activity_type: str = "page_access",
                    endpoint: Optional[str] = None,
                    method: Optional[str] = None,
                    ip_address: Optional[str] = None,
                    user_agent: Optional[str] = None,
                    details: Optional[Dict] = None,
                    status_code: Optional[int] = None,
                    response_time_ms: Optional[float] = None) -> bool:
        """
        Log a general user activity event.
        
        Args:
            user_id: Unique identifier for the user
            activity_type: Type of activity (page_access, api_call, etc.)
            endpoint: The endpoint/URL accessed
            method: HTTP method used
            ip_address: Client IP address
            user_agent: Client user agent string
            details: Additional details as dictionary
            status_code: HTTP response status code
            response_time_ms: Response time in milliseconds
            
        Returns:
            bool: True if logging successful, False otherwise
        """
        try:
            session_id = session.get('session_id', 'anonymous')
            details_json = json.dumps(details) if details else None
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO activity_logs 
                    (user_id, session_id, activity_type, endpoint, method, 
                     ip_address, user_agent, details, status_code, response_time_ms)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, session_id, activity_type, endpoint, method,
                      ip_address, user_agent, details_json, status_code, response_time_ms))
                conn.commit()
                
            return True
            
        except Exception as e:
            logger.error(f"Error logging activity: {e}")
            return False
    
    def log_auth_event(self,
                      user_id: Optional[str],
                      event_type: str,
                      ip_address: str,
                      user_agent: Optional[str] = None,
                      success: bool = True,
                      failure_reason: Optional[str] = None,
                      additional_data: Optional[Dict] = None) -> bool:
        """
        Log an authentication-related event.
        
        Args:
            user_id: User identifier (can be None for failed attempts)
            event_type: Type of auth event (login, logout, registration, etc.)
            ip_address: Client IP address
            user_agent: Client user agent string
            success: Whether the auth event was successful
            failure_reason: Reason for failure if applicable
            additional_data: Additional data as dictionary
            
        Returns:
            bool: True if logging successful, False otherwise
        """
        try:
            session_id = session.get('session_id', 'anonymous')
            additional_data_json = json.dumps(additional_data) if additional_data else None
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO auth_events 
                    (user_id, session_id, event_type, ip_address, user_agent, 
                     success, failure_reason, additional_data)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, session_id, event_type, ip_address, user_agent,
                      success, failure_reason, additional_data_json))
                conn.commit()
                
            return True
            
        except Exception as e:
            logger.error(f"Error logging auth event: {e}")
            return False
    
    def get_activity_logs(self,
                         user_id: Optional[str] = None,
                         activity_type: Optional[str] = None,
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None,
                         limit: int = 100,
                         offset: int = 0) -> List[Dict]:
        """
        Retrieve activity logs with filtering options.
        
        Args:
            user_id: Filter by specific user ID
            activity_type: Filter by activity type
            start_date: Filter logs from this date onwards
            end_date: Filter logs up to this date
            limit: Maximum number of records to return
            offset: Number of records to skip
            
        Returns:
            List of activity log dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row  # Enable dict-like access
                cursor = conn.cursor()
                
                # Build dynamic query based on filters
                query = "SELECT * FROM activity_logs WHERE 1=1"
                params = []
                
                if user_id:
                    query += " AND user_id = ?"
                    params.append(user_id)
                
                if activity_type:
                    query += " AND activity_type = ?"
                    params.append(activity_type)
                
                if start_date:
                    query += " AND timestamp >= ?"
                    params.append(start_date.isoformat())
                
                if end_date:
                    query += " AND timestamp <= ?"
                    params.append(end_date.isoformat())
                
                query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                # Convert to list of dictionaries
                logs = []
                for row in rows:
                    log_dict = dict(row)
                    # Parse JSON details if present
                    if log_dict['details']:
                        try:
                            log_dict['details'] = json.loads(log_dict['details'])
                        except json.JSONDecodeError:
                            pass
                    logs.append(log_dict)
                
                return logs
                
        except Exception as e:
            logger.error(f"Error retrieving activity logs: {e}")
            return []
    
    def get_auth_events(self,
                       user_id: Optional[str] = None,
                       event_type: Optional[str] = None,
                       success: Optional[bool] = None,
                       start_date: Optional[datetime] = None,
                       end_date: Optional[datetime] = None,
                       limit: int = 100,
                       offset: int = 0) -> List[Dict]:
        """
        Retrieve authentication events with filtering options.
        
        Args:
            user_id: Filter by specific user ID
            event_type: Filter by event type
            success: Filter by success status
            start_date: Filter events from this date onwards
            end_date: Filter events up to this date
            limit: Maximum number of records to return
            offset: Number of records to skip
            
        Returns:
            List of authentication event dictionaries
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = "SELECT * FROM auth_events WHERE 1=1"
                params = []
                
                if user_id:
                    query += " AND user_id = ?"
                    params.append(user_id)
                
                if event_type:
                    query += " AND event_type = ?"
                    params.append(event_type)
                
                if success is not None:
                    query += " AND success = ?"
                    params.append(success)
                
                if start_date:
                    query += " AND timestamp >= ?"
                    params.append(start_date.isoformat())
                
                if end_date:
                    query += " AND timestamp <= ?"
                    params.append(end_date.isoformat())
                
                query += " ORDER BY timestamp DESC LIMIT ? OFFSET ?"
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                events = []
                for row in rows:
                    event_dict = dict(row)
                    if event_dict['additional_data']:
                        try:
                            event_dict['additional_data'] = json.loads(event_dict['additional_data'])
                        except json.JSONDecodeError:
                            pass
                    events.append(event_dict)
                
                return events
                
        except Exception as e:
            logger.error(f"Error retrieving auth events: {e}")
            return []
    
    def get_activity_summary(self, days: int = 7) -> Dict[str, Any]:
        """
        Get activity summary statistics for the specified number of days.
        
        Args:
            days: Number of days to include in summary
            
        Returns:
            Dictionary containing activity summary statistics
        """
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Get activity counts by type
                cursor.execute('''
                    SELECT activity_type, COUNT(*) as count
                    FROM activity_logs 
                    WHERE timestamp >= ?
                    GROUP BY activity_type
                ''', (start_date.isoformat(),))
                activity_counts = dict(cursor.fetchall())
                
                # Get auth event counts
                cursor.execute('''
                    SELECT event_type, success, COUNT(*) as count
                    FROM auth_events 
                    WHERE timestamp >= ?
                    GROUP BY event_type, success
                ''', (start_date.isoformat(),))
                auth_counts = cursor.fetchall()
                
                # Get unique users count
                cursor.execute('''
                    SELECT COUNT(DISTINCT user_id) as unique_users
                    FROM activity_logs 
                    WHERE timestamp >= ? AND user_id IS NOT NULL
                ''', (start_date.isoformat(),))
                unique_users = cursor.fetchone()[0]
                
                # Get total activities
                cursor.execute('''
                    SELECT COUNT(*) as total_activities
                    FROM activity_logs 
                    WHERE timestamp >= ?
                ''', (start_date.isoformat(),))
                total_activities = cursor.fetchone()[0]
                
                return {
                    'period_days': days,
                    'start_date': start_date.isoformat(),
                    'end_date': datetime.now().isoformat(),
                    'total_activities': total_activities,
                    'unique_users': unique_users,
                    'activity_counts': activity_counts,
                    'auth_events': [{'event_type': row[0], 'success': bool(row[1]), 'count': row[2]} 
                                   for row in auth_counts]
                }
                
        except Exception as e:
            logger.error(f"Error getting activity summary: {e}")
            return {}
    
    def export_logs(self,
                   format_type: str = "json",
                   user_id: Optional[str] = None,
                   start_date: Optional[datetime] = None,
                   end_date: Optional[datetime] = None) -> Optional[str]:
        """
        Export activity logs in specified format.
        
        Args:
            format_type: Export format ("json" or "csv")
            user_id: Filter by specific user ID
            start_date: Export logs from this date onwards
            end_date: Export logs up to this date
            
        Returns:
            Exported data as string, or None if error
        """
        try:
            # Get logs with filters (no limit for export)
            logs = self.get_activity_logs(
                user_id=user_id,
                start_date=start_date,
                end_date=end_date,
                limit=10000  # Large limit for export
            )
            
            auth_events = self.get_auth_events(
                user_id=user_id,
                start_date=start_date,
                end_date=end_date,
                limit=10000
            )
            
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'activity_logs': logs,
                'auth_events': auth_events,
                'summary': self.get_activity_summary()
            }
            
            if format_type.lower() == "json":
                return json.dumps(export_data, indent=2, default=str)
            elif format_type.lower() == "csv":
                # For CSV, we'll return a simple format
                import csv
                import io
                
                output = io.StringIO()
                
                # Write activity logs
                if logs:
                    writer = csv.DictWriter(output, fieldnames=logs[0].keys())
                    writer.writeheader()
                    writer.writerows(logs)
                
                return output.getvalue()
            else:
                logger.error(f"Unsupported export format: {format_type}")
                return None
                
        except Exception as e:
            logger.error(f"Error exporting logs: {e}")
            return None


# Global activity logger instance
activity_logger = ActivityLogger()


def log_request_activity(f):
    """
    Decorator to automatically log request activities.
    
    This decorator captures request details and logs them automatically
    for any Flask route it decorates.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = datetime.now()
        
        # Get request details
        user_id = session.get('user_id')
        ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
        user_agent = request.headers.get('User-Agent')
        endpoint = request.endpoint
        method = request.method
        
        try:
            # Execute the original function
            response = f(*args, **kwargs)
            
            # Calculate response time
            end_time = datetime.now()
            response_time_ms = (end_time - start_time).total_seconds() * 1000
            
            # Determine status code
            status_code = getattr(response, 'status_code', 200)
            
            # Log the activity
            activity_logger.log_activity(
                user_id=user_id,
                activity_type="api_call" if request.is_json else "page_access",
                endpoint=endpoint,
                method=method,
                ip_address=ip_address,
                user_agent=user_agent,
                status_code=status_code,
                response_time_ms=response_time_ms,
                details={
                    'args': dict(request.args),
                    'form_data': dict(request.form) if request.form else None,
                    'json_data': request.get_json() if request.is_json else None
                }
            )
            
            return response
            
        except Exception as e:
            # Log error activity
            end_time = datetime.now()
            response_time_ms = (end_time - start_time).total_seconds() * 1000
            
            activity_logger.log_activity(
                user_id=user_id,
                activity_type="error",
                endpoint=endpoint,
                method=method,
                ip_address=ip_address,
                user_agent=user_agent,
                status_code=500,
                response_time_ms=response_time_ms,
                details={'error': str(e)}
            )
            
            raise
    
    return decorated_function