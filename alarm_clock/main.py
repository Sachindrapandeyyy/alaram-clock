import datetime
import logging
import sys
import time
from typing import Optional, Sequence

from alarm_clock.adapters.cli import parse_args
from alarm_clock.bootstrap import bootstrap
from alarm_clock.domain.exceptions import AlarmClockException
from alarm_clock.use_cases.add_alarm import AddAlarmUseCase
from alarm_clock.use_cases.delete_alarm import DeleteAlarmUseCase
from alarm_clock.use_cases.list_alarms import ListAlarmsUseCase
from alarm_clock.use_cases.trigger_alarm import TriggerAlarmUseCase
from alarm_clock.use_cases.search_alarms import SearchAlarmsUseCase
from alarm_clock.use_cases.get_stats import GetAlarmStatsUseCase
from alarm_clock.use_cases.import_export import ExportAlarmsUseCase, ImportAlarmsUseCase


def main(args: Optional[Sequence[str]] = None) -> None:
    """Bootstrap components from container and execute corresponding CLI command."""
    # Wire dependencies and configurations via Bootstrapper
    container = bootstrap()
    logger = logging.getLogger("alarm_clock")

    parsed_args = parse_args(args)

    try:
        # Command routing
        if parsed_args.command == "add":
            use_case = AddAlarmUseCase(container.repository, default_timezone_str=container.config.timezone)
            alarm = use_case.execute(
                time_str=parsed_args.time,
                title=parsed_args.title,
                description=parsed_args.description,
                is_recurring=not parsed_args.once,
                timezone=parsed_args.timezone,
                tags=parsed_args.tag
            )
            logger.info(f"Successfully added alarm: {alarm}")
            print(f"Added Alarm {alarm.id} set for {alarm.time.strftime('%H:%M')} (Title: '{alarm.title}', Recurring: {alarm.is_recurring})")

        elif parsed_args.command == "list":
            use_case = ListAlarmsUseCase(container.repository)
            alarms = use_case.execute(tag=parsed_args.tag)
            if not alarms:
                if parsed_args.tag:
                    print(f"No alarms set matching tag '{parsed_args.tag}'.")
                else:
                    print("No alarms set. Use 'add' command to create one.")
                return

            header = f"\n=== Current Alarms {'(Filtered by tag: ' + parsed_args.tag + ')' if parsed_args.tag else ''} ==="
            print(header)
            print(f"{'ID':<10} | {'Time':<6} | {'Title':<12} | {'Recurring':<10} | {'Active':<8} | {'Timezone':<15} | {'Tags':<15}")
            print("-" * 90)
            for alarm in alarms:
                recurring_str = "Daily" if alarm.is_recurring else "Once"
                active_str = "Yes" if alarm.is_active else "No"
                tz_str = alarm.timezone or container.config.timezone
                tags_str = ", ".join(alarm.tags) if alarm.tags else "-"
                print(
                    f"{alarm.id:<10} | {alarm.time.strftime('%H:%M'):<6} | {alarm.title[:12]:<12} | "
                    f"{recurring_str:<10} | {active_str:<8} | {tz_str:<15} | {tags_str:<15}"
                )
            print()

        elif parsed_args.command == "delete":
            use_case = DeleteAlarmUseCase(container.repository)
            use_case.execute(parsed_args.id)
            logger.info(f"Successfully deleted alarm: {parsed_args.id}")
            print(f"Deleted alarm {parsed_args.id}.")

        elif parsed_args.command == "search":
            use_case = SearchAlarmsUseCase(container.repository)
            alarms = use_case.execute(parsed_args.query)
            if not alarms:
                print(f"No alarms found matching search query: '{parsed_args.query}'")
                return

            print(f"\n=== Search Results for '{parsed_args.query}' ===")
            print(f"{'ID':<10} | {'Time':<6} | {'Title':<12} | {'Recurring':<10} | {'Active':<8} | {'Timezone':<15} | {'Tags':<15}")
            print("-" * 90)
            for alarm in alarms:
                recurring_str = "Daily" if alarm.is_recurring else "Once"
                active_str = "Yes" if alarm.is_active else "No"
                tz_str = alarm.timezone or container.config.timezone
                tags_str = ", ".join(alarm.tags) if alarm.tags else "-"
                print(
                    f"{alarm.id:<10} | {alarm.time.strftime('%H:%M'):<6} | {alarm.title[:12]:<12} | "
                    f"{recurring_str:<10} | {active_str:<8} | {tz_str:<15} | {tags_str:<15}"
                )
            print()

        elif parsed_args.command == "stats":
            use_case = GetAlarmStatsUseCase(container.repository, default_timezone_str=container.config.timezone)
            # Use localized current datetime
            now = datetime.datetime.now()
            stats = use_case.execute(now)
            
            print("\n=== Alarm Clock Statistics ===")
            print(f"Total alarms:      {stats['total_alarms']}")
            print(f"Recurring alarms:  {stats['recurring_alarms']}")
            print(f"Active alarms:     {stats['active_alarms']}")
            print(f"Triggered today:   {stats['triggered_today']}")
            print(f"Snoozed today:     {stats['snoozed_today']}")
            print()

        elif parsed_args.command == "export":
            use_case = ExportAlarmsUseCase(container.repository)
            use_case.execute(parsed_args.file_path)
            logger.info(f"Successfully exported alarms config to: {parsed_args.file_path}")
            print(f"Successfully exported alarms configuration to '{parsed_args.file_path}'.")

        elif parsed_args.command == "import":
            use_case = ImportAlarmsUseCase(container.repository)
            count = use_case.execute(parsed_args.file_path)
            logger.info(f"Successfully imported {count} alarms from: {parsed_args.file_path}")
            print(f"Successfully imported {count} alarms from '{parsed_args.file_path}'.")

        elif parsed_args.command == "run":
            # Override configurations with explicit CLI flags if user supplied them
            snooze_min = parsed_args.snooze if parsed_args.snooze is not None else container.config.default_snooze_minutes
            interval = parsed_args.interval if parsed_args.interval is not None else container.config.check_interval_seconds

            use_case = TriggerAlarmUseCase(
                repository=container.repository,
                notifier=container.notifier,
                snooze_minutes=snooze_min,
                default_timezone_str=container.config.timezone
            )
            
            print("\n" + "=" * 55)
            print("Starting Alarm Clock Daemon...")
            print(f"Polling Interval: {interval} seconds")
            print(f"Default Snooze:   {snooze_min} minutes")
            print(f"Local Timezone:   {container.config.timezone}")
            print("Press Ctrl+C to exit.")
            print("Monitoring active alarms...")
            print("=" * 55 + "\n")
            logger.info("Alarm Clock Daemon started.")

            try:
                while True:
                    now = datetime.datetime.now()
                    use_case.execute(now)
                    time.sleep(interval)
            except KeyboardInterrupt:
                logger.info("Alarm Clock Daemon stopped by user.")
                print("\nDaemon stopped gracefully. Goodbye!")
                sys.exit(0)

    except AlarmClockException as e:
        logger.error(f"Application exception occurred: {e.message if hasattr(e, 'message') else e}")
        print(f"Error: {e.message if hasattr(e, 'message') else e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        logger.critical(f"Unhandled critical exception: {e}", exc_info=True)
        print(f"Critical Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
