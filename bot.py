import asyncio
import os

try:
    from aiogram import Bot, Dispatcher, types
    from aiogram.filters import Command
except Exception:
    Bot = None
    Dispatcher = None
    types = None
    Command = None

from edulex_assistant import build_edulex_response


TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")


async def start_handler(message):
    await message.answer(
        "Здравствуйте! Я EduLex — помощник по ДПО, ФЗ-273, договорам и документам учебного центра. "
        "Задайте вопрос обычным текстом, и я пришлю ответ со ссылками на источники."
    )


async def answer_handler(message):
    text = message.text or ""
    await message.answer(build_edulex_response(text))


async def main():
    if not TOKEN or Bot is None or Dispatcher is None:
        print("EduLex Telegram bot stub is ready. Set TELEGRAM_BOT_TOKEN to run the real bot.")
        return

    bot = Bot(token=TOKEN)
    await bot.delete_webhook(drop_pending_updates=True)
    dp = Dispatcher()
    if Command is not None:
        dp.message.register(start_handler, Command("start"))
    dp.message.register(answer_handler)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
