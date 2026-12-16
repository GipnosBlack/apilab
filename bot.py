import os
import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

# === КОНФИГУРАЦИЯ ===
BOT_TOKEN = os.getenv("BOT_TOKEN")
MEDIA_DIR = "/root/apilab/media"
os.makedirs(MEDIA_DIR, exist_ok=True)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# === ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ===
def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="ℹ️ Инфо"), KeyboardButton(text="🎲 Число")],
            [KeyboardButton(text="🆘 Помощь")],
        ],
        resize_keyboard=True
    )

# === ОБРАБОТЧИКИ КОМАНД И КНОПОК ===
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        f"Йо, {message.from_user.first_name}! 🔥 Бот обновлён через VS Code!",
        reply_markup=main_menu()
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "Команды:\n/start — меню\n/help — помощь\n\n"
        "Отправь мне фото, видео, голосовое или документ — я сохраню их!"
    )

@dp.message(F.text == "ℹ️ Инфо")
async def info(message: types.Message):
    await message.answer("🤖 API Lab Bot v2\nСтек: Python + aiogram 3\nХостинг: VPS Ubuntu 24.04")

@dp.message(F.text == "🆘 Помощь")
async def help_btn(message: types.Message):
    await help_cmd(message)

@dp.message(F.text == "🎲 Число")
async def number(message: types.Message):
    n = random.randint(1, 100)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Ещё раз", callback_data="reroll")]
    ])
    await message.answer(f"🎲 Твоё число: <b>{n}</b>", reply_markup=kb, parse_mode="HTML")

@dp.callback_query(F.data == "reroll")
async def reroll(callback: types.CallbackQuery):
    n = random.randint(1, 100)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Ещё раз", callback_data="reroll")]
    ])
    await callback.message.edit_text(f"🎲 Твоё число: <b>{n}</b>", reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@dp.message(F.text)
async def echo(message: types.Message):
    await message.answer(f"Ты написал: {message.text}")

# === ОБРАБОТЧИКИ МЕДИА (теперь ПОСЛЕ создания dp!) ===
@dp.message(F.photo)
async def handle_photo(message: types.Message):
    photo = message.photo[-1]
    file_path = await bot.download(photo)
    
    save_path = f"{MEDIA_DIR}/photo_{message.from_user.id}_{int(message.date.timestamp())}.jpg"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    
    await message.answer(
        f"📸 Фото получено!\n"
        f"Размер: {photo.width}x{photo.height}\n"
        f"Сохранено как: {os.path.basename(save_path)}"
    )

@dp.message(F.video)
async def handle_video(message: types.Message):
    video = message.video
    file_path = await bot.download(video)
    
    save_path = f"{MEDIA_DIR}/video_{message.from_user.id}_{int(message.date.timestamp())}.mp4"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    
    await message.answer(
        f"🎥 Видео получено!\n"
        f"Длительность: {video.duration} сек\n"
        f"Разрешение: {video.width}x{video.height}\n"
        f"Сохранено как: {os.path.basename(save_path)}"
    )

@dp.message(F.voice)
async def handle_voice(message: types.Message):
    voice = message.voice
    file_path = await bot.download(voice)
    
    save_path = f"{MEDIA_DIR}/voice_{message.from_user.id}_{int(message.date.timestamp())}.ogg"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    
    await message.answer(
        f"🎤 Голосовое получено!\n"
        f"Длительность: {voice.duration} сек\n"
        f"Сохранено как: {os.path.basename(save_path)}"
    )

@dp.message(F.document)
async def handle_document(message: types.Message):
    doc = message.document
    file_path = await bot.download(doc)
    
    ext = doc.file_name.split('.')[-1] if doc.file_name else 'bin'
    save_path = f"{MEDIA_DIR}/doc_{message.from_user.id}_{int(message.date.timestamp())}.{ext}"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    
    await message.answer(
        f"📄 Документ получен!\n"
        f"Имя: {doc.file_name or 'без имени'}\n"
        f"Размер: {doc.file_size // 1024} КБ\n"
        f"Сохранено как: {os.path.basename(save_path)}"
    )

# === ЗАПУСК ===
async def main():
    print("✅ Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())