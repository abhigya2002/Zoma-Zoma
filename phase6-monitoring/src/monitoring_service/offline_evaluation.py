import asyncio
import json
import time
from typing import List, Dict, Any, Optional
from datetime import datetime
import pandas as pd
import numpy as np
from sklearn.metrics import precision_score, recall_score, f1_score, mean_squared_error
import requests

from .models import EvaluationScenario, EvaluationResult, EvaluationMetric


class OfflineEvaluator:
    """Offline evaluation framework for recommendation quality"""
    
    def __init__(self, phase5_url: str = "http://localhost:8003"):
        self.phase5_url = phase5_url
        self.scenarios = []
        self.results = []
    
    def load_scenarios(self, scenarios_file: str = "evaluation_scenarios.json"):
        """Load evaluation scenarios from file"""
        try:
            with open(scenarios_file, 'r') as f:
                scenarios_data = json.load(f)
                self.scenarios = [EvaluationScenario(**scenario) for scenario in scenarios_data]
            print(f"Loaded {len(self.scenarios)} evaluation scenarios")
        except FileNotFoundError:
            print(f"Scenarios file {scenarios_file} not found. Using default scenarios.")
            self._create_default_scenarios()
    
    def _create_default_scenarios(self):
        """Create default evaluation scenarios"""
        default_scenarios = [
            {
                "scenario_id": "scenario_001",
                "name": "Jayanagar Italian High Rating",
                "description": "Test Italian restaurants in Jayanagar with high rating requirement",
                "input_preferences": {
                    "location": "Jayanagar",
                    "cuisine": "Italian",
                    "budget": "medium",
                    "min_rating": 4.0,
                    "top_k": 5
                },
                "expected_results": ["res001", "res002"],
                "evaluation_metrics": ["precision", "recall", "f1_score", "response_time"]
            },
            {
                "scenario_id": "scenario_002", 
                "name": "Budget Conscious Chinese",
                "description": "Test budget-friendly Chinese restaurants",
                "input_preferences": {
                    "location": "Koramangala",
                    "cuisine": "Chinese",
                    "budget": "low",
                    "min_rating": 3.0,
                    "top_k": 3
                },
                "expected_results": ["res003", "res004"],
                "evaluation_metrics": ["precision", "recall", "f1_score", "response_time"]
            },
            {
                "scenario_id": "scenario_003",
                "name": "Multi-cuisine Search",
                "description": "Test search with multiple cuisine preferences",
                "input_preferences": {
                    "location": "Indiranagar",
                    "cuisine": "North Indian",
                    "budget": "high",
                    "min_rating": 3.5,
                    "top_k": 10
                },
                "evaluation_metrics": ["diversity", "coverage", "response_time"]
            }
        ]
        
        self.scenarios = [EvaluationScenario(**scenario) for scenario in default_scenarios]
    
    async def execute_scenario(self, scenario: EvaluationScenario) -> EvaluationResult:
        """Execute a single evaluation scenario"""
        execution_id = f"{scenario.scenario_id}_{int(time.time())}"
        start_time = time.time()
        
        try:
            # Call recommendation API
            response = requests.post(
                f"{self.phase5_url}/api/v1/recommendations",
                json={
                    "preferences": scenario.input_preferences,
                    "top_k": scenario.input_preferences.get("top_k", 5)
                },
                timeout=30
            )
            
            execution_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                recommendations = data.get("recommendations", [])
                
                # Calculate metrics
                metrics = self._calculate_metrics(
                    scenario, recommendations, execution_time
                )
                
                return EvaluationResult(
                    scenario_id=scenario.scenario_id,
                    execution_id=execution_id,
                    metrics=metrics,
                    recommendations=recommendations,
                    execution_time_ms=execution_time,
                    success=True
                )
            else:
                return EvaluationResult(
                    scenario_id=scenario.scenario_id,
                    execution_id=execution_id,
                    metrics={"error": 1},
                    recommendations=[],
                    execution_time_ms=execution_time,
                    success=False,
                    error_message=f"API returned status {response.status_code}"
                )
                
        except Exception as e:
            execution_time = (time.time() - start_time) * 1000
            return EvaluationResult(
                scenario_id=scenario.scenario_id,
                execution_id=execution_id,
                metrics={"error": 1},
                recommendations=[],
                execution_time_ms=execution_time,
                success=False,
                error_message=str(e)
            )
    
    def _calculate_metrics(self, scenario: EvaluationScenario, recommendations: List[Dict], execution_time: float) -> Dict[str, float]:
        """Calculate evaluation metrics for a scenario"""
        metrics = {}
        
        # Basic metrics
        metrics["response_time"] = execution_time
        metrics["num_recommendations"] = len(recommendations)
        
        # Precision, Recall, F1 (if expected results are provided)
        if scenario.expected_results:
            recommended_ids = [rec.get("restaurant", {}).get("restaurant_id", "") for rec in recommendations]
            expected_set = set(scenario.expected_results)
            recommended_set = set(recommended_ids)
            
            if expected_set and recommended_set:
                # True positives, false positives, false negatives
                tp = len(expected_set & recommended_set)
                fp = len(recommended_set - expected_set)
                fn = len(expected_set - recommended_set)
                
                # Calculate precision, recall, F1
                precision = tp / (tp + fp) if (tp + fp) > 0 else 0
                recall = tp / (tp + fn) if (tp + fn) > 0 else 0
                f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                
                metrics["precision"] = precision
                metrics["recall"] = recall
                metrics["f1_score"] = f1
                metrics["true_positives"] = tp
                metrics["false_positives"] = fp
                metrics["false_negatives"] = fn
        
        # Diversity metrics
        if len(recommendations) > 1:
            cuisines = [rec.get("restaurant", {}).get("cuisine", "") for rec in recommendations]
            unique_cuisines = len(set(cuisines))
            metrics["cuisine_diversity"] = unique_cuisines / len(recommendations)
            
            # Rating diversity
            ratings = [rec.get("restaurant", {}).get("rating", 0) for rec in recommendations]
            if ratings:
                metrics["rating_std"] = np.std(ratings)
                metrics["rating_range"] = max(ratings) - min(ratings)
        
        # Coverage metrics
        if recommendations:
            avg_rating = np.mean([rec.get("restaurant", {}).get("rating", 0) for rec in recommendations])
            metrics["avg_rating"] = avg_rating
            
            # Cost coverage
            costs = [rec.get("restaurant", {}).get("estimated_cost", 0) for rec in recommendations if rec.get("restaurant", {}).get("estimated_cost")]
            if costs:
                metrics["cost_range"] = max(costs) - min(costs)
                metrics["avg_cost"] = np.mean(costs)
        
        return metrics
    
    async def run_all_scenarios(self) -> List[EvaluationResult]:
        """Run all evaluation scenarios"""
        print(f"Running {len(self.scenarios)} evaluation scenarios...")
        results = []
        
        for scenario in self.scenarios:
            if scenario.is_active:
                print(f"Executing scenario: {scenario.name}")
                result = await self.execute_scenario(scenario)
                results.append(result)
                
                if result.success:
                    print(f"✅ {scenario.name}: {result.metrics.get('f1_score', 'N/A'):.3f} F1, {result.execution_time_ms:.0f}ms")
                else:
                    print(f"❌ {scenario.name}: {result.error_message}")
        
        self.results = results
        return results
    
    def generate_report(self) -> str:
        """Generate evaluation report"""
        if not self.results:
            return "No evaluation results available"
        
        # Create DataFrame for analysis
        data = []
        for result in self.results:
            row = {
                "scenario_id": result.scenario_id,
                "success": result.success,
                "execution_time_ms": result.execution_time_ms
            }
            row.update(result.metrics)
            data.append(row)
        
        df = pd.DataFrame(data)
        
        # Generate report
        report = []
        report.append("# Offline Evaluation Report")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Total Scenarios: {len(self.results)}")
        report.append(f"Successful: {len([r for r in self.results if r.success])}")
        report.append("")
        
        # Summary statistics
        successful_results = [r for r in self.results if r.success]
        if successful_results:
            report.append("## Summary Statistics")
            report.append(f"Average Response Time: {df['execution_time_ms'].mean():.2f}ms")
            report.append(f"Average F1 Score: {df['f1_score'].mean():.3f}")
            report.append(f"Average Precision: {df['precision'].mean():.3f}")
            report.append(f"Average Recall: {df['recall'].mean():.3f}")
            report.append("")
        
        # Detailed results
        report.append("## Detailed Results")
        for result in self.results:
            report.append(f"### {result.scenario_id}")
            report.append(f"**Success:** {result.success}")
            report.append(f"**Execution Time:** {result.execution_time_ms:.2f}ms")
            
            if result.success:
                for metric, value in result.metrics.items():
                    if isinstance(value, float):
                        report.append(f"**{metric}:** {value:.3f}")
                    else:
                        report.append(f"**{metric}:** {value}")
            else:
                report.append(f"**Error:** {result.error_message}")
            
            report.append("")
        
        return "\n".join(report)
    
    def save_results(self, filename: str = "evaluation_results.json"):
        """Save evaluation results to file"""
        results_data = [result.model_dump() for result in self.results]
        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)
        print(f"Results saved to {filename}")


async def main():
    """Main function for testing"""
    evaluator = OfflineEvaluator()
    evaluator.load_scenarios()
    
    results = await evaluator.run_all_scenarios()
    report = evaluator.generate_report()
    print(report)
    
    evaluator.save_results()


if __name__ == "__main__":
    asyncio.run(main())
