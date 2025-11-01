from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import Command
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.enums import ParseMode, ContentType
import asyncio
from config import TG_TOKEN
from data.state import user_mode

bot = Bot(token=TG_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
bot_router = Router()

def bot_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🌤️ Погода'),
                KeyboardButton(text='📰 Новости')
            ],
            [
                KeyboardButton(text='💰 Валюты'),
                KeyboardButton(text='🕐 Время')
            ],
            [
                KeyboardButton(text='🎲 Игры'),
                KeyboardButton(text='✅ Задачи')
            ]
        ],
        resize_keyboard=True
    )
    return markup

@bot_router.message(Command('start'))
async def start(message: Message):
    user_mode.pop(message.from_user.id, None)
    user_name = message.from_user.first_name
    welcome_text = f'''
<b>Привет, {user_name}! 👋</b>

Я твой универсальный помощник!
Вот что я умею:

• 🌤️ <b>Погода</b> - узнай погоду
• 📰 <b>Новости</b> - свежие новости
• 💰 <b>Валюты</b> - курсы валют
• 🕐 <b>Время</b> - время в мире
• 🎲 <b>Игры</b> - поиграем?
• ✅ <b>Задача</b> - управляй задачами

<b>Выбирай кнопку ниже ↓</b>
    '''
    await message.answer(welcome_text, parse_mode = ParseMode.HTML, reply_markup = bot_keyboard())

@bot_router.message(
    F.content_type.in_([
        ContentType.PHOTO,
        ContentType.VIDEO, 
        ContentType.VOICE, 
        ContentType.STICKER,
        ContentType.ANIMATION,
        ContentType.DOCUMENT,
        ContentType.AUDIO,
        ContentType.VIDEO_NOTE, 
        ContentType.CONTACT
    ]),
)

async def catch_unhandled_media(message: Message):
    await message.answer(
        '😈 Не балуйся! Я бот-работяга, мне нужен текст или кнопка. Все эти твои стикеры меня смущают!',
        parse_mode=ParseMode.MARKDOWN
    )

if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.INFO)
    
    
    from db.init import init_db
    init_db()
    
    
    from handlers.weather import weather_router
    from handlers.news import news_router
    from handlers.currency import currency_router
    from handlers.clock import clock_router
    from handlers.games.menu_game import game_router
    from handlers.games.guess_number import guess_router
    from handlers.games.rps import rps_router
    from handlers.todolist.tasks_menu import tasks_router
    from handlers.todolist.daily_task import daily_task_router
    #from handlers.todolist.goal_tracker import goal_tracker_router


    dp.include_router(bot_router)
    dp.include_router(weather_router)
    dp.include_router(news_router)
    dp.include_router(currency_router) 
    dp.include_router(clock_router)
    dp.include_router(game_router)  
    dp.include_router(guess_router)  
    dp.include_router(rps_router)       
    dp.include_router(tasks_router)  
    dp.include_router(daily_task_router) 
    #dp.include_router(goal_tracker_router) 
    
    asyncio.run(dp.start_polling(bot))
    print('✅Бот запущен✅')



