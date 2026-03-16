#!/usr/bin/env python3
"""Command-line interface for system status checker."""

import argparse
import sys
from system_checker import SystemChecker


def main():
    parser = argparse.ArgumentParser(description="Check system status with Claude analysis")
    parser.add_argument(
        "-d",
        "--detailed",
        action="store_true",
        help="Request detailed Claude analysis (costs API tokens)",
    )
    parser.add_argument(
        "-a",
        "--api-key",
        help="Claude API key (or use ANTHROPIC_API_KEY env var)",
    )
    parser.add_argument(
        "-j",
        "--json",
        action="store_true",
        help="Output raw JSON instead of formatted report",
    )

    args = parser.parse_args()

    try:
        checker = SystemChecker(api_key=args.api_key)
        result = checker.check_status(detailed=args.detailed)

        if args.json:
            import json

            print(json.dumps(result, indent=2))
        else:
            print("\n📊 System Status Report")
            print("=" * 60)
            print(f"Timestamp: {result['metrics']['timestamp']}")

            print("\n📈 Metrics:")
            print(f"  CPU Usage:     {result['metrics']['cpu']['percent']:>6.1f}%")
            print(
                f"  Memory Usage:  {result['metrics']['memory']['percent']:>6.1f}% "
                f"({result['metrics']['memory']['used_gb']:.1f}/{result['metrics']['memory']['total_gb']:.1f} GB)"
            )
            print(
                f"  Disk Usage:    {result['metrics']['disk']['percent']:>6.1f}% "
                f"({result['metrics']['disk']['used_gb']:.1f}/{result['metrics']['disk']['total_gb']:.1f} GB)"
            )

            if result["threshold_check"]["alerts"]:
                print("\n⚠️  Alerts:")
                for alert in result["threshold_check"]["alerts"]:
                    print(f"  {alert}")

            print("\n🤖 Claude Analysis:")
            print("-" * 60)
            print(result["analysis"])
            print("-" * 60)

            if not result["threshold_check"]["has_alerts"] and not args.detailed:
                print(
                    "\n💡 Tip: Use --detailed to get detailed analysis even when "
                    "system is healthy"
                )

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
