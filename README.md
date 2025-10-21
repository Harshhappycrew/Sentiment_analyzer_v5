# Multi-Platform Social Media Sentiment Analyzer

A comprehensive web-based application that collects real-time data from multiple social media platforms (Twitter and Reddit), applies machine learning algorithms for sentiment analysis, and presents comprehensive analytics through an interactive dashboard.

## 🚀 Features

- **Multi-Platform Data Collection**: Collect data from Twitter and Reddit APIs
- **Advanced Sentiment Analysis**: Machine learning-based sentiment classification using scikit-learn
- **Interactive Web Dashboard**: Real-time visualization with charts and analytics
- **Real-time Processing**: Live sentiment monitoring and trend analysis
- **Responsive Design**: Mobile-friendly interface with Bootstrap
- **Export Functionality**: Export analysis results and data
- **History Tracking**: Keep track of previous analyses

## 🛠️ Technology Stack

### Backend
- **Python 3.9+**: Core programming language
- **Flask**: Web framework for API and web interface
- **scikit-learn**: Machine learning library for sentiment analysis
- **NLTK**: Natural language processing toolkit
- **TextBlob**: Sentiment analysis utilities
- **Pandas & NumPy**: Data manipulation and analysis

### Frontend
- **HTML5/CSS3**: Modern web standards
- **JavaScript**: Client-side functionality
- **Bootstrap 5**: Responsive UI framework
- **Chart.js**: Interactive data visualization
- **Font Awesome**: Icons and visual elements

### APIs
- **Twitter API v2**: Tweet collection and analysis
- **Reddit API (PRAW)**: Reddit posts and comments collection

## 📋 Prerequisites

- Python 3.9 or higher
- Twitter Developer Account (for Twitter API access)
- Reddit Application (for Reddit API access)
- Internet connection for API calls and web interface

## 🔧 Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd sentiment_analyzer
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
Copy the example environment file and fill in your API credentials:
```bash
cp .env.example .env
```

Edit the `.env` file with your actual API credentials:
```env
# Flask Configuration
SECRET_KEY=your-secret-key-here
DEBUG=True

# Twitter API Credentials (Get from https://developer.x.com)
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_ACCESS_TOKEN=your_twitter_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_twitter_access_token_secret
TWITTER_BEARER_TOKEN=your_twitter_bearer_token

# Reddit API Credentials (Get from https://www.reddit.com/prefs/apps)
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=SentimentAnalyzer/1.0
```

## 🔑 API Setup Instructions

### Twitter API Setup
1. Go to [Twitter Developer Portal](https://developer.x.com)
2. Create a new project/app
3. Generate API keys and tokens
4. Copy the credentials to your `.env` file

**Required Twitter API Credentials:**
- API Key
- API Secret Key
- Bearer Token
- Access Token
- Access Token Secret

### Reddit API Setup
1. Go to [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Create a new application (select "script" type)
3. Copy the client ID and secret
4. Add credentials to your `.env` file

**Required Reddit API Credentials:**
- Client ID
- Client Secret
- User Agent

## 🚀 Running the Application

### Option 1: Quick Start
```bash
python run.py
```

### Option 2: Development Mode
```bash
python app.py
```

### Option 3: Production Mode
```bash
# On Linux / production (uses gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 app:app

# On Windows for production-like serving use Waitress (recommended for Windows dev/test)
python -m waitress --listen=0.0.0.0:5000 app:app
```

The application will be available at `http://localhost:5000`

## 📊 Usage

### 1. Data Collection
- Enter a keyword or topic to analyze
- Select platforms (Twitter, Reddit, or both)
- Set collection limits for each platform
- Click "Collect & Analyze Data"

### 2. Quick Analysis
- Enter any text in the quick analysis box
- Get instant sentiment analysis results
- View confidence scores and sentiment distribution

### 3. View Results
- Interactive charts showing sentiment distribution
- Platform comparison analytics
- Detailed results with engagement metrics
- Filter results by sentiment (positive, negative, neutral)

### 4. Export Data
- Export analysis results as JSON
- Download historical data
- Share analysis results

## 🧠 Model Training

The application includes a pre-trained sentiment analysis model, but you can retrain it with your own data:

```bash
python train_model.py
```

### Custom Training Data
To use your own training data:
1. Create a CSV file with columns: `text`, `sentiment`
2. Sentiment values: 0 (negative), 1 (neutral), 2 (positive)
3. Modify the `load_external_dataset()` function in `train_model.py`

## 📁 Project Structure

```
sentiment_analyzer/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── requirements.txt      # Dependencies
├── run.py               # Production runner
├── train_model.py       # Model training script
├── .env.example         # Environment variables template
├── models/
│   ├── __init__.py
│   ├── data_collector.py    # Social media data collection
│   └── sentiment_model.py   # ML model implementation
├── templates/
│   ├── base.html           # Base template
│   ├── dashboard.html      # Main dashboard
│   ├── 404.html           # Error pages
│   └── 500.html
├── static/
│   ├── css/
│   │   └── style.css      # Custom styles
│   └── js/
│       └── main.js        # Frontend JavaScript
└── data/                  # Data storage
    ├── raw/              # Raw collected data
    └── processed/        # Processed data
```

## 🔧 Configuration

### Environment Variables
All configuration is handled through environment variables in the `.env` file:

- `SECRET_KEY`: Flask secret key for sessions
- `DEBUG`: Enable/disable debug mode
- `TWITTER_*`: Twitter API credentials
- `REDDIT_*`: Reddit API credentials
- `DATABASE_URL`: Database connection (optional)

### Application Settings
Modify `config.py` to adjust:
- API rate limits
- Model paths
- Default collection limits
- Database settings

## 🚨 Troubleshooting

### Common Issues

1. **API Credentials Not Working**
   - Verify credentials in `.env` file
   - Check API rate limits
   - Ensure proper API permissions

2. **Model Training Fails**
   - Check if all dependencies are installed
   - Verify training data format
   - Check available disk space

3. **Web Interface Not Loading**
   - Verify Flask is running on correct port
   - Check for JavaScript errors in browser console
   - Ensure all static files are present

### Mock Data Mode
If API credentials are not available, the application will automatically use mock data for demonstration purposes.

## 📈 Performance Optimization

- **Caching**: Results are cached to reduce API calls
- **Rate Limiting**: Built-in rate limit handling for APIs
- **Batch Processing**: Efficient processing of multiple texts
- **Lazy Loading**: Charts and data load on demand

## 🔒 Security Considerations

- Store API credentials in environment variables
- Use HTTPS in production
- Implement proper error handling
- Validate user inputs
- Rate limit API endpoints

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Check the troubleshooting section
- Review the API documentation
- Create an issue in the repository

## 🎯 Future Enhancements

- Support for additional social media platforms
- Advanced analytics and reporting
- Real-time streaming dashboard
- Machine learning model improvements
- Mobile application
- API rate optimization
- Advanced filtering options

---

**Note**: This application is designed for educational and research purposes. Please ensure compliance with platform terms of service and API usage policies.