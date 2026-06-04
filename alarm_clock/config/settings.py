import json
import os
import sys


class AppConfig:
    """Application-wide configuration loaded dynamically from JSON config files, environment variables, or defaults."""

    def __init__(self, config_path: str = "config.json") -> None:
        self.file_path: str = os.getenv("ALARM_FILE_PATH", "alarms.json")
        self.log_file: str = os.getenv("ALARM_LOG_FILE", "logs/alarm.log")
        
        # Default config options
        poll_val = 2.0
        snooze_val = 5
        timezone_val = "Asia/Kolkata"

        # Load from config.json if available
        if os.path.exists(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        poll_val = data.get("poll_interval", poll_val)
                        snooze_val = data.get("default_snooze_minutes", snooze_val)
                        timezone_val = data.get("timezone", timezone_val)
            except (json.JSONDecodeError, IOError) as e:
                # Safe print warning to stderr
                sys.stderr.write(f"Warning: Failed to load configuration file '{config_path}'. Using defaults. {e}\n")

        # Resolve hierarchy: Env Var -> JSON value -> absolute default
        try:
            self.check_interval_seconds: float = float(os.getenv("ALARM_CHECK_INTERVAL_SECONDS", poll_val))
        except ValueError:
            self.check_interval_seconds = float(poll_val)

        try:
            self.default_snooze_minutes: int = int(os.getenv("ALARM_SNOOZE_MINUTES", snooze_val))
        except ValueError:
            self.default_snooze_minutes = int(snooze_val)

        self.timezone: str = os.getenv("ALARM_TIMEZONE", timezone_val)

    def __repr__(self) -> str:
        return (
            f"AppConfig(file_path={self.file_path}, log_file={self.log_file}, "
            f"default_snooze_minutes={self.default_snooze_minutes}, "
            f"check_interval_seconds={self.check_interval_seconds}, timezone={self.timezone})"
        )
