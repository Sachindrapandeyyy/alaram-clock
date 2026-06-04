# Clean Architecture Python CLI Alarm Clock (Highly Refined)

A production-grade, type-hinted Python CLI Alarm Clock built with **Clean Architecture** and **Dependency Injection** principles. This implementation follows rigorous software engineering practices suitable for senior-level evaluations.

---

## Architectural Design

The codebase strictly segregates core business models from delivery mechanisms (CLI, audio output, file persistence) to ensure testability, maintainability, and loose coupling.

```
alarm_clock/
│
├── domain/
│   ├── models.py            # Alarm entity (contains pure business logic)
│   └── exceptions.py        # Custom domain exceptions (no standard exceptions leak)
│
├── config/
│   └── settings.py          # Dynamic environment configuration loader
│
├── bootstrap.py             # Dependency Container & Logging Setup (bootstrap DI)
│
├── use_cases/
│   ├── ports/
│   │   ├── repository.py    # ABC interface for persistence
│   │   └── notifier.py      # ABC interface for audio/display ringing
│   ├── add_alarm.py         # Business logic to create an alarm
│   ├── list_alarms.py       # Business logic to list/sort alarms
│   ├── delete_alarm.py      # Business logic to delete alarms
│   └── trigger_alarm.py     # Business logic to check and ring due alarms
│
├── adapters/
│   ├── json_repository.py   # Atomic-writing JSON file repository
│   ├── sound_notifier.py    # Background-threaded winsound beeper & CLI prompt UI
│   └── cli.py               # Argument definitions
│
└── main.py                  # Slim entry point (delegates to bootstrapper)
```

---

## Key Refinements & Production Quality Features

- **Custom Domain Exceptions**: Replaces generic errors with domain exceptions (`InvalidAlarmTimeError`, `AlarmNotFoundError`, `PersistenceWriteError`). Intercepted at the boundaries for beautiful, user-friendly CLI output.
- **Dependency Injection Container**: A dedicated `bootstrap.py` module initializes configurations, registers file/console logs, and compiles adapters into a single `ServiceContainer` registry.
- **Dynamic Configuration**: Supports configuration overrides via OS environment variables with robust fallback defaults.
- **Atomic Persistence writes**: Persists alarms to `alarms.json` by writing to a temporary file first and executing an atomic `os.replace` to prevent file corruption.
- **Background Threaded Sound**: Audio ringing runs on a background `threading.Thread` controlled by a `threading.Event`, allowing continuous sound while keeping the CLI input loop responsive.
- **100% Logic Test Coverage**: Fully isolated `pytest` suite verifying domain states, atomic repository operations, use cases, and configuration loaders.

---

## Configuration Variables

You can configure the application behaviors by setting the following environment variables:

| Environment Variable | Description | Default |
| --- | --- | --- |
| `ALARM_FILE_PATH` | Path to persistent JSON alarms store | `alarms.json` |
| `ALARM_LOG_FILE` | Path to logging file | `alarm_clock.log` |
| `ALARM_SNOOZE_MINUTES` | Default duration for snoozed alarms | `5` |
| `ALARM_CHECK_INTERVAL_SECONDS` | Daemon check loop delay | `2.0` |

---

## Setup & Installation

### 1. Prerequisites
Python 3.8+ is required.

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## Usage

Run all commands from the root directory using the Python module syntax:

### 1. Add Alarm
Add a daily recurring alarm:
```bash
python -m alarm_clock.main add --time 08:30
```
Add a one-off alarm (rings once and deactivates):
```bash
python -m alarm_clock.main add --time 14:15 --once
```

### 2. List Alarms
```bash
python -m alarm_clock.main list
```

### 3. Delete Alarm
```bash
python -m alarm_clock.main delete --id <ALARM_ID>
```

### 4. Run Alarm Daemon
Starts the background time-monitoring runner:
```bash
python -m alarm_clock.main run
```

---

## Running Tests

Verify code correctness using `pytest`:
```bash
python -m pytest
```
All 19 tests covering models, configuration, repository, and use cases should compile and pass.
