#!/usr/bin/env python3
"""
Test Phase 4 with Jayanagar location, Italian cuisine, 2.0+ rating
"""

import json
import requests
from typing import List, Dict, Any

def create_test_data() -> Dict[str, Any]:
    """Create test request for Jayanagar Italian restaurants with 2.0+ rating"""
    
    # Sample candidate restaurants for testing
    candidates = [
        {
            "candidate_id": "res001",
            "restaurant_name": "Toit - Jayanagar",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 4.2,
            "estimated_cost": 800.0,
            "deterministic_score": 0.85
        },
        {
            "candidate_id": "res002", 
            "restaurant_name": "Little Italy",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 4.0,
            "estimated_cost": 600.0,
            "deterministic_score": 0.80
        },
        {
            "candidate_id": "res003",
            "restaurant_name": "Pasta Street",
            "location": "Jayanagar", 
            "cuisine": "Italian",
            "rating": 3.8,
            "estimated_cost": 500.0,
            "deterministic_score": 0.75
        },
        {
            "candidate_id": "res004",
            "restaurant_name": "Romano's Italian Kitchen",
            "location": "Jayanagar",
            "cuisine": "Italian", 
            "rating": 3.5,
            "estimated_cost": 700.0,
            "deterministic_score": 0.70
        },
        {
            "candidate_id": "res005",
            "restaurant_name": "Bella Cucina",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 3.2,
            "estimated_cost": 450.0,
            "deterministic_score": 0.65
        },
        {
            "candidate_id": "res006",
            "restaurant_name": "Pizza Express",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 2.8,
            "estimated_cost": 400.0,
            "deterministic_score": 0.55
        },
        {
            "candidate_id": "res007",
            "restaurant_name": "Mama Mia Pizzeria",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 2.5,
            "estimated_cost": 350.0,
            "deterministic_score": 0.50
        },
        {
            "candidate_id": "res008",
            "restaurant_name": "Sogno Italiano",
            "location": "Jayanagar",
            "cuisine": "Italian",
            "rating": 2.2,
            "estimated_cost": 380.0,
            "deterministic_score": 0.45
        }
    ]
    
    # Filter candidates with 2.0+ rating as specified
    filtered_candidates = [c for c in candidates if c["rating"] >= 2.0]
    
    request_data = {
        "preferences": {
            "location": "Jayanagar",
            "budget": "medium",
            "cuisine": "Italian", 
            "min_rating": 2.0,
            "additional_preferences": "Looking for authentic Italian food with good ambiance"
        },
        "candidates": filtered_candidates,
        "top_k": 5
    }
    
    return request_data

def test_phase4_api():
    """Test Phase 4 API with the created test data"""
    
    url = "http://localhost:8002/api/v1/llm/rank"
    
    try:
        # Create test data
        test_request = create_test_data()
        
        print("=== Phase 4 LLM Test ===")
        print(f"Location: {test_request['preferences']['location']}")
        print(f"Cuisine: {test_request['preferences']['cuisine']}")
        print(f"Min Rating: {test_request['preferences']['min_rating']}")
        print(f"Number of candidates: {len(test_request['candidates'])}")
        print(f"Requesting top {test_request['top_k']} recommendations")
        print("\n=== Request Payload ===")
        print(json.dumps(test_request, indent=2))
        
        # Send request to API
        print("\n=== Sending Request to API ===")
        response = requests.post(url, json=test_request, timeout=30)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Response Successful!")
            print("\n=== LLM Recommendations ===")
            print(json.dumps(result, indent=2))
            
            # Display top 5 recommendations in a readable format
            print("\n=== Top 5 Recommendations Summary ===")
            for i, rec in enumerate(result['recommendations'], 1):
                print(f"{i}. {rec['restaurant_name']} (ID: {rec['candidate_id']})")
                print(f"   Rating: {rec['rating']}/5.0")
                print(f"   Cost: ₹{rec['estimated_cost']}" if rec['estimated_cost'] else "   Cost: N/A")
                print(f"   Explanation: {rec['explanation']}")
                print()
                
            print(f"Model used: {result['model']}")
            print(f"Fallback used: {result['used_fallback']}")
            if result.get('fallback_reason'):
                print(f"Fallback reason: {result['fallback_reason']}")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Could not connect to the API.")
        print("Make sure the Phase 4 API is running on localhost:8002")
    except requests.exceptions.Timeout:
        print("❌ Timeout Error: API request took too long.")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")

if __name__ == "__main__":
    test_phase4_api()
