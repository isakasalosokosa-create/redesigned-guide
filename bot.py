from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram import F
import asyncio

API_TOKEN = "8631725881:AAFW8uvcgs5gWxsnHNv-z_ybj3EN_GeKw1U"

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

PLATFORMS = ["ТТ", "Ютуб", "Инста", "Телеграм"]
SERVICES = {
    "ТТ": ["просмотры", "лайки"],
    "Ютуб": ["подписчики", "просмотры", "лайки"],
    "Инста": ["подписчики", "просмотры", "лайки"],
    "Телеграм": ["подписки", "просмотры", "реакции"]
}
AMOUNTS = ["100", "500", "1000", "2500", "5000", "своё"]

# Состояние для своего количества
class CustomStates:
    custom_amount = "custom_amount"

# Стартовое меню
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Перейти в канал", callback_data="channel")],
            [InlineKeyboardButton(text="Купить подписчиков", callback_data="buy")],
            [InlineKeyboardButton(text="Помощь", callback_data="help")]
        ]
    )
    await message.answer_photo(
        photo=open("Start.jpg","rb"),
        caption=f"👾 Добро пожаловать в CHEVIP, {message.from_user.first_name}! 👾\n\n"
                f"❤️‍🔥 Что тут есть? ❤️‍🔥\n"
                f"🚀 Покупка подписчиков\n"
                f"🛍️ Дешёвые цены\n"
                f"🌐 И переход в канал\n\n"
                f"👇 Выбери своё 👇",
        reply_markup=kb
    )

# Главное меню
@dp.callback_query(F.data)
async def main_menu(call: types.CallbackQuery, state: FSMContext):
    if call.data == "help":
        await call.message.answer(
            "Инструкция:\n1. Нажми 'Купить подписчиков'.\n"
            "2. Выбери платформу.\n"
            "3. Выбери услугу и количество.\n"
            "4. Скопируй текст и отправь менеджеру."
        )
    elif call.data == "channel":
        msg = await call.message.answer("❤️‍🔥 Загрузка 0%")
        for i in range(1, 101):
            await msg.edit_text(f"❤️‍🔥 Загрузка {i}%")
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text="Перейти", url="https://t.me/themeloveee")]]
        )
        await call.message.answer("Добро пожаловать в канал! Нажми кнопку ниже чтобы перейти.", reply_markup=kb)
    elif call.data == "buy":
        kb = InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=p, callback_data=f"plat:{p}")] for p in PLATFORMS]
        )
        await call.message.answer_photo(open("plat.jpg","rb"), caption="👇 Выбери платформу 👇", reply_markup=kb)

# Выбор платформы
@dp.callback_query(F.data.startswith("plat:"))
async def choose_service(call: types.CallbackQuery, state: FSMContext):
    platform = call.data.split(":")[1]
    await state.update_data(platform=platform)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=s, callback_data=f"service:{s}")] for s in SERVICES[platform]]
    )
    await call.message.answer(f"🌐 Платформа: {platform}\nВыбери услугу 👇", reply_markup=kb)

# Выбор услуги
@dp.callback_query(F.data.startswith("service:"))
async def choose_amount(call: types.CallbackQuery, state: FSMContext):
    service = call.data.split(":")[1]
    data = await state.get_data()
    platform = data.get("platform")
    await state.update_data(service=service)
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=a, callback_data=f"amount:{a}")] for a in AMOUNTS]
    )
    await call.message.answer_photo(open("kol.jpg","rb"), caption=f"🌐 Платформа: {platform}\n🚀 Услуга: {service}\nВыбери количество 🤏", reply_markup=kb)

# Выбор количества
@dp.callback_query(F.data.startswith("amount:"))
async def final_text(call: types.CallbackQuery, state: FSMContext):
    amount = call.data.split(":")[1]
    data = await state.get_data()
    platform = data.get("platform")
    service = data.get("service")

    if amount == "своё":
        await call.message.answer("Напиши своё количество")
        await state.set_state(CustomStates.custom_amount)
        return

    text = f"🌐 Платформа: {platform}\n🚀 Услуга: {service}\n👥 Количество: {amount}\n\n❗Скопируй текст нажав❗"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Написать менеджеру", url="https://t.me/elbukaevaa")]]
    )
    await call.message.answer(text, reply_markup=kb)
    await state.clear()

# Обработка своего количества
@dp.message(F.state=CustomStates.custom_amount)
async def custom_amount(message: types.Message, state: FSMContext):
    data = await state.get_data()
    platform = data.get("platform")
    service = data.get("service")
    amount = message.text
    text = f"🌐 Платформа: {platform}\n🚀 Услуга: {service}\n👥 Количество: {amount}\n\n❗Скопируй текст нажав❗"
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Написать менеджеру", url="https://t.me/elbukaevaa")]]
    )
    await message.answer(text, reply_markup=kb)
    await state.clear()

if __name__ == "__main__":
    asyncio.run(dp.start_polling(bot))