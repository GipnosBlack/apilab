import os
import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.types import ReactionType  # <-- ИСПРАВЛЕНО: правильное название класса

# === КОНФИГУРАЦИЯ ===
BOT_TOKEN = os.getenv("BOT_TOKEN")
MEDIA_DIR = "/root/apilab/media"
os.makedirs(MEDIA_DIR, exist_ok=True)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Хранилище последнего сообщения пользователя
last_user_message_id = {}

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
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(
        f"Йо, {message.from_user.first_name}! 🔥 Бот обновлён через VS Code!",
        reply_markup=main_menu()
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(
        "Команды:\n/start — меню\n/help — помощь\n\n"
        "Отправь мне фото, видео, голосовое, документ или кружочек!\n"
        "Поставь реакцию на моё сообщение — я отвечу тем же!"
    )

@dp.message(F.text == "ℹ️ Инфо")
async def info(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer("🤖 API Lab Bot v2\nСтек: Python + aiogram 3\nХостинг: VPS Ubuntu 24.04")

@dp.message(F.text == "🆘 Помощь")
async def help_btn(message: types.Message):
    await help_cmd(message)

@dp.message(F.text == "🎲 Число")
async def number(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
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

# === ЭХО ДЛЯ СТИКЕРОВ И ЭМОДЗИ ===
@dp.message(F.sticker)
async def echo_sticker(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer_sticker(sticker=message.sticker.file_id)

@dp.message(lambda msg: msg.text and len(msg.text.strip()) <= 2 and all(ord(c) > 127 for c in msg.text))
async def echo_emoji(message: types.Message):
    """Ловит сообщения из 1-2 эмодзи без сложных регулярок"""
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(message.text)

# === ОБРАБОТЧИКИ МЕДИА (с сохранением) ===
@dp.message(F.photo)
async def handle_photo(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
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
    last_user_message_id[message.from_user.id] = message.message_id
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
    last_user_message_id[message.from_user.id] = message.message_id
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
    last_user_message_id[message.from_user.id] = message.message_id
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

@dp.message(F.video_note)
async def handle_video_note(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    vn = message.video_note
    file_path = await bot.download(vn)
    
    save_path = f"{MEDIA_DIR}/circle_{message.from_user.id}_{int(message.date.timestamp())}.mp4"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    
    await message.answer(
        f"⭕ Кружочек получен!\n"
        f"Длительность: {vn.duration} сек\n"
        f"Диаметр: {vn.length} px\n"
        f"Сохранено как: {os.path.basename(save_path)}"
    )

# === РЕАКЦИИ: ЗЕРКАЛИМ НА ПОСЛЕДНЕЕ СООБЩЕНИЕ ПОЛЬЗОВАТЕЛЯ ===
@dp.message_reaction()
async def reaction_handler(update: types.MessageReactionUpdated):
    print(f"🔔 Реакция от {update.user.id}: {update.new_reaction}")
    user_id = update.user.id
    if user_id in last_user_message_id and update.new_reaction:
        new_reaction = update.new_reaction[0]
        # Проверяем, что реакция - это эмодзи (а не кастомный стикер)
        if isinstance(new_reaction, ReactionType) and hasattr(new_reaction, 'emoji'):
            emoji = new_reaction.emoji
            try:
                # Ставим ту же реакцию на последнее сообщение пользователя
                await bot.set_message_reaction(
                    chat_id=update.chat.id,
                    message_id=last_user_message_id[user_id],
                    reaction=[ReactionType(emoji=emoji)]  # <-- ИСПРАВЛЕНО: ReactionType вместо ReactionTypeEmoji
                )
                print(f"✅ Реакция {emoji} на сообщение {last_user_message_id[user_id]}")
            except Exception as e:
                print(f"❌ Ошибка реакции: {e}")

# === ТЕКСТОВОЕ ЭХО ===
@dp.message(F.text)
async def echo(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(f"Ты написал: {message.text}")



# === ЗАПУСК ===
async def main():
    print("✅ Бот запущен")
    # Явно включаем получение обновлений реакций!
    await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())

if __name__ == "__main__":
    asyncio.run(main())