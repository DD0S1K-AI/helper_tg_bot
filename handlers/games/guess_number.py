from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
import sys
from random import randint
from data.state import user_mode

guess_router = Router()
active_games = {}

class GuessGame:
    def __init__(self):
        self.reset_game()

    def reset_game(self):
        self.bot = randint(1, 100)
        self.endless_count = 0
        self.five_count = 5
        self.ten_count = 10

    def check_number_endless(self, user_number):
        self.endless_count += 1
        if user_number < self.bot:
            return '🔽 Маловато будет, попробуй еще разок'
        elif user_number > self.bot:
            return '🔼 Переборщил, попробуй еще разок'
        elif user_number == self.bot:
            return f'🎯 Поздравляю, ты угадал! Количество попыток: {self.endless_count}'
        else:
            return '🌀 Чет я завис!'

    def check_number_five(self, user_number):
        attempts_used = 5 - self.five_count + 1
        self.five_count -= 1
        if self.five_count == 0:
            return f'☠️ Ты проиграл! Я загадал число {self.bot}'
        elif user_number < self.bot:
            return f'🔽 Маловато будет, попробуй еще разок.Осталось попыток: {self.five_count}'
        elif user_number > self.bot:
            return f'🔼 Переборщил, попробуй еще разок. Осталось попыток: {self.five_count}'
        elif user_number == self.bot:
            return f'🎯Поздравляю, ты угадал! Потрачено попыток: {attempts_used}'
        else:
            return '🌀 Чет я завис!'
    
    def check_number_ten(self, user_number):
        attempts_used = 10 - self.ten_count + 1
        self.ten_count -= 1
        if self.ten_count == 0:
            return f'☠️ Ты проиграл! Я загадал число {self.bot}'
        elif user_number < self.bot:
            return f'🔽 Маловато будет, попробуй еще разок.Осталось попыток: {self.ten_count}'
        elif user_number > self.bot:
            return f'🔼 Переборщил, попробуй еще разок. Осталось попыток: {self.ten_count}'
        elif user_number == self.bot:
            return f'🎯Поздравляю, ты угадал! Потрачено попыток: {attempts_used}'
        else:
            return '🌀 Чет я завис!'
    
def guess_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='♾️ Бесконечный режим'),
                KeyboardButton(text='⭐ 10 попыток'),
                KeyboardButton(text='🔥 5 попыток')
            ],
            [
                KeyboardButton(text='↩️ Назад'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''🎯 <b>Добро пожаловать в "Угадай число"!</b>

Я загадал число от 1 до 100, а ты попробуй угадать!

📊 <b>Уровни сложности:</b>
• ♾️ <b>Бесконечный</b> - угадывай пока не надоест
• ⭐ <b>10 попыток</b> - золотая середина
• 🔥 <b>5 попыток</b> - для настоящих экстрасенсов

🎮 <b>Как играть:</b>
Просто вводи числа, а я буду подсказывать:
🔼 - твое число МЕНЬШЕ загаданного
🔽 - твое число БОЛЬШЕ загаданного
🎯 - ПОПАЛ в точку!

<b>Выбирай уровень и начинаем! ↓</b>'''
    return text, markup

@guess_router.message(F.text.in_({'♾️ Бесконечный режим', '⭐ 10 попыток', '🔥 5 попыток'}))
async def handle_guess(message: Message):
    if user_mode.get(message.from_user.id, {}).get('game') != 'guess_number':
        return
    chat_id = message.chat.id
    
    if message.text == '♾️ Бесконечный режим':
        active_games[chat_id] = {'game': GuessGame(), 'mode': 'endless'}
        await message.answer('♾️ Выбран бесконечный режим! Вводи число от 1 до 100:')
    elif message.text == '⭐ 10 попыток':
        active_games[chat_id] = {'game': GuessGame(), 'mode': 'ten'}
        await message.answer('⭐ У тебя 10 попыток! Вводи число от 1 до 100:')
    elif message.text == '🔥 5 попыток':
        active_games[chat_id] = {'game': GuessGame(), 'mode': 'five'}
        await message.answer('🔥 У тебя 5 попыток! Вводи число от 1 до 100:')

@guess_router.message(F.text == '↩️ Назад')   
async def go_back(message: Message):
    chat_id = message.chat.id
    if chat_id in active_games:
        del active_games[chat_id]

    user_id = message.from_user.id
    if user_id in user_mode and 'game' in user_mode[user_id]:
        user_mode[user_id]['game'] = None
    from handlers.games.menu_game import games_keyboard
    markup = games_keyboard()[1]
    await message.answer('↩️ Возвращаемся в меню игр!', reply_markup=markup)
@guess_router.message(F.text =='🏠 Домой')
async def go_home(message: Message):
    chat_id = message.chat.id
    if chat_id in active_games:
        del active_games[chat_id]
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    markup = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=markup)

@guess_router.message(lambda msg: 
    msg.text and msg.text.isdigit() and msg.chat.id in active_games
)
async def process_guess(message: Message):
    chat_id = message.chat.id
    
    try:
        user_number = int(message.text)
        game_data = active_games[chat_id]
        game = game_data['game']
        mode = game_data['mode']

        if mode == 'endless':
            result = game.check_number_endless(user_number)
        elif mode == 'five':
            result = game.check_number_five(user_number)
        elif mode == 'ten':
            result = game.check_number_ten(user_number)
        
        await message.answer(result)

        if '🎯' in result or '☠️' in result:
            del active_games[chat_id]
    except ValueError:
        await message.answer('❗Пожалуйста, вводи только числа от 1 до 100')
        
