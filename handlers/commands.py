import random
from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

router = Router()
last_user_message_id = {}

def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="ℹ️ Инфо"), KeyboardButton(text="🎲 Число")],
            [KeyboardButton(text="🆘 Помощь")],
        ],
        resize_keyboard=True
    )

@router.message(Command("start"))
async def start(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(f"Йо, {message.from_user.first_name}! 🔥", reply_markup=main_menu())

@router.message(Command("help"))
async def help_cmd(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer("Команды:\n/start — меню\n/help — помощь\nОтправь ГС для транскрипции!")

@router.message(F.text == "ℹ️ Инфо")
async def info(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer("🤖 API Lab Bot v2 | Python + aiogram 3")

@router.message(F.text == "🆘 Помощь")
async def help_btn(message: types.Message):
    await help_cmd(message)

@router.message(F.text == "🎲 Число")
async def number(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    n = random.randint(1, 100)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔄 Ещё раз", callback_data="reroll")]])
    await message.answer(f"🎲 Твоё число: <b>{n}</b>", reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data == "reroll")
async def reroll(callback: types.CallbackQuery):
    n = random.randint(1, 100)
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🔄 Ещё раз", callback_data="reroll")]])
    await callback.message.edit_text(f"🎲 Твоё число: <b>{n}</b>", reply_markup=kb, parse_mode="HTML")
    await callback.answer()

@router.message(F.sticker)
async def echo_sticker(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer_sticker(sticker=message.sticker.file_id)

@router.message(lambda msg: msg.text and len(msg.text.strip()) <= 2 and all(ord(c) > 127 for c in msg.text))
async def echo_emoji(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(message.text)

@router.message_reaction()
async def reaction_handler(update: types.MessageReactionUpdated):
    user_id = update.user.id
    if not update.new_reaction or user_id not in last_user_message_id:
        return
    try:
        new_reaction = update.new_reaction[0]
        if hasattr(new_reaction, 'emoji'):
            emoji = new_reaction.emoji
            await update.bot.set_message_reaction(
                chat_id=update.chat.id,
                message_id=last_user_message_id[user_id],
                reaction=[{"type": "emoji", "emoji": emoji}]
            )
    except Exception as e:
        print(f"❌ Реакция: {e}")

@router.message(F.text)
async def echo(message: types.Message):
    last_user_message_id[message.from_user.id] = message.message_id
    await message.answer(f"Ты написал: {message.text}")