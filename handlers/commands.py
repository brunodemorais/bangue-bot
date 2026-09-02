from datetime import datetime

from telegram import Update
from telegram.ext import ContextTypes

from storage import load_profiles, save_profiles
from jobs import schedule_user_job, cancel_user_job
from weather import check_rain
from location import resolve_and_save_city
import texts


async def cancel_awaiting(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Clear any pending 'awaiting city' state when the user sends any command.
    Registered in an earlier handler group so the actual command still runs."""
    context.user_data.pop('awaiting_city', None)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profiles = load_profiles()
    chat_id = str(update.effective_chat.id)

    is_new = chat_id not in profiles
    if is_new:
        profiles[chat_id] = {}

    # set/refresh these fields regardless
    profiles[chat_id]['chat_id'] = update.effective_chat.id
    profiles[chat_id]['username'] = update.effective_user.username
    profiles[chat_id]['first_name'] = update.effective_user.first_name
    profiles[chat_id].setdefault('joined', datetime.now().isoformat())

    save_profiles(profiles)

    first_name = update.effective_user.first_name
    location = profiles[chat_id].get('location')

    if is_new:
        message = texts.WELCOME_NEW
    elif location:
        message = texts.WELCOME_BACK_WITH_LOCATION.format(
            first_name=first_name, city=location['city']
        )
    else:
        message = texts.WELCOME_BACK_NO_LOCATION.format(first_name=first_name)

    await context.bot.send_message(chat_id=update.effective_chat.id, text=message)


async def setlocation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # context.args is a list of words the user typed after the command
    # e.g. "/setlocation New York" → context.args = ['New', 'York']
    if not context.args:
        # naked /setlocation (often from tapping the highlighted command): prompt for
        # the city and wait for the user's next plain-text message to supply it.
        context.user_data['awaiting_city'] = True
        await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.SETLOCATION_PROMPT)
        return

    city = ' '.join(context.args)  # handles multi-word cities
    await resolve_and_save_city(update, context, city)


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profiles = load_profiles()
    chat_id = str(update.effective_chat.id)
    profile = profiles.get(chat_id, {})
    location = profile.get('location')

    if not location:
        message = texts.STATUS_NO_LOCATION
    elif profile.get('alerts_paused'):
        message = texts.STATUS_PAUSED.format(city=location['city'])
    else:
        message = texts.STATUS_ACTIVE.format(city=location['city'])

    await context.bot.send_message(chat_id=update.effective_chat.id, text=message)


async def pause(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profiles = load_profiles()
    chat_id = str(update.effective_chat.id)
    profile = profiles.get(chat_id, {})

    # already paused?
    if profile.get('alerts_paused'):
        await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.ALERTS_ALREADY_PAUSED)
        return

    # cancel the scheduled job and persist the paused flag
    cancel_user_job(context.application.job_queue, chat_id)

    if chat_id not in profiles:
        profiles[chat_id] = {}
    profiles[chat_id]['alerts_paused'] = True
    save_profiles(profiles)

    await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.ALERTS_PAUSED)


async def resume(update: Update, context: ContextTypes.DEFAULT_TYPE):
    profiles = load_profiles()
    chat_id = str(update.effective_chat.id)
    profile = profiles.get(chat_id, {})
    location = profile.get('location')

    # can't resume without a location to check
    if not location:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=texts.ALERTS_RESUME_NO_LOCATION)
        return

    # not paused? nothing to do
    if not profile.get('alerts_paused'):
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=texts.ALERTS_NOT_PAUSED.format(city=location['city'])
        )
        return

    # clear the flag, persist, and reschedule
    profiles[chat_id]['alerts_paused'] = False
    save_profiles(profiles)
    schedule_user_job(context.application.job_queue, chat_id, location['timezone'])

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=texts.ALERTS_RESUMED.format(city=location['city'])
    )


async def _send_forecast(update, day_offset, rain_header, no_rain_text):
    """Shared logic for /hoje and /amanha: check the forecast for the given day
    and reply with either the rainy-hours breakdown or a no-rain message."""
    profiles = load_profiles()
    chat_id = str(update.effective_chat.id)
    location = profiles.get(chat_id, {}).get('location')

    if not location:
        return texts.FORECAST_NO_LOCATION

    rainy_hours = check_rain(location['lat'], location['lon'], location['timezone'], day_offset=day_offset)

    if not rainy_hours:
        return no_rain_text.format(city=location['city'])

    lines = [rain_header.format(city=location['city'])]
    for ts, prob in rainy_hours:
        hour = ts.split('T')[1]
        lines.append(texts.RAIN_ALERT_LINE.format(hour=hour, prob=prob))
    return '\n'.join(lines)


async def hoje(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = await _send_forecast(
        update,
        day_offset=0,
        rain_header=texts.FORECAST_TODAY_RAIN_HEADER,
        no_rain_text=texts.FORECAST_TODAY_NO_RAIN,
    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=message)


async def amanha(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = await _send_forecast(
        update,
        day_offset=1,
        rain_header=texts.FORECAST_TOMORROW_RAIN_HEADER,
        no_rain_text=texts.FORECAST_TOMORROW_NO_RAIN,
    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=message)
