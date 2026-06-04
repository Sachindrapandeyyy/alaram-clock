class AlarmClockException(Exception):
    """Base exception for all alarm clock related errors."""
    pass


class DomainException(AlarmClockException):
    """Base exception for domain-level business rule validation failures."""
    pass


class InvalidAlarmTimeError(DomainException):
    """Raised when an invalid alarm time is supplied or parsing fails."""

    def __init__(self, time_str: str, message: str = "Invalid time format") -> None:
        self.time_str = time_str
        self.message = f"{message}: '{time_str}'. Time must be in 24-hour HH:MM format (00:00 - 23:59)."
        super().__init__(self.message)


class AlarmNotFoundError(DomainException):
    """Raised when an action is performed on an alarm that does not exist."""

    def __init__(self, alarm_id: str) -> None:
        self.alarm_id = alarm_id
        self.message = f"Alarm with ID '{alarm_id}' was not found."
        super().__init__(self.message)


class RepositoryError(AlarmClockException):
    """Base exception for data persistence layer failures."""
    pass


class PersistenceWriteError(RepositoryError):
    """Raised when writing to the persistent JSON store fails."""
    pass
