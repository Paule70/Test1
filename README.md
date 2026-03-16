# System Status Checker

Smart system monitoring tool that combines local metrics with Claude API analysis.

## Features

- **Local System Metrics** (no API cost)
  - CPU usage
  - Memory usage
  - Disk usage
  - Top processes

- **Smart Claude Analysis**
  - Only calls Claude API when:
    - Alert thresholds are exceeded, OR
    - You request detailed analysis with `--detailed`
  - Reduces token consumption & costs
  - Health assessment & actionable recommendations

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-api-key"
```

## Usage

**Quick check** (local metrics only, no API cost):
```bash
python main.py
```

**With analysis** (calls Claude if alerts detected):
```bash
# Auto-runs if CPU >80%, memory >80%, or disk >85%
python main.py
```

**Force detailed analysis**:
```bash
python main.py --detailed
```

**JSON output** (for scripting):
```bash
python main.py --json
```

**Custom API key**:
```bash
python main.py --api-key "sk-..."
```

## Alert Thresholds

- CPU: >80%
- Memory: >80%
- Disk: >85%

Claude analysis is triggered automatically when any threshold is exceeded.

## Example Output

```
📊 System Status Report
============================================================
Timestamp: 2026-03-16T16:20:45.123456

📈 Metrics:
  CPU Usage:      45.2%
  Memory Usage:   62.3% (8.5/13.6 GB)
  Disk Usage:     58.1% (120.3/207.0 GB)

🤖 Claude Analysis:
────────────────────────────────────────────────────────
Your system is running smoothly with moderate resource usage.
Memory is the most used resource at 62%, which is healthy...
────────────────────────────────────────────────────────
```

## Architecture

- `system_checker.py` - Core logic (metrics collection, thresholds, Claude integration)
- `main.py` - CLI interface
- `requirements.txt` - Python dependencies