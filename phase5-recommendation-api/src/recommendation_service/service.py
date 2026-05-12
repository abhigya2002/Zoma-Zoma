import time
import requests
from typing import Dict, List, Any, Optional
from .models import RecommendationRequest, RecommendationResponse, ErrorResponse
from .response_formatter import ResponseFormatter


class RecommendationService:
    """Main service for restaurant recommendations"""
    
    def __init__(self):
        import os
        self.phase3_url = os.getenv("PHASE3_URL", "http://localhost:8001") + "/api/v1/candidates"
        self.phase4_url = os.getenv("PHASE4_URL", "http://localhost:8002") + "/api/v1/llm/rank"
        self.formatter = ResponseFormatter()
    
    def get_mock_restaurants(self, preferences: dict) -> List[Dict[str, Any]]:
        """Mock data for testing when Phase 3 is not available"""
        mock_data = [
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
            }
        ]
        
        # Filter based on preferences
        filtered = []
        for restaurant in mock_data:
            if (restaurant["location"].lower() == preferences["location"].lower() and
                restaurant["cuisine"].lower() == preferences["cuisine"].lower() and
                restaurant["rating"] >= preferences["min_rating"]):
                filtered.append(restaurant)
        
        return filtered
    
    async def get_filtered_restaurants(self, preferences: dict) -> List[Dict[str, Any]]:
        """Get filtered restaurants from Phase 3 service"""
        try:
            payload = {
                "location": preferences["location"],
                "cuisine": preferences["cuisine"],
                "min_rating": preferences["min_rating"],
                "budget": preferences["budget"]
            }
            
            response = requests.post(self.phase3_url, json=payload, timeout=10)
            if response.status_code == 200:
                data = response.json()
                # Phase 3 returns {"candidates": [...], "candidate_count": N, ...}
                # Each candidate has: restaurant_name, location, cuisine, rating, estimated_cost, score
                candidates = data.get("candidates", [])
                # Normalise to the shape the rest of Phase 5 expects
                return [
                    {
                        "candidate_id": f"res{i:03d}",
                        "restaurant_name": c.get("restaurant_name", ""),
                        "location": c.get("location", ""),
                        "cuisine": c.get("cuisine", ""),
                        "rating": c.get("rating", 0),
                        "estimated_cost": c.get("estimated_cost"),
                        "deterministic_score": c.get("score", 0),
                    }
                    for i, c in enumerate(candidates)
                ]
            else:
                return self.get_mock_restaurants(preferences)
                
        except Exception:
            return self.get_mock_restaurants(preferences)
    
    async def get_ranked_recommendations(self, preferences: dict, candidates: List[Dict[str, Any]], top_k: int) -> List[Dict[str, Any]]:
        """Get ranked recommendations from Phase 4 service"""
        try:
            payload = {
                "preferences": preferences,
                "candidates": candidates,
                "top_k": top_k
            }
            
            response = requests.post(self.phase4_url, json=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                return [
                    {
                        "candidate_id": rec.get("candidate_id", ""),
                        "restaurant_name": rec.get("restaurant_name", ""),
                        "location": rec.get("location", ""),
                        "cuisine": rec.get("cuisine", ""),
                        "rating": rec["rating"],
                        "estimated_cost": rec.get("estimated_cost"),
                        "explanation": rec.get("explanation", ""),
                        "match_score": rec.get("match_score")
                    }
                    for rec in data.get("recommendations", [])
                ]
            else:
                # Fall back to simple ranking by rating
                return sorted(candidates, key=lambda x: x.get("rating", 0), reverse=True)[:top_k]
                
        except Exception:
            # Fall back to simple ranking by rating
            return sorted(candidates, key=lambda x: x.get("rating", 0), reverse=True)[:top_k]
    
    async def get_recommendations(self, request: RecommendationRequest) -> RecommendationResponse:
        """Main method to get restaurant recommendations"""
        start_time = time.time()
        
        try:
            # Convert preferences to dict
            preferences_dict = request.preferences.model_dump()
            
            # Step 1: Get filtered restaurants
            candidates = await self.get_filtered_restaurants(preferences_dict)
            
            if not candidates:
                return RecommendationResponse(
                    success=False,
                    message="No restaurants found matching your criteria",
                    total_recommendations=0,
                    recommendations=[],
                    processing_time_ms=(time.time() - start_time) * 1000,
                    metadata={"query": preferences_dict}
                )
            
            # Step 2: Get ranked recommendations
            recommendations = await self.get_ranked_recommendations(
                preferences_dict, 
                candidates, 
                request.top_k
            )
            
            # Step 3: Format response
            processing_time = (time.time() - start_time) * 1000
            metadata = {
                "query": preferences_dict,
                "total_candidates": len(candidates),
                "model_used": "llm_with_fallback"
            }
            
            return self.formatter.format_api_response(
                recommendations=recommendations,
                processing_time_ms=processing_time,
                metadata=metadata
            )
            
        except Exception as e:
            return RecommendationResponse(
                success=False,
                message=f"Error processing recommendations: {str(e)}",
                total_recommendations=0,
                recommendations=[],
                processing_time_ms=(time.time() - start_time) * 1000,
                metadata={"error": str(e)}
            )
