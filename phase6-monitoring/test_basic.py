#!/usr/bin/env python3
"""
Basic test script for Phase 6 (without external dependencies)
"""

import sys
import os
import json
from datetime import datetime

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_basic_functionality():
    """Test basic functionality without external dependencies"""
    print("🧪 Phase 6 Basic Functionality Test")
    print("=" * 50)
    
    test_results = {}
    
    # Test 1: Model imports
    try:
        from src.monitoring_service.models import (
            UserFeedback, FeedbackType, EvaluationScenario,
            PerformanceMetric, SystemHealth, Alert
        )
        
        # Test creating models
        feedback = UserFeedback(
            recommendation_id="test_001",
            user_id="test_user",
            feedback_type=FeedbackType.THUMBS_UP,
            comments="Great recommendations!"
        )
        
        health = SystemHealth(
            service_name="test_service",
            status="healthy"
        )
        
        alert = Alert(
            alert_id="test_alert",
            severity="info",
            title="Test Alert",
            message="This is a test alert",
            service="test"
        )
        
        print("✅ Models import and creation working")
        test_results["models"] = True
        
    except Exception as e:
        print(f"❌ Models test failed: {e}")
        test_results["models"] = False
    
    # Test 2: Basic evaluation scenario
    try:
        scenario = EvaluationScenario(
            scenario_id="test_scenario",
            name="Test Scenario",
            description="Basic test scenario",
            input_preferences={
                "location": "Test Location",
                "cuisine": "Test Cuisine",
                "budget": "medium",
                "min_rating": 3.0
            },
            expected_results=["res1", "res2"]
        )
        
        print("✅ Evaluation scenario creation working")
        test_results["evaluation_scenario"] = True
        
    except Exception as e:
        print(f"❌ Evaluation scenario test failed: {e}")
        test_results["evaluation_scenario"] = False
    
    # Test 3: File structure
    try:
        required_files = [
            "src/monitoring_service/__init__.py",
            "src/monitoring_service/models.py",
            "src/monitoring_service/api.py",
            "src/monitoring_service/offline_evaluation.py",
            "src/monitoring_service/runtime_monitoring.py",
            "src/monitoring_service/feedback_loop.py",
            "src/monitoring_service/dashboard.py",
            "run_monitoring.py",
            "test_phase6.py",
            "requirements.txt",
            "README.md"
        ]
        
        missing_files = []
        for file_path in required_files:
            if not os.path.exists(file_path):
                missing_files.append(file_path)
        
        if missing_files:
            print(f"❌ Missing files: {missing_files}")
            test_results["file_structure"] = False
        else:
            print("✅ All required files present")
            test_results["file_structure"] = True
            
    except Exception as e:
        print(f"❌ File structure test failed: {e}")
        test_results["file_structure"] = False
    
    # Test 4: Configuration files
    try:
        # Check requirements.txt
        with open("requirements.txt", 'r') as f:
            requirements = f.read()
            
        required_packages = [
            "fastapi", "uvicorn", "pydantic", "requests", 
            "pandas", "numpy", "matplotlib", "plotly"
        ]
        
        missing_packages = []
        for package in required_packages:
            if package not in requirements.lower():
                missing_packages.append(package)
        
        if missing_packages:
            print(f"❌ Missing packages in requirements: {missing_packages}")
            test_results["requirements"] = False
        else:
            print("✅ Requirements file properly configured")
            test_results["requirements"] = True
            
    except Exception as e:
        print(f"❌ Requirements test failed: {e}")
        test_results["requirements"] = False
    
    # Test 5: API structure
    try:
        from src.monitoring_service.api import app
        
        # Check if FastAPI app is properly configured
        if hasattr(app, 'title') and hasattr(app, 'version'):
            print("✅ API app properly configured")
            test_results["api_structure"] = True
        else:
            print("❌ API app not properly configured")
            test_results["api_structure"] = False
            
    except Exception as e:
        print(f"❌ API structure test failed: {e}")
        test_results["api_structure"] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 BASIC TEST SUMMARY")
    print("=" * 50)
    
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\n🎯 Overall Status: {passed_tests}/{total_tests} tests passed")
    
    # Export basic test results
    test_results["timestamp"] = datetime.now().isoformat()
    test_results["total_tests"] = total_tests
    test_results["passed_tests"] = passed_tests
    test_results["success_rate"] = passed_tests / total_tests
    
    with open("phase6_basic_test_results.json", "w") as f:
        json.dump(test_results, f, indent=2, default=str)
    
    print("📄 Basic test results saved to phase6_basic_test_results.json")
    
    return passed_tests == total_tests


if __name__ == "__main__":
    success = test_basic_functionality()
    sys.exit(0 if success else 1)
