#!/usr/bin/env python3
"""
Test script for Phase 5 Recommendation API
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.recommendation_service.service import RecommendationService
from src.recommendation_service.models import RecommendationRequest, UserPreferences

async def test_phase5():
    """Test Phase 5 with the same example as Phase 4"""
    
    print("=== Phase 5 Recommendation API Test ===")
    print("Testing with: Jayanagar, Italian cuisine, 2.0+ rating")
    print()
    
    # Create service instance
    service = RecommendationService()
    
    # Create test request
    preferences = UserPreferences(
        location="Jayanagar",
        budget="medium",
        cuisine="Italian",
        min_rating=2.0,
        additional_preferences="Looking for authentic Italian food with good ambiance"
    )
    
    request = RecommendationRequest(
        preferences=preferences,
        top_k=5
    )
    
    try:
        # Get recommendations
        print("Getting recommendations...")
        response = await service.get_recommendations(request)
        
        if response.success:
            print("✅ Recommendations retrieved successfully!")
            print(f"Processing time: {response.processing_time_ms:.0f}ms")
            print(f"Total recommendations: {response.total_recommendations}")
            print()
            
            # Display recommendations
            print("=== Top 5 Recommendations ===")
            for rec in response.recommendations:
                print(f"🏆 #{rec.rank} {rec.restaurant.name}")
                print(f"   📍 {rec.restaurant.location}")
                print(f"   🍴 {rec.restaurant.cuisine}")
                print(f"   ⭐ {rec.restaurant.rating}/5.0")
                if rec.restaurant.estimated_cost:
                    print(f"   💰 ₹{rec.restaurant.estimated_cost}")
                if rec.match_score:
                    print(f"   🎯 Match Score: {rec.match_score:.2f}")
                print(f"   💬 {rec.explanation}")
                print()
            
            # Display metadata
            if response.metadata:
                print("=== Metadata ===")
                print(f"Query: {response.metadata.get('query', {})}")
                print(f"Total candidates: {response.metadata.get('total_candidates', 'N/A')}")
                print(f"Model used: {response.metadata.get('model_used', 'N/A')}")
                
        else:
            print(f"❌ Error: {response.message}")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_phase5())
