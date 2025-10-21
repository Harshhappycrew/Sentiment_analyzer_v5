#!/usr/bin/env python3
"""
Production runner for the Sentiment Analyzer application
"""

import os
import sys
import logging
import importlib
from app import app
from config import Config

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_directories():
    """Create necessary directories"""
    directories = [
        'models',
        'data/raw',
        'data/processed',
        'static/css',
        'static/js',
        'static/images',
        'templates'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Ensured directory exists: {directory}")

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = [
        'flask', 'scikit-learn', 'pandas', 'numpy', 
        'tweepy', 'praw', 'nltk', 'textblob', 
        'joblib', 'python-dotenv'
    ]
    
    # Map PyPI package names to their importable module names when they differ
    import_map = {
        'scikit-learn': 'sklearn',
        'python-dotenv': 'dotenv'
    }

    missing_packages = []

    for package in required_packages:
        import_name = import_map.get(package, package.replace('-', '_'))
        try:
            importlib.import_module(import_name)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        logger.error(f"Missing required packages: {', '.join(missing_packages)}")
        logger.error("Please install them using: pip install -r requirements.txt")
        return False
    
    logger.info("All required dependencies are installed")
    return True

def initialize_model():
    """Initialize the sentiment analysis model"""
    try:
        from models.sentiment_model import SentimentAnalyzer
        
        # Check if model exists
        if not os.path.exists(Config.MODEL_PATH):
            logger.info("No pre-trained model found. Training initial model...")
            analyzer = SentimentAnalyzer()
            analyzer.train_model()
            logger.info("Initial model training completed")
        else:
            logger.info("Pre-trained model found")
        
        return True
    except Exception as e:
        logger.error(f"Error initializing model: {e}")
        return False

def main():
    """Main function to run the application"""
    logger.info("Starting Sentiment Analyzer application...")
    
    # Create necessary directories
    create_directories()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Initialize model
    if not initialize_model():
        logger.warning("Model initialization failed, but continuing with TextBlob fallback")
    
    # Get configuration
    host = os.environ.get('HOST', '0.0.0.0')
    port = int(os.environ.get('PORT', 5000))
    debug = Config.DEBUG
    
    logger.info(f"Starting server on {host}:{port}")
    logger.info(f"Debug mode: {debug}")
    
    # Run the application
    try:
        app.run(host=host, port=port, debug=debug)
    except KeyboardInterrupt:
        logger.info("Application stopped by user")
    except Exception as e:
        logger.error(f"Error running application: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()