import sys
import json
import os
import re
import pytz
from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from aiogram.dispatcher.event.bases import SkipHandler
from datetime import datetime, timedelta, time 
from data.state import user_mode

clock_router = Router()

def load_cities():
    try:
        file_path = os.path.join('data', 'timezones.json')
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            return data['cities']
    except FileNotFoundError:
        os.makedirs('data', exist_ok=True)
        base_cities = {
            'владивосток': 'Asia/Vladivostok',
            'москва': 'Europe/Moscow',
            'токио': 'Asia/Tokyo',
            'пекин': 'Asia/Shanghai'
        }
        save_cities(base_cities)
        return base_cities
    
def save_cities(cities):
    file_path = os.path.join('data', 'timezones.json')
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump({'cities': cities}, file, ensure_ascii=False, indent=2)

CITY_TO_TIMEZONE = load_cities()

def clock_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🌏 Выбрать город'),
                KeyboardButton(text='⏱️ Расчет времени')
            ],
            [
                KeyboardButton(text='➕ Добавить город'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''⏰ <b>Я мастер времени</b>
Текущее время:
• Владивосток: ''' + datetime.now(pytz.timezone('Asia/Vladivostok')).strftime('%H:%M')+ '''
• Москва: ''' + datetime.now(pytz.timezone('Europe/Moscow')).strftime('%H:%M')+ '''
• Токио: ''' + datetime.now(pytz.timezone('Asia/Tokyo')).strftime('%H:%M')+ '''
• Пекин: ''' + datetime.now(pytz.timezone('Asia/Shanghai')).strftime('%H:%M')+ '''
• Вашингтон: ''' + datetime.now(pytz.timezone('America/New_York')).strftime('%H:%M')+ '''

• 🌏 <b>Выбрать город</b> - узнать время в любом городе мира
• ⏱️ <b>Расчет времени</b> - Расчитай время в пути между поясами
• ➕ <b>Добавить город</b> - Добавь свой любимый город в список быстрого доступа

Выбери кнопку ниже ↓'''
    return text, markup

@clock_router.message(F.text.regexp('🕐 Время'))
async def show_clock_menu(message: Message):
    user_mode[message.from_user.id] = {'section': 'clock'}
    text, markup = clock_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=markup)
@clock_router.message(F.text == '🌏 Выбрать город')
async def choose_city(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id, {}).get('section') != 'clock':
        return
    user_mode[user_id]['awaiting_city'] = True
    text = 'Введите название города (например: Москва)'
    await message.answer(text)

@clock_router.message(F.text == '⏱️ Расчет времени')
async def calculate_time(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id, {}).get('section') != 'clock':
        return
    user_mode[user_id].pop('awaiting_city', None)
    text = '''⏱️ <b>Я умею считать время</b>

Введите два города:
Пример: 
<code>Москва Токио 14:30 06:15</code>
<code>Владивосток Москва 08:00 12:00</code>

<i>Время указывайте в 24-часовом формате ЧЧ:ММ</i>'''

    await message.answer(text, parse_mode=ParseMode.HTML)

def calculate_flight_time(departure_city, arrival_city, departure_time_str, arrival_time_str):
    try:
        departure_tz = pytz.timezone(CITY_TO_TIMEZONE[departure_city.lower()])
        arrival_tz = pytz.timezone(CITY_TO_TIMEZONE[arrival_city.lower()])
        departure_time = datetime.strptime(departure_time_str, '%H:%M').time()
        arrival_time = datetime.strptime(arrival_time_str, '%H:%M').time()

        now = datetime.now()
        departure_dt = datetime.combine(now.date(), departure_time)
        arrival_dt = datetime.combine(now.date(), arrival_time)
        departure_dt_tz = departure_tz.localize(departure_dt)
        arrival_dt_tz = arrival_tz.localize(arrival_dt)

        if arrival_dt_tz < departure_dt_tz:
            arrival_dt_tz += timedelta(days=1)

        flight_duration = arrival_dt_tz - departure_dt_tz
        return flight_duration, departure_dt_tz, arrival_dt_tz
    except Exception as e:
        print(f"[clock error] {e}")
        return None,None,None

def format_duration(duration):
    total_seconds = int(duration.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60

    if hours == 0:
        return f'{minutes} минут'
    elif minutes == 0:
        return f'{hours} часов'
    else:
        return f'{hours} часов {minutes} минут'
@clock_router.message(F.text.regexp(r'^[а-яёa-z-]+\s+[а-яёa-z-]+\s+(\d{1,2}:\d{2})\s+(\d{1,2}:\d{2})$', flags=re.IGNORECASE))
async def handle_flight_time(message: Message):
    try:
        parts = message.text.split()
        if len(parts) !=4:
            await message.answer('❌ Неверный формат. Используйте: <code>Город1 Город2 ЧЧ:ММ ЧЧ:ММ</code>', parse_mode=ParseMode.HTML)
            return 
        departure_city, arrival_city, departure_time, arrival_time = parts

        if departure_city.lower() not in CITY_TO_TIMEZONE:
            await message.answer(f'❌ Город "{departure_city}" не найден в базе. Добавьте его через "➕ Добавить город"')
            return
        if arrival_city.lower() not in CITY_TO_TIMEZONE:
            await message.answer(f'❌ Город "{arrival_city}" не найден в базе. Добавьте его через "➕ Добавить город"')
            return 
        time_pattern = re.compile(r'^([0-1]?[0-9]|2[0-3]):([0-5][0-9])$')
        if not time_pattern.match(departure_time) or not time_pattern.match(arrival_time):
            await message.answer('❌ Неверный формат времени. Используйте ЧЧ:ММ (например: 14:30)')
            return
        flight_duration, departure_dt,arrival_dt = calculate_flight_time(departure_city, arrival_city, departure_time, arrival_time)
        if flight_duration is None:
            await message.answer('❌ Ошибка при расчете времени полета')
            return
        response = f'''✈️ <b>Результат расчета:</b>
        
🏁 <b>Вылет:</b> {departure_city.capitalize()}
⏰ <b>Время:</b> {departure_dt.strftime('%H:%M')} ({CITY_TO_TIMEZONE[departure_city.lower()]})

🏁 <b>Прилет:</b> {arrival_city.capitalize()}
⏰ <b>Время:</b> {arrival_dt.strftime('%H:%M')} ({CITY_TO_TIMEZONE[arrival_city.lower()]})

⏱️ <b>Время в пути:</b> {format_duration(flight_duration)}

📅 <b>Дата прилета:</b> {arrival_dt.strftime('%d.%m.%Y')}'''
        
        await message.answer(response, parse_mode=ParseMode.HTML)

    except Exception as e:
        await message.answer('❌ Ошибка при обработке запроса. Проверьте правильность введенных данных')
        

@clock_router.message(F.text == '➕ Добавить город')
async def add_city(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id, {}).get('section') != 'clock':
        return
    user_mode[user_id].pop('awaiting_city', None)
    text = '''➕ <b>Добавление города</b>
    
Введите название города и его часовой пояс:
<b>Пример:</b>
<code>Осака Asia/Tokyo</code>
<code>Милан Europe/Rome</code>
<code>Пекин Asia/Shanghai</code>

<i>Часоввой пояс можно найти через Google</i>
<i>Или посмотреть список тут: https://en.wikipedia.org/wiki/List_of_tz_database_time_zones</i>'''
    await message.answer(text, parse_mode=ParseMode.HTML)

@clock_router.message(F.text.regexp(r'^[а-яёa-z-]+\s+(?:Asia|Europe|America|Pacific|Atlantic|Indian|Antarctica)/[a-z_-]+$', flags=re.IGNORECASE))
async def handle_add_city(message: Message):
    try:
        city_name, timezone = message.text.split(' ', 1)
        city_name = city_name.lower().strip()
        timezone = timezone.strip()

        if city_name in CITY_TO_TIMEZONE:
            current_tz = CITY_TO_TIMEZONE[city_name]
            await message.answer(
                f'❌ Город "{city_name.capitalize()}" уже есть в базе!\n'
                f'Текущий часовой пояс: {current_tz}',
                parse_mode=ParseMode.HTML
            )
            return
        try:
            pytz.timezone(timezone)
        except:
            await message.answer('❌ Неверный часовой пояс')
            return
        
        CITY_TO_TIMEZONE[city_name] = timezone
        save_cities(CITY_TO_TIMEZONE)

        await message.answer(
            f'✅ Город "{city_name.capitalize()}" добавлен!\n'
            f'Часовой пояс: {timezone}',
            parse_mode=ParseMode.HTML
        )
    except Exception as e:
        await message.answer('❌ Ошибка формата. Используйте: <code>Город ЧасовойПояс</code>', parse_mode=ParseMode.HTML)

@clock_router.message(F.text.regexp(r'^[а-яёa-z-]+$', flags=re.IGNORECASE))
async def handle_city_input(message: Message):
    user_id = message.from_user.id
    current_mode = user_mode.get(user_id, {})
    if current_mode.get('section') != 'clock' or not current_mode.get('awaiting_city'):
        raise SkipHandler
    text = message.text.strip().lower()
    
    button_texts = [btn.text.lower() for row in clock_keyboard()[1].keyboard for btn in row]
    
    if text in button_texts:
        current_mode.pop('awaiting_city', None)
        return

    if text in CITY_TO_TIMEZONE:
        timezone_str = CITY_TO_TIMEZONE[text]
        city_name = text.capitalize()
        current_mode.pop('awaiting_city', None)

        try:
            tz = pytz.timezone(timezone_str)
            time = datetime.now(tz).strftime('%H:%M')
            await message.answer(f'🌍 <b>{city_name}</b>\n🕐 {time}', parse_mode=ParseMode.HTML)
        except:
            await message.answer('❌ Ошибка при получении времени для этого города. Пожалуйста, проверьте правильность часового пояса.')
    else:
        current_mode.pop('awaiting_city', None)
        text, markup = clock_keyboard()
        await message.answer(
            f'❌ Город "{text.capitalize()}" не найден\n\n'
            'Нажмите кнопку "➕ Добавить город" чтобы добавить новый город',
            reply_markup=markup
        )

@clock_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    kb = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=kb)



