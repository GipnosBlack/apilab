import os
from aiogram import Router, F, types

router = Router()
MEDIA_DIR = "/root/apilab/media"

@router.message(F.photo)
async def handle_photo(message: types.Message):
    photo = message.photo[-1]
    file_path = await message.bot.download(photo)
    save_path = f"{MEDIA_DIR}/photo_{message.from_user.id}_{int(message.date.timestamp())}.jpg"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    await message.answer(f"📸 Фото получено!\nРазмер: {photo.width}x{photo.height}\nСохранено: {os.path.basename(save_path)}")

@router.message(F.video)
async def handle_video(message: types.Message):
    video = message.video
    file_path = await message.bot.download(video)
    save_path = f"{MEDIA_DIR}/video_{message.from_user.id}_{int(message.date.timestamp())}.mp4"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    await message.answer(f"🎥 Видео!\nДлительность: {video.duration}с\nРазрешение: {video.width}x{video.height}")

@router.message(F.document)
async def handle_document(message: types.Message):
    doc = message.document
    file_path = await message.bot.download(doc)
    ext = doc.file_name.split('.')[-1] if doc.file_name else 'bin'
    save_path = f"{MEDIA_DIR}/doc_{message.from_user.id}_{int(message.date.timestamp())}.{ext}"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    await message.answer(f"📄 Документ!\nИмя: {doc.file_name or 'без имени'}\nРазмер: {doc.file_size // 1024} КБ")

@router.message(F.video_note)
async def handle_video_note(message: types.Message):
    vn = message.video_note
    file_path = await message.bot.download(vn)
    save_path = f"{MEDIA_DIR}/circle_{message.from_user.id}_{int(message.date.timestamp())}.mp4"
    with open(save_path, "wb") as f:
        f.write(file_path.read())
    await message.answer(f"⭕ Кружочек!\nДлительность: {vn.duration}с\nДиаметр: {vn.length}px")