"""System status checker with Claude API for intelligent analysis."""

import json
import os
import psutil
from datetime import datetime
from typing import Optional
from anthropic import Anthropic


class SystemChecker:
    """Collect local system metrics and use Claude API for smart analysis."""

    def __init__(self, api_key: Optional[str] = None):
        """Initialize the system checker.

        Args:
            api_key: Claude API key. Defaults to ANTHROPIC_API_KEY env var.
        """
        self.client = Anthropic(api_key=api_key or os.getenv("ANTHROPIC_API_KEY"))
        self.model = "claude-opus-4-6"

    def collect_metrics(self) -> dict:
        """Collect current system metrics locally (free, no API calls)."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        cpu_count = psutil.cpu_count()

        # Get top processes by memory usage
        processes = sorted(
            psutil.process_iter(["pid", "name", "memory_percent"]),
            key=lambda p: p.info.get("memory_percent") or 0,
            reverse=True,
        )
        top_processes = [
            {
                "pid": p.info["pid"],
                "name": p.info["name"],
                "memory_percent": round(p.info.get("memory_percent") or 0, 2),
            }
            for p in processes[:5]
        ]

        metrics = {
            "timestamp": datetime.now().isoformat(),
            "cpu": {
                "percent": cpu_percent,
                "count": cpu_count,
            },
            "memory": {
                "percent": memory.percent,
                "used_gb": round(memory.used / (1024 ** 3), 2),
                "total_gb": round(memory.total / (1024 ** 3), 2),
                "available_gb": round(memory.available / (1024 ** 3), 2),
            },
            "disk": {
                "percent": disk.percent,
                "used_gb": round(disk.used / (1024 ** 3), 2),
                "total_gb": round(disk.total / (1024 ** 3), 2),
                "free_gb": round(disk.free / (1024 ** 3), 2),
            },
            "top_processes": top_processes,
        }

        return metrics

    def check_thresholds(self, metrics: dict) -> dict:
        """Check if any metrics exceed alert thresholds.

        Returns:
            Dictionary with threshold status and alerts.
        """
        alerts = []

        if metrics["cpu"]["percent"] > 80:
            alerts.append(f"⚠️  High CPU usage: {metrics['cpu']['percent']}%")

        if metrics["memory"]["percent"] > 80:
            alerts.append(f"⚠️  High memory usage: {metrics['memory']['percent']}%")

        if metrics["disk"]["percent"] > 85:
            alerts.append(f"⚠️  Disk almost full: {metrics['disk']['percent']}%")

        return {"has_alerts": len(alerts) > 0, "alerts": alerts}

    def analyze_with_claude(
        self, metrics: dict, threshold_check: dict, detailed: bool = False
    ) -> str:
        """Use Claude API to analyze metrics intelligently.

        Only calls Claude when:
        - There are alerts (thresholds exceeded), OR
        - User explicitly requests detailed analysis

        Args:
            metrics: System metrics from collect_metrics()
            threshold_check: Alert status from check_thresholds()
            detailed: Force detailed analysis even without alerts

        Returns:
            Claude's analysis text.
        """
        # Skip Claude call if no alerts and not detailed
        if not threshold_check["has_alerts"] and not detailed:
            return "✅ System healthy - no analysis needed"

        metrics_str = json.dumps(metrics, indent=2)

        prompt = f"""Analyze these system metrics and provide:
1. Health assessment (healthy/warning/critical)
2. Key insights
3. Top 3 recommendations if needed

Metrics:
{metrics_str}

Be concise, actionable, and focus on what matters most."""

        message = self.client.messages.create(
            model=self.model,
            max_tokens=500,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text

    def check_status(self, detailed: bool = False) -> dict:
        """Run a complete system check.

        Args:
            detailed: Request detailed Claude analysis even if no alerts.

        Returns:
            Dictionary with metrics, alerts, and analysis.
        """
        metrics = self.collect_metrics()
        threshold_check = self.check_thresholds(metrics)

        analysis = self.analyze_with_claude(metrics, threshold_check, detailed)

        return {
            "metrics": metrics,
            "threshold_check": threshold_check,
            "analysis": analysis,
        }


if __name__ == "__main__":
    checker = SystemChecker()
    result = checker.check_status()

    print("\n📊 System Status Report")
    print("=" * 50)
    print(f"Timestamp: {result['metrics']['timestamp']}")
    print("\nMetrics Summary:")
    print(f"  CPU:    {result['metrics']['cpu']['percent']}%")
    print(f"  Memory: {result['metrics']['memory']['percent']}%")
    print(f"  Disk:   {result['metrics']['disk']['percent']}%")

    if result["threshold_check"]["alerts"]:
        print("\n⚠️  Alerts:")
        for alert in result["threshold_check"]["alerts"]:
            print(f"  {alert}")

    print("\n📋 Analysis:")
    print(result["analysis"])
