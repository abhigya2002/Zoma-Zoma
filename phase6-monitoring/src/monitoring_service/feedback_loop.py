import asyncio
import json
import sqlite3
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
import pandas as pd
import numpy as np

from .models import UserFeedback, FeedbackType


class FeedbackCollector:
    """Collects and manages user feedback"""
    
    def __init__(self, db_path: str = "feedback.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Initialize feedback database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recommendation_id TEXT NOT NULL,
                user_id TEXT,
                feedback_type TEXT NOT NULL,
                rating REAL,
                relevance_score REAL,
                comments TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                context TEXT
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS recommendations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                recommendation_id TEXT NOT NULL,
                restaurant_id TEXT NOT NULL,
                restaurant_name TEXT NOT NULL,
                user_preferences TEXT NOT NULL,
                rank INTEGER NOT NULL,
                explanation TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def collect_feedback(self, feedback: UserFeedback) -> bool:
        """Collect user feedback"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO feedback 
                (recommendation_id, user_id, feedback_type, rating, relevance_score, comments, context)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                feedback.recommendation_id,
                feedback.user_id,
                feedback.feedback_type.value,
                feedback.rating,
                feedback.relevance_score,
                feedback.comments,
                json.dumps(feedback.context) if feedback.context else None
            ))
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error collecting feedback: {e}")
            return False
    
    def record_recommendation(self, recommendation_id: str, restaurant_data: List[Dict], user_preferences: Dict):
        """Record recommendation details for feedback tracking"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            for i, restaurant in enumerate(restaurant_data):
                cursor.execute('''
                    INSERT INTO recommendations 
                    (recommendation_id, restaurant_id, restaurant_name, user_preferences, rank, explanation)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    recommendation_id,
                    restaurant.get("restaurant", {}).get("restaurant_id", ""),
                    restaurant.get("restaurant", {}).get("name", ""),
                    json.dumps(user_preferences),
                    i + 1,
                    restaurant.get("explanation", "")
                ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Error recording recommendation: {e}")
    
    def get_feedback_stats(self, days: int = 30) -> Dict:
        """Get feedback statistics for the last N days"""
        conn = sqlite3.connect(self.db_path)
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Overall feedback stats
        df = pd.read_sql_query('''
            SELECT 
                feedback_type,
                COUNT(*) as count,
                AVG(rating) as avg_rating,
                AVG(relevance_score) as avg_relevance
            FROM feedback 
            WHERE timestamp >= ?
            GROUP BY feedback_type
        ''', conn, params=[cutoff_date.isoformat()])
        
        # Daily feedback trends
        daily_df = pd.read_sql_query('''
            SELECT 
                DATE(timestamp) as date,
                COUNT(*) as feedback_count,
                AVG(rating) as avg_rating
            FROM feedback 
            WHERE timestamp >= ?
            GROUP BY DATE(timestamp)
            ORDER BY date DESC
        ''', conn, params=[cutoff_date.isoformat()])
        
        # Restaurant performance
        restaurant_df = pd.read_sql_query('''
            SELECT 
                r.restaurant_name,
                COUNT(f.id) as feedback_count,
                AVG(f.rating) as avg_rating,
                AVG(f.relevance_score) as avg_relevance
            FROM recommendations r
            LEFT JOIN feedback f ON r.recommendation_id = f.recommendation_id
            WHERE r.timestamp >= ?
            GROUP BY r.restaurant_name
            ORDER BY feedback_count DESC
            LIMIT 10
        ''', conn, params=[cutoff_date.isoformat()])
        
        conn.close()
        
        return {
            "overall_stats": df.to_dict('records'),
            "daily_trends": daily_df.to_dict('records'),
            "restaurant_performance": restaurant_df.to_dict('records')
        }


class FeedbackAnalyzer:
    """Analyzes feedback for insights and improvements"""
    
    def __init__(self, feedback_collector: FeedbackCollector):
        self.collector = feedback_collector
    
    def analyze_feedback_patterns(self, days: int = 30) -> Dict:
        """Analyze patterns in user feedback"""
        conn = sqlite3.connect(self.collector.db_path)
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Load feedback data
        feedback_df = pd.read_sql_query('''
            SELECT f.*, r.restaurant_name, r.user_preferences, r.rank
            FROM feedback f
            JOIN recommendations r ON f.recommendation_id = r.recommendation_id
            WHERE f.timestamp >= ?
        ''', conn, params=[cutoff_date.isoformat()])
        
        if feedback_df.empty:
            return {"message": "No feedback data available for analysis"}
        
        analysis = {}
        
        # Feedback type distribution
        feedback_dist = feedback_df['feedback_type'].value_counts().to_dict()
        analysis['feedback_distribution'] = feedback_dist
        
        # Rating distribution
        if 'rating' in feedback_df.columns:
            rating_dist = feedback_df['rating'].value_counts().sort_index().to_dict()
            analysis['rating_distribution'] = rating_dist
            analysis['avg_rating'] = feedback_df['rating'].mean()
        
        # Relevance score analysis
        if 'relevance_score' in feedback_df.columns:
            analysis['avg_relevance_score'] = feedback_df['relevance_score'].mean()
            analysis['relevance_std'] = feedback_df['relevance_score'].std()
        
        # Performance by rank
        rank_performance = feedback_df.groupby('rank').agg({
            'rating': 'mean',
            'relevance_score': 'mean',
            'id': 'count'
        }).rename(columns={'id': 'feedback_count'})
        analysis['performance_by_rank'] = rank_performance.to_dict('index')
        
        # Performance by cuisine (extract from user preferences)
        if 'user_preferences' in feedback_df.columns:
            feedback_df['cuisine'] = feedback_df['user_preferences'].apply(
                lambda x: json.loads(x).get('cuisine', 'Unknown') if x else 'Unknown'
            )
            cuisine_performance = feedback_df.groupby('cuisine').agg({
                'rating': 'mean',
                'relevance_score': 'mean',
                'id': 'count'
            }).rename(columns={'id': 'feedback_count'})
            analysis['performance_by_cuisine'] = cuisine_performance.to_dict('index')
        
        # Performance by budget
        if 'user_preferences' in feedback_df.columns:
            feedback_df['budget'] = feedback_df['user_preferences'].apply(
                lambda x: json.loads(x).get('budget', 'Unknown') if x else 'Unknown'
            )
            budget_performance = feedback_df.groupby('budget').agg({
                'rating': 'mean',
                'relevance_score': 'mean',
                'id': 'count'
            }).rename(columns={'id': 'feedback_count'})
            analysis['performance_by_budget'] = budget_performance.to_dict('index')
        
        # Common complaints (from comments)
        if 'comments' in feedback_df.columns:
            comments = feedback_df['comments'].dropna().tolist()
            if comments:
                # Simple keyword analysis
                common_words = {}
                for comment in comments:
                    words = comment.lower().split()
                    for word in words:
                        if len(word) > 3:  # Ignore short words
                            common_words[word] = common_words.get(word, 0) + 1
                
                # Top 10 most common words
                top_words = sorted(common_words.items(), key=lambda x: x[1], reverse=True)[:10]
                analysis['common_keywords'] = [{'word': word, 'count': count} for word, count in top_words]
        
        conn.close()
        return analysis
    
    def generate_improvement_suggestions(self) -> List[Dict]:
        """Generate improvement suggestions based on feedback analysis"""
        analysis = self.analyze_feedback_patterns()
        suggestions = []
        
        if 'performance_by_rank' in analysis:
            rank_perf = analysis['performance_by_rank']
            # Check if lower-ranked items perform poorly
            if len(rank_perf) > 1:
                avg_ratings = [rank_perf.get(str(i), {}).get('rating', 0) for i in range(1, len(rank_perf) + 1)]
                if len(avg_ratings) > 1 and avg_ratings[0] > avg_ratings[-1]:
                    suggestions.append({
                        "category": "ranking",
                        "priority": "medium",
                        "suggestion": "Consider adjusting ranking algorithm - lower-ranked items receive lower ratings",
                        "metric": f"Top position avg rating: {avg_ratings[0]:.2f}, Bottom position: {avg_ratings[-1]:.2f}"
                    })
        
        if 'performance_by_cuisine' in analysis:
            cuisine_perf = analysis['performance_by_cuisine']
            # Find poorly performing cuisines
            for cuisine, metrics in cuisine_perf.items():
                if metrics.get('rating', 0) < 3.0 and metrics.get('feedback_count', 0) > 5:
                    suggestions.append({
                        "category": "cuisine_quality",
                        "priority": "high",
                        "suggestion": f"Improve {cuisine} restaurant recommendations - low user satisfaction",
                        "metric": f"Average rating: {metrics.get('rating', 0):.2f}"
                    })
        
        if 'avg_rating' in analysis and analysis['avg_rating'] < 3.5:
            suggestions.append({
                "category": "overall_quality",
                "priority": "high",
                "suggestion": "Overall recommendation quality needs improvement",
                "metric": f"Average rating: {analysis['avg_rating']:.2f}"
            })
        
        if 'avg_relevance_score' in analysis and analysis['avg_relevance_score'] < 0.7:
            suggestions.append({
                "category": "relevance",
                "priority": "medium",
                "suggestion": "Improve recommendation relevance matching",
                "metric": f"Average relevance: {analysis['avg_relevance_score']:.2f}"
            })
        
        return suggestions


class ContinuousImprovement:
    """Manages continuous improvement pipeline"""
    
    def __init__(self, feedback_collector: FeedbackCollector):
        self.collector = feedback_collector
        self.analyzer = FeedbackAnalyzer(feedback_collector)
        self.improvement_history = []
    
    def run_improvement_cycle(self) -> Dict:
        """Run a complete improvement cycle"""
        print("🔄 Starting continuous improvement cycle...")
        
        # Analyze feedback
        analysis = self.analyzer.analyze_feedback_patterns()
        
        # Generate suggestions
        suggestions = self.analyzer.generate_improvement_suggestions()
        
        # Record improvement cycle
        cycle_result = {
            "timestamp": datetime.now().isoformat(),
            "analysis": analysis,
            "suggestions": suggestions,
            "feedback_volume": analysis.get("overall_stats", [])
        }
        
        self.improvement_history.append(cycle_result)
        
        # Print summary
        print(f"📊 Analysis complete - {len(suggestions)} improvement suggestions generated")
        for suggestion in suggestions:
            print(f"  {suggestion['priority'].upper()}: {suggestion['suggestion']}")
        
        return cycle_result
    
    def get_improvement_history(self, limit: int = 10) -> List[Dict]:
        """Get history of improvement cycles"""
        return self.improvement_history[-limit:]
    
    def export_feedback_report(self, filename: str = "feedback_report.json"):
        """Export comprehensive feedback report"""
        report = {
            "generated_at": datetime.now().isoformat(),
            "feedback_stats": self.collector.get_feedback_stats(),
            "feedback_analysis": self.analyzer.analyze_feedback_patterns(),
            "improvement_suggestions": self.analyzer.generate_improvement_suggestions(),
            "improvement_history": self.get_improvement_history()
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"📄 Feedback report exported to {filename}")


# Global feedback system instance
feedback_collector = FeedbackCollector()
continuous_improvement = ContinuousImprovement(feedback_collector)
