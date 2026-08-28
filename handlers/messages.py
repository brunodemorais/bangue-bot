import random

from telegram import Update
from telegram.ext import ContextTypes

import texts


async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    reply = random.choice(texts.ECHO_REPLIES)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=reply)
