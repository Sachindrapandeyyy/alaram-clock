import argparse
from typing import Optional, Sequence


def parse_args(args: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parses command-line arguments for the alarm clock CLI."""
    parser = argparse.ArgumentParser(
        description="Clean Architecture Python CLI Alarm Clock",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python alarm_clock/main.py add --time 08:30
  python alarm_clock/main.py add --time 14:15 --once
  python alarm_clock/main.py list
  python alarm_clock/main.py delete --id a1b2c3d4
  python alarm_clock/main.py run
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    subparsers.required = True

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new alarm")
    add_parser.add_argument(
        "--time",
        required=True,
        help="Alarm time in 24-hour format HH:MM (e.g., 07:30, 18:45)"
    )
    add_parser.add_argument(
        "--once",
        action="store_true",
        help="Make the alarm ring only once (non-recurring, deletes/deactivates after ring)"
    )

    # List command
    subparsers.add_parser("list", help="List all configured alarms")

    # Delete command
    del_parser = subparsers.add_parser("delete", help="Delete an alarm by ID")
    del_parser.add_argument(
        "--id",
        required=True,
        help="The short 8-character ID of the alarm to delete"
    )

    # Run command
    run_parser = subparsers.add_parser("run", help="Run the background daemon loop")
    run_parser.add_argument(
        "--interval",
        type=float,
        default=2.0,
        help="Check interval in seconds (default: 2.0)"
    )
    run_parser.add_argument(
        "--snooze",
        type=int,
        default=5,
        help="Snooze time in minutes (default: 5)"
    )

    return parser.parse_args(args)
