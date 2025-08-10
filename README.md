# TrendLens – Daily Trend Pull

TrendLens is an automated trend analysis system that pulls the latest news from hospitality, health & social care, and recruitment industries, filters for emerging trends, and generates 3-5 actionable insights daily.

## 🚀 Features

- **Multi-Industry News Aggregation**: Automatically scrapes news from RSS feeds across hospitality, healthcare, and recruitment sectors
- **AI-Powered Trend Analysis**: Uses NLP and machine learning (TF-IDF vectorization, clustering) to identify emerging trends
- **Actionable Insights Generation**: Produces 3-5 daily insights with confidence scores and specific recommendations
- **Professional Dashboard**: Clean, responsive React interface with real-time statistics and insights display
- **Automated Scheduling**: Daily insights generation at 6:00 AM with manual refresh capability
- **RESTful API**: Comprehensive FastAPI backend with multiple endpoints for data access

## 🏗️ Architecture

### Backend (FastAPI)
- **News Scraper**: Fetches articles from industry-specific RSS feeds
- **Trend Analyzer**: Processes text using NLTK, scikit-learn for trend identification
- **Insight Generator**: Creates actionable recommendations based on trend analysis
- **Scheduler**: Automated daily processing with background tasks

### Frontend (React + TypeScript)
- **Dashboard Interface**: Statistics cards, insights display, and refresh controls
- **Responsive Design**: Built with Tailwind CSS and shadcn/ui components
- **Real-time Updates**: Live data fetching from backend API
- **Professional UI**: Clean, modern interface optimized for business users

## 📊 Current Data Sources

### Hospitality Industry
- Hotel Management
- Skift
- Travel Weekly

### Healthcare Industry  
- Healthcare Dive
- Becker's Hospital Review
- Modern Healthcare

### Recruitment Industry
- HR Dive
- RecruitingDaily
- SHRM

## 🛠️ Technology Stack

**Backend:**
- FastAPI (Python web framework)
- NLTK (Natural language processing)
- scikit-learn (Machine learning)
- feedparser (RSS feed parsing)
- BeautifulSoup (Web scraping)
- pandas, numpy (Data processing)
- schedule (Task scheduling)

**Frontend:**
- React 18 with TypeScript
- Vite (Build tool)
- Tailwind CSS (Styling)
- shadcn/ui (UI components)
- Lucide React (Icons)
- Recharts (Data visualization)

## 🚀 Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- Poetry (Python package manager)
- npm or pnpm

### Backend Setup

1. Navigate to the backend directory:
```bash
cd trendlens-backend
```

2. Install dependencies:
```bash
poetry install
```

3. Start the development server:
```bash
poetry run fastapi dev app/main.py
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd trendlens-frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## 📡 API Endpoints

- `GET /healthz` - Health check
- `GET /insights/today` - Get today's insights
- `GET /insights/{date}` - Get insights for specific date
- `GET /insights` - Get all available insights
- `GET /articles/latest` - Get latest fetched articles
- `GET /trends/latest` - Get latest identified trends
- `POST /insights/generate` - Manually trigger insight generation
- `GET /stats` - Get system statistics

## 🔧 Configuration

### Environment Variables

**Frontend (.env):**
```
VITE_API_URL=http://localhost:8000
```

### RSS Feed Sources
RSS feed URLs are configured in `trendlens-backend/app/news_scraper.py` in the `NewsSourceConfig` class.

## 📈 Usage

1. **Automatic Operation**: The system automatically generates insights daily at 6:00 AM
2. **Manual Refresh**: Use the "Refresh Insights" button in the dashboard to trigger immediate analysis
3. **View Insights**: Access the dashboard to see:
   - Daily statistics (articles processed, trends identified)
   - Generated insights with confidence scores
   - Actionable recommendations
   - Supporting article links

## 🎯 Sample Output

The system generates insights like:

**Emerging Trend: Bookings in Hospitality**
- Industry: Hospitality
- Confidence: 100%
- Description: The hospitality industry is experiencing increased adoption of bookings. Consider implementing these technologies to enhance guest experience and operational efficiency.
- Recommendation: Monitor the development of bookings and consider pilot programs to test implementation. Assess ROI and guest satisfaction impact before full deployment.

## 🔮 Future Enhancements

- Additional industry verticals
- More sophisticated ML models
- Email/Slack notifications
- Historical trend analysis
- Custom RSS feed management
- Multi-language support

## 📝 License

This project is proprietary software developed for The Access Group.

## 👥 Contributing

This is an internal project. For questions or contributions, please contact the development team.

---

**TrendLens** - Automated trend analysis for industry professionals
