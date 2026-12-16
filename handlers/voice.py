from aiogram import Router, F, types
from utils.speech import transcribe_voice
from config import SPEECH_API_KEY

router = Router()

@router.message(F.voice)
async def handle_voice(message: types.Message):
    voice = message.voice
    file_path = await message.bot.download(voice)
    
    result = await transcribe_voice(file_path.read(), SPEECH_API_KEY)
    
    if result["success"]:
        cache_label = " [из кэша]" if result.get("cached") else ""
        await message.answer(f"🎤{cache_label}\n{result['text']}")
    else:
        await message.answer(f"❌ Ошибка транскрипции: {result['error']}")