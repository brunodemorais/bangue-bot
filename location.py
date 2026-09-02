import requests

from storage import load_profiles, save_profiles
from jobs import schedule_user_job
import texts


async def resolve_and_save_city(update, context, city):
    """Geocode a city name, save it to the user's profile, (re)schedule their daily
    rain check, and reply. Shared by /setlocation (inline arg) and the awaiting-city
    flow in the message handler. Sends the appropriate Banguela-persona reply."""
    chat_id = str(update.effective_chat.id)

    # call the geocoding API
    response = requests.get(f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1")
    data = response.json()

    if 'results' not in data:
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=texts.LOCATION_NOT_FOUND.format(city=city),
        )
        return

    result = data['results'][0]

    profiles = load_profiles()
    if chat_id not in profiles:
        profiles[chat_id] = {}

    profiles[chat_id]['location'] = {
        'city': result['name'],
        'lat': result['latitude'],
        'lon': result['longitude'],
        'timezone': result['timezone'],
    }
    save_profiles(profiles)

    # schedule (or reschedule) this user's daily rain check
    schedule_user_job(context.application.job_queue, chat_id, result['timezone'])

    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=texts.LOCATION_SET.format(city=result['name']),
    )
