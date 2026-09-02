# Product

bangue-bot is a Telegram bot that sends proactive weather alerts to users based on a location they choose.

## Persona, language & tone

- The bot's persona is **Banguela**, a cat meteorologist (named after the owner's cat). All user-facing copy is written in-character as this cat.
- **All user-facing text is in Brazilian Portuguese.** Do not write user-facing strings in English.
- Tone is playful, warm, and cat-themed (miados, patadas, farejar a chuva, emojis de gato 🐱🐾🙀😻). Keep it light but still clear about what the bot does.
- All user-facing strings live in `texts.py` at the project root. Never hardcode user-facing text in handlers or jobs — add a constant to `texts.py` and format it at the call site. This keeps tone/wording consistent and easy to tune.

## Core features

- **User profiles** — each user who interacts with the bot gets a profile stored in `profiles.json`, keyed by their Telegram `chat_id`.
- **Location setup** — users run `/setlocation <city>` to set their city. The bot geocodes the city name into coordinates and timezone via the Open-Meteo geocoding API. If the user sends `/setlocation` with no city (e.g. by tapping the highlighted command), the bot prompts for the city and reads it from their next message, instead of erroring in a loop.
- **Proactive rain alerts** — once a day, in each user's local timezone, the bot checks tomorrow's hourly forecast and sends an alert if any hour has a precipitation probability above 0%. The alert fires at 18:00 by default, or at the time the user set via `/setalerttime`.
- **On-demand forecast** — `/hoje` and `/amanha` let users check today's or tomorrow's rain forecast right away, without waiting for the daily alert. Same forecast logic as the alert, day-aware.
- **Configurable alert time** — users set their daily alert time with `/setalerttime HH:MM` (24h). Stored per profile as an `alert_time` string; falls back to the 18:00 default when unset. Sending `/setalerttime` with no time prompts and reads the time from the next message (same conversational pattern as `/setlocation`), but only after a location exists.
- **Personalized `/start`** — the welcome message has three variants: a full intro for new users, a "welcome back" for returning users who already set a location, and a nudge for returning users without a location. It reuses the stored `first_name` and `location`.
- **Pause / resume alerts** — users can pause (`/pause`) and resume (`/resume`) their daily alerts. Pausing cancels the scheduled job and persists an `alerts_paused` flag so the pause survives a bot restart.
- **Status** — `/status` shows the user's configured city, alert time, and whether alerts are active or paused.
- **Random echo** — any non-command text message gets a randomly chosen cat reply from a pool. Some replies gently point the user toward `/status` or `/setlocation`, so lost users still get direction without every reply being pushy.

## Commands

Command names are in English; their descriptions and all replies are in Portuguese. The command menu shown in Telegram's "/" UI is registered at startup via `set_my_commands` (see `main.py` `post_init`), sourced from `texts.COMMAND_DESCRIPTIONS`.

- `/start` — registers or refreshes the user's profile.
- `/setlocation <city>` — sets the user's location and schedules their daily alert. With no argument, prompts for the city conversationally.
- `/setalerttime <HH:MM>` — sets the user's daily alert time. With no argument, prompts for the time conversationally (requires a location first).
- `/hoje` — shows today's rain forecast on demand.
- `/amanha` — shows tomorrow's rain forecast on demand.
- `/status` — shows the current configuration (city, alert time, active/paused).
- `/pause` — pauses daily alerts.
- `/resume` — resumes daily alerts.

## Behavior notes

- The bot can only message a user after they have interacted with it at least once (Telegram requires prior contact to obtain a `chat_id`).
- Alerts fire per user in their own timezone and at their own chosen time (default 18:00), not on a single global schedule.
- When adding a new command, also add its description to `texts.COMMAND_DESCRIPTIONS` so it appears in the Telegram command menu.
