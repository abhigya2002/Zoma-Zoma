import time
import psutil
import threading
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from collections import defaultdict, deque
from dataclasses import dataclass
import requests
import json

from .models import PerformanceMetric, LLMMetric, SystemHealth, Alert


@dataclass
class MetricCollector:
    """Base class for metric collection"""
    name: str
    collection_interval: float = 60.0  # seconds
    
    def collect(self) -> Dict:
        raise NotImplementedError


class ResponseTimeCollector(MetricCollector):
    """Collects API response time metrics"""
    
    def __init__(self):
        super().__init__("response_time")
        self.response_times = deque(maxlen=1000)
        self.status_codes = defaultdict(int)
        self.request_count = 0
    
    def record_request(self, endpoint: str, response_time_ms: float, status_code: int):
        """Record a request metric"""
        self.response_times.append(response_time_ms)
        self.status_codes[status_code] += 1
        self.request_count += 1
    
    def collect(self) -> Dict:
        if not self.response_times:
            return {}
        
        return {
            "avg_response_time_ms": sum(self.response_times) / len(self.response_times),
            "min_response_time_ms": min(self.response_times),
            "max_response_time_ms": max(self.response_times),
            "p95_response_time_ms": sorted(self.response_times)[int(len(self.response_times) * 0.95)],
            "p99_response_time_ms": sorted(self.response_times)[int(len(self.response_times) * 0.99)],
            "total_requests": self.request_count,
            "error_rate": sum(self.status_codes.get(code, 0) for code in [400, 500, 502, 503]) / self.request_count,
            "status_codes": dict(self.status_codes)
        }


class SystemMetricsCollector(MetricCollector):
    """Collects system-level metrics"""
    
    def __init__(self):
        super().__init__("system_metrics", collection_interval=30.0)
    
    def collect(self) -> Dict:
        return {
            "cpu_percent": psutil.cpu_percent(interval=1),
            "memory_percent": psutil.virtual_memory().percent,
            "memory_available_gb": psutil.virtual_memory().available / (1024**3),
            "disk_usage_percent": psutil.disk_usage('/').percent,
            "load_average": psutil.getloadavg()[0] if hasattr(psutil, 'getloadavg') else 0,
            "process_count": len(psutil.pids())
        }


class LLMetricsCollector(MetricCollector):
    """Collects LLM-specific metrics"""
    
    def __init__(self):
        super().__init__("llm_metrics")
        self.token_usage = defaultdict(int)
        self.llm_response_times = deque(maxlen=500)
        self.model_requests = defaultdict(int)
    
    def record_llm_call(self, model_name: str, prompt_tokens: int, completion_tokens: int, response_time_ms: float):
        """Record an LLM call"""
        total_tokens = prompt_tokens + completion_tokens
        self.token_usage['prompt_tokens'] += prompt_tokens
        self.token_usage['completion_tokens'] += completion_tokens
        self.token_usage['total_tokens'] += total_tokens
        self.llm_response_times.append(response_time_ms)
        self.model_requests[model_name] += 1
    
    def collect(self) -> Dict:
        if not self.llm_response_times:
            return {"token_usage": dict(self.token_usage), "model_requests": dict(self.model_requests)}
        
        return {
            "token_usage": dict(self.token_usage),
            "avg_llm_response_time_ms": sum(self.llm_response_times) / len(self.llm_response_times),
            "model_requests": dict(self.model_requests),
            "total_llm_calls": len(self.llm_response_times)
        }


class HealthChecker:
    """Monitors health of external services"""
    
    def __init__(self):
        self.services = {
            "phase3": "http://localhost:8001/health",
            "phase4": "http://localhost:8002/health", 
            "phase5": "http://localhost:8003/health"
        }
        self.health_status = {}
    
    async def check_service_health(self, service_name: str, url: str) -> SystemHealth:
        """Check health of a specific service"""
        start_time = time.time()
        
        try:
            response = requests.get(url, timeout=5)
            response_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                status = "healthy"
            elif response.status_code < 500:
                status = "degraded"
            else:
                status = "unhealthy"
                
            return SystemHealth(
                service_name=service_name,
                status=status,
                response_time_ms=response_time,
                details={"status_code": response.status_code}
            )
            
        except Exception as e:
            return SystemHealth(
                service_name=service_name,
                status="unhealthy",
                response_time_ms=None,
                details={"error": str(e)}
            )
    
    async def check_all_services(self) -> Dict[str, SystemHealth]:
        """Check health of all services"""
        import asyncio
        
        tasks = []
        for service_name, url in self.services.items():
            task = self.check_service_health(service_name, url)
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        for i, result in enumerate(results):
            service_name = list(self.services.keys())[i]
            if isinstance(result, Exception):
                self.health_status[service_name] = SystemHealth(
                    service_name=service_name,
                    status="unhealthy",
                    details={"error": str(result)}
                )
            else:
                self.health_status[service_name] = result
        
        return self.health_status


class AlertManager:
    """Manages system alerts based on metrics"""
    
    def __init__(self):
        self.alerts = []
        self.alert_rules = {
            "high_response_time": {"threshold": 5000, "severity": "warning"},
            "high_error_rate": {"threshold": 0.1, "severity": "error"},
            "high_cpu_usage": {"threshold": 80, "severity": "warning"},
            "high_memory_usage": {"threshold": 85, "severity": "error"},
            "service_unhealthy": {"threshold": 0, "severity": "critical"}
        }
    
    def check_alerts(self, metrics: Dict, health_status: Dict[str, SystemHealth]) -> List[Alert]:
        """Check for alert conditions"""
        new_alerts = []
        
        # Check response time alerts
        if "avg_response_time_ms" in metrics:
            avg_rt = metrics["avg_response_time_ms"]
            if avg_rt > self.alert_rules["high_response_time"]["threshold"]:
                alert = Alert(
                    alert_id=f"rt_alert_{int(time.time())}",
                    severity=self.alert_rules["high_response_time"]["severity"],
                    title="High Response Time",
                    message=f"Average response time is {avg_rt:.2f}ms",
                    service="api"
                )
                new_alerts.append(alert)
        
        # Check error rate alerts
        if "error_rate" in metrics:
            error_rate = metrics["error_rate"]
            if error_rate > self.alert_rules["high_error_rate"]["threshold"]:
                alert = Alert(
                    alert_id=f"error_alert_{int(time.time())}",
                    severity=self.alert_rules["high_error_rate"]["severity"],
                    title="High Error Rate",
                    message=f"Error rate is {(error_rate * 100):.1f}%",
                    service="api"
                )
                new_alerts.append(alert)
        
        # Check system resource alerts
        if "cpu_percent" in metrics:
            cpu = metrics["cpu_percent"]
            if cpu > self.alert_rules["high_cpu_usage"]["threshold"]:
                alert = Alert(
                    alert_id=f"cpu_alert_{int(time.time())}",
                    severity=self.alert_rules["high_cpu_usage"]["severity"],
                    title="High CPU Usage",
                    message=f"CPU usage is {cpu:.1f}%",
                    service="system"
                )
                new_alerts.append(alert)
        
        if "memory_percent" in metrics:
            memory = metrics["memory_percent"]
            if memory > self.alert_rules["high_memory_usage"]["threshold"]:
                alert = Alert(
                    alert_id=f"mem_alert_{int(time.time())}",
                    severity=self.alert_rules["high_memory_usage"]["severity"],
                    title="High Memory Usage",
                    message=f"Memory usage is {memory:.1f}%",
                    service="system"
                )
                new_alerts.append(alert)
        
        # Check service health alerts
        for service_name, health in health_status.items():
            if health.status == "unhealthy":
                alert = Alert(
                    alert_id=f"health_alert_{service_name}_{int(time.time())}",
                    severity=self.alert_rules["service_unhealthy"]["severity"],
                    title=f"Service Unhealthy: {service_name}",
                    message=f"Service {service_name} is {health.status}",
                    service=service_name
                )
                new_alerts.append(alert)
        
        self.alerts.extend(new_alerts)
        return new_alerts


class RuntimeMonitor:
    """Main runtime monitoring system"""
    
    def __init__(self):
        self.collectors = [
            ResponseTimeCollector(),
            SystemMetricsCollector(),
            LLMetricsCollector()
        ]
        self.health_checker = HealthChecker()
        self.alert_manager = AlertManager()
        self.is_running = False
        self.monitoring_thread = None
        
        # Metrics storage
        self.metrics_history = deque(maxlen=1000)
        self.health_history = deque(maxlen=100)
    
    def record_api_request(self, endpoint: str, response_time_ms: float, status_code: int):
        """Record an API request metric"""
        for collector in self.collectors:
            if isinstance(collector, ResponseTimeCollector):
                collector.record_request(endpoint, response_time_ms, status_code)
    
    def record_llm_call(self, model_name: str, prompt_tokens: int, completion_tokens: int, response_time_ms: float):
        """Record an LLM call metric"""
        for collector in self.collectors:
            if isinstance(collector, LLMetricsCollector):
                collector.record_llm_call(model_name, prompt_tokens, completion_tokens, response_time_ms)
    
    def collect_all_metrics(self) -> Dict:
        """Collect metrics from all collectors"""
        all_metrics = {}
        for collector in self.collectors:
            metrics = collector.collect()
            all_metrics[collector.name] = metrics
        
        return all_metrics
    
    async def start_monitoring(self):
        """Start the monitoring loop"""
        self.is_running = True
        
        def monitoring_loop():
            while self.is_running:
                try:
                    # Collect metrics
                    metrics = self.collect_all_metrics()
                    metrics["timestamp"] = datetime.now()
                    self.metrics_history.append(metrics)
                    
                    # Check service health
                    import asyncio
                    health_status = asyncio.run(self.health_checker.check_all_services())
                    self.health_history.append({
                        "timestamp": datetime.now(),
                        "status": health_status
                    })
                    
                    # Check for alerts
                    alerts = self.alert_manager.check_alerts(
                        metrics.get("response_time", {}),
                        health_status
                    )
                    
                    if alerts:
                        print(f"🚨 {len(alerts)} new alerts generated")
                        for alert in alerts:
                            print(f"  {alert.severity.upper()}: {alert.title} - {alert.message}")
                    
                    time.sleep(60)  # Collect every minute
                    
                except Exception as e:
                    print(f"Monitoring error: {e}")
                    time.sleep(60)
        
        self.monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        print("📊 Runtime monitoring started")
    
    def stop_monitoring(self):
        """Stop the monitoring loop"""
        self.is_running = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        print("📊 Runtime monitoring stopped")
    
    def get_current_metrics(self) -> Dict:
        """Get current metrics snapshot"""
        return self.collect_all_metrics()
    
    def get_current_health(self) -> Dict[str, SystemHealth]:
        """Get current health status"""
        import asyncio
        return asyncio.run(self.health_checker.check_all_services())
    
    def get_recent_alerts(self, limit: int = 10) -> List[Alert]:
        """Get recent alerts"""
        return self.alert_manager[-limit:] if len(self.alert_manager.alerts) >= limit else self.alert_manager.alerts


# Global monitor instance
runtime_monitor = RuntimeMonitor()
