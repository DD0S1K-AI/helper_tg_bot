from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
import sys
import random
from data.state import user_mode

rps_router = Router()

def rps_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🪨 Камень'),
                KeyboardButton(text='📄 Бумага'),
                KeyboardButton(text='✂️ Ножницы')
            ],
            [
                KeyboardButton(text='↩️ Назад'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''🎮 <b>Камень-Ножницы-Бумага</b>

Правила:
🪨 Камень бьёт ✂️ Ножницы
✂️ Ножницы бьют 📄 Бумагу  
📄 Бумага бьёт 🪨 Камень

<b>Выбирай свой ход!</b>'''
    return text, markup

@rps_router.message(F.text.in_({'🪨 Камень', '📄 Бумага', '✂️ Ножницы'}))
async def rps_game(message: Message):
    if user_mode.get(message.from_user.id, {}).get('game') != 'rps':
        return
    user_choice = message.text
    bot_choice = random.choice(['🪨 Камень', '📄 Бумага', '✂️ Ножницы'])

    if user_choice == bot_choice:
        result = '🤝 <b>Ничья!</b>'
    elif (user_choice == '🪨 Камень' and bot_choice == '✂️ Ножницы') or \
         (user_choice == '✂️ Ножницы' and bot_choice == '📄 Бумага') or \
         (user_choice == '📄 Бумага' and bot_choice == '🪨 Камень'):
        result = '🎉 <b>Ты победил!</b>'
    else:
        result = '💀 <b>Бот победил!</b>'
    
    text = f'''{result}

Ты выбрал: {user_choice}
Я выбрал: {bot_choice}'''
    
    await message.answer(text, parse_mode=ParseMode.HTML)

@rps_router.message(F.text == '↩️ Назад')
async def go_back(message: Message):
    user_id = message.from_user.id
    if user_id in user_mode and 'game' in user_mode[user_id]:
        user_mode[user_id]['game'] = None
    from handlers.games.menu_game import games_keyboard
    markup = games_keyboard()[1]
    await message.answer('↩️ Возвращаемся в меню игр!', reply_markup = markup)

@rps_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    markup = main_mod.main_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=markup)

        