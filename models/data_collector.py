import tweepy
import praw
import pandas as pd
from datetime import datetime
import time
import re
import logging
from config import Config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TwitterCollector:
    def __init__(self):
        self.api_key = Config.TWITTER_API_KEY
        self.api_secret = Config.TWITTER_API_SECRET
        self.access_token = Config.TWITTER_ACCESS_TOKEN
        self.access_token_secret = Config.TWITTER_ACCESS_TOKEN_SECRET
        self.bearer_token = Config.TWITTER_BEARER_TOKEN
        
        # Initialize Twitter API client
        if all([self.api_key, self.api_secret, self.access_token, self.access_token_secret, self.bearer_token]):
            try:
                self.client = tweepy.Client(
                    bearer_token=self.bearer_token,
                    consumer_key=self.api_key,
                    consumer_secret=self.api_secret,
                    access_token=self.access_token,
                    access_token_secret=self.access_token_secret,
                    wait_on_rate_limit=Config.RATE_LIMIT_WAIT
                )
                logger.info("Twitter API client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Twitter API client: {e}")
                self.client = None
        else:
            logger.warning("Twitter API credentials not found. Using mock data.")
            self.client = None
    
    def collect_tweets(self, keyword, limit=100):
        """
        Collect tweets based on keyword search
        """
        if not self.client:
            return self._get_mock_twitter_data(keyword, limit)
        
        tweets_data = []
        
        try:
            # Search for tweets
            query = f"{keyword} -is:retweet lang:en"
            tweets = tweepy.Paginator(
                self.client.search_recent_tweets,
                query=query,
                tweet_fields=['created_at', 'author_id', 'public_metrics'],
                max_results=min(100, limit)
            ).flatten(limit=limit)
            
            for tweet in tweets:
                tweet_data = {
                    'id': tweet.id,
                    'text': self._clean_tweet_text(tweet.text),
                    'created_at': tweet.created_at,
                    'author_id': tweet.author_id,
                    'retweet_count': tweet.public_metrics.get('retweet_count', 0),
                    'like_count': tweet.public_metrics.get('like_count', 0),
                    'reply_count': tweet.public_metrics.get('reply_count', 0),
                    'platform': 'twitter',
                    'keyword': keyword
                }
                tweets_data.append(tweet_data)
                
        except Exception as e:
            logger.error(f"Error collecting tweets: {e}")
            return self._get_mock_twitter_data(keyword, limit)
        
        logger.info(f"Collected {len(tweets_data)} tweets for keyword: {keyword}")
        return tweets_data
    
    def _clean_tweet_text(self, text):
        """Clean tweet text by removing URLs and extra whitespace"""
        # Remove URLs
        text = re.sub(r'http\S+|www\S+|https\S+', '', text, flags=re.MULTILINE)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def _get_mock_twitter_data(self, keyword, limit):
        """Generate mock Twitter data for testing"""
        mock_tweets = [
            f"I love {keyword}! It's absolutely amazing and wonderful.",
            f"Not sure about {keyword}, seems okay but nothing special.",
            f"{keyword} is terrible, worst experience ever. Very disappointed.",
            f"Great experience with {keyword}, highly recommend to everyone!",
            f"{keyword} could be better, average quality for the price.",
            f"Outstanding {keyword}! Exceeded all my expectations completely.",
            f"Poor quality {keyword}, would not recommend to anyone.",
            f"Decent {keyword} for the price, meets basic expectations.",
            f"Excellent {keyword}! Best value for money I've found.",
            f"Mediocre {keyword}, nothing to write home about really."
        ]
        
        mock_data = []
        for i in range(min(limit, len(mock_tweets) * 10)):
            tweet_text = mock_tweets[i % len(mock_tweets)]
            mock_data.append({
                'id': f'mock_tweet_{i}',
                'text': tweet_text,
                'created_at': datetime.now(),
                'author_id': f'mock_user_{i % 5}',
                'retweet_count': i % 50,
                'like_count': i % 100,
                'reply_count': i % 20,
                'platform': 'twitter',
                'keyword': keyword
            })
        
        logger.info(f"Generated {len(mock_data)} mock tweets for keyword: {keyword}")
        return mock_data

class RedditCollector:
    def __init__(self):
        self.client_id = Config.REDDIT_CLIENT_ID
        self.client_secret = Config.REDDIT_CLIENT_SECRET
        self.user_agent = Config.REDDIT_USER_AGENT
        
        # Initialize Reddit API client
        if all([self.client_id, self.client_secret, self.user_agent]):
            try:
                self.reddit = praw.Reddit(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    user_agent=self.user_agent
                )
                logger.info("Reddit API client initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Reddit API client: {e}")
                self.reddit = None
        else:
            logger.warning("Reddit API credentials not found. Using mock data.")
            self.reddit = None
    
    def collect_posts(self, keyword, subreddits=['all'], limit=100):
        """
        Collect Reddit posts based on keyword search
        """
        if not self.reddit:
            return self._get_mock_reddit_data(keyword, limit)
        
        posts_data = []
        
        try:
            posts_per_subreddit = max(1, limit // len(subreddits))
            
            for subreddit_name in subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    # Search for posts
                    for post in subreddit.search(keyword, limit=posts_per_subreddit):
                        post_data = {
                            'id': post.id,
                            'title': post.title,
                            'text': post.selftext if post.selftext else post.title,
                            'score': post.score,
                            'upvote_ratio': post.upvote_ratio,
                            'num_comments': post.num_comments,
                            'created_at': datetime.fromtimestamp(post.created_utc),
                            'subreddit': post.subreddit.display_name,
                            'author': str(post.author) if post.author else 'deleted',
                            'platform': 'reddit',
                            'keyword': keyword
                        }
                        posts_data.append(post_data)
                        
                        # Collect top comments
                        try:
                            post.comments.replace_more(limit=0)
                            for comment in post.comments[:3]:  # Top 3 comments
                                if hasattr(comment, 'body') and comment.body:
                                    comment_data = {
                                        'id': comment.id,
                                        'title': f"Comment on: {post.title[:50]}...",
                                        'text': comment.body,
                                        'score': comment.score,
                                        'created_at': datetime.fromtimestamp(comment.created_utc),
                                        'subreddit': post.subreddit.display_name,
                                        'author': str(comment.author) if comment.author else 'deleted',
                                        'platform': 'reddit',
                                        'parent_post': post.id,
                                        'keyword': keyword
                                    }
                                    posts_data.append(comment_data)
                        except Exception as e:
                            logger.warning(f"Error collecting comments for post {post.id}: {e}")
                            
                except Exception as e:
                    logger.error(f"Error collecting from subreddit {subreddit_name}: {e}")
                    continue
                        
        except Exception as e:
            logger.error(f"Error collecting Reddit posts: {e}")
            return self._get_mock_reddit_data(keyword, limit)
        
        logger.info(f"Collected {len(posts_data)} Reddit posts/comments for keyword: {keyword}")
        return posts_data
    
    def _get_mock_reddit_data(self, keyword, limit):
        """Generate mock Reddit data for testing"""
        mock_posts = [
            {
                'title': f"Amazing {keyword} experience!",
                'text': f"Just tried {keyword} and it's absolutely fantastic. Highly recommend to everyone!"
            },
            {
                'title': f"Disappointed with {keyword}",
                'text': f"Had high hopes for {keyword} but it didn't meet expectations. Very disappointing."
            },
            {
                'title': f"Average {keyword} review",
                'text': f"{keyword} is okay, nothing special but does the job adequately."
            },
            {
                'title': f"Best {keyword} ever!",
                'text': f"This {keyword} exceeded all my expectations. Outstanding quality and service!"
            },
            {
                'title': f"Mixed feelings about {keyword}",
                'text': f"Some good aspects of {keyword} but also some issues. Overall neutral experience."
            }
        ]
        
        mock_data = []
        for i in range(min(limit, len(mock_posts) * 20)):
            post = mock_posts[i % len(mock_posts)]
            mock_data.append({
                'id': f'mock_post_{i}',
                'title': post['title'],
                'text': post['text'],
                'score': (i % 200) - 50,  # Random score between -50 and 150
                'upvote_ratio': 0.5 + (i % 50) / 100,  # Between 0.5 and 1.0
                'num_comments': i % 100,
                'created_at': datetime.now(),
                'subreddit': ['technology', 'reviews', 'general', 'discussion'][i % 4],
                'author': f'mock_user_{i % 10}',
                'platform': 'reddit',
                'keyword': keyword
            })
        
        logger.info(f"Generated {len(mock_data)} mock Reddit posts for keyword: {keyword}")
        return mock_data

# Data collection utility functions
def collect_all_data(keyword, platforms=['twitter', 'reddit'], limits=None):
    """
    Collect data from all specified platforms
    """
    if limits is None:
        limits = {'twitter': 100, 'reddit': 100}
    
    all_data = []
    
    if 'twitter' in platforms:
        twitter_collector = TwitterCollector()
        twitter_data = twitter_collector.collect_tweets(keyword, limits.get('twitter', 100))
        all_data.extend(twitter_data)
    
    if 'reddit' in platforms:
        reddit_collector = RedditCollector()
        reddit_data = reddit_collector.collect_posts(keyword, limit=limits.get('reddit', 100))
        all_data.extend(reddit_data)
    
    return all_data

def save_data_to_csv(data, filename):
    """Save collected data to CSV file"""
    df = pd.DataFrame(data)
    df.to_csv(filename, index=False)
    logger.info(f"Data saved to {filename}")
    return df