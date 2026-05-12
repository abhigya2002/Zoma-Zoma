from typing import List, Dict, Any
from .models import Recommendation, Restaurant, RecommendationResponse


class ResponseFormatter:
    """Formats recommendation responses in user-friendly formats"""
    
    @staticmethod
    def format_api_response(
        recommendations: List[Dict[str, Any]], 
        processing_time_ms: float,
        metadata: Dict[str, Any] = None
    ) -> RecommendationResponse:
        """Format recommendations for API response"""
        
        formatted_recommendations = []
        for i, rec in enumerate(recommendations, 1):
            restaurant = Restaurant(
                restaurant_id=rec.get('candidate_id', ''),
                name=rec.get('restaurant_name', ''),
                location=rec.get('location', ''),
                cuisine=rec.get('cuisine', ''),
                rating=rec.get('rating', 0.0),
                estimated_cost=rec.get('estimated_cost'),
                description=rec.get('description')
            )
            
            recommendation = Recommendation(
                rank=i,
                restaurant=restaurant,
                explanation=rec.get('explanation', ''),
                match_score=rec.get('match_score')
            )
            formatted_recommendations.append(recommendation)
        
        return RecommendationResponse(
            success=True,
            message=f"Successfully retrieved {len(formatted_recommendations)} recommendations",
            total_recommendations=len(formatted_recommendations),
            recommendations=formatted_recommendations,
            processing_time_ms=processing_time_ms,
            metadata=metadata
        )
    
    @staticmethod
    def format_cli_output(response: RecommendationResponse) -> str:
        """Format recommendations for CLI output"""
        if not response.success:
            return f"❌ Error: {response.message}"
        
        output = []
        output.append("🍽️  Restaurant Recommendations")
        output.append("=" * 50)
        output.append(f"📍 Location: {response.metadata.get('location', 'N/A') if response.metadata else 'N/A'}")
        output.append(f"🍴 Cuisine: {response.metadata.get('cuisine', 'N/A') if response.metadata else 'N/A'}")
        output.append(f"⭐ Min Rating: {response.metadata.get('min_rating', 'N/A') if response.metadata else 'N/A'}")
        output.append(f"⏱️  Processing Time: {response.processing_time_ms:.0f}ms" if response.processing_time_ms else "")
        output.append("")
        
        for rec in response.recommendations:
            output.append(f"🏆 #{rec.rank} {rec.restaurant.name}")
            output.append(f"   📍 {rec.restaurant.location}")
            output.append(f"   🍴 {rec.restaurant.cuisine}")
            output.append(f"   ⭐ {rec.restaurant.rating}/5.0")
            if rec.restaurant.estimated_cost:
                output.append(f"   💰 ₹{rec.restaurant.estimated_cost}")
            if rec.match_score:
                output.append(f"   🎯 Match Score: {rec.match_score:.2f}")
            output.append(f"   💬 {rec.explanation}")
            output.append("")
        
        return "\n".join(output)
    
    @staticmethod
    def format_table_output(response: RecommendationResponse) -> str:
        """Format recommendations as a table"""
        if not response.success:
            return f"Error: {response.message}"
        
        # Simple table format
        header = f"{'Rank':<5} {'Name':<25} {'Rating':<8} {'Cost':<10} {'Explanation':<40}"
        separator = "-" * len(header)
        
        rows = [header, separator]
        for rec in response.recommendations:
            cost_str = f"₹{rec.restaurant.estimated_cost}" if rec.restaurant.estimated_cost else "N/A"
            explanation = rec.explanation[:37] + "..." if len(rec.explanation) > 40 else rec.explanation
            row = f"{rec.rank:<5} {rec.restaurant.name[:24]:<25} {rec.restaurant.rating:<8.1f} {cost_str:<10} {explanation:<40}"
            rows.append(row)
        
        return "\n".join(rows)
    
    @staticmethod
    def format_json_output(response: RecommendationResponse) -> dict:
        """Format recommendations as JSON/dict"""
        return response.model_dump()
    
    @staticmethod
    def format_html_cards(response: RecommendationResponse) -> str:
        """Format recommendations as HTML cards"""
        if not response.success:
            return f'<div class="error">Error: {response.message}</div>'
        
        html_cards = []
        for rec in response.recommendations:
            card = f"""
            <div class="recommendation-card" style="border: 1px solid #ddd; margin: 10px; padding: 15px; border-radius: 8px; max-width: 400px;">
                <h3>#{rec.rank} {rec.restaurant.name}</h3>
                <p><strong>Location:</strong> {rec.restaurant.location}</p>
                <p><strong>Cuisine:</strong> {rec.restaurant.cuisine}</p>
                <p><strong>Rating:</strong> ⭐ {rec.restaurant.rating}/5.0</p>
                {f'<p><strong>Cost:</strong> 💰 ₹{rec.restaurant.estimated_cost}</p>' if rec.restaurant.estimated_cost else ''}
                {f'<p><strong>Match Score:</strong> 🎯 {rec.match_score:.2f}</p>' if rec.match_score else ''}
                <p><strong>Why recommended:</strong> {rec.explanation}</p>
            </div>
            """
            html_cards.append(card)
        
        return f"""
        <div class="recommendations">
            <h2>Restaurant Recommendations</h2>
            {''.join(html_cards)}
        </div>
        """
