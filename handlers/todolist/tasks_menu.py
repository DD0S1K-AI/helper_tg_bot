from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from data.state import user_mode
import sys

tasks_router = Router()

@tasks_router.message(F.text == '✅ Задачи')
async def enter_tasks(message: Message):
    user_mode[message.from_user.id] = {
        'section': 'todolist',
        'mode': None
    }
    text, markup = tasks_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=markup)

def tasks_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='📌 Задачи на день'),
                KeyboardButton(text='📝 Трекер целей')
            ],
            [
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''Йо! 👊 Готов взять контроль над хаосом?

•📌 *Задачи на день* — для всего, что надо сделать сегодня. Быстро, чётко, без лишнего.    
•📝 *Трекер целей* — для тех, кто играет в долгую. Прокачивай себя по месяцам и не сдавайся.

Выбирай режим — и покажи, кто тут хозяин времени 🔥'''
    return text, markup

@tasks_router.message(F.text == '📌 Задачи на день')
async def daily_tasks(message: Message):
    user_mode[message.from_user.id]['mode'] = 'daily'
    from handlers.todolist.daily_task import daily_tasks_keyboard
    text, markup = daily_tasks_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=markup)
@tasks_router.message(F.text == '📝 Трекер целей')
async def goal_tracker(message: Message):
    #from handlers.todolist.goal_tracker import goal_tracker_router
    #text, markup = goal_tracker_router()
    await message.answer('Скоро будет.....')
@tasks_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    kb = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=kb)