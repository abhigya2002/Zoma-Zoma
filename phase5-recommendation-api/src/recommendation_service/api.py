from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import asyncio

from .models import RecommendationRequest, RecommendationResponse, ErrorResponse
from .service import RecommendationService
from .response_formatter import ResponseFormatter

app = FastAPI(
    title="Restaurant Recommendation API",
    description="Phase 5: User-friendly restaurant recommendation service",
    version="1.0.0"
)

# CORS — allow requests from any origin (frontend on Vercel)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize service
recommendation_service = RecommendationService()
formatter = ResponseFormatter()


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Restaurant Recommendation API",
        "phase": "Phase 5",
        "version": "1.0.0",
        "endpoints": {
            "recommendations": "/api/v1/recommendations",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "recommendation-api"}


@app.post("/api/v1/recommendations", response_model=RecommendationResponse)
async def get_recommendations(request: RecommendationRequest):
    """Get restaurant recommendations based on user preferences"""
    try:
        response = await recommendation_service.get_recommendations(request)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.get("/api/v1/recommendations")
async def get_recommendations_get(
    location: str = Query(..., description="Preferred location"),
    cuisine: str = Query(..., description="Preferred cuisine"),
    budget: str = Query(..., regex="^(low|medium|high)$", description="Budget preference"),
    min_rating: float = Query(..., ge=0, le=5, description="Minimum rating"),
    top_k: int = Query(default=5, ge=1, le=20, description="Number of recommendations"),
    additional_preferences: Optional[str] = Query(default=None, description="Additional preferences"),
    format: str = Query(default="json", regex="^(json|table|cli|html)$", description="Response format")
):
    """Get recommendations using GET parameters with different output formats"""
    
    try:
        # Create request object
        preferences = {
            "location": location,
            "cuisine": cuisine,
            "budget": budget,
            "min_rating": min_rating,
            "additional_preferences": additional_preferences
        }
        
        request = RecommendationRequest(
            preferences=preferences,
            top_k=top_k
        )
        
        # Get recommendations
        response = await recommendation_service.get_recommendations(request)
        
        # Format based on requested format
        if format == "json":
            return response
        elif format == "table":
            return {"table": formatter.format_table_output(response)}
        elif format == "cli":
            return {"cli_output": formatter.format_cli_output(response)}
        elif format == "html":
            return HTMLResponse(content=formatter.format_html_cards(response))
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/demo")
async def demo_page():
    """Demo page showing restaurant recommendations"""
    
    demo_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Restaurant Recommendation Demo</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; }
            .header { text-align: center; color: #333; margin-bottom: 30px; }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
            button { background-color: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
            button:hover { background-color: #0056b3; }
            .recommendations { margin-top: 30px; }
            .recommendation-card { border: 1px solid #ddd; margin: 15px 0; padding: 15px; border-radius: 8px; }
            .rank { font-size: 24px; font-weight: bold; color: #007bff; }
            .restaurant-name { font-size: 18px; font-weight: bold; margin: 5px 0; }
            .details { color: #666; margin: 5px 0; }
            .explanation { background-color: #f8f9fa; padding: 10px; border-radius: 4px; margin-top: 10px; }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🍽️ Restaurant Recommendation System</h1>
                <p>Phase 5: User-friendly recommendation service</p>
            </div>
            
            <form id="recommendationForm">
                <div class="form-group">
                    <label for="location">Location:</label>
                    <input type="text" id="location" name="location" value="Jayanagar" required>
                </div>
                
                <div class="form-group">
                    <label for="cuisine">Cuisine:</label>
                    <input type="text" id="cuisine" name="cuisine" value="Italian" required>
                </div>
                
                <div class="form-group">
                    <label for="budget">Budget:</label>
                    <select id="budget" name="budget">
                        <option value="low">Low</option>
                        <option value="medium" selected>Medium</option>
                        <option value="high">High</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label for="min_rating">Minimum Rating:</label>
                    <input type="number" id="min_rating" name="min_rating" min="0" max="5" step="0.1" value="2.0" required>
                </div>
                
                <div class="form-group">
                    <label for="top_k">Number of Recommendations:</label>
                    <input type="number" id="top_k" name="top_k" min="1" max="20" value="5">
                </div>
                
                <button type="submit">Get Recommendations</button>
            </form>
            
            <div id="recommendations" class="recommendations"></div>
        </div>
        
        <script>
            document.getElementById('recommendationForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                
                const formData = new FormData(e.target);
                const params = new URLSearchParams();
                
                for (let [key, value] of formData.entries()) {
                    params.append(key, value);
                }
                params.append('format', 'json');
                
                try {
                    const response = await fetch(`/api/v1/recommendations?${params}`);
                    const data = await response.json();
                    
                    const recommendationsDiv = document.getElementById('recommendations');
                    
                    if (data.success && data.recommendations) {
                        let html = '<h2>🏆 Top Recommendations</h2>';
                        
                        data.recommendations.forEach(rec => {
                            html += `
                                <div class="recommendation-card">
                                    <div class="rank">#${rec.rank}</div>
                                    <div class="restaurant-name">${rec.restaurant.name}</div>
                                    <div class="details">📍 ${rec.restaurant.location} | 🍴 ${rec.restaurant.cuisine} | ⭐ ${rec.restaurant.rating}/5.0</div>
                                    ${rec.restaurant.estimated_cost ? `<div class="details">💰 ₹${rec.restaurant.estimated_cost}</div>` : ''}
                                    <div class="explanation"><strong>Why recommended:</strong> ${rec.explanation}</div>
                                </div>
                            `;
                        });
                        
                        recommendationsDiv.innerHTML = html;
                    } else {
                        recommendationsDiv.innerHTML = `<div class="recommendation-card"><p>Error: ${data.message}</p></div>`;
                    }
                } catch (error) {
                    document.getElementById('recommendations').innerHTML = 
                        `<div class="recommendation-card"><p>Error: ${error.message}</p></div>`;
                }
            });
        </script>
    </body>
    </html>
    """
    
    return HTMLResponse(content=demo_html)
