import asyncio
import os
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN, MEDIA_DIR
from handlers import commands, media, voice  # Импортируем роутеры

os.makedirs(MEDIA_DIR, exist_ok=True)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Подключаем обработчики
dp.include_router(commands.router)
dp.include_router(media.router)
dp.include_router(voice.router)

async def main():
    print("✅ Бот запущен (модульная версия)")
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    asyncio.run(main())