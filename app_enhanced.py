from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, session
import json
from datetime import datetime, timedelta
import logging
import traceback
from functools import wraps
from models.data_collector import TwitterCollector, RedditCollector, collect_all_data
from models.sentiment_model import SentimentAnalyzer
from models.activity_logger import activity_logger, log_request_activity
from models.auth_manager import auth_manager, require_auth, require_admin
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Initialize sentiment analyzer
sentiment_analyzer = SentimentAnalyzer()

# Global variables for caching
cached_results = {}
analysis_history = []

# Activity logging middleware
@app.before_request
def before_request():
    """Log request start time for performance tracking."""
    request.start_time = datetime.now()

@app.after_request
def after_request(response):
    """Log request completion with activity tracking."""
    if hasattr(request, 'start_time'):
        response_time = (datetime.now() - request.start_time).total_seconds() * 1000
        
        # Skip logging for static files
        if not request.endpoint or request.endpoint == 'static':
            return response
        
        # Log activity for all requests
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="api_call" if request.is_json else "page_access",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            status_code=response.status_code,
            response_time_ms=response_time
        )
    
    return response

# Authentication routes
@app.route('/auth/register', methods=['POST'])
@log_request_activity
def register():
    """User registration endpoint with activity logging."""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        result = auth_manager.register_user(username, email, password)
        
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Error in registration: {e}")
        return jsonify({"success": False, "message": "Registration failed"}), 500

@app.route('/auth/login', methods=['POST'])
@log_request_activity
def login():
    """User login endpoint with activity logging."""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        password = data.get('password', '')
        
        result = auth_manager.login_user(username, password)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 401
            
    except Exception as e:
        logger.error(f"Error in login: {e}")
        return jsonify({"success": False, "message": "Login failed"}), 500

@app.route('/auth/logout', methods=['POST'])
@log_request_activity
def logout():
    """User logout endpoint with activity logging."""
    try:
        result = auth_manager.logout_user()
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"Error in logout: {e}")
        return jsonify({"success": False, "message": "Logout failed"}), 500

@app.route('/auth/status')
@log_request_activity
def auth_status():
    """Check authentication status."""
    return jsonify({
        'authenticated': auth_manager.is_authenticated(),
        'is_admin': auth_manager.is_admin(),
        'user': auth_manager.get_current_user()
    })

# Admin activity monitoring endpoints
@app.route('/admin/activity-logs')
@require_admin
@log_request_activity
def get_activity_logs():
    """
    Admin endpoint to retrieve activity logs with filtering.
    
    Query parameters:
    - user_id: Filter by user ID
    - activity_type: Filter by activity type
    - start_date: Start date (ISO format)
    - end_date: End date (ISO format)
    - limit: Number of records (default: 100)
    - offset: Pagination offset (default: 0)
    """
    try:
        # Parse query parameters
        user_id = request.args.get('user_id')
        activity_type = request.args.get('activity_type')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Parse dates
        start_date = None
        end_date = None
        
        if request.args.get('start_date'):
            start_date = datetime.fromisoformat(request.args.get('start_date'))
        if request.args.get('end_date'):
            end_date = datetime.fromisoformat(request.args.get('end_date'))
        
        # Get activity logs
        logs = activity_logger.get_activity_logs(
            user_id=user_id,
            activity_type=activity_type,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset
        )
        
        return jsonify({
            'success': True,
            'logs': logs,
            'count': len(logs),
            'filters': {
                'user_id': user_id,
                'activity_type': activity_type,
                'start_date': start_date.isoformat() if start_date else None,
                'end_date': end_date.isoformat() if end_date else None,
                'limit': limit,
                'offset': offset
            }
        })
        
    except Exception as e:
        logger.error(f"Error retrieving activity logs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/auth-events')
@require_admin
@log_request_activity
def get_auth_events():
    """
    Admin endpoint to retrieve authentication events.
    
    Query parameters similar to activity-logs endpoint.
    """
    try:
        user_id = request.args.get('user_id')
        event_type = request.args.get('event_type')
        success = request.args.get('success')
        limit = int(request.args.get('limit', 100))
        offset = int(request.args.get('offset', 0))
        
        # Parse success parameter
        success_filter = None
        if success is not None:
            success_filter = success.lower() == 'true'
        
        # Parse dates
        start_date = None
        end_date = None
        
        if request.args.get('start_date'):
            start_date = datetime.fromisoformat(request.args.get('start_date'))
        if request.args.get('end_date'):
            end_date = datetime.fromisoformat(request.args.get('end_date'))
        
        # Get auth events
        events = activity_logger.get_auth_events(
            user_id=user_id,
            event_type=event_type,
            success=success_filter,
            start_date=start_date,
            end_date=end_date,
            limit=limit,
            offset=offset
        )
        
        return jsonify({
            'success': True,
            'events': events,
            'count': len(events),
            'filters': {
                'user_id': user_id,
                'event_type': event_type,
                'success': success_filter,
                'start_date': start_date.isoformat() if start_date else None,
                'end_date': end_date.isoformat() if end_date else None,
                'limit': limit,
                'offset': offset
            }
        })
        
    except Exception as e:
        logger.error(f"Error retrieving auth events: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/activity-summary')
@require_admin
@log_request_activity
def get_activity_summary():
    """
    Admin endpoint to get activity summary statistics.
    
    Query parameters:
    - days: Number of days to include (default: 7)
    """
    try:
        days = int(request.args.get('days', 7))
        summary = activity_logger.get_activity_summary(days=days)
        
        return jsonify({
            'success': True,
            'summary': summary
        })
        
    except Exception as e:
        logger.error(f"Error getting activity summary: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/export-logs')
@require_admin
@log_request_activity
def export_activity_logs():
    """
    Admin endpoint to export activity logs.
    
    Query parameters:
    - format: Export format (json or csv, default: json)
    - user_id: Filter by user ID
    - start_date: Start date (ISO format)
    - end_date: End date (ISO format)
    """
    try:
        format_type = request.args.get('format', 'json').lower()
        user_id = request.args.get('user_id')
        
        # Parse dates
        start_date = None
        end_date = None
        
        if request.args.get('start_date'):
            start_date = datetime.fromisoformat(request.args.get('start_date'))
        if request.args.get('end_date'):
            end_date = datetime.fromisoformat(request.args.get('end_date'))
        
        # Export logs
        exported_data = activity_logger.export_logs(
            format_type=format_type,
            user_id=user_id,
            start_date=start_date,
            end_date=end_date
        )
        
        if exported_data is None:
            return jsonify({'success': False, 'error': 'Export failed'}), 500
        
        # Set appropriate content type and filename
        if format_type == 'csv':
            response = app.response_class(
                exported_data,
                mimetype='text/csv',
                headers={'Content-Disposition': f'attachment; filename=activity_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'}
            )
        else:
            response = app.response_class(
                exported_data,
                mimetype='application/json',
                headers={'Content-Disposition': f'attachment; filename=activity_logs_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'}
            )
        
        return response
        
    except Exception as e:
        logger.error(f"Error exporting logs: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/admin/dashboard')
@require_admin
@log_request_activity
def admin_dashboard():
    """Admin dashboard page for monitoring user activity."""
    return render_template('admin_dashboard.html')

# Enhanced existing routes with activity logging
@app.route('/')
@log_request_activity
def dashboard():
    """Main dashboard page with activity logging."""
    return render_template('dashboard.html')

@app.route('/analyze', methods=['POST'])
@log_request_activity
def analyze_sentiment():
    """API endpoint for sentiment analysis with enhanced logging."""
    try:
        data = request.get_json()
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        # Perform sentiment analysis
        result = sentiment_analyzer.predict(text)
        
        # Add timestamp and original text
        result.update({
            'text': text,
            'timestamp': datetime.now().isoformat(),
            'user_id': session.get('user_id')
        })
        
        # Add to history
        analysis_history.append(result)
        
        # Keep only last 100 analyses
        if len(analysis_history) > 100:
            analysis_history.pop(0)
        
        # Log detailed analysis activity
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="sentiment_analysis",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            details={
                'text_length': len(text),
                'sentiment': result.get('sentiment'),
                'confidence': result.get('confidence')
            }
        )
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/collect-data', methods=['POST'])
@log_request_activity
def collect_data():
    """Collect data from social media platforms with enhanced logging."""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        platforms = data.get('platforms', ['twitter', 'reddit'])
        limits = data.get('limits', {'twitter': 50, 'reddit': 50})
        
        if not keyword:
            return jsonify({'error': 'No keyword provided'}), 400
        
        logger.info(f"Collecting data for keyword: {keyword}, platforms: {platforms}")
        
        results = {}
        
        # Collect from Twitter
        if 'twitter' in platforms:
            try:
                twitter_collector = TwitterCollector()
                twitter_data = twitter_collector.collect_tweets(keyword, limit=limits.get('twitter', 50))
                
                # Analyze sentiment for each tweet
                for tweet in twitter_data:
                    sentiment_result = sentiment_analyzer.predict(tweet['text'])
                    tweet.update(sentiment_result)
                
                results['twitter'] = twitter_data
                logger.info(f"Collected {len(twitter_data)} tweets")
                
            except Exception as e:
                logger.error(f"Error collecting Twitter data: {e}")
                results['twitter'] = []
        
        # Collect from Reddit
        if 'reddit' in platforms:
            try:
                reddit_collector = RedditCollector()
                reddit_data = reddit_collector.collect_posts(keyword, limit=limits.get('reddit', 50))
                
                # Analyze sentiment for each post
                for post in reddit_data:
                    sentiment_result = sentiment_analyzer.predict(post['text'])
                    post.update(sentiment_result)
                
                results['reddit'] = reddit_data
                logger.info(f"Collected {len(reddit_data)} Reddit posts")
                
            except Exception as e:
                logger.error(f"Error collecting Reddit data: {e}")
                results['reddit'] = []
        
        # Cache results
        cache_key = f"{keyword}_{'_'.join(platforms)}"
        cached_results[cache_key] = {
            'data': results,
            'timestamp': datetime.now().isoformat(),
            'keyword': keyword
        }
        
        # Calculate summary statistics
        summary = calculate_sentiment_summary(results)
        
        # Log data collection activity
        total_collected = sum(len(data) for data in results.values())
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="data_collection",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            details={
                'keyword': keyword,
                'platforms': platforms,
                'limits': limits,
                'total_collected': total_collected,
                'summary': summary
            }
        )
        
        return jsonify({
            'data': results,
            'summary': summary,
            'keyword': keyword,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in data collection: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

# Keep all other existing routes with @log_request_activity decorator
@app.route('/batch-analyze', methods=['POST'])
@log_request_activity
def batch_analyze():
    """Analyze sentiment for multiple texts with logging."""
    try:
        data = request.get_json()
        texts = data.get('texts', [])
        
        if not texts:
            return jsonify({'error': 'No texts provided'}), 400
        
        results = sentiment_analyzer.predict_batch(texts)
        
        # Log batch analysis
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="batch_analysis",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            details={
                'batch_size': len(texts),
                'total_characters': sum(len(text) for text in texts)
            }
        )
        
        return jsonify({
            'results': results,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history')
@log_request_activity
def get_analysis_history():
    """Get analysis history with logging."""
    return jsonify({
        'history': analysis_history[-50:],  # Last 50 analyses
        'total_count': len(analysis_history)
    })

@app.route('/train-model', methods=['POST'])
@require_admin
@log_request_activity
def train_model():
    """Train the sentiment analysis model (admin only) with logging."""
    try:
        data = request.get_json()
        training_data = data.get('training_data')
        labels = data.get('labels')
        
        # Train model
        accuracy, report = sentiment_analyzer.train_model(training_data, labels)
        
        # Log model training
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="model_training",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            details={
                'accuracy': accuracy,
                'training_data_size': len(training_data) if training_data else 0
            }
        )
        
        return jsonify({
            'success': True,
            'accuracy': accuracy,
            'report': report,
            'message': 'Model trained successfully'
        })
        
    except Exception as e:
        logger.error(f"Error training model: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/status')
@log_request_activity
def api_status():
    """API status endpoint with logging."""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': sentiment_analyzer.model is not None,
        'vectorizer_loaded': sentiment_analyzer.vectorizer is not None,
        'activity_logging': True,
        'authentication': True
    })

@app.route('/export-data')
@log_request_activity
def export_data():
    """Export collected data with logging."""
    try:
        # Get all cached results
        export_data = {
            'cached_results': cached_results,
            'analysis_history': analysis_history,
            'export_timestamp': datetime.now().isoformat()
        }
        
        # Log data export
        activity_logger.log_activity(
            user_id=session.get('user_id'),
            activity_type="data_export",
            endpoint=request.endpoint,
            method=request.method,
            ip_address=request.environ.get('HTTP_X_FORWARDED_FOR', request.remote_addr),
            user_agent=request.headers.get('User-Agent'),
            details={
                'cached_results_count': len(cached_results),
                'analysis_history_count': len(analysis_history)
            }
        )
        
        return jsonify(export_data)
        
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        return jsonify({'error': str(e)}), 500

def calculate_sentiment_summary(results):
    """Calculate sentiment summary statistics (unchanged)."""
    summary = {
        'total_items': 0,
        'positive': 0,
        'negative': 0,
        'neutral': 0,
        'average_confidence': 0.0,
        'platform_breakdown': {}
    }
    
    total_confidence = 0
    
    for platform, data in results.items():
        platform_summary = {'positive': 0, 'negative': 0, 'neutral': 0, 'count': len(data)}
        
        for item in data:
            sentiment = item.get('sentiment', 'neutral')
            confidence = item.get('confidence', 0.0)
            
            summary['total_items'] += 1
            summary[sentiment] += 1
            platform_summary[sentiment] += 1
            total_confidence += confidence
        
        summary['platform_breakdown'][platform] = platform_summary
    
    # Calculate average confidence
    if summary['total_items'] > 0:
        summary['average_confidence'] = total_confidence / summary['total_items']
    
    # Calculate percentages
    if summary['total_items'] > 0:
        summary['positive_percentage'] = (summary['positive'] / summary['total_items']) * 100
        summary['negative_percentage'] = (summary['negative'] / summary['total_items']) * 100
        summary['neutral_percentage'] = (summary['neutral'] / summary['total_items']) * 100
    else:
        summary['positive_percentage'] = 0
        summary['negative_percentage'] = 0
        summary['neutral_percentage'] = 0
    
    return summary

@app.errorhandler(404)
def not_found_error(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Create necessary directories
    import os
    os.makedirs('models', exist_ok=True)
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    
    # Train model if not exists
    if not os.path.exists(Config.MODEL_PATH):
        logger.info("Training initial model...")
        try:
            sentiment_analyzer.train_model()
        except Exception as e:
            logger.warning(f"Could not train initial model: {e}")
    
    app.run(debug=Config.DEBUG, host='0.0.0.0', port=5000)