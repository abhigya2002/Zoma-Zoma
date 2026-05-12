#!/usr/bin/env python3
"""
CLI Client for Phase 5 Recommendation API
"""

import argparse
import requests
import json
from typing import Dict, Any

class RecommendationClient:
    """CLI client for restaurant recommendations"""
    
    def __init__(self, base_url: str = "http://localhost:8003"):
        self.base_url = base_url
    
    def get_recommendations(self, preferences: Dict[str, Any], top_k: int = 5, format_type: str = "cli") -> Dict[str, Any]:
        """Get recommendations from the API"""
        
        params = {
            "location": preferences["location"],
            "cuisine": preferences["cuisine"],
            "budget": preferences["budget"],
            "min_rating": preferences["min_rating"],
            "top_k": top_k,
            "format": format_type
        }
        
        if preferences.get("additional_preferences"):
            params["additional_preferences"] = preferences["additional_preferences"]
        
        try:
            response = requests.get(f"{self.base_url}/api/v1/recommendations", params=params, timeout=30)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            return {"error": "Could not connect to the recommendation service. Make sure it's running."}
        except requests.exceptions.RequestException as e:
            return {"error": f"Request failed: {str(e)}"}
    
    def display_recommendations(self, result: Dict[str, Any]):
        """Display recommendations in a user-friendly format"""
        
        if "error" in result:
            print(f"❌ Error: {result['error']}")
            return
        
        if result.get("cli_output"):
            print(result["cli_output"])
        elif result.get("table"):
            print(result["table"])
        elif result.get("success"):
            # JSON format - display nicely
            print("🍽️  Restaurant Recommendations")
            print("=" * 50)
            print(f"📍 Location: {result.get('metadata', {}).get('query', {}).get('location', 'N/A')}")
            print(f"🍴 Cuisine: {result.get('metadata', {}).get('query', {}).get('cuisine', 'N/A')}")
            print(f"⭐ Min Rating: {result.get('metadata', {}).get('query', {}).get('min_rating', 'N/A')}")
            if result.get('processing_time_ms'):
                print(f"⏱️  Processing Time: {result['processing_time_ms']:.0f}ms")
            print()
            
            for rec in result.get('recommendations', []):
                print(f"🏆 #{rec['rank']} {rec['restaurant']['name']}")
                print(f"   📍 {rec['restaurant']['location']}")
                print(f"   🍴 {rec['restaurant']['cuisine']}")
                print(f"   ⭐ {rec['restaurant']['rating']}/5.0")
                if rec['restaurant'].get('estimated_cost'):
                    print(f"   💰 ₹{rec['restaurant']['estimated_cost']}")
                print(f"   💬 {rec['explanation']}")
                print()
        else:
            print("Unknown response format:")
            print(json.dumps(result, indent=2))


def main():
    """Main CLI interface"""
    parser = argparse.ArgumentParser(description="Restaurant Recommendation CLI Client")
    parser.add_argument("--location", "-l", required=True, help="Preferred location")
    parser.add_argument("--cuisine", "-c", required=True, help="Preferred cuisine")
    parser.add_argument("--budget", "-b", choices=["low", "medium", "high"], default="medium", help="Budget preference")
    parser.add_argument("--rating", "-r", type=float, default=2.0, help="Minimum rating (0-5)")
    parser.add_argument("--top", "-t", type=int, default=5, help="Number of recommendations")
    parser.add_argument("--format", "-f", choices=["json", "table", "cli"], default="cli", help="Output format")
    parser.add_argument("--preferences", "-p", help="Additional preferences")
    parser.add_argument("--url", default="http://localhost:8003", help="API base URL")
    
    args = parser.parse_args()
    
    # Create preferences
    preferences = {
        "location": args.location,
        "cuisine": args.cuisine,
        "budget": args.budget,
        "min_rating": args.rating
    }
    
    if args.preferences:
        preferences["additional_preferences"] = args.preferences
    
    # Get recommendations
    client = RecommendationClient(args.url)
    result = client.get_recommendations(preferences, args.top, args.format)
    
    # Display results
    client.display_recommendations(result)


if __name__ == "__main__":
    main()
