# Refined Clean Architecture Python CLI Alarm Clock

A production-grade, fully typed CLI Alarm Clock built in Python adhering strictly to **Clean Architecture** (Uncle Bob) design principles. This project incorporates advanced senior-level patterns, including natural language time parsing, atomic database persistence, timezone standardizations, background threads for audio, dynamic configuration loading, stats lookups, tagging, metadata searching, and backup utilities.

---

## 🏗️ Architectural Design

The codebase strictly segregates core business models from delivery mechanisms (CLI, audio output, file persistence) to ensure testability, maintainability, and loose coupling.

```
alarm_clock/
│
├── domain/
│   ├── models.py            # Alarm entity (encapsulates pure time rules)
│   └── exceptions.py        # Custom domain exceptions (no system errors leak)
│
├── config/
│   └── settings.py          # Configuration loader (config.json -> env -> fallback)
│
├── bootstrap.py             # Dependency injection container & logging setup
│
├── use_cases/
│   ├── ports/
│   │   ├── repository.py    # ABC persistence contract
│   │   └── notifier.py      # ABC ringing notifier contract
│   ├── add_alarm.py         # Business logic to create an alarm using dateparser
│   ├── list_alarms.py       # Business logic to list alarms (supports tag filtering)
│   ├── delete_alarm.py      # Business logic to delete alarms
│   ├── search_alarms.py     # Search matching query in ID/title/tags/desc
│   ├── get_stats.py         # Usage statistics collector
│   ├── import_export.py     # Backup export and restored imports interactors
│   └── trigger_alarm.py     # Localized trigger checker loop
│
├── adapters/
│   ├── json_repository.py   # Atomic-writing repository persistence
│   ├── sound_notifier.py    # Threaded sound plays & interactive input loop
│   └── cli.py               # Argument definitions
│
└── main.py                  # Entry point (delegates to bootstrapper)
```

---

## 🚀 Key Features

### Tier 1: High Signal Features
*   **Natural Language Time Parsing:** Parsed using `dateparser` localized to the target timezone. Accepts relative offsets (`"in 10 minutes"`), weekday dates (`"next monday 8am"`), calendar datetimes (`"tomorrow 7:30am"`), and 24-hr values (`"08:30"`). Resolves relative offsets to one-off alarms automatically.
*   **Background Alarm Runner:** Foregrounds checking ticks (`run`), rings using standard Windows beeps on a background thread (`threading.Thread`), and displays full alarm parameters (ID, Title, Description, Time, Timezone) without blocking console inputs.
*   **Comprehensive Testing:** Standardized `pytest` suite verification covering edge case rollover math, timezone offsets, persistence operations, and configuration fallbacks.

### Tier 2: Strong Additions
*   **JSON Backups:** Export (`export backup.json`) or restored imports (`import backup.json`) file configurations safely.
*   **Audit Logger:** Operation lifecycle tracks (create, trigger, snooze, dismiss, delete) recorded inside [logs/alarm.log](file:///C:/Users/Sachi/Desktop/alarm-clock/logs/alarm.log).
*   **Dynamically Configured:** Automatically resolves preferences from [config.json](file:///C:/Users/Sachi/Desktop/alarm-clock/config.json) (polling rates, default snooze times, local timezones) with env-var fallbacks.

### Tier 3: "Wow" Features
*   **Time Zone Support:** Restricts ring evaluation by standardizing datetimes to their target timezone (utilizes `zoneinfo`).
*   **Alarm Tags:** Associate multiple category tags (`--tag`) on creation and filter lists accordingly (`list --tag`).
*   **Contextual Search:** Filter alarms matching text strings across ID, title, description, or tags (`search`).
*   **Usage Statistics:** Check totals, recurring, triggered-today, and active alarms counts (`stats`).

---

## 📂 Configuration Setup (`config.json`)

The application configures parameters via `config.json` in the root workspace directory:
```json
{
  "poll_interval": 5,
  "default_snooze_minutes": 10,
  "timezone": "Asia/Kolkata"
}
```

---

## 🚀 Quick Start: Step-by-Step walkthrough

Follow this guide to get the Alarm Clock application running and verify its capabilities:

### Step 1: Setup virtual environment
```bash
python -m venv venv
venv\Scripts\activate       # On Windows
source venv/bin/activate    # On macOS/Linux
pip install -r requirements.txt
```

### Step 2: Add Alarms (Natural Language & Standard)
Create a daily recurring alarm:
```bash
python -m alarm_clock.main add "08:30" "Morning Standup" --tag work --description "Sync with team"
```
Create a relative one-off alarm (which defaults to running once):
```bash
python -m alarm_clock.main add "in 5 minutes" "Coffee Break" --tag personal --timezone Asia/Kolkata
```

### Step 3: List & Filter Alarms
List all configured alarms:
```bash
python -m alarm_clock.main list
```
Filter alarms list using category tags:
```bash
python -m alarm_clock.main list --tag work
```

### Step 4: Search Alarms
Query keywords across IDs, titles, descriptions, and tags:
```bash
python -m alarm_clock.main search "Coffee"
```

### Step 5: Run the Scheduler Loop
Launch the background timer loop:
```bash
python -m alarm_clock.main run
```
*When the alarm triggers, it rings continuously. Type `d` to dismiss, or `s` to snooze.*

### Step 6: Verify Stats & Backups
Print current statistics:
```bash
python -m alarm_clock.main stats
```
Export current configurations to a backup file:
```bash
python -m alarm_clock.main export backup.json
```

---

## ⚙️ Usage Commands

Run commands from the root folder using python's module runner:

### 1. Add Alarm
```bash
python -m alarm_clock.main add "in 10 minutes" "Standup" --tag work --description "Team sync"
python -m alarm_clock.main add "tomorrow 7:30am" "Workout" --tag health --timezone Asia/Kolkata
```
*Options:*
- `--description <desc>`: Add detailed description.
- `--once`: Overrides recurring status (deactivates alarm after it rings).
- `--tag <tags...>`: Assign category tags.
- `--timezone <timezone>`: Localize target time checks to a specific timezone.

### 2. List Alarms
```bash
python -m alarm_clock.main list
python -m alarm_clock.main list --tag work
```

### 3. Search Alarms
```bash
python -m alarm_clock.main search "Workout"
```

### 4. Delete Alarm
```bash
python -m alarm_clock.main delete <ALARM_ID>
```

### 5. Alarm Statistics
```bash
python -m alarm_clock.main stats
```

### 6. Export Backups
```bash
python -m alarm_clock.main export backup.json
```

### 7. Import Backups
```bash
python -m alarm_clock.main import backup.json
```

### 8. Run Background Daemon
```bash
python -m alarm_clock.main run
```

---

## 🧪 Testing Suite

Run tests via `pytest`:
```bash
python -m pytest
```

---

## 📄 Documentation Index
Detailed interview evaluation documents can be found inside the `docs/` folder:
- [AI_WORKFLOW.md](file:///C:/Users/Sachi/Desktop/alarm-clock/docs/AI_WORKFLOW.md)
- [ENGINEERING_DECISIONS.md](file:///C:/Users/Sachi/Desktop/alarm-clock/docs/ENGINEERING_DECISIONS.md)
- [VALIDATION.md](file:///C:/Users/Sachi/Desktop/alarm-clock/docs/VALIDATION.md)
- [FUTURE_IMPROVEMENTS.md](file:///C:/Users/Sachi/Desktop/alarm-clock/docs/FUTURE_IMPROVEMENTS.md)
