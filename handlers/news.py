from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
import sys
from data.state import user_mode
import requests
from bs4 import BeautifulSoup
from requests.exceptions import RequestException, HTTPError
from urllib.parse import urljoin

news_router = Router()


@news_router.message(F.text.regexp('📰 Новости'))
async def enter_news(message: Message):
    user_mode[message.from_user.id] = 'news'
    text, markup = news_keyboard()
    await message.answer(text, parse_mode=ParseMode.HTML, reply_markup=markup)

def news_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='🧵 Lenta.ru')
            ],
            [
                KeyboardButton(text='💼 Коммерсантъ')
            ],
            [
                KeyboardButton(text='🗞️ РИА Новости')
            ],
            [
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''👽 Связь установлена.
Ты здесь не за мнением — ты здесь за фактами.

Выбирай источник:
• 🗞️ РИА Новости
• 🧵 Лента.ру
• 💼 Коммерсантъ

🛰️ Я не интерпретирую. Я не фильтрую. Я просто показываю, что они пишут.
Дальше — решаешь ты.'''
    return text, markup

headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

@news_router.message(F.text == '🏠 Домой')
async def go_home(message: Message):
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    kb = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=kb)

def get_lenta():
    url = 'https://lenta.ru/parts/news/'
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
    except requests.RequestException:
        return '⚠️ Lenta.ru недоступен. Источник не отвечает.'

    soup = BeautifulSoup(r.text, 'html.parser')
    items = soup.select('h3.card-full-news__title')
    result = ''
    for i in items[:5]:
        title = i.text.strip()
        parent_link = i.find_parent('a')
        time_tag = i.find_next('time', class_='card-full-news__date')
        time = time_tag.text.strip() if time_tag else '—:—'

        if parent_link and parent_link.has_attr('href'):
            link = 'https://lenta.ru' + parent_link['href']
            result += f'• <b>{time}</b> — <a href="{link}">{title}</a>\n\n'
        else:
            result += f'• <b>{time}</b> — {title}\n'

    return result or '⚠️ Нет доступных новостей на Lenta.ru.'

def get_ria():
    url = 'https://ria.ru/lenta/'
    try:
        r = requests.get(url, timeout=5)
        r.raise_for_status()
    except requests.RequestException:
        return '⚠️ РИА Новости недоступен. Источник не отвечает.'

    soup = BeautifulSoup(r.text, 'html.parser')
    items = soup.select('a.list-item__title')
    result = ''
    for item in items[:5]:
        title = item.text.strip()
        link = item['href']
        time_tag = item.find_next('div', class_='list-item__info-item')
        time = time_tag.text.strip() if time_tag else '—:—'
        result += f'• <b>{time}</b> — <a href="{link}">{title}</a>\n\n'

    return result or '⚠️ Нет доступных новостей на РИА.'

def get_kommersant():
    url = 'https://www.kommersant.ru/lenta?from=all_lenta'
    try:
        r = requests.get(url, timeout=5, headers=headers)
        r.raise_for_status()
    except requests.RequestException:
        return '⚠️ Коммерсантъ недоступен. Источник не отвечает.'
    
    soup = BeautifulSoup(r.text, 'html.parser')
    items = soup.select('a.uho__link')
    result = ''

    for i in items[:5]:
        title = i.text.strip()
        link = 'https://www.kommersant.ru' + i['href']
        time_tag = i.find_next('p', class_='uho__tag')

        if time_tag:
            time_full = time_tag.text.strip()
            if ',' in time_full:
                time = time_full.split(',')[1].strip() 
            else:
                time = '-:-' 
        else:
            time = '-:-'

        result += f'• <b>{time}</b> — <a href="{link}">{title}</a>\n\n'
    return result or '⚠️ Нет доступных новостей на Коммерсанте.'

@news_router.message(F.text == '🧵 Lenta.ru')
async def handle_lenta(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'news':
        return 
    await message.answer(get_lenta(), parse_mode=ParseMode.HTML)

@news_router.message(F.text == '🗞️ РИА Новости')
async def handle_ria(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'news':
        return 
    await message.answer(get_ria(), parse_mode=ParseMode.HTML)
@news_router.message(F.text == '💼 Коммерсантъ')
async def handle_kommersant(message: Message):
    user_id = message.from_user.id
    if user_mode.get(user_id) != 'news':
        return 
    await message.answer(get_kommersant(), parse_mode=ParseMode.HTML)
