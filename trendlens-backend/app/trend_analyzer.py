import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from collections import Counter, defaultdict
from typing import List, Dict, Tuple
import re
import logging
from datetime import datetime, timedelta
from .models import NewsArticle, Trend, Insight

logger = logging.getLogger(__name__)

class TrendAnalyzer:
    def __init__(self):
        self.trend_keywords = {
            'hospitality': [
                'digital transformation', 'contactless', 'sustainability', 'eco-friendly',
                'automation', 'ai', 'artificial intelligence', 'mobile app', 'booking',
                'guest experience', 'personalization', 'revenue management', 'dynamic pricing',
                'wellness', 'health protocols', 'safety measures', 'hybrid events',
                'virtual reality', 'augmented reality', 'blockchain', 'cryptocurrency'
            ],
            'healthcare': [
                'telemedicine', 'telehealth', 'digital health', 'ai diagnosis', 'machine learning',
                'electronic health records', 'ehr', 'patient portal', 'wearable devices',
                'remote monitoring', 'precision medicine', 'genomics', 'mental health',
                'burnout', 'staffing shortage', 'nurse retention', 'value-based care',
                'population health', 'interoperability', 'cybersecurity', 'data privacy'
            ],
            'recruitment': [
                'remote work', 'hybrid work', 'work from home', 'flexible work', 'gig economy',
                'skills gap', 'upskilling', 'reskilling', 'talent shortage', 'great resignation',
                'quiet quitting', 'employee experience', 'employer branding', 'diversity',
                'inclusion', 'ai recruiting', 'automated screening', 'video interviews',
                'candidate experience', 'retention strategies', 'compensation transparency'
            ]
        }
    
    def preprocess_text(self, text: str) -> str:
        text = re.sub(r'[^a-zA-Z\s]', '', text.lower())
        text = ' '.join(text.split())
        return text
    
    def extract_trending_keywords(self, articles: List[NewsArticle], industry: str) -> List[Tuple[str, int]]:
        all_text = []
        for article in articles:
            if article.industry == industry:
                combined_text = f"{article.title} {article.content}"
                all_text.append(self.preprocess_text(combined_text))
        
        if not all_text:
            return []
        
        vectorizer = TfidfVectorizer(
            max_features=100,
            ngram_range=(1, 3),
            stop_words='english',
            min_df=2
        )
        
        try:
            tfidf_matrix = vectorizer.fit_transform(all_text)
            feature_names = vectorizer.get_feature_names_out()
            
            mean_scores = tfidf_matrix.mean(axis=0).A1
            keyword_scores = list(zip(feature_names, mean_scores))
            keyword_scores.sort(key=lambda x: x[1], reverse=True)
            
            trending_keywords = []
            for keyword, score in keyword_scores[:50]:
                if any(trend_word in keyword for trend_word in self.trend_keywords.get(industry, [])):
                    trending_keywords.append((keyword, int(score * 1000)))  # Scale score
                elif len(keyword.split()) > 1 and score > 0.1:  # Multi-word phrases with high scores
                    trending_keywords.append((keyword, int(score * 1000)))
            
            return trending_keywords[:10]  # Return top 10 trending keywords
            
        except Exception as e:
            logger.error(f"Error extracting keywords for {industry}: {e}")
            return []
    
    def identify_trends(self, articles: List[NewsArticle]) -> List[Trend]:
        trends = []
        industries = ['hospitality', 'healthcare', 'recruitment']
        
        for industry in industries:
            industry_articles = [a for a in articles if a.industry == industry]
            if not industry_articles:
                continue
            
            trending_keywords = self.extract_trending_keywords(articles, industry)
            
            for keyword, frequency in trending_keywords:
                related_articles = []
                for article in industry_articles:
                    combined_text = f"{article.title} {article.content}".lower()
                    if keyword.lower() in combined_text:
                        related_articles.append(article)
                
                if len(related_articles) >= 2:  # Require at least 2 articles for a trend
                    trend_score = frequency * len(related_articles) / len(industry_articles)
                    
                    trend = Trend(
                        keyword=keyword,
                        frequency=frequency,
                        industry=industry,
                        articles=related_articles,
                        trend_score=trend_score,
                        first_seen=min(article.published_date for article in related_articles)
                    )
                    trends.append(trend)
        
        trends.sort(key=lambda x: x.trend_score, reverse=True)
        return trends[:15]  # Return top 15 trends
    
    def generate_insights(self, trends: List[Trend]) -> List[Insight]:
        insights = []
        
        industry_trends = defaultdict(list)
        for trend in trends:
            industry_trends[trend.industry].append(trend)
        
        insight_templates = {
            'hospitality': [
                "The hospitality industry is experiencing increased adoption of {keyword}. Consider implementing these technologies to enhance guest experience and operational efficiency.",
                "Growing trend in {keyword} suggests hotels should invest in staff training and infrastructure to meet evolving customer expectations.",
                "The rise of {keyword} in hospitality indicates a shift towards more sustainable and technology-driven operations."
            ],
            'healthcare': [
                "Healthcare organizations are increasingly focusing on {keyword}. This presents opportunities for improved patient outcomes and operational efficiency.",
                "The trend towards {keyword} in healthcare suggests providers should prioritize digital transformation and patient-centered care.",
                "Growing emphasis on {keyword} indicates healthcare systems need to adapt their strategies to address evolving patient needs and regulatory requirements."
            ],
            'recruitment': [
                "The recruitment landscape is being shaped by {keyword}. Organizations should adapt their talent acquisition strategies accordingly.",
                "Emerging trend in {keyword} suggests companies need to rethink their approach to employee engagement and retention.",
                "The focus on {keyword} in recruitment indicates a shift towards more flexible and employee-centric workplace policies."
            ]
        }
        
        for industry, industry_trend_list in industry_trends.items():
            top_trends = industry_trend_list[:2]
            
            for i, trend in enumerate(top_trends):
                template = insight_templates[industry][i % len(insight_templates[industry])]
                
                insight = Insight(
                    title=f"Emerging Trend: {trend.keyword.title()} in {industry.title()}",
                    description=template.format(keyword=trend.keyword),
                    industry=industry,
                    trend_keywords=[trend.keyword],
                    actionable_recommendation=self._generate_recommendation(trend),
                    confidence_score=min(trend.trend_score / 10, 1.0),  # Normalize to 0-1
                    supporting_articles=[article.url for article in trend.articles[:3]],
                    generated_date=datetime.now()
                )
                insights.append(insight)
        
        return insights[:5]  # Return top 5 insights
    
    def _generate_recommendation(self, trend: Trend) -> str:
        recommendations = {
            'hospitality': {
                'default': f"Monitor the development of {trend.keyword} and consider pilot programs to test implementation. Assess ROI and guest satisfaction impact before full deployment."
            },
            'healthcare': {
                'default': f"Evaluate how {trend.keyword} can be integrated into current workflows. Consider staff training needs and regulatory compliance requirements."
            },
            'recruitment': {
                'default': f"Review current policies related to {trend.keyword}. Survey employees to understand expectations and develop implementation timeline."
            }
        }
        
        return recommendations.get(trend.industry, {}).get('default', 
            f"Stay informed about {trend.keyword} developments and assess potential impact on your organization.")
