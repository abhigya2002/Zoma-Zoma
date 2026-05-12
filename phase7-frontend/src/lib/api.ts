import axios from 'axios'

const API_BASE_URL = ''  // Use relative URLs — proxied through Next.js to avoid CORS

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`)
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    console.error('API Error:', error.response?.data || error.message)
    return Promise.reject(error)
  }
)

export interface RecommendationRequest {
  preferences: {
    location: string
    budget: string
    cuisine: string
    min_rating: number
    additional_preferences?: string
  }
  top_k?: number
}

export interface Recommendation {
  rank: number
  restaurant: {
    restaurant_id: string
    name: string
    location: string
    cuisine: string
    rating: number
    estimated_cost?: number
  }
  explanation: string
  match_score?: number
}

export interface RecommendationResponse {
  success: boolean
  message: string
  total_recommendations: number
  recommendations: Recommendation[]
  processing_time_ms?: number
  metadata?: any
}

// API Functions
export const recommendationAPI = {
  // Get recommendations based on user preferences
  getRecommendations: async (request: RecommendationRequest): Promise<RecommendationResponse> => {
    const response = await api.post('/api/v1/recommendations', request)
    return response.data
  },

  // Get recommendations using GET parameters
  getRecommendationsByParams: async (
    location: string,
    cuisine: string,
    budget: string,
    minRating: number,
    topK: number = 5,
    additionalPreferences?: string
  ): Promise<RecommendationResponse> => {
    const params: any = {
      location,
      cuisine,
      budget,
      min_rating: minRating,
      top_k: topK,
    }
    
    if (additionalPreferences) {
      params.additional_preferences = additionalPreferences
    }

    const response = await api.get('/api/v1/recommendations', { params })
    return response.data
  },

  // Get health status
  getHealth: async () => {
    const response = await api.get('/health')
    return response.data
  },
}

export default api
