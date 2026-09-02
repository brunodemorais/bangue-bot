import random

from telegram import Update
from telegram.ext import ContextTypes

from location import resolve_and_save_city
from alerts import resolve_and_save_alert_time
import texts


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # if the user was prompted for input, consume this message as that input
    # instead of replying with a random cat line. The two awaiting states are
    # mutually exclusive (any command clears both via cancel_awaiting).
    if context.user_data.get('awaiting_city'):
        context.user_data.pop('awaiting_city', None)
        await resolve_and_save_city(update, context, update.message.text)
        return

    if context.user_data.get('awaiting_time'):
        context.user_data.pop('awaiting_time', None)
        await resolve_and_save_alert_time(update, context, update.message.text)
        return

    reply = random.choice(texts.ECHO_REPLIES)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=reply)
