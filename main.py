import logging

from telegram import BotCommand
from telegram.ext import filters, MessageHandler, ApplicationBuilder, CommandHandler

from config import TOKEN, BOT_ENV, parse_alert_time
from storage import load_profiles
from jobs import schedule_user_job
from handlers.commands import start, setlocation, setalerttime, status, pause, resume, hoje, amanha, cancel_awaiting
from handlers.messages import echo
import texts

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)


async def post_init(application):
    """Register the command menu shown in Telegram's "/" UI. Runs once at startup."""
    commands = [
        BotCommand(name, description)
        for name, description in texts.COMMAND_DESCRIPTIONS.items()
    ]
    await application.bot.set_my_commands(commands)


def main():
    logging.info("Starting Banguela in %s mode", BOT_ENV.upper())
    application = ApplicationBuilder().token(TOKEN).post_init(post_init).build()

    # schedule jobs for users that have a location saved and alerts not paused
    profiles = load_profiles()
    for chat_id, profile in profiles.items():
        location = profile.get('location')
        if not location or 'timezone' not in location:
            continue
        if profile.get('alerts_paused'):
            continue
        alert_time = parse_alert_time(profile.get('alert_time'))
        schedule_user_job(application.job_queue, chat_id, location['timezone'], alert_time)

    # any command cancels a pending "awaiting city" prompt; runs before the
    # actual command handlers (earlier group) without consuming the update
    application.add_handler(MessageHandler(filters.COMMAND, cancel_awaiting), group=-1)

    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('setlocation', setlocation))
    application.add_handler(CommandHandler('setalerttime', setalerttime))
    application.add_handler(CommandHandler('hoje', hoje))
    application.add_handler(CommandHandler('amanha', amanha))
    application.add_handler(CommandHandler('status', status))
    application.add_handler(CommandHandler('pause', pause))
    application.add_handler(CommandHandler('resume', resume))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))

    application.run_polling()


if __name__ == '__main__':
    main()
