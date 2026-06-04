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


def main(args: Optional[Sequence[str]] = None) -> None:
    """Bootstrap components from container and execute corresponding CLI command."""
    # Wire dependencies and configurations via Bootstrapper
    container = bootstrap()
    logger = logging.getLogger("alarm_clock")

    parsed_args = parse_args(args)

    try:
        # Command routing
        if parsed_args.command == "add":
            use_case = AddAlarmUseCase(container.repository)
            is_recurring = not parsed_args.once
            alarm = use_case.execute(parsed_args.time, is_recurring=is_recurring)
            logger.info(f"Successfully added alarm: {alarm}")
            print(f"Added Alarm {alarm.id} set for {alarm.time.strftime('%H:%M')} (Recurring: {alarm.is_recurring})")

        elif parsed_args.command == "list":
            use_case = ListAlarmsUseCase(container.repository)
            alarms = use_case.execute()
            if not alarms:
                print("No alarms set. Use 'add' command to create one.")
                return

            print("\n=== Current Alarms ===")
            print(f"{'ID':<10} | {'Time':<6} | {'Recurring':<10} | {'Active':<8} | {'Snoozed':<10}")
            print("-" * 55)
            for alarm in alarms:
                snoozed_str = alarm.snoozed_until.strftime("%H:%M") if alarm.snoozed_until else "No"
                recurring_str = "Daily" if alarm.is_recurring else "Once"
                active_str = "Yes" if alarm.is_active else "No"
                print(
                    f"{alarm.id:<10} | {alarm.time.strftime('%H:%M'):<6} | "
                    f"{recurring_str:<10} | {active_str:<8} | {snoozed_str:<10}"
                )
            print()

        elif parsed_args.command == "delete":
            use_case = DeleteAlarmUseCase(container.repository)
            use_case.execute(parsed_args.id)
            logger.info(f"Successfully deleted alarm: {parsed_args.id}")
            print(f"Deleted alarm {parsed_args.id}.")

        elif parsed_args.command == "run":
            # Override configurations with explicit CLI flags if user supplied them
            snooze_min = parsed_args.snooze if parsed_args.snooze != 5 else container.config.default_snooze_minutes
            interval = parsed_args.interval if parsed_args.interval != 2.0 else container.config.check_interval_seconds

            use_case = TriggerAlarmUseCase(
                repository=container.repository,
                notifier=container.notifier,
                snooze_minutes=snooze_min
            )
            
            print("\n" + "=" * 55)
            print("Starting Alarm Clock Daemon...")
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


if __name__ == "__main__":
    main()
