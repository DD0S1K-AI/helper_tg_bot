from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
import requests
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from data.state import user_mode

currency_router = Router()
class CurrencyStates(StatesGroup):
    waiting_for_conversion = State()

def get_cbr_rates():
    try:
        response = requests.get('https://www.cbr.ru/scripts/XML_daily.asp')
        response.encoding = 'utf-8'
        root = ET.fromstring(response.text)

        date = root.attrib['Date']
        rates = {}

        for valute in root.findall('Valute'):
            char_code = valute.find('CharCode').text
            if char_code in ['USD', 'EUR', 'GBP', 'CNY']:
                value = float(valute.find('Value').text.replace(',', '.'))
                nominal = int(valute.find('Nominal').text)
                rates[char_code] = value / nominal
        return rates, date
    except Exception as e:
        print(f"[currency error] {e}")
        return None, None

def currency_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='🧮 Перевод')],
            [KeyboardButton(text='🔄 Обновить')],
            [KeyboardButton(text='🏠 Домой')]
        ],
        resize_keyboard=True
    )
    return markup

@currency_router.message(F.text.regexp('💰 Валюты'))
async def show_currency_menu(message: Message):
    user_mode[message.from_user.id] = 'currency'
    rates, date = get_cbr_rates()
    if rates:
        text = f'''💹 <b>Курсы ЦБ РФ</b>
📅 <i>на {date}</i>

🇺🇸 <b>Доллар (USD):</b> {rates['USD']:.2f} ₽
🇪🇺 <b>Евро (EUR):</b> {rates['EUR']:.2f} ₽
🇨🇳 <b>Юань (CNY):</b> {rates['CNY']:.2f} ₽

<b>Выбирай действие ниже ↓</b>'''
    else:
        text = '❌ Не удалось получить курсы валют\nПопробуйте позже'

    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=currency_keyboard())

@currency_router.message(F.text == '🔄 Обновить')
async def refresh_rates(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'currency':
        return 
    await show_currency_menu(message)

@currency_router.message(F.text == '🧮 Перевод')
async def currency_conversion(message: Message, state: FSMContext):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'currency':
        return 
    await message.answer(
        '🧮 <b>Конвертер валют</b>\n\n'
        'Введите запрос в формате:\n'
        '<code>100 USD RUB</code>\n\n'
        '<b>Примеры:</b>\n'
        '<code>100 USD RUB</code> - 100 долларов в рубли\n'
        '<code>50 EUR USD</code> - 50 евро в доллары\n'
        '<code>1000 CNY EUR</code> - 1000 юаней в евро',
        parse_mode=ParseMode.HTML
    )
    await state.set_state(CurrencyStates.waiting_for_conversion)

@currency_router.message(F.text.regexp(r'^\d+(\.\d+)?\s+[A-Z]{3}\s+[A-Z]{3}$'))
async def convert_currency(message: Message, state: FSMContext):
    try:
        amount, from_curr, to_curr = message.text.split()
        amount = float(amount)

        rates, _ = get_cbr_rates()

        if not rates:
            await message.answer('❌ Не удалось получить курсы валют')
            return 
        
        if from_curr == 'RUB':
            result = amount / rates[to_curr]
        elif to_curr == 'RUB':
            result = amount * rates[from_curr]
        else:
            result = (amount * rates[from_curr]) / rates[to_curr]

        await message.answer(f'💱 <b>Результат:</b>\n{amount} {from_curr} = {result:.2f} {to_curr}', parse_mode=ParseMode.HTML)
    except Exception as e:
        await message.answer('❌ Ошибка конвертации. Проверьте формат ввода.')
    await state.clear()

@currency_router.message(F.text =='🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    markup = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=markup)