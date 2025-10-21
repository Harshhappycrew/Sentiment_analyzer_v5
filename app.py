from flask import Flask, render_template, request, jsonify, flash, redirect, url_for, send_from_directory
import json
from datetime import datetime
import logging
import traceback
from models.data_collector import TwitterCollector, RedditCollector, collect_all_data
from models.sentiment_model import SentimentAnalyzer
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)
# Improve client-side performance with sensible cache age for static files
app.config.setdefault('SEND_FILE_MAX_AGE_DEFAULT', 86400)  # 1 day

# Initialize sentiment analyzer
sentiment_analyzer = SentimentAnalyzer()

# Global variables for caching
cached_results = {}
analysis_history = []

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/analyze', methods=['POST'])
def analyze_sentiment():
    """API endpoint for sentiment analysis"""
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
            'timestamp': datetime.now().isoformat()
        })
        
        # Add to history
        analysis_history.append(result)
        
        # Keep only last 100 analyses
        if len(analysis_history) > 100:
            analysis_history.pop(0)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error in sentiment analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/collect-data', methods=['POST'])
def collect_data():
    """Collect data from social media platforms"""
    try:
        data = request.get_json()
        keyword = data.get('keyword', '')
        platforms = data.get('platforms', ['twitter', 'reddit'])
        # Support both {limits:{twitter,reddit}} and flat twitter_limit/reddit_limit payloads from UI
        limits = data.get('limits') or {
            'twitter': int(data.get('twitter_limit', Config.DEFAULT_TWEET_LIMIT if hasattr(Config, 'DEFAULT_TWEET_LIMIT') else 50)),
            'reddit': int(data.get('reddit_limit', Config.DEFAULT_REDDIT_LIMIT if hasattr(Config, 'DEFAULT_REDDIT_LIMIT') else 50))
        }
        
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
                    # Ensure platform field for UI consistency
                    tweet.setdefault('platform', 'twitter')
                
                results['twitter'] = twitter_data
                logger.info(f"Collected {len(twitter_data)} tweets")
                
            except Exception as e:
                logger.error(f"Error collecting Twitter data: {e}")
                results['twitter'] = []
        
        # Collect from Reddit
        if 'reddit' in platforms:
            try:
                reddit_collector = RedditCollector()
                # Try to pass subreddits if collector supports it; otherwise fall back
                try:
                    reddit_data = reddit_collector.collect_posts(keyword, limit=limits.get('reddit', 50), subreddits=data.get('subreddits'))
                except TypeError:
                    reddit_data = reddit_collector.collect_posts(keyword, limit=limits.get('reddit', 50))
                
                # Analyze sentiment for each post
                for post in reddit_data:
                    sentiment_result = sentiment_analyzer.predict(post['text'])
                    post.update(sentiment_result)
                    # Ensure platform field for UI consistency
                    post.setdefault('platform', 'reddit')
                
                results['reddit'] = reddit_data
                logger.info(f"Collected {len(reddit_data)} Reddit posts")
                
            except Exception as e:
                logger.error(f"Error collecting Reddit data: {e}")
                results['reddit'] = []
        
        # Cache results
        cache_key = f"{keyword}_{'-'.join(platforms)}"
        cached_results[cache_key] = {
            'data': results,
            'timestamp': datetime.now().isoformat(),
            'keyword': keyword
        }
        
        # Calculate summary statistics
        summary = calculate_sentiment_summary(results)
        
        total_collected = sum(len(items) for items in results.values())
        return jsonify({
            'data': results,
            'summary': summary,
            'keyword': keyword,
            'timestamp': datetime.now().isoformat(),
            'total_collected': total_collected
        })
        
    except Exception as e:
        logger.error(f"Error in data collection: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    """Analyze sentiment for multiple texts"""
    try:
        data = request.get_json()
        texts = data.get('texts', [])
        
        if not texts:
            return jsonify({'error': 'No texts provided'}), 400
        
        results = sentiment_analyzer.predict_batch(texts)
        
        return jsonify({
            'results': results,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error in batch analysis: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_analysis_history():
    """Get analysis history"""
    return jsonify({
        'history': analysis_history[-50:],  # Last 50 analyses
        'total_count': len(analysis_history)
    })

@app.route('/train-model', methods=['POST'])
def train_model():
    """Train the sentiment analysis model"""
    try:
        data = request.get_json()
        training_data = data.get('training_data')
        labels = data.get('labels')
        
        # Train model
        accuracy, report = sentiment_analyzer.train_model(training_data, labels)
        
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
def api_status():
    """API status endpoint"""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': sentiment_analyzer.model is not None,
        'vectorizer_loaded': sentiment_analyzer.vectorizer is not None
    })

@app.route('/api-status')
def api_status_compat():
    """Compatibility API status endpoint expected by enhanced UI.
    Returns consolidated service availability for UI display.
    """
    try:
        api_status = {
            'twitter': bool(getattr(Config, 'TWITTER_BEARER_TOKEN', None) or getattr(Config, 'TWITTER_API_KEY', None)),
            'reddit': bool(getattr(Config, 'REDDIT_CLIENT_ID', None) and getattr(Config, 'REDDIT_CLIENT_SECRET', None)),
            'sentiment_model': bool(getattr(sentiment_analyzer, 'model', None))
        }
        return jsonify({'api_status': api_status, 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        logger.error(f"Error building api status: {e}")
        return jsonify({'api_status': {'twitter': False, 'reddit': False, 'sentiment_model': False}}), 200

# Service worker route at application root for proper scope
@app.route('/sw.js')
def service_worker():
    return send_from_directory('static', 'sw.js', mimetype='application/javascript')

@app.route('/export-data')
def export_data():
    """Export collected data"""
    try:
        # Get all cached results
        export_data = {
            'cached_results': cached_results,
            'analysis_history': analysis_history,
            'export_timestamp': datetime.now().isoformat()
        }
        
        return jsonify(export_data)
        
    except Exception as e:
        logger.error(f"Error exporting data: {e}")
        return jsonify({'error': str(e)}), 500

def calculate_sentiment_summary(results):
    """Calculate sentiment summary statistics"""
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
