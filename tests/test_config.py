import os
from alarm_clock.config.settings import AppConfig


def test_config_defaults() -> None:
    """Verifies that the configuration loads standard defaults when no environment variables are set."""
    # Ensure variables are cleared
    os.environ.pop("ALARM_FILE_PATH", None)
    os.environ.pop("ALARM_LOG_FILE", None)
    os.environ.pop("ALARM_SNOOZE_MINUTES", None)
    os.environ.pop("ALARM_CHECK_INTERVAL_SECONDS", None)

    config = AppConfig(config_path="nonexistent.json")
    assert config.file_path == "alarms.json"
    assert config.log_file == "logs/alarm.log"
    assert config.default_snooze_minutes == 5
    assert config.check_interval_seconds == 2.0


def test_config_environment_overrides() -> None:
    """Verifies that environment variables correctly override configuration defaults."""
    os.environ["ALARM_FILE_PATH"] = "custom_alarms.json"
    os.environ["ALARM_LOG_FILE"] = "custom_log.log"
    os.environ["ALARM_SNOOZE_MINUTES"] = "10"
    os.environ["ALARM_CHECK_INTERVAL_SECONDS"] = "4.5"

    try:
        config = AppConfig(config_path="nonexistent.json")
        assert config.file_path == "custom_alarms.json"
        assert config.log_file == "custom_log.log"
        assert config.default_snooze_minutes == 10
        assert config.check_interval_seconds == 4.5
    finally:
        # Cleanup
        os.environ.pop("ALARM_FILE_PATH", None)
        os.environ.pop("ALARM_LOG_FILE", None)
        os.environ.pop("ALARM_SNOOZE_MINUTES", None)
        os.environ.pop("ALARM_CHECK_INTERVAL_SECONDS", None)
