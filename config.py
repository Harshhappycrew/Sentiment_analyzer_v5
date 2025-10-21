import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Twitter API Configuration
    # TODO: Get these from Twitter Developer Portal (https://developer.x.com)
    TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY')  # Your API Key
    TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET')  # Your API Secret Key
    TWITTER_ACCESS_TOKEN = os.environ.get('TWITTER_ACCESS_TOKEN')  # Your Access Token
    TWITTER_ACCESS_TOKEN_SECRET = os.environ.get('TWITTER_ACCESS_TOKEN_SECRET')  # Your Access Token Secret
    TWITTER_BEARER_TOKEN = os.environ.get('TWITTER_BEARER_TOKEN')  # Your Bearer Token
    
    # Reddit API Configuration
    # TODO: Get these from Reddit API (https://www.reddit.com/prefs/apps)
    REDDIT_CLIENT_ID = os.environ.get('REDDIT_CLIENT_ID')  # Your Client ID
    REDDIT_CLIENT_SECRET = os.environ.get('REDDIT_CLIENT_SECRET')  # Your Client Secret
    REDDIT_USER_AGENT = os.environ.get('REDDIT_USER_AGENT') or 'SentimentAnalyzer/1.0'  # Your User Agent
    
    # Database Configuration (Optional)
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///sentiment_data.db'
    
    # Application Settings
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    TESTING = False
    
    # Model Settings
    MODEL_PATH = 'models/sentiment_model.pkl'
    VECTORIZER_PATH = 'models/vectorizer.pkl'
    
    # Data Collection Settings
    DEFAULT_TWEET_LIMIT = 100
    DEFAULT_REDDIT_LIMIT = 100
    RATE_LIMIT_WAIT = True