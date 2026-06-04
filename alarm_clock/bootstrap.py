import logging
import os
import sys
from alarm_clock.adapters.json_repository import JsonAlarmRepository
from alarm_clock.adapters.sound_notifier import SoundAlarmNotifier
from alarm_clock.config.settings import AppConfig


class ServiceContainer:
    """Dependency Injection container acting as a central Service Registry."""

    def __init__(self, config: AppConfig) -> None:
        self.config: AppConfig = config
        # Instantiating concrete adapters injected with config properties
        self.repository = JsonAlarmRepository(file_path=config.file_path)
        self.notifier = SoundAlarmNotifier()


def bootstrap() -> ServiceContainer:
    """
    Bootstraps the application configuration and global logging setups,
    wiring and compiling the Dependency Container.
    """
    config = AppConfig()

    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    # Configure logging if handlers are not already set up
    if not logger.handlers:
        # 1. File Handler
        try:
            # Ensure log directory exists
            log_dir = os.path.dirname(os.path.abspath(config.log_file))
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)
            
            file_handler = logging.FileHandler(config.log_file, encoding="utf-8")
            file_handler.setFormatter(
                logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
            )
            file_handler.setLevel(logging.INFO)
            logger.addHandler(file_handler)
        except IOError as e:
            # Fallback output in case of permissions errors writing log file
            print(f"Warning: Could not initialize log file '{config.log_file}'. Details: {e}", file=sys.stderr)

        # 2. Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(
            logging.Formatter("[%(asctime)s] %(message)s", datefmt="%H:%M:%S")
        )
        console_handler.setLevel(logging.INFO)
        logger.addHandler(console_handler)

    return ServiceContainer(config)
