import argparse
from typing import Optional, Sequence


def parse_args(args: Optional[Sequence[str]] = None) -> argparse.Namespace:
    """Parses command-line arguments for the refined Alarm Clock CLI."""
    parser = argparse.ArgumentParser(
        description="Clean Architecture Python CLI Alarm Clock (Highly Refined)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python -m alarm_clock.main add "in 10 minutes" "Standup" --tag work --description "Team sync"
  python -m alarm_clock.main add "tomorrow 7:30am" "Workout" --tag health --timezone Asia/Kolkata
  python -m alarm_clock.main list --tag work
  python -m alarm_clock.main search "Workout"
  python -m alarm_clock.main stats
  python -m alarm_clock.main delete a1b2c3d4
  python -m alarm_clock.main export backup.json
  python -m alarm_clock.main import backup.json
  python -m alarm_clock.main run
        """
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    subparsers.required = True

    # 1. Add command
    add_parser = subparsers.add_parser("add", help="Add a new alarm")
    add_parser.add_argument(
        "time",
        help="Alarm time expression. Can be 24-hr (HH:MM) or natural language (e.g. 'in 10 minutes', 'tomorrow 7am')"
    )
    add_parser.add_argument(
        "title",
        nargs="?",
        default="Alarm",
        help="Title of the alarm (default: 'Alarm')"
    )
    add_parser.add_argument(
        "--description",
        help="Optional detailed alarm description"
    )
    add_parser.add_argument(
        "--once",
        action="store_true",
        help="Make the alarm ring only once (turns inactive after dismissing)"
    )
    add_parser.add_argument(
        "--tag",
        nargs="+",
        default=[],
        help="List of space-separated tags (e.g. --tag work office)"
    )
    add_parser.add_argument(
        "--timezone",
        help="Specific timezone for this alarm (e.g. America/New_York, Asia/Kolkata)"
    )

    # 2. List command
    list_parser = subparsers.add_parser("list", help="List all configured alarms")
    list_parser.add_argument(
        "--tag",
        help="Filter listed alarms by tag"
    )

    # 3. Delete command
    del_parser = subparsers.add_parser("delete", help="Delete an alarm by ID")
    del_parser.add_argument(
        "id",
        help="The short 8-character ID of the alarm to delete"
    )

    # 4. Search command
    search_parser = subparsers.add_parser("search", help="Search alarms by title, description, or tags")
    search_parser.add_argument(
        "query",
        help="Search query text"
    )

    # 5. Stats command
    subparsers.add_parser("stats", help="Show alarm usage and triggering statistics")

    # 6. Export command
    export_parser = subparsers.add_parser("export", help="Export all alarms to a backup JSON file")
    export_parser.add_argument(
        "file_path",
        help="Path to save the exported configuration JSON"
    )

    # 7. Import command
    import_parser = subparsers.add_parser("import", help="Import alarms from a backup JSON file")
    import_parser.add_argument(
        "file_path",
        help="Path to load the backup configuration JSON"
    )

    # 8. Run command
    run_parser = subparsers.add_parser("run", help="Run the background daemon time checker")
    run_parser.add_argument(
        "--interval",
        type=float,
        help="Override config polling interval in seconds"
    )
    run_parser.add_argument(
        "--snooze",
        type=int,
        help="Override config default snooze duration in minutes"
    )

    return parser.parse_args(args)
