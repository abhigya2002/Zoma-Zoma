# Phase 5: Recommendation API and Output Layer

## Overview
Phase 5 provides a user-friendly API and multiple output formats for restaurant recommendations. It integrates with Phase 3 (filtering) and Phase 4 (LLM ranking) to deliver comprehensive recommendations.

## Features
- **RESTful API** with GET and POST endpoints
- **Multiple output formats**: JSON, CLI, Table, HTML cards
- **Interactive web demo** for testing
- **CLI client** for command-line usage
- **Graceful fallback** when upstream services are unavailable
- **Comprehensive error handling** and response formatting

## Project Structure
```
phase5-recommendation-api/
├── src/
│   └── recommendation_service/
│       ├── __init__.py
│       ├── api.py              # FastAPI endpoints
│       ├── models.py           # Pydantic models
│       ├── response_formatter.py # Output formatting
│       └── service.py          # Core business logic
├── cli_client.py               # CLI client
├── run_api.py                  # API server
├── requirements.txt            # Dependencies
└── README.md                   # This file
```

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the API Server
```bash
python run_api.py
```
The API will be available at `http://localhost:8003`

### 3. Access Interactive Demo
Open your browser and navigate to:
```
http://localhost:8003/demo
```

## API Endpoints

### GET /api/v1/recommendations
Get recommendations using query parameters.

**Parameters:**
- `location` (required): Preferred location
- `cuisine` (required): Preferred cuisine
- `budget` (required): low, medium, or high
- `min_rating` (required): Minimum rating (0-5)
- `top_k` (optional): Number of recommendations (default: 5)
- `additional_preferences` (optional): Additional preferences
- `format` (optional): Output format - json, table, cli, html (default: json)

**Example:**
```bash
curl "http://localhost:8003/api/v1/recommendations?location=Jayanagar&cuisine=Italian&budget=medium&min_rating=2.0&top_k=5&format=json"
```

### POST /api/v1/recommendations
Get recommendations using JSON payload.

**Request Body:**
```json
{
  "preferences": {
    "location": "Jayanagar",
    "budget": "medium",
    "cuisine": "Italian",
    "min_rating": 2.0,
    "additional_preferences": "Looking for authentic Italian food"
  },
  "top_k": 5
}
```

### GET /demo
Interactive web demo for testing recommendations.

### GET /health
Health check endpoint.

## CLI Client Usage

### Basic Usage
```bash
python cli_client.py --location Jayanagar --cuisine Italian --budget medium --rating 2.0 --top 5
```

### With Custom Format
```bash
python cli_client.py -l Jayanagar -c Italian -b medium -r 2.0 -t 5 -f table
```

### With Additional Preferences
```bash
python cli_client.py -l Jayanagar -c Italian -b medium -r 2.0 -t 5 -p "Good ambiance"
```

## Response Formats

### JSON Format
```json
{
  "success": true,
  "message": "Successfully retrieved 5 recommendations",
  "total_recommendations": 5,
  "recommendations": [
    {
      "rank": 1,
      "restaurant": {
        "restaurant_id": "res001",
        "name": "Toit - Jayanagar",
        "location": "Jayanagar",
        "cuisine": "Italian",
        "rating": 4.2,
        "estimated_cost": 800.0
      },
      "explanation": "Best match on location, cuisine, budget, and rating.",
      "match_score": 0.85
    }
  ],
  "processing_time_ms": 245.6,
  "metadata": {
    "query": {...},
    "total_candidates": 8,
    "model_used": "llm_with_fallback"
  }
}
```

### CLI Format
```
🍽️  Restaurant Recommendations
==================================================
📍 Location: Jayanagar
🍴 Cuisine: Italian
⭐ Min Rating: 2.0
⏱️  Processing Time: 246ms

🏆 #1 Toit - Jayanagar
   📍 Jayanagar
   🍴 Italian
   ⭐ 4.2/5.0
   💰 ₹800.0
   💬 Best match on location, cuisine, budget, and rating.
```

### Table Format
```
Rank Name                     Rating   Cost      Explanation                               
----------------------------------------------------------------------------------------
1    Toit - Jayanagar         4.2      ₹800.0    Best match on location, cuisine, budget...
2    Little Italy             4.0      ₹600.0    Good match on location, cuisine, budget...
```

### HTML Cards Format
Renders as styled HTML cards with restaurant information and explanations.

## Integration with Other Phases

### Phase 3 Integration
- Calls Phase 3 filtering service at `http://localhost:8001/api/v1/filter/restaurants`
- Falls back to mock data if Phase 3 is unavailable

### Phase 4 Integration
- Calls Phase 4 LLM ranking service at `http://localhost:8002/api/v1/llm/rank`
- Falls back to deterministic ranking by rating if Phase 4 is unavailable

## Error Handling
- Graceful degradation when upstream services are unavailable
- Comprehensive error messages and fallback mechanisms
- Input validation with clear error messages

## Performance
- Processing time tracking and reporting
- Asynchronous operations for better performance
- Timeout handling for external service calls

## Testing
The service includes mock data for testing when Phase 3 services are not available, making it easy to test in isolation.

## Dependencies
- FastAPI for the web framework
- Pydantic for data validation
- Requests for HTTP client calls
- Jinja2 for template rendering
- Rich for enhanced CLI output
