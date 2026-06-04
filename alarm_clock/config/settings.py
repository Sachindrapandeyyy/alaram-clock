import os


class AppConfig:
    """Application-wide configuration loaded dynamically with robust fallbacks."""

    def __init__(self) -> None:
        self.file_path: str = os.getenv("ALARM_FILE_PATH", "alarms.json")
        self.log_file: str = os.getenv("ALARM_LOG_FILE", "alarm_clock.log")
        
        # Safe casting for numeric values
        try:
            self.default_snooze_minutes: int = int(os.getenv("ALARM_SNOOZE_MINUTES", "5"))
        except ValueError:
            self.default_snooze_minutes = 5

        try:
            self.check_interval_seconds: float = float(os.getenv("ALARM_CHECK_INTERVAL_SECONDS", "2.0"))
        except ValueError:
            self.check_interval_seconds = 2.0

    def __repr__(self) -> str:
        return (
            f"AppConfig(file_path={self.file_path}, log_file={self.log_file}, "
            f"default_snooze_minutes={self.default_snooze_minutes}, "
            f"check_interval_seconds={self.check_interval_seconds})"
        )
