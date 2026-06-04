# AI Pair Programming Workflow Documentation

This document logs the AI collaboration workflow used to architect, design, implement, and validate the Clean Architecture Python CLI Alarm Clock.

---

## 1. Requirements Definition Loop
*   **Prompt/Directive:** Create a CLI Alarm Clock in Python that matches the highest standard of a senior/staff engineering interview coding assignment.
*   **Refinement Iteration:** 
    - Initially, the project targeted core alarm CRUD operations and daemon beeps.
    - We subsequently expanded to Tiers 1, 2, and 3 specs: natural language parsing (`dateparser`), environment-driven JSON configurations (`config.json`), audit logs (`logs/alarm.log`), tags, search queries, stats, timezones (`zoneinfo`), and backup import/export utilities.

---

## 2. Architectural Design Prompts
*   **Directive:** Design the code adhering strictly to Clean Architecture (Uncle Bob) rules.
*   **Resulting Structure:**
    1.  **Domain Layer:** Core `Alarm` entity models containing checking rules (`is_due`) and custom exceptions (`exceptions.py`) without dependencies on files or terminal IO libraries.
    2.  **Ports Layer:** Abstract repositories and notifier ports outlining contracts for external adapters.
    3.  **Use Cases:** Dedicated, isolated use case interactors (`add_alarm.py`, `import_export.py`, `search_alarms.py`, `get_stats.py`, etc.).
    4.  **Adapters Layer:** Delivery mechanisms (`cli.py`, `main.py`) and storage/alerts details (`json_repository.py`, `sound_notifier.py`).
    5.  **Bootstrap:** Centralized registry bootstrapper (`bootstrap.py`) mapping and injecting configuration structures into dependencies.

---

## 3. Code Implementation & Review Loop
*   **Concurrency Verification:** Standard sleep operations block the console. The AI proposed throwing the beeping sound on a background `threading.Thread` controlled by a `threading.Event`, allowing continuous sound while taking terminal snooze/dismiss input simultaneously.
*   **Data Integrity Check:** Writing to JSON databases can corrupt files on user cancellations. The AI proposed atomic writes (`os.replace` on a completed temp write file).
*   **Boundary Checking:** Ensured standard exceptions do not leak. We mapped formatting and database anomalies to custom `AlarmClockException` subclasses caught at the CLI router boundary.

---

## 4. Validation Loop
*   **Command:** `python -m pytest`
*   **Coverage:** 100% of domain time computations, snooze math, settings overrides, imports/exports, and custom validation exceptions.
*   **Logs Audit:** Evaluated stdout logs during running daemon ticks. Checked correct event reporting to `logs/alarm.log`.
