import asyncio
from datetime import datetime, timedelta

from aiogram import Bot, Dispatcher, F
from aiogram.types import (
    Message,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile
)
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage


TOKEN = "8430538613:AAFqne259lBds-Em-hovB8oPyotylS8FMd8"
ADMIN_ID = 5941552761


bot = Bot(TOKEN)
dp = Dispatcher(storage=MemoryStorage())


class Booking(StatesGroup):
    room = State()
    name = State()
    phone = State()


# 📋 Главное меню
menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⭐ VIP Room")],
        [KeyboardButton(text="🔥 Premium Room")],
        [KeyboardButton(text="💻 Standard Room")]
    ],
    resize_keyboard=True
)


# 🔘 Кнопки под фото
def room_buttons():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Book this room", callback_data="book")],
            [InlineKeyboardButton(text="🔙 Choose another room", callback_data="back")]
        ]
    )


# 📅 Календарь
def calendar_keyboard():

    today = datetime.today()
    buttons = []

    for i in range(9):
        day = today + timedelta(days=i)

        buttons.append(
            InlineKeyboardButton(
                text=day.strftime("%d %b"),
                callback_data=f"date_{day.strftime('%d-%m')}"
            )
        )

    return InlineKeyboardMarkup(
        inline_keyboard=[
            buttons[0:3],
            buttons[3:6],
            buttons[6:9]
        ]
    )


# 🚀 START
@dp.message(CommandStart())
async def start(message: Message):

    text = """
Welcome to Aura Gaming 🎮

The ultimate gaming club experience.

Choose a room category:
"""

    await message.answer(text, reply_markup=menu)


# ⭐ VIP
@dp.message(F.text == "⭐ VIP Room")
async def vip_room(message: Message, state: FSMContext):

    await state.update_data(room="VIP Room")

    photo = FSInputFile("vip.jpg")

    text = """⭐ VIP ROOM

• RTX Gaming PCs
• Private gaming space
• Premium chairs
"""

    await message.answer_photo(photo, caption=text, reply_markup=room_buttons())


# 🔥 Premium
@dp.message(F.text == "🔥 Premium Room")
async def premium_room(message: Message, state: FSMContext):

    await state.update_data(room="Premium Room")

    photo = FSInputFile("premium.jpg")

    text = """🔥 PREMIUM ROOM

• High performance PCs
• Comfortable gaming setup
"""

    await message.answer_photo(photo, caption=text, reply_markup=room_buttons())


# 💻 Standard
@dp.message(F.text == "💻 Standard Room")
async def standard_room(message: Message, state: FSMContext):

    await state.update_data(room="Standard Room")

    photo = FSInputFile("standard.jpg")

    text = """💻 STANDARD ROOM

• Good gaming PCs
• Budget friendly
"""

    await message.answer_photo(photo, caption=text, reply_markup=room_buttons())


# 📥 Начало брони
@dp.callback_query(F.data == "book")
async def start_booking(callback, state: FSMContext):

    await callback.answer()

    await callback.message.answer("Enter your name:")

    await state.set_state(Booking.name)


# 🔙 Назад
@dp.callback_query(F.data == "back")
async def back_menu(callback):

    await callback.answer()

    await callback.message.answer(
        "Choose a room category:",
        reply_markup=menu
    )


# 👤 Имя
@dp.message(Booking.name)
async def get_name(message: Message, state: FSMContext):

    await state.update_data(name=message.text)

    await message.answer("Enter your phone number:")

    await state.set_state(Booking.phone)


# 📞 Телефон
@dp.message(Booking.phone)
async def get_phone(message: Message, state: FSMContext):

    await state.update_data(phone=message.text)

    await message.answer(
        "Choose booking date:",
        reply_markup=calendar_keyboard()
    )


# 📅 Выбор даты
@dp.callback_query(F.data.startswith("date_"))
async def get_date(callback, state: FSMContext):

    await callback.answer()

    date = callback.data.split("_")[1]

    data = await state.get_data()

    text = f"""
🎮 New Booking

Room: {data['room']}
Name: {data['name']}
Phone: {data['phone']}
Date: {date}
"""

    await bot.send_message(ADMIN_ID, text)

    await callback.message.answer("✅ Your booking request has been sent!")

    await state.clear()


async def main():
    await dp.start_polling(bot)






if __name__ == "__main__":
    asyncio.run(main())