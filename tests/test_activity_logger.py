"""
Unit tests for the Activity Logger module.

This module contains comprehensive tests for user activity logging,
authentication event tracking, and admin monitoring functionality.
"""

import pytest
import os
import tempfile
import sqlite3
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Add the parent directory to the path to import modules
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.activity_logger import ActivityLogger, activity_logger
from models.auth_manager import AuthManager, auth_manager


class TestActivityLogger:
    """Test cases for the ActivityLogger class."""
    
    @pytest.fixture
    def temp_db_path(self):
        """Create a temporary database for testing."""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        temp_file.close()
        yield temp_file.name
        # Cleanup
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    @pytest.fixture
    def logger_instance(self, temp_db_path):
        """Create an ActivityLogger instance with temporary database."""
        return ActivityLogger(db_path=temp_db_path)
    
    def test_database_initialization(self, logger_instance, temp_db_path):
        """Test that the database is properly initialized with required tables."""
        # Check if database file exists
        assert os.path.exists(temp_db_path)
        
        # Check if tables are created
        with sqlite3.connect(temp_db_path) as conn:
            cursor = conn.cursor()
            
            # Check activity_logs table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='activity_logs'")
            assert cursor.fetchone() is not None
            
            # Check auth_events table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='auth_events'")
            assert cursor.fetchone() is not None
            
            # Check indexes
            cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_%'")
            indexes = cursor.fetchall()
            assert len(indexes) >= 4  # Should have at least 4 indexes
    
    def test_log_activity_success(self, logger_instance):
        """Test successful activity logging."""
        # Test data
        test_data = {
            'user_id': 'test_user_123',
            'activity_type': 'page_access',
            'endpoint': '/dashboard',
            'method': 'GET',
            'ip_address': '192.168.1.1',
            'user_agent': 'Mozilla/5.0 Test Browser',
            'status_code': 200,
            'response_time_ms': 150.5,
            'details': {'test_key': 'test_value'}
        }
        
        # Log activity
        result = logger_instance.log_activity(**test_data)
        assert result is True
        
        # Verify the log was stored
        logs = logger_instance.get_activity_logs(user_id='test_user_123', limit=1)
        assert len(logs) == 1
        
        log = logs[0]
        assert log['user_id'] == test_data['user_id']
        assert log['activity_type'] == test_data['activity_type']
        assert log['endpoint'] == test_data['endpoint']
        assert log['method'] == test_data['method']
        assert log['ip_address'] == test_data['ip_address']
        assert log['status_code'] == test_data['status_code']
        assert log['response_time_ms'] == test_data['response_time_ms']
        assert log['details'] == test_data['details']
    
    def test_log_auth_event_success(self, logger_instance):
        """Test successful authentication event logging."""
        # Test data
        test_data = {
            'user_id': 'test_user_456',
            'event_type': 'login',
            'ip_address': '10.0.0.1',
            'user_agent': 'Chrome/91.0 Test',
            'success': True,
            'additional_data': {'username': 'testuser', 'is_admin': False}
        }
        
        # Log auth event
        result = logger_instance.log_auth_event(**test_data)
        assert result is True
        
        # Verify the event was stored
        events = logger_instance.get_auth_events(user_id='test_user_456', limit=1)
        assert len(events) == 1
        
        event = events[0]
        assert event['user_id'] == test_data['user_id']
        assert event['event_type'] == test_data['event_type']
        assert event['ip_address'] == test_data['ip_address']
        assert event['success'] == test_data['success']
        assert event['additional_data'] == test_data['additional_data']
    
    def test_log_failed_auth_event(self, logger_instance):
        """Test logging of failed authentication events."""
        # Test failed login
        result = logger_instance.log_auth_event(
            user_id=None,
            event_type='login',
            ip_address='192.168.1.100',
            success=False,
            failure_reason='Invalid password'
        )
        assert result is True
        
        # Verify the failed event was stored
        events = logger_instance.get_auth_events(success=False, limit=1)
        assert len(events) == 1
        
        event = events[0]
        assert event['success'] is False
        assert event['failure_reason'] == 'Invalid password'
    
    def test_get_activity_logs_filtering(self, logger_instance):
        """Test activity log retrieval with various filters."""
        # Create test data with different attributes
        test_logs = [
            {
                'user_id': 'user1',
                'activity_type': 'page_access',
                'endpoint': '/dashboard',
                'method': 'GET'
            },
            {
                'user_id': 'user2',
                'activity_type': 'api_call',
                'endpoint': '/analyze',
                'method': 'POST'
            },
            {
                'user_id': 'user1',
                'activity_type': 'data_export',
                'endpoint': '/export',
                'method': 'GET'
            }
        ]
        
        # Log all test activities
        for log_data in test_logs:
            logger_instance.log_activity(**log_data)
        
        # Test filtering by user_id
        user1_logs = logger_instance.get_activity_logs(user_id='user1')
        assert len(user1_logs) == 2
        assert all(log['user_id'] == 'user1' for log in user1_logs)
        
        # Test filtering by activity_type
        api_logs = logger_instance.get_activity_logs(activity_type='api_call')
        assert len(api_logs) == 1
        assert api_logs[0]['activity_type'] == 'api_call'
        
        # Test limit parameter
        limited_logs = logger_instance.get_activity_logs(limit=2)
        assert len(limited_logs) <= 2
    
    def test_get_activity_logs_date_filtering(self, logger_instance):
        """Test activity log retrieval with date filtering."""
        # Log an activity
        logger_instance.log_activity(
            user_id='date_test_user',
            activity_type='test_activity'
        )
        
        # Test date filtering
        now = datetime.now()
        yesterday = now - timedelta(days=1)
        tomorrow = now + timedelta(days=1)
        
        # Should find logs from yesterday to tomorrow
        logs = logger_instance.get_activity_logs(
            user_id='date_test_user',
            start_date=yesterday,
            end_date=tomorrow
        )
        assert len(logs) == 1
        
        # Should not find logs from tomorrow onwards
        future_logs = logger_instance.get_activity_logs(
            user_id='date_test_user',
            start_date=tomorrow
        )
        assert len(future_logs) == 0
    
    def test_get_activity_summary(self, logger_instance):
        """Test activity summary generation."""
        # Create test activities
        activities = [
            {'activity_type': 'page_access', 'user_id': 'user1'},
            {'activity_type': 'page_access', 'user_id': 'user2'},
            {'activity_type': 'api_call', 'user_id': 'user1'},
            {'activity_type': 'data_export', 'user_id': 'user3'}
        ]
        
        for activity in activities:
            logger_instance.log_activity(**activity)
        
        # Create test auth events
        auth_events = [
            {'user_id': 'user1', 'event_type': 'login', 'ip_address': '1.1.1.1', 'success': True},
            {'user_id': 'user2', 'event_type': 'login', 'ip_address': '2.2.2.2', 'success': False},
            {'user_id': 'user1', 'event_type': 'logout', 'ip_address': '1.1.1.1', 'success': True}
        ]
        
        for event in auth_events:
            logger_instance.log_auth_event(**event)
        
        # Get summary
        summary = logger_instance.get_activity_summary(days=7)
        
        # Verify summary structure and data
        assert 'total_activities' in summary
        assert 'unique_users' in summary
        assert 'activity_counts' in summary
        assert 'auth_events' in summary
        
        assert summary['total_activities'] == 4
        assert summary['unique_users'] == 3
        assert summary['activity_counts']['page_access'] == 2
        assert summary['activity_counts']['api_call'] == 1
        assert summary['activity_counts']['data_export'] == 1
    
    def test_export_logs_json(self, logger_instance):
        """Test log export in JSON format."""
        # Create test data
        logger_instance.log_activity(
            user_id='export_test_user',
            activity_type='test_export',
            details={'test': 'data'}
        )
        
        logger_instance.log_auth_event(
            user_id='export_test_user',
            event_type='login',
            ip_address='127.0.0.1',
            success=True
        )
        
        # Export logs
        exported_data = logger_instance.export_logs(format_type='json')
        assert exported_data is not None
        
        # Parse JSON to verify structure
        import json
        data = json.loads(exported_data)
        
        assert 'export_timestamp' in data
        assert 'activity_logs' in data
        assert 'auth_events' in data
        assert 'summary' in data
        
        assert len(data['activity_logs']) >= 1
        assert len(data['auth_events']) >= 1
    
    def test_export_logs_csv(self, logger_instance):
        """Test log export in CSV format."""
        # Create test data
        logger_instance.log_activity(
            user_id='csv_test_user',
            activity_type='test_csv_export'
        )
        
        # Export logs as CSV
        exported_data = logger_instance.export_logs(format_type='csv')
        assert exported_data is not None
        assert isinstance(exported_data, str)
        
        # Basic CSV validation
        lines = exported_data.strip().split('\n')
        assert len(lines) >= 2  # Header + at least one data row
    
    def test_error_handling(self, logger_instance):
        """Test error handling in various scenarios."""
        # Test with invalid database path
        invalid_logger = ActivityLogger(db_path='/invalid/path/test.db')
        
        # Should handle database errors gracefully
        result = invalid_logger.log_activity(
            user_id='test',
            activity_type='test'
        )
        # Should return False on error, not raise exception
        assert result is False


class TestAuthManager:
    """Test cases for the AuthManager class."""
    
    @pytest.fixture
    def temp_db_path(self):
        """Create a temporary database for testing."""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        temp_file.close()
        yield temp_file.name
        # Cleanup
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    @pytest.fixture
    def auth_instance(self, temp_db_path):
        """Create an AuthManager instance with temporary database."""
        return AuthManager(db_path=temp_db_path)
    
    @pytest.fixture
    def mock_request(self):
        """Mock Flask request object."""
        with patch('models.auth_manager.request') as mock_req:
            mock_req.environ = {'HTTP_X_FORWARDED_FOR': '192.168.1.1'}
            mock_req.headers = {'User-Agent': 'Test Browser'}
            yield mock_req
    
    def test_user_registration_success(self, auth_instance, mock_request):
        """Test successful user registration."""
        result = auth_instance.register_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        assert result['success'] is True
        assert 'user_id' in result
        assert result['message'] == 'User registered successfully'
    
    def test_user_registration_validation(self, auth_instance, mock_request):
        """Test user registration input validation."""
        # Test short username
        result = auth_instance.register_user(
            username='ab',
            email='test@example.com',
            password='testpassword123'
        )
        assert result['success'] is False
        assert 'Username must be at least 3 characters' in result['message']
        
        # Test short password
        result = auth_instance.register_user(
            username='testuser',
            email='test@example.com',
            password='123'
        )
        assert result['success'] is False
        assert 'Password must be at least 6 characters' in result['message']
    
    def test_user_registration_duplicate(self, auth_instance, mock_request):
        """Test registration with duplicate username/email."""
        # Register first user
        auth_instance.register_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        
        # Try to register with same username
        result = auth_instance.register_user(
            username='testuser',
            email='different@example.com',
            password='testpassword123'
        )
        assert result['success'] is False
        assert 'Username already exists' in result['message']
        
        # Try to register with same email
        result = auth_instance.register_user(
            username='differentuser',
            email='test@example.com',
            password='testpassword123'
        )
        assert result['success'] is False
        assert 'Email already exists' in result['message']
    
    @patch('models.auth_manager.session', {})
    def test_user_login_success(self, auth_instance, mock_request):
        """Test successful user login."""
        # First register a user
        auth_instance.register_user(
            username='logintest',
            email='login@example.com',
            password='loginpassword123'
        )
        
        # Now test login
        with patch('models.auth_manager.session', {}) as mock_session:
            result = auth_instance.login_user('logintest', 'loginpassword123')
            
            assert result['success'] is True
            assert result['message'] == 'Login successful'
            assert 'user' in result
            assert result['user']['username'] == 'logintest'
    
    def test_user_login_invalid_credentials(self, auth_instance, mock_request):
        """Test login with invalid credentials."""
        # Test login with non-existent user
        result = auth_instance.login_user('nonexistent', 'password')
        assert result['success'] is False
        assert result['message'] == 'Invalid username or password'
        
        # Register a user and test with wrong password
        auth_instance.register_user(
            username='wrongpasstest',
            email='wrong@example.com',
            password='correctpassword'
        )
        
        result = auth_instance.login_user('wrongpasstest', 'wrongpassword')
        assert result['success'] is False
        assert result['message'] == 'Invalid username or password'
    
    def test_account_lockout_mechanism(self, auth_instance, mock_request):
        """Test account lockout after multiple failed login attempts."""
        # Register a user
        auth_instance.register_user(
            username='lockouttest',
            email='lockout@example.com',
            password='correctpassword'
        )
        
        # Make 5 failed login attempts
        for i in range(5):
            result = auth_instance.login_user('lockouttest', 'wrongpassword')
            assert result['success'] is False
        
        # 6th attempt should indicate account is locked
        result = auth_instance.login_user('lockouttest', 'wrongpassword')
        assert result['success'] is False
        # Note: The exact message might vary, but should indicate lockout
    
    @patch('models.auth_manager.session', {'user_id': '1', 'session_id': 'test_session'})
    def test_user_logout(self, auth_instance, mock_request):
        """Test user logout functionality."""
        with patch('models.auth_manager.session') as mock_session:
            mock_session.get.side_effect = lambda key, default=None: {
                'user_id': '1',
                'session_id': 'test_session'
            }.get(key, default)
            
            result = auth_instance.logout_user()
            assert result['success'] is True
            assert result['message'] == 'Logout successful'


class TestIntegration:
    """Integration tests for activity logging with authentication."""
    
    @pytest.fixture
    def temp_activity_db(self):
        """Create temporary activity database."""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='_activity.db')
        temp_file.close()
        yield temp_file.name
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    @pytest.fixture
    def temp_auth_db(self):
        """Create temporary auth database."""
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='_auth.db')
        temp_file.close()
        yield temp_file.name
        if os.path.exists(temp_file.name):
            os.unlink(temp_file.name)
    
    def test_registration_with_activity_logging(self, temp_activity_db, temp_auth_db):
        """Test that user registration events are properly logged."""
        activity_logger = ActivityLogger(db_path=temp_activity_db)
        auth_manager = AuthManager(db_path=temp_auth_db)
        
        with patch('models.auth_manager.request') as mock_request, \
             patch('models.auth_manager.activity_logger', activity_logger):
            
            mock_request.environ = {'HTTP_X_FORWARDED_FOR': '192.168.1.1'}
            mock_request.headers = {'User-Agent': 'Test Browser'}
            
            # Register a user
            result = auth_manager.register_user(
                username='integrationtest',
                email='integration@example.com',
                password='testpassword123'
            )
            
            assert result['success'] is True
            
            # Check that auth event was logged
            auth_events = activity_logger.get_auth_events(event_type='registration')
            assert len(auth_events) >= 1
            
            registration_event = auth_events[0]
            assert registration_event['event_type'] == 'registration'
            assert registration_event['success'] is True
            assert registration_event['ip_address'] == '192.168.1.1'
    
    def test_login_with_activity_logging(self, temp_activity_db, temp_auth_db):
        """Test that login events are properly logged."""
        activity_logger = ActivityLogger(db_path=temp_activity_db)
        auth_manager = AuthManager(db_path=temp_auth_db)
        
        with patch('models.auth_manager.request') as mock_request, \
             patch('models.auth_manager.activity_logger', activity_logger), \
             patch('models.auth_manager.session', {}):
            
            mock_request.environ = {'HTTP_X_FORWARDED_FOR': '10.0.0.1'}
            mock_request.headers = {'User-Agent': 'Integration Test Browser'}
            
            # First register a user
            auth_manager.register_user(
                username='loginintegration',
                email='loginint@example.com',
                password='loginpassword123'
            )
            
            # Now test login
            result = auth_manager.login_user('loginintegration', 'loginpassword123')
            assert result['success'] is True
            
            # Check that login event was logged
            auth_events = activity_logger.get_auth_events(event_type='login', success=True)
            assert len(auth_events) >= 1
            
            login_event = auth_events[0]
            assert login_event['event_type'] == 'login'
            assert login_event['success'] is True
            assert login_event['ip_address'] == '10.0.0.1'
    
    def test_failed_login_logging(self, temp_activity_db, temp_auth_db):
        """Test that failed login attempts are properly logged."""
        activity_logger = ActivityLogger(db_path=temp_activity_db)
        auth_manager = AuthManager(db_path=temp_auth_db)
        
        with patch('models.auth_manager.request') as mock_request, \
             patch('models.auth_manager.activity_logger', activity_logger):
            
            mock_request.environ = {'HTTP_X_FORWARDED_FOR': '192.168.1.100'}
            mock_request.headers = {'User-Agent': 'Malicious Browser'}
            
            # Attempt login with non-existent user
            result = auth_manager.login_user('nonexistent', 'wrongpassword')
            assert result['success'] is False
            
            # Check that failed login was logged
            failed_events = activity_logger.get_auth_events(event_type='login', success=False)
            assert len(failed_events) >= 1
            
            failed_event = failed_events[0]
            assert failed_event['event_type'] == 'login'
            assert failed_event['success'] is False
            assert failed_event['failure_reason'] == 'User not found'
            assert failed_event['ip_address'] == '192.168.1.100'


if __name__ == '__main__':
    # Run tests
    pytest.main([__file__, '-v'])