import os
from aiogram.types import ContentType

# Создаём папку для медиа, если нет
MEDIA_DIR = "/root/apilab/media"
os.makedirs(MEDIA_DIR, exist_ok=True)

@dp.message(F.photo)
async def handle_photo(message: types.Message):
    # Берём самое качественное фото из набора
    photo = message.photo[-1]
    file_path = await bot.download(photo)
    
    # Сохраняем в нашу папку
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