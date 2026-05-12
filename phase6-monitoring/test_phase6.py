#!/usr/bin/env python3
"""
Test script for Phase 6 Monitoring System
"""

import asyncio
import sys
import os
import time
import json
import requests
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.monitoring_service.models import (
    UserFeedback, FeedbackType, PerformanceMetric, LLMMetric
)
from src.monitoring_service.offline_evaluation import OfflineEvaluator
from src.monitoring_service.runtime_monitoring import runtime_monitor
from src.monitoring_service.feedback_loop import feedback_collector, continuous_improvement


async def test_offline_evaluation():
    """Test offline evaluation framework"""
    print("=== Testing Offline Evaluation ===")
    
    evaluator = OfflineEvaluator()
    evaluator.load_scenarios()
    
    print(f"Loaded {len(evaluator.scenarios)} scenarios")
    
    # Run evaluation
    results = await evaluator.run_all_scenarios()
    
    # Generate report
    report = evaluator.generate_report()
    print("\n" + "="*50)
    print("EVALUATION REPORT")
    print("="*50)
    print(report[:500] + "..." if len(report) > 500 else report)
    
    # Save results
    evaluator.save_results("test_evaluation_results.json")
    
    return len(results)


async def test_runtime_monitoring():
    """Test runtime monitoring"""
    print("\n=== Testing Runtime Monitoring ===")
    
    # Test recording metrics
    print("Recording test metrics...")
    
    # Simulate API requests
    for i in range(5):
        runtime_monitor.record_api_request(
            endpoint="/api/v1/recommendations",
            response_time_ms=200 + (i * 50),
            status_code=200
        )
    
    # Simulate LLM calls
    runtime_monitor.record_llm_call(
        model_name="llama-3.1-8b-instant",
        prompt_tokens=100,
        completion_tokens=50,
        response_time_ms=1500
    )
    
    # Get current metrics
    metrics = runtime_monitor.get_current_metrics()
    print("Current metrics:")
    print(json.dumps(metrics, indent=2, default=str))
    
    # Test health checking
    health = runtime_monitor.get_current_health()
    print("\nService health:")
    for service, status in health.items():
        print(f"  {service}: {status.status} ({status.response_time_ms:.2f}ms)" if status.response_time_ms else f"  {service}: {status.status}")
    
    return len(metrics)


def test_feedback_system():
    """Test feedback collection and analysis"""
    print("\n=== Testing Feedback System ===")
    
    # Test feedback submission
    test_feedback = UserFeedback(
        recommendation_id="test_rec_001",
        user_id="test_user_123",
        feedback_type=FeedbackType.RATING,
        rating=4.5,
        relevance_score=0.8,
        comments="Great recommendations! Very relevant to my preferences.",
        context={"cuisine": "Italian", "location": "Jayanagar"}
    )
    
    success = feedback_collector.collect_feedback(test_feedback)
    print(f"Feedback collection: {'✅ Success' if success else '❌ Failed'}")
    
    # Test recommendation recording
    test_recommendations = [
        {
            "restaurant": {
                "restaurant_id": "res001",
                "name": "Test Restaurant"
            },
            "explanation": "Great match for preferences"
        }
    ]
    
    feedback_collector.record_recommendation(
        "test_rec_001",
        test_recommendations,
        {"cuisine": "Italian", "location": "Jayanagar"}
    )
    
    # Test feedback analysis
    analysis = continuous_improvement.analyzer.analyze_feedback_patterns()
    print("Feedback analysis keys:", list(analysis.keys()) if isinstance(analysis, dict) else "No analysis data")
    
    # Test improvement suggestions
    suggestions = continuous_improvement.generate_improvement_suggestions()
    print(f"Generated {len(suggestions)} improvement suggestions")
    
    for suggestion in suggestions:
        print(f"  - {suggestion['category']}: {suggestion['suggestion']}")
    
    return len(suggestions)


async def test_api_integration():
    """Test API integration"""
    print("\n=== Testing API Integration ===")
    
    base_url = "http://localhost:8004"
    
    try:
        # Test health endpoint
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health endpoint working")
            health_data = response.json()
            print(f"  Overall status: {health_data.get('status', 'unknown')}")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
            return False
        
        # Test metrics endpoint
        response = requests.get(f"{base_url}/api/v1/monitoring/metrics", timeout=5)
        if response.status_code == 200:
            print("✅ Metrics endpoint working")
        else:
            print(f"❌ Metrics endpoint failed: {response.status_code}")
        
        # Test feedback submission
        feedback_data = {
            "recommendation_id": "api_test_001",
            "user_id": "api_test_user",
            "feedback_type": "thumbs_up",
            "comments": "Test feedback via API"
        }
        
        response = requests.post(f"{base_url}/api/v1/feedback", json=feedback_data, timeout=5)
        if response.status_code == 200:
            print("✅ Feedback submission working")
        else:
            print(f"❌ Feedback submission failed: {response.status_code}")
        
        # Test evaluation scenarios
        response = requests.get(f"{base_url}/api/v1/evaluation/scenarios", timeout=10)
        if response.status_code == 200:
            scenarios_data = response.json()
            print(f"✅ Evaluation scenarios working: {scenarios_data.get('total', 0)} scenarios")
        else:
            print(f"❌ Evaluation scenarios failed: {response.status_code}")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to monitoring API. Make sure it's running on port 8004")
        return False
    except Exception as e:
        print(f"❌ API integration test failed: {e}")
        return False


async def main():
    """Main test function"""
    print("🧪 Phase 6 Monitoring System Test")
    print("=" * 50)
    
    test_results = {}
    
    # Test offline evaluation
    try:
        eval_count = await test_offline_evaluation()
        test_results["offline_evaluation"] = eval_count
    except Exception as e:
        print(f"❌ Offline evaluation test failed: {e}")
        test_results["offline_evaluation"] = 0
    
    # Test runtime monitoring
    try:
        metrics_count = await test_runtime_monitoring()
        test_results["runtime_monitoring"] = metrics_count
    except Exception as e:
        print(f"❌ Runtime monitoring test failed: {e}")
        test_results["runtime_monitoring"] = 0
    
    # Test feedback system
    try:
        suggestions_count = test_feedback_system()
        test_results["feedback_system"] = suggestions_count
    except Exception as e:
        print(f"❌ Feedback system test failed: {e}")
        test_results["feedback_system"] = 0
    
    # Test API integration
    try:
        api_success = await test_api_integration()
        test_results["api_integration"] = api_success
    except Exception as e:
        print(f"❌ API integration test failed: {e}")
        test_results["api_integration"] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    # Overall status
    all_passed = all(
        result > 0 if isinstance(result, (int, float)) else result 
        for result in test_results.values()
    )
    
    print(f"\n🎯 Overall Status: {'✅ ALL TESTS PASSED' if all_passed else '❌ SOME TESTS FAILED'}")
    
    # Export test results
    test_results["timestamp"] = datetime.now().isoformat()
    test_results["overall_success"] = all_passed
    
    with open("phase6_test_results.json", "w") as f:
        json.dump(test_results, f, indent=2, default=str)
    
    print("📄 Test results saved to phase6_test_results.json")


if __name__ == "__main__":
    asyncio.run(main())
