# Structure

## Layout

```
bangue-bot/
  main.py              # entry point: builds the app, registers handlers, schedules startup jobs, runs polling
  config.py            # loads TOKEN from .env; defines PROFILES_FILE and ALERT_TIME
  storage.py           # load_profiles / save_profiles (JSON persistence)
  weather.py           # check_rain (Open-Meteo forecast logic, day_offset-aware)
  location.py          # resolve_and_save_city (geocode + save + schedule), shared by handlers
  alerts.py            # resolve_and_save_alert_time (validate + save + reschedule), shared by handlers
  texts.py             # all user-facing strings (Portuguese, Banguela cat persona)
  jobs.py              # daily_rain_check job + schedule_user_job helper
  handlers/
    __init__.py
    commands.py        # /start, /setlocation, /setalerttime, /hoje, /amanha, /status, /pause, /resume handlers
    messages.py        # random cat echo for non-command text (also consumes the awaiting-city / awaiting-time prompts)
  .env                 # secrets (gitignored)
  .gitignore
  requirements.txt     # pinned dependencies
  profiles.json        # per-user data (gitignored)
```

## Module responsibilities

- **main.py** — the only file that builds the `Application` and calls `run_polling()`. On startup it loops through saved profiles and schedules a daily job for each user that has a location + timezone and is not paused. Its `post_init` hook registers the Telegram command menu via `set_my_commands`.
- **config.py** — single source of truth for configuration. Runs `load_dotenv()` at import. Also holds the alert-time helpers `parse_alert_time` (`"HH:MM"` → `time`, or `None` if invalid) and `format_alert_time` (`time` → `"HH:MM"`), used wherever a per-user alert time is read or displayed.
- **storage.py** — the only module that reads/writes `profiles.json`. `load_profiles` tolerates a missing, empty, or invalid file by returning `{}`.
- **weather.py** — pure forecast API logic. `check_rain(lat, lon, timezone, day_offset=1)` returns a list of `(timestamp, probability)` tuples for the target day (0 = today, 1 = tomorrow), deriving the date from the user's timezone; an empty list means no rain.
- **location.py** — `resolve_and_save_city`: geocodes a city via the Open-Meteo geocoding API, saves it to the profile, (re)schedules the daily job, and replies. Shared by `/setlocation` (inline city arg) and the awaiting-city flow in `messages.py`, so the geocode/save/schedule logic lives in one place and the two handlers stay independent of each other.
- **alerts.py** — `resolve_and_save_alert_time`: validates an `"HH:MM"` string, saves it to the profile, reschedules the daily job at the new time (unless paused), and replies. Requires an existing location (nudges to `/setlocation` otherwise). Shared by `/setalerttime` (inline arg) and the awaiting-time flow in `messages.py`, mirroring `location.py`.
- **texts.py** — the single home for every user-facing string. Constants use named `{placeholders}` and are formatted with `.format(...)` at the call site. All copy is Portuguese, in the Banguela cat persona.
- **jobs.py** — holds `daily_rain_check` (the scheduled callback), `schedule_user_job` (cancels any existing job and reschedules, taking an optional `alert_time`; `None` falls back to the global `ALERT_TIME`), and `cancel_user_job` (removes a user's job, used by `/pause`). `main.py` startup, `setlocation`/`location.py`, `resume`, and `setalerttime` all reuse `schedule_user_job` so the scheduling logic is never duplicated, and all pass the user's saved `alert_time` so rescheduling never silently resets it.
- **handlers/** — Telegram update handlers, split by type (commands vs. messages).
  - **Awaiting-input flows**: a naked `/setlocation` or `/setalerttime` (no argument, common when the user taps the highlighted command) sets `context.user_data['awaiting_city']` / `['awaiting_time']` and prompts for the value. The next plain-text message is consumed by `messages.py` as that value (routed through `location.resolve_and_save_city` or `alerts.resolve_and_save_alert_time`) instead of getting a random echo. The two awaiting states are mutually exclusive. `cancel_awaiting` (registered as a `MessageHandler(filters.COMMAND)` in handler **group -1**) clears both flags on any command so an interrupted flow never sticks; it runs before the real command handlers in the default group and does not consume the update. `/setalerttime` fails fast: if the user has no location, it nudges to `/setlocation` instead of prompting for a time it couldn't schedule.

## Data model

Profiles are keyed by `chat_id` (as a string, since JSON keys must be strings):

```json
{
    "<chat_id>": {
        "chat_id": 123456789,
        "username": "bruno",
        "first_name": "Bruno",
        "joined": "2026-08-28T02:26:08",
        "location": {
            "city": "Porto Alegre",
            "lat": -30.03283,
            "lon": -51.23019,
            "timezone": "America/Sao_Paulo"
        },
        "alerts_paused": false,
        "alert_time": "09:00"
    }
}
```

`alerts_paused` is optional and defaults to falsy (a missing key means alerts are active). When `true`, the startup loop skips scheduling for that user.

`alert_time` is optional, stored as an `"HH:MM"` string (set via `/setalerttime`). When missing or invalid, scheduling falls back to the global `ALERT_TIME` default in `config.py`. Always read it defensively through `config.parse_alert_time(...)`, which returns `None` on bad/absent input.

## Guidelines for changes

- New commands: add the handler function to `handlers/commands.py`, register it in `main.py`, and add its description to `texts.COMMAND_DESCRIPTIONS` so it shows in the Telegram command menu.
- New scheduled behavior: add the job callback to `jobs.py`; reuse or mirror `schedule_user_job` for per-user timing.
- New user-facing text: add a constant to `texts.py` and format it at the call site. Never hardcode user-facing strings in handlers/jobs. Keep it Portuguese and in the Banguela persona.
- Never write to `profiles.json` outside `storage.py`.
- A profile always has `chat_id`; `location` is optional. Guard against missing `location`/`timezone` before scheduling (the startup loop already does this).
