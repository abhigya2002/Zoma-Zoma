import json
import asyncio
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import plotly.graph_objects as go
import plotly.express as px
from jinja2 import Template

from .models import SystemHealth, Alert
from .runtime_monitoring import runtime_monitor
from .feedback_loop import feedback_collector, continuous_improvement


class MonitoringDashboard:
    """Web dashboard for monitoring and evaluation"""
    
    def __init__(self):
        self.app = FastAPI(title="Monitoring Dashboard", version="1.0.0")
        self._setup_routes()
    
    def _setup_routes(self):
        """Setup dashboard routes"""
        
        @self.app.get("/", response_class=HTMLResponse)
        async def dashboard_home():
            """Main dashboard page"""
            return self._generate_dashboard_html()
        
        @self.app.get("/api/metrics")
        async def get_metrics():
            """Get current metrics"""
            return runtime_monitor.get_current_metrics()
        
        @self.app.get("/api/health")
        async def get_health():
            """Get service health status"""
            health_status = runtime_monitor.get_current_health()
            return {name: health.model_dump() for name, health in health_status.items()}
        
        @self.app.get("/api/alerts")
        async def get_alerts(limit: int = 20):
            """Get recent alerts"""
            alerts = runtime_monitor.get_recent_alerts(limit)
            return [alert.model_dump() for alert in alerts]
        
        @self.app.get("/api/feedback/stats")
        async def get_feedback_stats(days: int = 30):
            """Get feedback statistics"""
            return feedback_collector.get_feedback_stats(days)
        
        @self.app.get("/api/feedback/analysis")
        async def get_feedback_analysis(days: int = 30):
            """Get feedback analysis"""
            return continuous_improvement.analyzer.analyze_feedback_patterns(days)
        
        @self.app.get("/api/feedback/suggestions")
        async def get_improvement_suggestions():
            """Get improvement suggestions"""
            return continuous_improvement.generate_improvement_suggestions()
        
        @self.app.get("/api/charts/response-time")
        async def response_time_chart():
            """Generate response time chart data"""
            metrics = runtime_monitor.get_current_metrics()
            response_data = metrics.get("response_time", {})
            
            if not response_data:
                return {"error": "No response time data available"}
            
            fig = go.Figure()
            fig.add_trace(go.Indicator(
                mode="gauge+number+delta",
                value=response_data.get("avg_response_time_ms", 0),
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Avg Response Time (ms)"},
                delta={'reference': 1000},
                gauge={
                    'axis': {'range': [None, 5000]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 1000], 'color': "lightgray"},
                        {'range': [1000, 3000], 'color': "gray"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 3000
                    }
                }
            ))
            
            return json.loads(fig.to_json())
        
        @self.app.get("/api/charts/feedback-distribution")
        async def feedback_distribution_chart():
            """Generate feedback distribution chart"""
            stats = feedback_collector.get_feedback_stats()
            overall_stats = stats.get("overall_stats", [])
            
            if not overall_stats:
                return {"error": "No feedback data available"}
            
            df = pd.DataFrame(overall_stats)
            
            fig = px.pie(
                df, 
                values='count', 
                names='feedback_type',
                title="Feedback Distribution"
            )
            
            return json.loads(fig.to_json())
        
        @self.app.get("/api/charts/system-metrics")
        async def system_metrics_chart():
            """Generate system metrics chart"""
            metrics = runtime_monitor.get_current_metrics()
            system_data = metrics.get("system_metrics", {})
            
            if not system_data:
                return {"error": "No system metrics available"}
            
            fig = go.Figure()
            
            # CPU gauge
            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=system_data.get("cpu_percent", 0),
                domain={'x': [0, 0.5], 'y': [0, 1]},
                title={'text': "CPU %"},
                gauge={'axis': {'range': [None, 100]}}
            ))
            
            # Memory gauge
            fig.add_trace(go.Indicator(
                mode="gauge+number",
                value=system_data.get("memory_percent", 0),
                domain={'x': [0.5, 1], 'y': [0, 1]},
                title={'text': "Memory %"},
                gauge={'axis': {'range': [None, 100]}}
            ))
            
            return json.loads(fig.to_json())
    
    def _generate_dashboard_html(self) -> str:
        """Generate dashboard HTML"""
        template_str = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Restaurant Recommendation System - Monitoring Dashboard</title>
            <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
            <script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
                .header { text-align: center; margin-bottom: 30px; }
                .dashboard-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(400px, 1fr)); gap: 20px; }
                .card { background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                .card h3 { margin-top: 0; color: #333; }
                .metric { display: flex; justify-content: space-between; margin: 10px 0; }
                .metric-label { font-weight: bold; }
                .metric-value { color: #007bff; }
                .status-healthy { color: #28a745; }
                .status-degraded { color: #ffc107; }
                .status-unhealthy { color: #dc3545; }
                .alert { padding: 10px; margin: 10px 0; border-radius: 5px; }
                .alert-critical { background-color: #f8d7da; border: 1px solid #f5c6cb; }
                .alert-error { background-color: #f8d7da; border: 1px solid #f5c6cb; }
                .alert-warning { background-color: #fff3cd; border: 1px solid #ffeaa7; }
                .suggestion { background-color: #d1ecf1; border: 1px solid #bee5eb; padding: 10px; margin: 10px 0; border-radius: 5px; }
                .refresh-btn { background-color: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
                .refresh-btn:hover { background-color: #0056b3; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🍽️ Restaurant Recommendation System</h1>
                <h2>Monitoring Dashboard</h2>
                <button class="refresh-btn" onclick="refreshDashboard()">🔄 Refresh</button>
            </div>
            
            <div class="dashboard-grid">
                <!-- System Health Card -->
                <div class="card">
                    <h3>🏥 System Health</h3>
                    <div id="health-status"></div>
                </div>
                
                <!-- Performance Metrics Card -->
                <div class="card">
                    <h3>📊 Performance Metrics</h3>
                    <div id="performance-metrics"></div>
                    <div id="response-time-chart"></div>
                </div>
                
                <!-- System Resources Card -->
                <div class="card">
                    <h3>💻 System Resources</h3>
                    <div id="system-metrics"></div>
                    <div id="system-chart"></div>
                </div>
                
                <!-- Alerts Card -->
                <div class="card">
                    <h3>🚨 Recent Alerts</h3>
                    <div id="alerts"></div>
                </div>
                
                <!-- Feedback Stats Card -->
                <div class="card">
                    <h3>💬 Feedback Statistics</h3>
                    <div id="feedback-stats"></div>
                    <div id="feedback-chart"></div>
                </div>
                
                <!-- Improvement Suggestions Card -->
                <div class="card">
                    <h3>🔧 Improvement Suggestions</h3>
                    <div id="suggestions"></div>
                </div>
            </div>
            
            <script>
                function refreshDashboard() {
                    loadHealthStatus();
                    loadPerformanceMetrics();
                    loadSystemMetrics();
                    loadAlerts();
                    loadFeedbackStats();
                    loadSuggestions();
                }
                
                async function loadHealthStatus() {
                    try {
                        const response = await fetch('/api/health');
                        const health = await response.json();
                        
                        let html = '';
                        for (const [service, status] of Object.entries(health)) {
                            const statusClass = status.status === 'healthy' ? 'status-healthy' : 
                                              status.status === 'degraded' ? 'status-degraded' : 'status-unhealthy';
                            html += `
                                <div class="metric">
                                    <span class="metric-label">${service}</span>
                                    <span class="metric-value ${statusClass}">${status.status}</span>
                                </div>
                            `;
                        }
                        document.getElementById('health-status').innerHTML = html;
                    } catch (error) {
                        document.getElementById('health-status').innerHTML = '<div class="status-unhealthy">Error loading health status</div>';
                    }
                }
                
                async function loadPerformanceMetrics() {
                    try {
                        const response = await fetch('/api/metrics');
                        const metrics = await response.json();
                        const perf = metrics.response_time || {};
                        
                        let html = '';
                        if (perf.avg_response_time_ms) {
                            html += `
                                <div class="metric">
                                    <span class="metric-label">Avg Response Time</span>
                                    <span class="metric-value">${perf.avg_response_time_ms.toFixed(2)}ms</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Total Requests</span>
                                    <span class="metric-value">${perf.total_requests || 0}</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Error Rate</span>
                                    <span class="metric-value">${((perf.error_rate || 0) * 100).toFixed(2)}%</span>
                                </div>
                            `;
                        }
                        document.getElementById('performance-metrics').innerHTML = html;
                        
                        // Load response time chart
                        loadChart('/api/charts/response-time', 'response-time-chart');
                    } catch (error) {
                        document.getElementById('performance-metrics').innerHTML = '<div class="status-unhealthy">Error loading metrics</div>';
                    }
                }
                
                async function loadSystemMetrics() {
                    try {
                        const response = await fetch('/api/metrics');
                        const metrics = await response.json();
                        const sys = metrics.system_metrics || {};
                        
                        let html = '';
                        if (sys.cpu_percent !== undefined) {
                            html += `
                                <div class="metric">
                                    <span class="metric-label">CPU Usage</span>
                                    <span class="metric-value">${sys.cpu_percent.toFixed(1)}%</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Memory Usage</span>
                                    <span class="metric-value">${sys.memory_percent.toFixed(1)}%</span>
                                </div>
                                <div class="metric">
                                    <span class="metric-label">Disk Usage</span>
                                    <span class="metric-value">${sys.disk_usage_percent.toFixed(1)}%</span>
                                </div>
                            `;
                        }
                        document.getElementById('system-metrics').innerHTML = html;
                        
                        // Load system chart
                        loadChart('/api/charts/system-metrics', 'system-chart');
                    } catch (error) {
                        document.getElementById('system-metrics').innerHTML = '<div class="status-unhealthy">Error loading system metrics</div>';
                    }
                }
                
                async function loadAlerts() {
                    try {
                        const response = await fetch('/api/alerts');
                        const alerts = await response.json();
                        
                        let html = '';
                        if (alerts.length === 0) {
                            html = '<div class="status-healthy">No recent alerts</div>';
                        } else {
                            alerts.forEach(alert => {
                                const alertClass = alert.severity === 'critical' ? 'alert-critical' :
                                                 alert.severity === 'error' ? 'alert-error' : 'alert-warning';
                                html += `
                                    <div class="alert ${alertClass}">
                                        <strong>${alert.title}</strong><br>
                                        ${alert.message}<br>
                                        <small>${new Date(alert.timestamp).toLocaleString()}</small>
                                    </div>
                                `;
                            });
                        }
                        document.getElementById('alerts').innerHTML = html;
                    } catch (error) {
                        document.getElementById('alerts').innerHTML = '<div class="status-unhealthy">Error loading alerts</div>';
                    }
                }
                
                async function loadFeedbackStats() {
                    try {
                        const response = await fetch('/api/feedback/stats');
                        const stats = await response.json();
                        
                        let html = '';
                        if (stats.overall_stats && stats.overall_stats.length > 0) {
                            stats.overall_stats.forEach(stat => {
                                html += `
                                    <div class="metric">
                                        <span class="metric-label">${stat.feedback_type}</span>
                                        <span class="metric-value">${stat.count}</span>
                                    </div>
                                `;
                            });
                        } else {
                            html = '<div>No feedback data available</div>';
                        }
                        document.getElementById('feedback-stats').innerHTML = html;
                        
                        // Load feedback chart
                        loadChart('/api/charts/feedback-distribution', 'feedback-chart');
                    } catch (error) {
                        document.getElementById('feedback-stats').innerHTML = '<div class="status-unhealthy">Error loading feedback stats</div>';
                    }
                }
                
                async function loadSuggestions() {
                    try {
                        const response = await fetch('/api/feedback/suggestions');
                        const suggestions = await response.json();
                        
                        let html = '';
                        if (suggestions.length === 0) {
                            html = '<div class="status-healthy">No improvement suggestions at this time</div>';
                        } else {
                            suggestions.forEach(suggestion => {
                                html += `
                                    <div class="suggestion">
                                        <strong>${suggestion.category.toUpperCase()} (${suggestion.priority})</strong><br>
                                        ${suggestion.suggestion}<br>
                                        <small>${suggestion.metric}</small>
                                    </div>
                                `;
                            });
                        }
                        document.getElementById('suggestions').innerHTML = html;
                    } catch (error) {
                        document.getElementById('suggestions').innerHTML = '<div class="status-unhealthy">Error loading suggestions</div>';
                    }
                }
                
                async function loadChart(url, elementId) {
                    try {
                        const response = await fetch(url);
                        const chartData = await response.json();
                        if (!chartData.error) {
                            Plotly.newPlot(elementId, chartData.data, chartData.layout, {responsive: true});
                        }
                    } catch (error) {
                        console.error('Error loading chart:', error);
                    }
                }
                
                // Initial load
                refreshDashboard();
                
                // Auto-refresh every 30 seconds
                setInterval(refreshDashboard, 30000);
            </script>
        </body>
        </html>
        """
        
        return template_str


# Create dashboard instance
dashboard = MonitoringDashboard()
app = dashboard.app
