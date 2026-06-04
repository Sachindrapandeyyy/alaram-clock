# Validation and Test Matrix

This document outlines the validation procedures, manual test commands, edge cases, and error scenarios tested during development.

---

## 1. Automated Tests Run
The automated test suite contains unit and integration coverage. You can execute them by running:
```bash
python -m pytest
```

### Key Areas Covered by Tests:
- **Domain State Math:** Validated alarm time matching, daily recurrence, and snooze calculations.
- **Repository Isolation:** Tested database loads, writes, deletes, and corrupted file handling using temporary filesystem directories (`tmp_path`).
- **Use Cases Interaction:** Tested interactor dependency execution using mock alert channels.
- **Configuration Parsing:** Verified dynamic default values and environment configurations.

---

## 2. Manual Verification Checklist

### Command Parsing & Validation
1. **Invalid Time Formats:**
   - *Command:* `python -m alarm_clock.main add "26:90"`
   - *Expected:* Output `Error: Invalid time format: '26:90'. Time must be in 24-hour HH:MM format (00:00 - 23:59).`
2. **Invalid Natural Language Inputs:**
   - *Command:* `python -m alarm_clock.main add "sometime next week"`
   - *Expected:* Output `Error: Could not resolve natural language expression to date/time`
3. **Invalid Timezones:**
   - *Command:* `python -m alarm_clock.main add "08:30" --timezone "America/Invalid"`
   - *Expected:* Output `Error: Invalid timezone 'America/Invalid'`
4. **Deleting Non-Existent Alarm:**
   - *Command:* `python -m alarm_clock.main delete "missing1"`
   - *Expected:* Output `Error: Alarm with ID 'missing1' was not found.`

### Advanced Operations
5. **Add with Title, Description, and Tags:**
   - *Command:* `python -m alarm_clock.main add "08:30" "Morning Gym" --tag health gym --description "Do upper body split"`
   - *Expected:* Alarm created successfully, with tags and description correctly saved.
6. **Tag Filtering:**
   - *Command:* `python -m alarm_clock.main list --tag health`
   - *Expected:* Only showing alarms matching the tag `health`.
7. **Stats Check:**
   - *Command:* `python -m alarm_clock.main stats`
   - *Expected:* Returns totals of total, active, triggered, and snoozed counts.
8. **Export / Import Backup:**
   - *Command:* `python -m alarm_clock.main export backup.json`
   - *Expected:* File `backup.json` created in workspace.
   - *Command:* `python -m alarm_clock.main import backup.json`
   - *Expected:* Alarms imported from file successfully.

### Ring & Snooze Daemon Behavior
9. **Daemon Initialization:**
   - *Command:* `python -m alarm_clock.main run --interval 1`
   - *Expected:* Output lists local configurations, starts polling actively.
10. **Background Alert Ringing:**
    - Triggering an alarm plays sound loops on a background thread while displaying the high-visibility console alert.
11. **Snooze Selection:**
    - Type `s` when prompt rings. Alarm shuts off, registers the snooze timestamp, and resumes.
12. **Dismiss Selection:**
    - Type `d` when prompt rings. Alarm shuts off. If one-off, it deactivates; if recurring, it stays active but marks the trigger date to prevent double ringing.
