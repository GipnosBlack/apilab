import os
import asyncio
import random
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def main_menu():
    return types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="ℹ️ Инфо"), types.KeyboardButton(text="🎲 Число")],
            [types.KeyboardButton(text="🆘 Помощь")],
        ],
        resize_keyboard=True
    )

@dp.message(Command("start"))
async def start(message: types.Message):
        await message.answer(
        f"Йо, {message.from_user.first_name}! 🔥 Бот обновлён через VS Code! ес",
        reply_markup=main_menu()
    )

@dp.message(Command("help"))
async def help_cmd(message: types.Message):
    await message.answer(
        "Команды:\n/start — меню\n/help — помощь\n\n"
        "Или напиши мне текст — я повторю 😉"
    )

@dp.message(F.text == "ℹ️ Инфо")
async def info(message: types.Message):
    await message.answer("🤖 Учебный бот v1\nСтек: Python + aiogram 3\nХостинг: VPS Ubuntu 24.04")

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

async def main():
    print("✅ Бот запущен")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
