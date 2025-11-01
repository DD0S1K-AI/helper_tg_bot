from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
import sys
from data.state import user_mode

game_router = Router() 

@game_router.message(F.text.regexp('🎲 Игры'))
async def enter_games(message: Message):
    user_mode[message.from_user.id] = {
        'section': 'game',
        'game': None
    }

    text, markup = games_keyboard()
    await message.answer(text, parse_mode = ParseMode.HTML, reply_markup = markup)

def games_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🎯 Угадай число')],
            [KeyboardButton(text='🪨-✂️-📄')],
            [KeyboardButton(text='🏠 Домой')]
        ],
        resize_keyboard=True
    )
    
    text = '''🎮 <b>Да начнутся игры!</b>

Выбирай игру 
и пусть победит сильнейший! 

• 🎯 Угадай число
• 🪨 Камень ✂️Ножницы📄Бумага
• 🏠 Домой

Удачи! ✨
<b>Выбирай кнопку ниже ↓</b>'''
    return text, markup


@game_router.message(F.text == '🎯 Угадай число')
async def guess_number(message: Message):
    user_mode[message.from_user.id]['game'] = 'guess_number'
    from handlers.games.guess_number import guess_keyboard
    text, markup = guess_keyboard()
    await message.answer(text, parse_mode = ParseMode.HTML, reply_markup = markup)
@game_router.message(F.text == '🪨-✂️-📄')
async def rps(message: Message):
    user_mode[message.from_user.id]['game'] = 'rps'
    from handlers.games.rps import rps_keyboard
    text, markup = rps_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup = markup)
@game_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    kb = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=kb)