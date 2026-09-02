import random

from telegram import Update
from telegram.ext import ContextTypes

from location import resolve_and_save_city
import texts


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # if the user was prompted for a city (naked /setlocation), treat this
    # message as the city name instead of replying with a random cat line.
    if context.user_data.get('awaiting_city'):
        context.user_data.pop('awaiting_city', None)
        await resolve_and_save_city(update, context, update.message.text)
        return

    reply = random.choice(texts.ECHO_REPLIES)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=reply)
