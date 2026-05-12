#!/usr/bin/env python3
"""
Direct test of Phase 4 service without API
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.phase4_service.service import rank_with_llm
from src.phase4_service.models import RankRequest, PreferenceInput, CandidateInput

def create_test_request():
    """Create test request for Jayanagar Italian restaurants with 2.0+ rating"""
    
    candidates = [
        CandidateInput(
            candidate_id="res001",
            restaurant_name="Toit - Jayanagar",
            location="Jayanagar",
            cuisine="Italian",
            rating=4.2,
            estimated_cost=800.0,
            deterministic_score=0.85
        ),
        CandidateInput(
            candidate_id="res002",
            restaurant_name="Little Italy",
            location="Jayanagar",
            cuisine="Italian",
            rating=4.0,
            estimated_cost=600.0,
            deterministic_score=0.80
        ),
        CandidateInput(
            candidate_id="res003",
            restaurant_name="Pasta Street",
            location="Jayanagar",
            cuisine="Italian",
            rating=3.8,
            estimated_cost=500.0,
            deterministic_score=0.75
        ),
        CandidateInput(
            candidate_id="res004",
            restaurant_name="Romano's Italian Kitchen",
            location="Jayanagar",
            cuisine="Italian",
            rating=3.5,
            estimated_cost=700.0,
            deterministic_score=0.70
        ),
        CandidateInput(
            candidate_id="res005",
            restaurant_name="Bella Cucina",
            location="Jayanagar",
            cuisine="Italian",
            rating=3.2,
            estimated_cost=450.0,
            deterministic_score=0.65
        ),
        CandidateInput(
            candidate_id="res006",
            restaurant_name="Pizza Express",
            location="Jayanagar",
            cuisine="Italian",
            rating=2.8,
            estimated_cost=400.0,
            deterministic_score=0.55
        ),
        CandidateInput(
            candidate_id="res007",
            restaurant_name="Mama Mia Pizzeria",
            location="Jayanagar",
            cuisine="Italian",
            rating=2.5,
            estimated_cost=350.0,
            deterministic_score=0.50
        ),
        CandidateInput(
            candidate_id="res008",
            restaurant_name="Sogno Italiano",
            location="Jayanagar",
            cuisine="Italian",
            rating=2.2,
            estimated_cost=380.0,
            deterministic_score=0.45
        )
    ]
    
    # Filter candidates with 2.0+ rating
    filtered_candidates = [c for c in candidates if c.rating >= 2.0]
    
    request = RankRequest(
        preferences=PreferenceInput(
            location="Jayanagar",
            budget="medium",
            cuisine="Italian",
            min_rating=2.0,
            additional_preferences="Looking for authentic Italian food with good ambiance"
        ),
        candidates=filtered_candidates,
        top_k=5
    )
    
    return request

def main():
    print("=== Phase 4 Direct Test ===")
    print("Testing LLM ranking service directly...")
    
    try:
        # Create test request
        request = create_test_request()
        
        print(f"Location: {request.preferences.location}")
        print(f"Cuisine: {request.preferences.cuisine}")
        print(f"Min Rating: {request.preferences.min_rating}")
        print(f"Number of candidates: {len(request.candidates)}")
        print(f"Requesting top {request.top_k} recommendations")
        print()
        
        # Call the service directly
        print("Calling LLM ranking service...")
        result = rank_with_llm(request)
        
        print("✅ Service call successful!")
        print()
        print("=== LLM Recommendations ===")
        print(f"Model used: {result.model}")
        print(f"Fallback used: {result.used_fallback}")
        if result.fallback_reason:
            print(f"Fallback reason: {result.fallback_reason}")
        print()
        
        print("=== Top 5 Recommendations ===")
        for i, rec in enumerate(result.recommendations, 1):
            print(f"{i}. {rec.restaurant_name} (ID: {rec.candidate_id})")
            print(f"   Rating: {rec.rating}/5.0")
            if rec.estimated_cost:
                print(f"   Cost: ₹{rec.estimated_cost}")
            print(f"   Explanation: {rec.explanation}")
            print()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
