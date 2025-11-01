from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
import requests
import sys
from config import TOKEN_OPEN_WEATHER
from data.state import user_mode


weather_router = Router()

weather_api = TOKEN_OPEN_WEATHER

def weather_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🏙️ Владивосток (погода)'),
                KeyboardButton(text='🏡 Тимофеевка (погода)'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''☀️ <b>Погода на сегодня</b>

Выбери город из предложенных.'''
    return text, markup

@weather_router.message(F.text.regexp('🌤️ Погода'))
async def show_weather_menu(message: Message):
    user_mode[message.from_user.id] = 'weather'
    text, markup = weather_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=markup)

@weather_router.message(F.text.in_({'🏙️ Владивосток (погода)', '🏡 Тимофеевка (погода)'}))
async def show_fixed_weather(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'weather':
        return
    city_map = {
        '🏙️ Владивосток (погода)': 'Vladivostok',
        '🏡 Тимофеевка (погода)': 'Olga'
    }
    city_query = city_map.get(message.text)
    if not city_query:
        await message.answer(f'❌ Не удалось определить город из текста: "{message.text}"')
        return
    
    weather_data = get_current_weather(city_query)
    
    if weather_data:
        response = f'''🏙️ <b>{weather_data['city']}</b>

🌡️ Температура: <b>{weather_data['temp']}°C</b>
🤔 Ощущается как: {weather_data['feels_like']}°C
☁️ Погода: {weather_data['description'].capitalize()}
💧 Влажность: {weather_data['humidity']}%
💨 Ветер: {weather_data['wind']} м/с
📈 Давление: {weather_data['pressure']} гПа
🧭 Направление ветра: {weather_data['wind_deg']}°
🌅 Восход: {weather_data['sunrise']}
🌇 Закат: {weather_data['sunset']}'''
    else:
        response = f'❌ Не удалось получить погоду для населённого пункта "{message.text}"'
    
    await message.answer(response, parse_mode=ParseMode.HTML)

def get_current_weather(city):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={weather_api}&units=metric&lang=ru"
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200:
            from datetime import datetime

            sunrise = datetime.fromtimestamp(data['sys']['sunrise']).strftime('%H:%M')
            sunset = datetime.fromtimestamp(data['sys']['sunset']).strftime('%H:%M')

            return {
                'city': data['name'],
                'temp': round(data['main']['temp']),
                'feels_like': round(data['main']['feels_like']),
                'description': data['weather'][0]['description'],
                'humidity': data['main']['humidity'],
                'wind': data['wind']['speed'],
                'wind_deg': data['wind'].get('deg', 0),
                'pressure': data['main']['pressure'],
                'sunrise': sunrise,
                'sunset': sunset
            }
        return None
    except Exception as e:
        print(f"[weather error] {e}")
        return None

@weather_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    kb = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=kb)