import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

# Настройки
BOT_TOKEN = "8396762451:AAG1urWZSeKjYkhJy56nCSEvHhXCC7KLvmo"  # Получите у @BotFather
ADMIN_ID = 1511989875  # Ваш Telegram ID

# Включаем логирование
logging.basicConfig(level=logging.INFO)

# Инициализация бота и диспетчера
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


# Состояния для FSM (конечный автомат)
class OrderStates(StatesGroup):
    waiting_name = State()
    waiting_order = State()
    waiting_address = State()
    waiting_phone = State()


# Главная клавиатура
def get_main_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Новый заказ")],
            [KeyboardButton(text="❓ Помощь")]
        ],
        resize_keyboard=True
    )
    return keyboard


@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "👋 Добро пожаловать в бот для заказа продуктов!\n\n"
        "Нажмите '📋 Новый заказ' чтобы начать оформление.",
        reply_markup=get_main_keyboard()
    )


@dp.message(F.text == "📋 Новый заказ")
async def start_order(message: Message, state: FSMContext):
    await message.answer(
        "👤 Пожалуйста, укажите ваше имя и фамилию:"
    )
    await state.set_state(OrderStates.waiting_name)


@dp.message(OrderStates.waiting_name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer(
        "🛒 Отлично! Теперь напишите список продуктов, которые хотите заказать:\n"
        "Пример: 'молоко 2л, хлеб 1шт, яблоки 1кг'"
    )
    await state.set_state(OrderStates.waiting_order)


@dp.message(OrderStates.waiting_order)
async def process_order(message: Message, state: FSMContext):
    await state.update_data(order=message.text)
    await message.answer(
        "📍 Укажите адрес доставки:\n"
        "Пример: 'г. Казань, ул. Ленина 10, кв. 5'"
    )
    await state.set_state(OrderStates.waiting_address)


@dp.message(OrderStates.waiting_address)
async def process_address(message: Message, state: FSMContext):
    await state.update_data(address=message.text)
    await message.answer(
        "📞 Укажите номер телефона для связи:"
    )
    await state.set_state(OrderStates.waiting_phone)


@dp.message(OrderStates.waiting_phone)
async def process_phone(message: Message, state: FSMContext):
    # Сохраняем телефон
    await state.update_data(phone=message.text)

    # Получаем все данные заказа
    user_data = await state.get_data()

    # Формируем сообщение для админа
    order_text = (
        f"🆕 НОВЫЙ ЗАКАЗ!\n\n"
        f"👤 Имя: {user_data['name']}\n"
        f"📞 Телефон: {user_data['phone']}\n"
        f"📍 Адрес: {user_data['address']}\n"
        f"🛒 Заказ: {user_data['order']}\n\n"
        f"👤 Пользователь: @{message.from_user.username or 'нет username'} "
        f"(ID: {message.from_user.id})"
    )

    # Отправляем заказ админу
    await bot.send_message(ADMIN_ID, order_text)

    # Подтверждение пользователю
    await message.answer(
        "✅ Спасибо за заказ! Он отправлен администратору.\n"
        "Мы свяжемся с вами в ближайшее время.",
        reply_markup=get_main_keyboard()
    )

    # Сбрасываем состояние
    await state.clear()


@dp.message(F.text == "❓ Помощь")
async def help_handler(message: Message):
    await message.answer(
        "🆘 Как оформить заказ:\n\n"
        "1️⃣ Нажмите '📋 Новый заказ'\n"
        "2️⃣ Укажите ФИО\n"
        "3️⃣ Напишите список продуктов\n"
        "4️⃣ Укажите адрес доставки\n"
        "5️⃣ Укажите телефон\n\n"
        "✅ Готово! Администратор свяжется с вами.",
        reply_markup=get_main_keyboard()
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
