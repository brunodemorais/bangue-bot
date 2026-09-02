from config import parse_alert_time, format_alert_time
from storage import load_profiles, save_profiles
from jobs import schedule_user_job
import texts


async def resolve_and_save_alert_time(update, context, raw):
    """Validate an 'HH:MM' string, save it to the user's profile, (re)schedule their
    daily rain check at the new time, and reply. Shared by /setalerttime (inline arg)
    and the awaiting-time flow in the message handler. Requires an existing location
    (scheduling needs a timezone); nudges to /setlocation otherwise. Sends the
    appropriate Banguela-persona reply."""
    chat_id = str(update.effective_chat.id)

    alert_time = parse_alert_time(raw.strip() if raw else raw)
    if alert_time is None:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.SETALERTTIME_USAGE)
        return

    profiles = load_profiles()
    profile = profiles.get(chat_id, {})
    location = profile.get('location')

    if not location:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.SETALERTTIME_NO_LOCATION)
        return

    # persist the normalized time string
    if chat_id not in profiles:
        profiles[chat_id] = {}
    profiles[chat_id]['alert_time'] = format_alert_time(alert_time)
    save_profiles(profiles)

    # reschedule at the new time (only if alerts aren't paused; pausing means no job)
    if not profile.get('alerts_paused'):
        schedule_user_job(context.application.job_queue, chat_id, location['timezone'], alert_time)

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=texts.SETALERTTIME_SET.format(
            city=location['city'], alert_time=format_alert_time(alert_time)
        ),
    )
