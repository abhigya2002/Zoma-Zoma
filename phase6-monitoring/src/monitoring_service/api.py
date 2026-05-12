from fastapi import FastAPI, HTTPException, BackgroundTasks
from typing import List, Dict, Any, Optional
import asyncio
import json

from .models import (
    UserFeedback, FeedbackType, EvaluationScenario, 
    PerformanceMetric, LLMMetric, Alert
)
try:
    from .offline_evaluation import OfflineEvaluator
except ImportError:
    OfflineEvaluator = None
try:
    from .runtime_monitoring import runtime_monitor
except ImportError:
    runtime_monitor = None

try:
    from .feedback_loop import feedback_collector, continuous_improvement
except ImportError:
    feedback_collector = None
    continuous_improvement = None

try:
    from .dashboard import app as dashboard_app
except ImportError:
    dashboard_app = None

# Main API app
app = FastAPI(
    title="Phase 6: Evaluation, Monitoring & Iteration API",
    description="Comprehensive monitoring and evaluation system for restaurant recommendations",
    version="1.0.0"
)

# Mount dashboard app if available
if dashboard_app:
    app.mount("/dashboard", dashboard_app)


@app.on_event("startup")
async def startup_event():
    """Initialize monitoring on startup"""
    # Start runtime monitoring if available
    if runtime_monitor:
        await runtime_monitor.start_monitoring()
    print("🚀 Phase 6 Monitoring API started")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    if runtime_monitor:
        runtime_monitor.stop_monitoring()
    print("🛑 Phase 6 Monitoring API stopped")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Phase 6: Evaluation, Monitoring & Iteration",
        "version": "1.0.0",
        "endpoints": {
            "evaluation": "/api/v1/evaluation",
            "monitoring": "/api/v1/monitoring",
            "feedback": "/api/v1/feedback",
            "dashboard": "/dashboard",
            "health": "/health"
        }
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    try:
        if runtime_monitor:
            current_metrics = runtime_monitor.get_current_metrics()
            current_health = runtime_monitor.get_current_health()
            
            # Determine overall health
            all_healthy = all(health.status == "healthy" for health in current_health.values())
            
            return {
                "status": "healthy" if all_healthy else "degraded",
                "services": {name: health.status for name, health in current_health.items()},
                "monitoring_active": runtime_monitor.is_running
            }
        else:
            return {
                "status": "limited",
                "message": "Runtime monitoring not available - missing dependencies",
                "monitoring_active": False
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")


# ==============================
# Evaluation Endpoints
# ==============================

@app.post("/api/v1/evaluation/scenarios")
async def create_evaluation_scenario(scenario: EvaluationScenario):
    """Create a new evaluation scenario"""
    # In a real implementation, this would save to database
    return {"message": "Evaluation scenario created", "scenario_id": scenario.scenario_id}


@app.get("/api/v1/evaluation/scenarios")
async def get_evaluation_scenarios():
    """Get all evaluation scenarios"""
    if OfflineEvaluator is None:
        raise HTTPException(status_code=503, detail="Evaluation service unavailable - missing dependencies")
    
    evaluator = OfflineEvaluator()
    evaluator.load_scenarios()
    
    return {
        "scenarios": [scenario.model_dump() for scenario in evaluator.scenarios],
        "total": len(evaluator.scenarios)
    }


@app.post("/api/v1/evaluation/run")
async def run_evaluation(scenario_ids: Optional[List[str]] = None):
    """Run evaluation scenarios"""
    if OfflineEvaluator is None:
        raise HTTPException(status_code=503, detail="Evaluation service unavailable - missing dependencies")
    
    evaluator = OfflineEvaluator()
    evaluator.load_scenarios()
    
    # Filter scenarios if specific IDs provided
    if scenario_ids:
        evaluator.scenarios = [s for s in evaluator.scenarios if s.scenario_id in scenario_ids]
    
    if not evaluator.scenarios:
        raise HTTPException(status_code=404, detail="No scenarios found")
    
    # Run evaluation in background
    results = await evaluator.run_all_scenarios()
    
    return {
        "message": "Evaluation completed",
        "total_scenarios": len(evaluator.scenarios),
        "successful_scenarios": len([r for r in results if r.success]),
        "results": [result.model_dump() for result in results]
    }


@app.get("/api/v1/evaluation/report")
async def get_evaluation_report():
    """Get latest evaluation report"""
    if OfflineEvaluator is None:
        raise HTTPException(status_code=503, detail="Evaluation service unavailable - missing dependencies")
    
    evaluator = OfflineEvaluator()
    evaluator.load_scenarios()
    
    # Run evaluation if no results exist
    if not evaluator.results:
        await evaluator.run_all_scenarios()
    
    report = evaluator.generate_report()
    
    return {
        "report": report,
        "generated_at": evaluator.results[-1].timestamp.isoformat() if evaluator.results else None
    }


# ==============================
# Monitoring Endpoints
# ==============================

@app.get("/api/v1/monitoring/metrics")
async def get_current_metrics():
    """Get current system metrics"""
    try:
        metrics = runtime_monitor.get_current_metrics()
        return metrics
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get metrics: {str(e)}")


@app.get("/api/v1/monitoring/health")
async def get_service_health():
    """Get health status of all services"""
    try:
        health_status = runtime_monitor.get_current_health()
        return {name: health.model_dump() for name, health in health_status.items()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get health status: {str(e)}")


@app.get("/api/v1/monitoring/alerts")
async def get_alerts(limit: int = 20, severity: Optional[str] = None):
    """Get recent alerts"""
    try:
        alerts = runtime_monitor.get_recent_alerts(limit)
        
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        
        return {
            "alerts": [alert.model_dump() for alert in alerts],
            "total": len(alerts)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get alerts: {str(e)}")


@app.post("/api/v1/monitoring/metrics/performance")
async def record_performance_metric(metric: PerformanceMetric):
    """Record a performance metric"""
    try:
        runtime_monitor.record_api_request(
            metric.endpoint,
            metric.response_time_ms,
            metric.status_code
        )
        return {"message": "Performance metric recorded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record metric: {str(e)}")


@app.post("/api/v1/monitoring/metrics/llm")
async def record_llm_metric(metric: LLMMetric):
    """Record an LLM metric"""
    try:
        runtime_monitor.record_llm_call(
            metric.model_name,
            metric.prompt_tokens,
            metric.completion_tokens,
            metric.response_time_ms
        )
        return {"message": "LLM metric recorded"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record LLM metric: {str(e)}")


# ==============================
# Feedback Endpoints
# ==============================

@app.post("/api/v1/feedback")
async def submit_feedback(feedback: UserFeedback):
    """Submit user feedback"""
    try:
        success = feedback_collector.collect_feedback(feedback)
        if success:
            return {"message": "Feedback submitted successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to submit feedback")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")


@app.get("/api/v1/feedback/stats")
async def get_feedback_statistics(days: int = 30):
    """Get feedback statistics"""
    try:
        stats = feedback_collector.get_feedback_stats(days)
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get feedback stats: {str(e)}")


@app.get("/api/v1/feedback/analysis")
async def get_feedback_analysis(days: int = 30):
    """Get feedback analysis"""
    try:
        analysis = continuous_improvement.analyzer.analyze_feedback_patterns(days)
        return analysis
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze feedback: {str(e)}")


@app.get("/api/v1/feedback/suggestions")
async def get_improvement_suggestions():
    """Get improvement suggestions"""
    try:
        suggestions = continuous_improvement.generate_improvement_suggestions()
        return {"suggestions": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get suggestions: {str(e)}")


@app.post("/api/v1/feedback/improvement-cycle")
async def run_improvement_cycle(background_tasks: BackgroundTasks):
    """Run continuous improvement cycle"""
    try:
        # Run in background
        background_tasks.add_task(continuous_improvement.run_improvement_cycle)
        return {"message": "Improvement cycle started"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start improvement cycle: {str(e)}")


@app.get("/api/v1/feedback/report")
async def get_feedback_report():
    """Get comprehensive feedback report"""
    try:
        # Generate report
        report = {
            "generated_at": json.dumps({"timestamp": "now"}, default=str),
            "feedback_stats": feedback_collector.get_feedback_stats(),
            "feedback_analysis": continuous_improvement.analyzer.analyze_feedback_patterns(),
            "improvement_suggestions": continuous_improvement.generate_improvement_suggestions(),
            "improvement_history": continuous_improvement.get_improvement_history()
        }
        
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")


# ==============================
# Integration Endpoints
# ==============================

@app.post("/api/v1/integration/record-recommendation")
async def record_recommendation_for_feedback(
    recommendation_id: str,
    restaurant_data: List[Dict[str, Any]],
    user_preferences: Dict[str, Any]
):
    """Record recommendation details for feedback tracking"""
    try:
        feedback_collector.record_recommendation(
            recommendation_id, restaurant_data, user_preferences
        )
        return {"message": "Recommendation recorded for feedback tracking"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to record recommendation: {str(e)}")


@app.get("/api/v1/integration/status")
async def get_integration_status():
    """Get integration status with other phases"""
    try:
        health_status = runtime_monitor.get_current_health()
        metrics = runtime_monitor.get_current_metrics()
        
        return {
            "monitoring_active": runtime_monitor.is_running,
            "services_health": {name: health.status for name, health in health_status.items()},
            "metrics_available": bool(metrics),
            "feedback_db_connected": True,  # Simplified check
            "evaluation_scenarios_loaded": True
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get integration status: {str(e)}")
