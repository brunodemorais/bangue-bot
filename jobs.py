from zoneinfo import ZoneInfo

from telegram.ext import ContextTypes

from config import ALERT_TIME
from storage import load_profiles
from weather import check_rain
import texts


def cancel_user_job(job_queue, chat_id):
    """Remove any scheduled rain check for this user. Returns True if a job was removed."""
    jobs = job_queue.get_jobs_by_name(str(chat_id))
    for job in jobs:
        job.schedule_removal()
    return bool(jobs)


def schedule_user_job(job_queue, chat_id, timezone, alert_time=None):
    """Schedule (or reschedule) a user's daily rain check in their timezone.

    alert_time is a datetime.time; when None, the global ALERT_TIME default is used.
    """
    name = str(chat_id)

    # cancel any existing job for this user first
    cancel_user_job(job_queue, chat_id)

    when = alert_time or ALERT_TIME
    tz = ZoneInfo(timezone)
    job_queue.run_daily(
        daily_rain_check,
        time=when.replace(tzinfo=tz),
        name=name,
        data={'chat_id': int(chat_id)}
    )


async def daily_rain_check(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.data['chat_id']
    profiles = load_profiles()
    profile = profiles.get(str(chat_id))

    if not profile or 'location' not in profile:
        return

    loc = profile['location']
    rainy_hours = check_rain(loc['lat'], loc['lon'], loc['timezone'], day_offset=1)

    if rainy_hours:
        lines = [texts.RAIN_ALERT_HEADER.format(city=loc['city'])]
        for ts, prob in rainy_hours:
            hour = ts.split('T')[1]
            lines.append(texts.RAIN_ALERT_LINE.format(hour=hour, prob=prob))
        message = '\n'.join(lines)
        await context.bot.send_message(chat_id=chat_id, text=message)
