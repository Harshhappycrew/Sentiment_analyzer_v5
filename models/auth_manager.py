"""
User Authentication Manager

This module provides user authentication functionality including registration,
login, logout, and session management with activity logging integration.
"""

import hashlib
import secrets
import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from functools import wraps
from flask import session, request
from models.activity_logger import activity_logger
import logging

logger = logging.getLogger(__name__)


class AuthManager:
    """
    Handles user authentication operations with integrated activity logging.
    
    Features:
    - User registration and login
    - Password hashing and verification
    - Session management
    - Integration with activity logging
    - Admin user management
    """
    
    def __init__(self, db_path: str = "data/users.db"):
        """
        Initialize the AuthManager with database connection.
        
        Args:
            db_path (str): Path to SQLite database file for users
        """
        self.db_path = db_path
        self._ensure_db_directory()
        self._init_database()
    
    def _ensure_db_directory(self):
        """Ensure the database directory exists."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
    
    def _init_database(self):
        """Initialize the user database with required tables."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create users table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        salt TEXT NOT NULL,
                        is_admin BOOLEAN DEFAULT FALSE,
                        is_active BOOLEAN DEFAULT TRUE,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        last_login DATETIME,
                        login_attempts INTEGER DEFAULT 0,
                        locked_until DATETIME
                    )
                ''')
                
                # Create sessions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_sessions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        session_id TEXT UNIQUE NOT NULL,
                        ip_address TEXT,
                        user_agent TEXT,
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                        expires_at DATETIME,
                        is_active BOOLEAN DEFAULT TRUE,
                        FOREIGN KEY (user_id) REFERENCES users (id)
                    )
                ''')
                
                # Create indexes
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_session_id ON user_sessions(session_id)')
                
                conn.commit()
                
                # Create default admin user if none exists
                self._create_default_admin()
                
                logger.info("Authentication database initialized successfully")
                
        except Exception as e:
            logger.error(f"Error initializing authentication database: {e}")
            raise
    
    def _create_default_admin(self):
        """Create a default admin user if no admin exists."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if any admin user exists
                cursor.execute('SELECT COUNT(*) FROM users WHERE is_admin = TRUE')
                admin_count = cursor.fetchone()[0]
                
                if admin_count == 0:
                    # Create default admin user
                    default_password = "admin123"  # Should be changed in production
                    salt = secrets.token_hex(32)
                    password_hash = self._hash_password(default_password, salt)
                    
                    cursor.execute('''
                        INSERT INTO users (username, email, password_hash, salt, is_admin)
                        VALUES (?, ?, ?, ?, ?)
                    ''', ("admin", "admin@sentiment-analyzer.com", password_hash, salt, True))
                    
                    conn.commit()
                    logger.info("Default admin user created (username: admin, password: admin123)")
                    
        except Exception as e:
            logger.error(f"Error creating default admin user: {e}")
    
    def _hash_password(self, password: str, salt: str) -> str:
        """Hash a password with salt using SHA-256."""
        return hashlib.sha256((password + salt).encode()).hexdigest()
    
    def _verify_password(self, password: str, salt: str, password_hash: str) -> bool:
        """Verify a password against its hash."""
        return self._hash_password(password, salt) == password_hash
    
    def register_user(self, username: str, email: str, password: str, 
                     is_admin: bool = False) -> Dict[str, Any]:
        """
        Register a new user.
        
        Args:
            username: Unique username
            email: User email address
            password: Plain text password
            is_admin: Whether user should have admin privileges
            
        Returns:
            Dictionary with success status and message
        """
        try:
            # Get client info for logging
            ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            user_agent = request.headers.get('User-Agent')
            
            # Validate input
            if len(username) < 3:
                activity_logger.log_auth_event(
                    user_id=None,
                    event_type="registration",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=False,
                    failure_reason="Username too short"
                )
                return {"success": False, "message": "Username must be at least 3 characters long"}
            
            if len(password) < 6:
                activity_logger.log_auth_event(
                    user_id=None,
                    event_type="registration",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=False,
                    failure_reason="Password too short"
                )
                return {"success": False, "message": "Password must be at least 6 characters long"}
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if username or email already exists
                cursor.execute('SELECT username, email FROM users WHERE username = ? OR email = ?', 
                             (username, email))
                existing = cursor.fetchone()
                
                if existing:
                    failure_reason = "Username already exists" if existing[0] == username else "Email already exists"
                    activity_logger.log_auth_event(
                        user_id=None,
                        event_type="registration",
                        ip_address=ip_address,
                        user_agent=user_agent,
                        success=False,
                        failure_reason=failure_reason
                    )
                    return {"success": False, "message": failure_reason}
                
                # Create new user
                salt = secrets.token_hex(32)
                password_hash = self._hash_password(password, salt)
                
                cursor.execute('''
                    INSERT INTO users (username, email, password_hash, salt, is_admin)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, email, password_hash, salt, is_admin))
                
                user_id = cursor.lastrowid
                conn.commit()
                
                # Log successful registration
                activity_logger.log_auth_event(
                    user_id=str(user_id),
                    event_type="registration",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=True,
                    additional_data={"username": username, "email": email, "is_admin": is_admin}
                )
                
                return {"success": True, "message": "User registered successfully", "user_id": user_id}
                
        except Exception as e:
            logger.error(f"Error registering user: {e}")
            activity_logger.log_auth_event(
                user_id=None,
                event_type="registration",
                ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
                user_agent=request.headers.get('User-Agent'),
                success=False,
                failure_reason=f"System error: {str(e)}"
            )
            return {"success": False, "message": "Registration failed due to system error"}
    
    def login_user(self, username: str, password: str) -> Dict[str, Any]:
        """
        Authenticate and login a user.
        
        Args:
            username: Username or email
            password: Plain text password
            
        Returns:
            Dictionary with success status, message, and user info
        """
        try:
            ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            user_agent = request.headers.get('User-Agent')
            
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Find user by username or email
                cursor.execute('''
                    SELECT * FROM users 
                    WHERE (username = ? OR email = ?) AND is_active = TRUE
                ''', (username, username))
                
                user = cursor.fetchone()
                
                if not user:
                    activity_logger.log_auth_event(
                        user_id=None,
                        event_type="login",
                        ip_address=ip_address,
                        user_agent=user_agent,
                        success=False,
                        failure_reason="User not found"
                    )
                    return {"success": False, "message": "Invalid username or password"}
                
                # Check if account is locked
                if user['locked_until'] and datetime.fromisoformat(user['locked_until']) > datetime.now():
                    activity_logger.log_auth_event(
                        user_id=str(user['id']),
                        event_type="login",
                        ip_address=ip_address,
                        user_agent=user_agent,
                        success=False,
                        failure_reason="Account locked"
                    )
                    return {"success": False, "message": "Account is temporarily locked"}
                
                # Verify password
                if not self._verify_password(password, user['salt'], user['password_hash']):
                    # Increment login attempts
                    new_attempts = user['login_attempts'] + 1
                    locked_until = None
                    
                    # Lock account after 5 failed attempts for 30 minutes
                    if new_attempts >= 5:
                        locked_until = (datetime.now() + timedelta(minutes=30)).isoformat()
                    
                    cursor.execute('''
                        UPDATE users 
                        SET login_attempts = ?, locked_until = ?
                        WHERE id = ?
                    ''', (new_attempts, locked_until, user['id']))
                    conn.commit()
                    
                    activity_logger.log_auth_event(
                        user_id=str(user['id']),
                        event_type="login",
                        ip_address=ip_address,
                        user_agent=user_agent,
                        success=False,
                        failure_reason="Invalid password",
                        additional_data={"attempts": new_attempts, "locked": locked_until is not None}
                    )
                    
                    return {"success": False, "message": "Invalid username or password"}
                
                # Successful login - reset attempts and update last login
                cursor.execute('''
                    UPDATE users 
                    SET login_attempts = 0, locked_until = NULL, last_login = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (user['id'],))
                
                # Create session
                session_id = secrets.token_urlsafe(32)
                expires_at = (datetime.now() + timedelta(hours=24)).isoformat()
                
                cursor.execute('''
                    INSERT INTO user_sessions 
                    (user_id, session_id, ip_address, user_agent, expires_at)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user['id'], session_id, ip_address, user_agent, expires_at))
                
                conn.commit()
                
                # Set session data
                session['user_id'] = str(user['id'])
                session['username'] = user['username']
                session['is_admin'] = bool(user['is_admin'])
                session['session_id'] = session_id
                
                # Log successful login
                activity_logger.log_auth_event(
                    user_id=str(user['id']),
                    event_type="login",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=True,
                    additional_data={"username": user['username'], "is_admin": bool(user['is_admin'])}
                )
                
                return {
                    "success": True,
                    "message": "Login successful",
                    "user": {
                        "id": user['id'],
                        "username": user['username'],
                        "email": user['email'],
                        "is_admin": bool(user['is_admin'])
                    }
                }
                
        except Exception as e:
            logger.error(f"Error during login: {e}")
            activity_logger.log_auth_event(
                user_id=None,
                event_type="login",
                ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
                user_agent=request.headers.get('User-Agent'),
                success=False,
                failure_reason=f"System error: {str(e)}"
            )
            return {"success": False, "message": "Login failed due to system error"}
    
    def logout_user(self) -> Dict[str, Any]:
        """
        Logout the current user.
        
        Returns:
            Dictionary with success status and message
        """
        try:
            user_id = session.get('user_id')
            session_id = session.get('session_id')
            ip_address = request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr)
            user_agent = request.headers.get('User-Agent')
            
            if user_id and session_id:
                # Deactivate session in database
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        UPDATE user_sessions 
                        SET is_active = FALSE 
                        WHERE session_id = ? AND user_id = ?
                    ''', (session_id, user_id))
                    conn.commit()
                
                # Log logout event
                activity_logger.log_auth_event(
                    user_id=user_id,
                    event_type="logout",
                    ip_address=ip_address,
                    user_agent=user_agent,
                    success=True
                )
            
            # Clear session
            session.clear()
            
            return {"success": True, "message": "Logout successful"}
            
        except Exception as e:
            logger.error(f"Error during logout: {e}")
            return {"success": False, "message": "Logout failed"}
    
    def is_authenticated(self) -> bool:
        """Check if current user is authenticated."""
        return 'user_id' in session and 'session_id' in session
    
    def is_admin(self) -> bool:
        """Check if current user is an admin."""
        return session.get('is_admin', False)
    
    def get_current_user(self) -> Optional[Dict[str, Any]]:
        """Get current user information."""
        if not self.is_authenticated():
            return None
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT id, username, email, is_admin, created_at, last_login
                    FROM users 
                    WHERE id = ? AND is_active = TRUE
                ''', (session['user_id'],))
                
                user = cursor.fetchone()
                return dict(user) if user else None
                
        except Exception as e:
            logger.error(f"Error getting current user: {e}")
            return None


# Global auth manager instance
auth_manager = AuthManager()


def require_auth(f):
    """Decorator to require authentication for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not auth_manager.is_authenticated():
            return {"error": "Authentication required"}, 401
        return f(*args, **kwargs)
    return decorated_function


def require_admin(f):
    """Decorator to require admin privileges for a route."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not auth_manager.is_authenticated():
            return {"error": "Authentication required"}, 401
        if not auth_manager.is_admin():
            return {"error": "Admin privileges required"}, 403
        return f(*args, **kwargs)
    return decorated_function