import joblib
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
import pickle
import os
import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
from textblob import TextBlob
import logging
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('stopwords', quiet=True)
    nltk.download('wordnet', quiet=True)
    nltk.download('omw-1.4', quiet=True)
except Exception as e:
    logger.warning(f"Error downloading NLTK data: {e}")

class TextPreprocessor:
    def __init__(self):
        try:
            self.stop_words = set(stopwords.words('english'))
            self.lemmatizer = WordNetLemmatizer()
        except Exception as e:
            logger.warning(f"Error initializing NLTK components: {e}")
            self.stop_words = set()
            self.lemmatizer = None
    
    def clean_text(self, text):
        """
        Comprehensive text cleaning function
        """
        if not isinstance(text, str):
            return ""
        
        # Convert to lowercase
        text = text.lower()
        
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        
        # Remove user mentions and hashtags
        text = re.sub(r'@\w+|#\w+', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Remove punctuation
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        return text
    
    def advanced_preprocessing(self, text):
        """
        Advanced text preprocessing with lemmatization
        """
        # Clean text first
        text = self.clean_text(text)
        
        if not text:
            return ""
        
        try:
            # Tokenization
            tokens = word_tokenize(text)
            
            # Remove stopwords
            tokens = [token for token in tokens if token not in self.stop_words]
            
            # Lemmatization
            if self.lemmatizer:
                tokens = [self.lemmatizer.lemmatize(token) for token in tokens]
            
            # Remove short words
            tokens = [token for token in tokens if len(token) > 2]
            
            return ' '.join(tokens)
        except Exception as e:
            logger.warning(f"Error in advanced preprocessing: {e}")
            return text

class SentimentAnalyzer:
    def __init__(self, model_path=None, vectorizer_path=None):
        self.model_path = model_path or Config.MODEL_PATH
        self.vectorizer_path = vectorizer_path or Config.VECTORIZER_PATH
        self.model = None
        self.vectorizer = None
        self.preprocessor = TextPreprocessor()
        
        # Create models directory if it doesn't exist
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        
        # Load model if exists
        if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path):
            self.load_model()
        else:
            logger.info("No pre-trained model found. Will use TextBlob for basic sentiment analysis.")
    
    def preprocess_text(self, text):
        """
        Preprocess text for sentiment analysis
        """
        return self.preprocessor.advanced_preprocessing(text)
    
    def get_sample_training_data(self):
        """
        Generate sample training data for demonstration
        """
        sample_data = {
            'text': [
                "I love this product! It's amazing and wonderful!",
                "This is terrible, worst experience ever in my life",
                "It's okay, nothing special but does the job",
                "Absolutely fantastic, highly recommend to everyone!",
                "Not good at all, very disappointed with quality",
                "Average quality, meets basic expectations only",
                "Outstanding service and excellent quality throughout!",
                "Poor quality, would not buy again ever",
                "Decent product for the reasonable price point",
                "Excellent value for money, great purchase!",
                "Hate this so much, complete waste of money",
                "Perfect! Exactly what I was looking for",
                "Mediocre at best, nothing to get excited about",
                "Brilliant design and fantastic user experience!",
                "Disappointing results, expected much better quality",
                "Good enough for basic needs and requirements",
                "Exceptional quality, exceeded all my expectations!",
                "Awful experience, customer service was terrible",
                "Satisfactory performance, works as advertised exactly",
                "Amazing results, couldn't be happier with purchase!"
            ],
            'sentiment': [2, 0, 1, 2, 0, 1, 2, 0, 1, 2, 0, 2, 1, 2, 0, 1, 2, 0, 1, 2]
        }
        return pd.DataFrame(sample_data)
    
    def compare_algorithms(self, X_train, y_train):
        """
        Compare different ML algorithms for sentiment analysis
        """
        algorithms = {
            'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
            'SVM': SVC(kernel='linear', random_state=42),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'Naive Bayes': MultinomialNB()
        }
        
        results = {}
        for name, algorithm in algorithms.items():
            try:
                scores = cross_val_score(algorithm, X_train, y_train, cv=5, scoring='accuracy')
                results[name] = {
                    'mean_accuracy': scores.mean(),
                    'std_deviation': scores.std()
                }
            except Exception as e:
                logger.warning(f"Error evaluating {name}: {e}")
                results[name] = {'mean_accuracy': 0.0, 'std_deviation': 0.0}
        
        return results
    
    def create_feature_pipeline(self):
        """
        Create comprehensive feature extraction pipeline
        """
        tfidf_vectorizer = TfidfVectorizer(
            max_features=10000,
            ngram_range=(1, 2),
            min_df=2,
            max_df=0.95,
            stop_words='english'
        )
        return tfidf_vectorizer
    
    def train_model(self, training_data=None, labels=None):
        """
        Train sentiment analysis model
        """
        # Use sample data if none provided
        if training_data is None or labels is None:
            df = self.get_sample_training_data()
            training_data = df['text'].tolist()
            labels = df['sentiment'].tolist()
        
        # Preprocess training data
        processed_data = [self.preprocess_text(text) for text in training_data]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            processed_data, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        # Feature extraction
        self.vectorizer = self.create_feature_pipeline()
        X_train_vectorized = self.vectorizer.fit_transform(X_train)
        X_test_vectorized = self.vectorizer.transform(X_test)
        
        # Compare algorithms
        algorithm_results = self.compare_algorithms(X_train_vectorized, y_train)
        logger.info("Algorithm comparison results:")
        for name, result in algorithm_results.items():
            logger.info(f"{name}: {result['mean_accuracy']:.4f} (+/- {result['std_deviation']:.4f})")
        
        # Hyperparameter tuning for Logistic Regression
        param_grid = {
            'C': [0.1, 1, 10, 100],
            'penalty': ['l1', 'l2'],
            'solver': ['liblinear']
        }
        
        grid_search = GridSearchCV(
            LogisticRegression(max_iter=1000, random_state=42),
            param_grid,
            cv=5,
            scoring='accuracy',
            n_jobs=-1
        )
        
        # Train model
        grid_search.fit(X_train_vectorized, y_train)
        self.model = grid_search.best_estimator_
        
        # Predictions
        y_pred = self.model.predict(X_test_vectorized)
        
        # Evaluation metrics
        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred)
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        logger.info(f"Model Accuracy: {accuracy:.4f}")
        logger.info("Classification Report:")
        logger.info(report)
        
        # Save model
        self.save_model()
        
        return accuracy, report
    
    def predict(self, text):
        """
        Predict sentiment of given text
        """
        if not isinstance(text, str) or not text.strip():
            return {
                'sentiment': 'neutral',
                'confidence': 0.0,
                'probabilities': {'negative': 0.33, 'neutral': 0.34, 'positive': 0.33}
            }
        
        # Use trained model if available
        if self.model is not None and self.vectorizer is not None:
            return self._predict_with_model(text)
        else:
            # Fallback to TextBlob
            return self._predict_with_textblob(text)
    
    def _predict_with_model(self, text):
        """
        Predict using trained model
        """
        try:
            # Preprocess text
            processed_text = self.preprocess_text(text)
            
            # Vectorize text
            text_vectorized = self.vectorizer.transform([processed_text])
            
            # Predict sentiment
            prediction = self.model.predict(text_vectorized)[0]
            prediction_proba = self.model.predict_proba(text_vectorized)[0]
            
            # Map prediction to sentiment label
            sentiment_labels = {0: 'negative', 1: 'neutral', 2: 'positive'}
            sentiment = sentiment_labels.get(prediction, 'neutral')
            confidence = max(prediction_proba)
            
            return {
                'sentiment': sentiment,
                'confidence': float(confidence),
                'probabilities': {
                    'negative': float(prediction_proba[0]) if len(prediction_proba) > 0 else 0.0,
                    'neutral': float(prediction_proba[1]) if len(prediction_proba) > 1 else 0.0,
                    'positive': float(prediction_proba[2]) if len(prediction_proba) > 2 else 0.0
                }
            }
        except Exception as e:
            logger.error(f"Error in model prediction: {e}")
            return self._predict_with_textblob(text)
    
    def _predict_with_textblob(self, text):
        """
        Predict using TextBlob as fallback
        """
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            # Map polarity to sentiment
            if polarity > 0.1:
                sentiment = 'positive'
                confidence = min(0.9, 0.5 + polarity)
            elif polarity < -0.1:
                sentiment = 'negative'
                confidence = min(0.9, 0.5 + abs(polarity))
            else:
                sentiment = 'neutral'
                confidence = 0.6
            
            # Create probability distribution
            if sentiment == 'positive':
                probabilities = {
                    'positive': confidence,
                    'neutral': (1 - confidence) * 0.7,
                    'negative': (1 - confidence) * 0.3
                }
            elif sentiment == 'negative':
                probabilities = {
                    'negative': confidence,
                    'neutral': (1 - confidence) * 0.7,
                    'positive': (1 - confidence) * 0.3
                }
            else:
                probabilities = {
                    'neutral': confidence,
                    'positive': (1 - confidence) * 0.5,
                    'negative': (1 - confidence) * 0.5
                }
            
            return {
                'sentiment': sentiment,
                'confidence': float(confidence),
                'probabilities': probabilities
            }
        except Exception as e:
            logger.error(f"Error in TextBlob prediction: {e}")
            return {
                'sentiment': 'neutral',
                'confidence': 0.5,
                'probabilities': {'negative': 0.33, 'neutral': 0.34, 'positive': 0.33}
            }
    
    def predict_batch(self, texts):
        """
        Predict sentiment for multiple texts
        """
        results = []
        for text in texts:
            try:
                result = self.predict(text)
                result['text'] = text
                results.append(result)
            except Exception as e:
                results.append({
                    'text': text,
                    'sentiment': 'error',
                    'confidence': 0.0,
                    'error': str(e)
                })
        
        return results
    
    def save_model(self):
        """
        Save trained model and vectorizer
        """
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            joblib.dump(self.model, self.model_path)
            joblib.dump(self.vectorizer, self.vectorizer_path)
            logger.info(f"Model saved to {self.model_path}")
            logger.info(f"Vectorizer saved to {self.vectorizer_path}")
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self):
        """
        Load saved model and vectorizer
        """
        try:
            self.model = joblib.load(self.model_path)
            self.vectorizer = joblib.load(self.vectorizer_path)
            logger.info("Model and vectorizer loaded successfully")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            self.model = None
            self.vectorizer = None

# Utility functions
def remove_duplicates(dataframe, text_column='text'):
    """
    Remove duplicate entries based on text similarity
    """
    # Remove exact duplicates
    dataframe = dataframe.drop_duplicates(subset=[text_column])
    
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity
        
        vectorizer = TfidfVectorizer()
        tfidf_matrix = vectorizer.fit_transform(dataframe[text_column])
        
        # Calculate similarity matrix
        similarity_matrix = cosine_similarity(tfidf_matrix)
        
        # Remove highly similar texts (threshold > 0.9)
        indices_to_remove = set()
        for i in range(len(similarity_matrix)):
            for j in range(i+1, len(similarity_matrix)):
                if similarity_matrix[i][j] > 0.9:
                    indices_to_remove.add(j)
        
        return dataframe.drop(dataframe.index[list(indices_to_remove)])
    except Exception as e:
        logger.warning(f"Error in duplicate removal: {e}")
        return dataframe

def filter_relevant_content(dataframe, keywords, text_column='text'):
    """
    Filter content based on keyword relevance
    """
    # Create regex pattern for keywords
    pattern = '|'.join([re.escape(keyword.lower()) for keyword in keywords])
    
    # Filter relevant content
    mask = dataframe[text_column].str.lower().str.contains(pattern, na=False)
    
    return dataframe[mask]