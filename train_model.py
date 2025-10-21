#!/usr/bin/env python3
"""
Training script for the sentiment analysis model
"""

import pandas as pd
import logging
from models.sentiment_model import SentimentAnalyzer
from config import Config
import os

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def load_sample_training_data():
    """
    Load sample training data for demonstration
    You can replace this with your own dataset
    """
    sample_data = {
        'text': [
            # Positive examples
            "I absolutely love this product! It's amazing and works perfectly.",
            "This is fantastic! Highly recommend to everyone.",
            "Outstanding quality and excellent customer service!",
            "Perfect! Exactly what I was looking for.",
            "Brilliant design and great user experience!",
            "Exceptional value for money, couldn't be happier!",
            "Amazing results, exceeded all my expectations!",
            "Wonderful experience, will definitely buy again!",
            "Superb quality, worth every penny!",
            "Incredible product, love everything about it!",
            
            # Negative examples
            "This is terrible, worst experience ever in my life.",
            "Completely disappointed, waste of money and time.",
            "Awful quality, broke after just one day of use.",
            "Horrible customer service, very rude and unhelpful staff.",
            "Poor design, doesn't work as advertised at all.",
            "Terrible experience, would not recommend to anyone.",
            "Very bad quality, cheaply made and overpriced.",
            "Disappointing results, expected much better quality and service.",
            "Useless product, complete waste of money.",
            "Hate this so much, regret buying it.",
            
            # Neutral examples
            "It's okay, nothing special but does the job adequately.",
            "Average quality, meets basic expectations and requirements.",
            "Decent product for the reasonable price point offered.",
            "Satisfactory performance, works as advertised exactly.",
            "Good enough for basic needs and requirements.",
            "Mediocre at best, nothing to get excited about.",
            "Fair quality, acceptable for the price range.",
            "Standard product, no complaints but nothing outstanding.",
            "Reasonable option, serves its purpose adequately.",
            "Acceptable quality, meets minimum requirements."
        ],
        'sentiment': [
            # Positive labels (2)
            2, 2, 2, 2, 2, 2, 2, 2, 2, 2,
            # Negative labels (0)
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            # Neutral labels (1)
            1, 1, 1, 1, 1, 1, 1, 1, 1, 1
        ]
    }
    
    return pd.DataFrame(sample_data)

def load_external_dataset():
    """
    Load external dataset if available
    You can implement loading from CSV, JSON, or other sources here
    """
    # Example: Load from CSV file
    # try:
    #     df = pd.read_csv('data/training_data.csv')
    #     return df
    # except FileNotFoundError:
    #     logger.warning("External dataset not found, using sample data")
    #     return None
    
    return None

def main():
    """
    Main training function
    """
    logger.info("Starting sentiment analysis model training...")
    
    # Create necessary directories
    os.makedirs('models', exist_ok=True)
    os.makedirs('data/raw', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    
    # Try to load external dataset first
    df = load_external_dataset()
    
    if df is None:
        logger.info("Loading sample training data...")
        df = load_sample_training_data()
    else:
        logger.info(f"Loaded external dataset with {len(df)} samples")
    
    logger.info(f"Training data shape: {df.shape}")
    logger.info(f"Sentiment distribution:\n{df['sentiment'].value_counts()}")
    
    # Initialize sentiment analyzer
    analyzer = SentimentAnalyzer()
    
    # Train model
    logger.info("Training sentiment analysis model...")
    try:
        accuracy, report = analyzer.train_model(
            training_data=df['text'].tolist(),
            labels=df['sentiment'].tolist()
        )
        
        logger.info(f"Training completed successfully!")
        logger.info(f"Model accuracy: {accuracy:.4f}")
        logger.info("Classification report:")
        logger.info(report)
        
    except Exception as e:
        logger.error(f"Error during training: {e}")
        return False
    
    # Test the trained model
    logger.info("Testing trained model with sample texts...")
    test_texts = [
        "I really enjoyed this movie, it was fantastic!",
        "This product is awful, complete waste of money.",
        "It's an average experience, nothing special.",
        "Amazing quality and great customer service!",
        "Terrible experience, would not recommend."
    ]
    
    logger.info("Test results:")
    for text in test_texts:
        try:
            result = analyzer.predict(text)
            logger.info(f"Text: '{text[:50]}...'")
            logger.info(f"Predicted sentiment: {result['sentiment']} (confidence: {result['confidence']:.3f})")
            logger.info("-" * 80)
        except Exception as e:
            logger.error(f"Error predicting sentiment for text: {e}")
    
    logger.info("Model training and testing completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✅ Model training completed successfully!")
        print("You can now run the Flask application with: python app.py")
    else:
        print("\n❌ Model training failed. Please check the logs for errors.")