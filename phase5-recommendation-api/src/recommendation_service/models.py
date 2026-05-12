from typing import List, Optional
from pydantic import BaseModel, Field


class UserPreferences(BaseModel):
    """User preference model for recommendation requests"""
    location: str = Field(..., min_length=2, max_length=100, description="User's preferred location")
    budget: str = Field(..., pattern="^(low|medium|high)$", description="Budget preference: low, medium, or high")
    cuisine: str = Field(..., min_length=2, max_length=100, description="Preferred cuisine type")
    min_rating: float = Field(..., ge=0.0, le=5.0, description="Minimum acceptable rating")
    additional_preferences: Optional[str] = Field(default=None, max_length=300, description="Additional user preferences")


class Restaurant(BaseModel):
    """Restaurant information model"""
    restaurant_id: str = Field(..., description="Unique restaurant identifier")
    name: str = Field(..., description="Restaurant name")
    location: str = Field(..., description="Restaurant location")
    cuisine: str = Field(..., description="Cuisine type")
    rating: float = Field(..., ge=0.0, le=5.0, description="Restaurant rating")
    estimated_cost: Optional[float] = Field(default=None, description="Estimated cost for two people")
    description: Optional[str] = Field(default=None, description="Restaurant description")


class RecommendationRequest(BaseModel):
    """Request model for getting recommendations"""
    preferences: UserPreferences
    top_k: int = Field(default=5, ge=1, le=20, description="Number of recommendations to return")


class Recommendation(BaseModel):
    """Individual recommendation model"""
    rank: int = Field(..., description="Rank position")
    restaurant: Restaurant = Field(..., description="Restaurant details")
    explanation: str = Field(..., description="Why this restaurant is recommended")
    match_score: Optional[float] = Field(default=None, description="Match score (0-1)")


class RecommendationResponse(BaseModel):
    """Response model for recommendations"""
    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Response message")
    total_recommendations: int = Field(..., description="Total number of recommendations returned")
    recommendations: List[Recommendation] = Field(..., description="List of recommendations")
    processing_time_ms: Optional[float] = Field(default=None, description="Processing time in milliseconds")
    metadata: Optional[dict] = Field(default=None, description="Additional metadata")


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = Field(default=False, description="Always false for errors")
    error: str = Field(..., description="Error message")
    details: Optional[str] = Field(default=None, description="Additional error details")
