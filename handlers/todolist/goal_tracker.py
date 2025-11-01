from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from db.manager import GoalTrackerManager
import sys
from data.state import user_mode

goal_tracker_router = Router()
goal = GoalTrackerManager()

def goal_traker_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='☑️ Отметить прогресс'),
                KeyboardButton(text='📋 Результат')
            ],
            [
                KeyboardButton(text='📈 Статистика'),
                KeyboardButton(text='➕ Добавить трекер')
            ],
            [
                KeyboardButton(text='✏️ Редактировать трекер')
            ],
            [
                KeyboardButton(text='🔙 Назад'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''📌 Добро пожаловать в *Трекер целей*!

Здесь ты можешь:

• ☑️ Отметить прогресс
• 📋 Посмотреть результаты
• 📈 Посмотреть статистику (за всё время)
• ➕ Добавить трекер 
• ✏️ Редактировать цели (сменить ник или удалить)
• 🔙 🏠 Навигация (Назад/Домой)
    
Каждый день — это вызов на твоём пути. Контролируй его со мной 💪'''
    return text, markup

SYSTEM_BUTTONS = {
    '☑️ Отметить прогресс',
    '📋 Результат',
    '📈 Статистика',
    '➕ Добавить трекер',
    '✏️ Редактировать трекер',
    '🔙 Назад',
    '🏠 Домой'
}

@goal_tracker_router.message(F.text == '☑️ Отметить прогресс')
async def prompt_mark_done(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'goal':
        return
    tasks = goal.list(user_id)
    if not tasks:
        await message.answer("📭 У тебя пока нет задач.")
        return
    reset_goal_flag(user_id)
    user_mode[user_id]['mark'] = True
    user_mode[user_id]['goal_ids'] = [task[0] for task in tasks]
    tracker_text = '📋 Твои цели:\n\n'
    tracker_text += f'`{'ЦЕЛЬ':<4} | Пн Вт Ср Чт Пт Сб Вс | {'НЕД':>3}`\n'
    tracker_text += '—' * 30 + '\n'

    for i, goal_data in enumerate(tasks, start=1):
        goal_id, _, short_name, _, total_weeks = goal_data
        current_week = goal.get_max_week_number(goal_id)

        if current_week > total_weeks:
            continue
        progress_list = goal.get_week_progress(goal_id, current_week)
        progress_map = {day: '🔲' for day in range(7)}

        for day_of_week, status in progress_list:
            progress_map[day_of_week] = status

        status_line = ''.join([f'|{progress_map[day]}' for day in range(7)]) + '|'
        goal_label = f"{i} {short_name}"

        tracker_text += (
            f"`{goal_label:<5}`"
            f" {status_line}"     
            f" `{current_week:>3}`\n"  
        )

    await message.answer(tracker_text, parse_mode=ParseMode.MARKDOWN)

@goal_tracker_router.message(F.text == '📋 Результат')
async def show_goal(message: Message):
    user_id = message.from_user.id

    if user_mode.get(message.from_user.id, {}).get('mode') !='goal':
        return 
    
    reset_goal_flag(user_id)
    tasks = goal.list(message.from_user.id)

    if not tasks:
        await message.answer('📭 У тебя пока нет задач.')
        return
    
    tracker_text = '📋 Твои цели:\n\n'
    tracker_text += f'`{'ЦЕЛЬ':<4} | Пн Вт Ср Чт Пт Сб Вс | {'НЕД':>3}`\n'
    tracker_text += '—' * 30 + '\n'

    for i, goal_data in enumerate(tasks, start=1):
        goal_id, _, short_name, _, total_weeks = goal_data
        current_week = goal.get_max_week_number(goal_id)

        if current_week > total_weeks:
            continue
        progress_list = goal.get_week_progress(goal_id, current_week)
        progress_map = {day: '🔲' for day in range(7)}

        for day_of_week, status in progress_list:
            progress_map[day_of_week] = status

        status_line = ''.join([f'|{progress_map[day]}' for day in range(7)]) + '|'
        goal_label = f"{i} {short_name}"

        tracker_text += (
            f"`{goal_label:<5}`"
            f" {status_line}"     
            f" `{current_week:>3}`\n"  
        )

    await message.answer(tracker_text, parse_mode=ParseMode.MARKDOWN)

@goal_tracker_router.message(F.text == '📈 Статистика')
async def status_goal_tracker(message: Message):


@goal_tracker_router.message(F.text == '➕ Добавить трекер')
async def prompt_add_goal(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'goal':
        return
    reset_goal_flag(user_id)
    user_mode[user_id]['add'] = True
    await message.answer('✍️ Напиши текст:')

@goal_tracker_router.message(F.text == '✏️ Редактировать трекер')
async def prompt_edit_goal(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'goal':
        return
    tasks = goal.list(user_id)
    if not tasks:
        await message.answer('📭 У тебя пока нет задач.')
        return
    reset_goal_flag(user_id)
    user_mode[user_id]['edit'] = 'awaiting_task_id'
    user_mode[user_id]['goal_ids'] = [task[0] for task in tasks]
    tracker_text = '✏️ Напиши номер цели, которую хочешь изменить:\n\n'

    tracker_text += f'`{'ЦЕЛЬ':<4} | Пн Вт Ср Чт Пт Сб Вс | {'НЕД':>3}`\n'
    tracker_text += '—' * 30 + '\n'

    for i, goal_data in enumerate(tasks, start=1):
        goal_id, _, short_name, _, total_weeks = goal_data
        current_week = goal.get_max_week_number(goal_id)

        if current_week > total_weeks:
            continue
        progress_list = goal.get_week_progress(goal_id, current_week)
        progress_map = {day: '🔲' for day in range(7)}

        for day_of_week, status in progress_list:
            progress_map[day_of_week] = status

        status_line = ''.join([f'|{progress_map[day]}' for day in range(7)]) + '|'
        goal_label = f"{i} {short_name}"

        tracker_text += (
            f"`{goal_label:<5}`"
            f" {status_line}"     
            f" `{current_week:>3}`\n"  
        )

    await message.answer(tracker_text, parse_mode=ParseMode.MARKDOWN)


@goal_tracker_router.message(F.text == '🔙 Назад')   
async def go_back(message: Message):
    user_id = message.from_user.id
    reset_goal_flag(user_id)
    if user_id in user_mode and 'mode' in user_mode[user_id]:
        user_mode[user_id]['mode'] = None
    from handlers.todolist.tasks_menu import tasks_keyboard
    markup = tasks_keyboard()[1]
    await message.answer('🔙 Возвращаемся в меню задач!', reply_markup=markup)

@goal_tracker_router.message(F.text =='🏠 Домой')
async def go_home(message: Message):
    reset_goal_flag(message.from_user.id)
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    markup = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=markup)

def reset_goal_flag(user_id):
    if user_id in user_mode:
        user_mode[user_id].pop('add', None)
        user_mode[user_id].pop('edit', None)
        user_mode[user_id].pop('mark', None)
        user_mode[user_id].pop('unmark', None)
        user_mode[user_id].pop('delete', None)
        user_mode[user_id].pop('task_ids', None)

@goal_tracker_router.message()
async def catch_input(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()
    if not text:
        return 
    
    mode = user_mode.get(user_id, {})

    if text in SYSTEM_BUTTONS:
        return 
    
    if mode.get('section') != 'todolist' or mode.get('mode') != 'goal':
        return
    
