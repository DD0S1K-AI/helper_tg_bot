from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.enums import ParseMode
from db.manager import DailyTaskManager
import sys
from data.state import user_mode

daily_task_router = Router()
daily = DailyTaskManager()

def daily_tasks_keyboard():
    markup = ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text='📋 Мои задачи'),
                KeyboardButton(text='➕ Добавить задачу')
            ],
            [
                KeyboardButton(text='☑️ Отметить выполненной'),
                KeyboardButton(text='🧽 Снять галочку')
            ],
            [
                KeyboardButton(text='✏️ Редактировать задачу'),
                KeyboardButton(text='🗑️ Удалить задачу')
            ],
            [
                KeyboardButton(text='🔙 Назад'),
                KeyboardButton(text='🏠 Домой')
            ]
        ],
        resize_keyboard=True
    )

    text = '''📌 Добро пожаловать в *Менеджер задач*!

Здесь ты можешь:

• 📋 Посмотреть список дел
• ➕ Добавить новую задачу
• ☑️ Отметить задачу выполненной
• 🧽 Снять галочку, если передумал
• ✏️ Изменить текст задачи
• 🗑️ Удалить ненужное
• 🔙 🏠 Навигация (Назад/Домой)
    
Каждая задача — как чекпоинт на твоём пути. Управляй ими легко и честно 💪'''
    return text, markup

SYSTEM_BUTTONS = {
    '📋 Мои задачи',
    '➕ Добавить задачу',
    '☑️ Отметить выполненной',
    '🧽 Снять галочку',
    '✏️ Редактировать задачу',
    '🗑️ Удалить задачу',
    '🔙 Назад',
    '🏠 Домой'
}

@daily_task_router.message(F.text == '📋 Мои задачи')
async def show_tasks(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    reset_task_flag(user_id)

    tasks = daily.list(message.from_user.id)
    if not tasks:
        await message.answer('📭 У тебя пока нет задач.')
        return 
    text = "📋 Твои задачи:\n\n"
    for i, task in enumerate(tasks, start=1):
        status = "✅" if task[2] else "🔲"
        text += f"{i}. {status} {task[1]}\n"
    await message.answer(text)

@daily_task_router.message(F.text == '➕ Добавить задачу')
async def prompt_add_task(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    reset_task_flag(user_id)
    user_mode[user_id]['add'] = True
    await message.answer('✍️ Напиши текст новой задачи:')

@daily_task_router.message(F.text == '☑️ Отметить выполненной')
async def prompt_mark_done (message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    tasks = daily.list(user_id)
    if not tasks:
        await message.answer("📭 У тебя пока нет задач.")
        return 
    reset_task_flag(user_id)
    user_mode[user_id]['mark'] = True
    user_mode[user_id]['task_ids'] = [task[0] for task in tasks] 
    text = "🔢 Напиши номер задачи, которую хочешь отметить выполненной:\n\n"
    for i, task in enumerate(tasks, start=1):
        status = "✅" if task[2] else "🔲"
        text += f"{i}. {status} {task[1]}\n"
    await message.answer(text)

@daily_task_router.message(F.text == '🧽 Снять галочку')
async def prompt_unmark_done (message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    tasks = daily.list(user_id)
    if not tasks:
        await message.answer("📭 У тебя пока нет задач.")
        return 
    reset_task_flag(user_id)
    user_mode[user_id]['unmark'] = True
    user_mode[user_id]['task_ids'] = [task[0] for task in tasks] 
    text = "🔢 Напиши номер задачи, которую хочешь отметить выполненной:\n\n"
    for i, task in enumerate(tasks, start=1):
        status = "✅" if task[2] else "🔲"
        text += f"{i}. {status} {task[1]}\n"
    await message.answer(text)

@daily_task_router.message(F.text == '✏️ Редактировать задачу')
async def prompt_edit_task(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    tasks = daily.list(user_id)
    if not tasks:
        await message.answer("📭 У тебя пока нет задач.")
        return 
    reset_task_flag(user_id)
    user_mode[user_id]['edit'] = 'awaiting_task_id'
    user_mode[user_id]['task_ids'] = [task[0] for task in tasks]
    text = "✏️ Напиши номер задачи, которую хочешь изменить:\n\n"
    for i, task in enumerate(tasks, start=1):
        status = "✅" if task[2] else "🔲"
        text += f"{i}. {status} {task[1]}\n"
    await message.answer(text)

@daily_task_router.message(F.text == '🗑️ Удалить задачу')
async def prompt_delete_task(message: Message):
    user_id = message.from_user.id
    if user_mode.get(message.from_user.id, {}).get('mode') != 'daily':
        return
    tasks = daily.list(user_id)
    if not tasks:
        await message.answer("📭 У тебя пока нет задач.")
        return 
    reset_task_flag(user_id)
    user_mode[user_id]['delete'] = 'awaiting_task_id'
    user_mode[user_id]['task_ids'] = [task[0] for task in tasks] 
    text = "🗑️ Напиши номер задачи, которую хочешь удалить или слово *Все* для удаления всех задач:\n\n"
    for i, task in enumerate(tasks, start=1):
        status = "✅" if task[2] else "🔲"
        text += f"{i}. {status} {task[1]}\n"
    await message.answer(text,parse_mode=ParseMode.MARKDOWN)

@daily_task_router.message(F.text == '🔙 Назад')   
async def go_back(message: Message):
    user_id = message.from_user.id
    reset_task_flag(user_id)
    if user_id in user_mode and 'mode' in user_mode[user_id]:
        user_mode[user_id]['mode'] = None
    from handlers.todolist.tasks_menu import tasks_keyboard
    markup = tasks_keyboard()[1]
    await message.answer('🔙 Возвращаемся в меню задач!', reply_markup=markup)

@daily_task_router.message(F.text =='🏠 Домой')
async def go_home(message: Message):
    reset_task_flag(message.from_user.id)
    user_mode.pop(message.from_user.id, None)
    main_mod = sys.modules.get('__main__')
    markup = main_mod.bot_keyboard()
    await message.answer('🏠 Возвращаемся домой!!!', reply_markup=markup)

def confirm_delete_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text='✅ Да'), KeyboardButton(text='❌ Нет')]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )

def reset_task_flag(user_id):
    if user_id in user_mode:
        user_mode[user_id].pop('add', None)
        user_mode[user_id].pop('edit', None)
        user_mode[user_id].pop('mark', None)
        user_mode[user_id].pop('unmark', None)
        user_mode[user_id].pop('delete', None)
        user_mode[user_id].pop('task_ids', None)

@daily_task_router.message()
async def catch_input(message: Message):
    user_id = message.from_user.id
    text = message.text.strip()
    if not text:
        return

    
    mode = user_mode.get(user_id, {})

    if text in SYSTEM_BUTTONS:
        return 

    if mode.get('section') != 'todolist' or mode.get('mode') != 'daily':
        return

    if mode.get('edit') == 'awaiting_task_id' and text.isdigit():
        index = int(text) - 1
        task_ids = mode.get('task_ids', [])
        if 0 <= index < len(task_ids):
            task_id = task_ids[index]
            task = daily.get(task_id)
        else:
            task = None

        if task:
            user_mode[user_id]['edit'] = task_id
            await message.answer(f'✏️ Введи новый текст для задачи #{index + 1}:')
        else:
            await message.answer(f"❌ Задача с номером {index + 1} не найдена.")

        return
    if isinstance(mode.get('edit'), int):
        task_id = user_mode[user_id].pop('edit')
        new_text = text.capitalize()
        daily.edit_task(task_id, new_text)
        reset_task_flag(user_id)

        tasks = daily.list(user_id)
        response_text = f'✏️ Задача обновлена на: *"{new_text}"*.\n\n'
        response_text += "📋 Твой актуальный список:\n"
        for i, task_item in enumerate(tasks, start=1):
            status = "✅" if task_item[2] else "🔲"
            response_text += f"{i}. {status} {task_item[1]}\n"
        await message.answer(response_text, parse_mode=ParseMode.MARKDOWN, reply_markup=daily_tasks_keyboard()[1])
        return


    if mode.get('delete') == 'awaiting_task_id':
        is_all_tasks = text.lower() in ('все', 'все.')

        if is_all_tasks:
            user_mode[user_id]['delete'] = 'all'
            await message.answer(
                '🗑️ Подтверждаю: будут удалены **ВСЕ** твои задачи. Напиши ✅ Да для подтверждения.',
                  parse_mode=ParseMode.MARKDOWN, reply_markup=confirm_delete_keyboard()
            )
            return
        elif text.isdigit():
            index = int(text) - 1
            task_ids = mode.get('task_ids', [])
            if 0 <= index < len(task_ids):
                task_id = task_ids[index]
                task = daily.get(task_id)
                if task:
                    user_mode[user_id]['delete'] = task_id
                    await message.answer(f'🗑️ Подтверждаю: задача #{index + 1} будет удалена. Напиши любое слово для подтверждения.', reply_markup=confirm_delete_keyboard())
                else:
                    await message.answer(f"❌ Задача с номером {index + 1} не найдена.")
                return
            else:
                await message.answer(f"❌ Задача с номером {index + 1} не найдена.")
                return
            
    if mode.get('delete') and text in ['✅ Да', '❌ Нет']:
        delete_target = user_mode[user_id].pop('delete')
        if text == '✅ Да':
            if delete_target == 'all':
                daily.delete_all(user_id)
                response_text = '🗑️ Все задачи удалены.'
            elif isinstance(delete_target, int):
                daily.delete(delete_target)
                response_text = '🗑️ Задача удалена.'

            tasks = daily.list(user_id)

            if not tasks:
                 response_text += '\n\n📭 Твой список задач теперь пуст!'
            else:
                response_text += '\n\n📋 Твой актуальный список:\n'
                for i, task_item in enumerate(tasks, start=1):
                    status = "✅" if task_item[2] else "🔲"
                    response_text += f"{i}. {status} {task_item[1]}\n"
                    
            await message.answer(response_text, parse_mode=ParseMode.MARKDOWN, reply_markup=daily_tasks_keyboard()[1])
            
        else:
            await message.answer('🚫 Удаление отменено.', reply_markup=daily_tasks_keyboard()[1])
            
        reset_task_flag(user_id) 
        return


    if mode.get('mark'):
        if text.isdigit():
            index = int(text) - 1
            task_ids = mode.get('task_ids', [])
            if 0 <= index < len(task_ids):
                task_id = task_ids[index]
                task = daily.get(task_id)

                if task:
                    daily.mark_done(task_id)
                    tasks = daily.list(user_id)
                    response_text = f"☑️ Задача #{index + 1} отмечена как выполненная. Ты молодец! 💪 Введи номер следующего выполненного дела.\n\n"
                    response_text += "📋 Актуальный список:\n"
                    for i, t in enumerate(tasks, start=1):
                        status = "✅" if t[2] else "🔲"
                        response_text += f"{i}. {status} {t[1]}\n"
                        
                    await message.answer(response_text)
                else:
                    await message.answer(f"❌ Задача с номером {index + 1} не найдена. Попробуйте снова:")
            else:
                await message.answer(f"❌ Задача с номером {index + 1} не найдена. Попробуйте снова:")
        else:
            await message.answer(f"❌ Пожалуйста, введите *номер* задачи, которую хотите отметить выполненной.", parse_mode=ParseMode.MARKDOWN)
        return

    if mode.get('unmark'):
        if text.isdigit():
            index = int(text) - 1
            task_ids = mode.get('task_ids', [])
            if 0 <= index < len(task_ids):
                task_id = task_ids[index]
                task = daily.get(task_id)

                if task:
                    daily.unmark_done(task_id)
                    reset_task_flag(user_id)
                    tasks = daily.list(user_id)
                    response_text = f"🧽 Галочка снята у задачи #{index + 1}\n\n"
                    response_text += "📋 Твой актуальный список:\n"
                    for i, task_item in enumerate(tasks, start=1):
                         status = "✅" if task_item[2] else "🔲"
                         response_text += f"{i}. {status} {task_item[1]}\n"
                         
                    await message.answer(response_text, reply_markup=daily_tasks_keyboard()[1])
                else:
                    await message.answer(f"❌ Задача с номером {index + 1} не найдена.")
            else:
                await message.answer(f"❌ Задача с номером {index + 1} не найдена.")
        else:
             await message.answer(f"❌ Пожалуйста, введите *номер* задачи, с которой хотите снять галочку.", parse_mode=ParseMode.MARKDOWN)
        return


    if mode.get('add'):
        user_id = message.from_user.id
        new_task_text = text.capitalize()
        daily.add(user_id, new_task_text)
        tasks = daily.list(user_id)
        response_text = f'✅ Задача добавлена: "{new_task_text}". Кидай следующую! \n\n'
        response_text += "📋 Твой актуальный список:\n\n"
        for i, task in enumerate(tasks, start=1):
            status = "✅" if task[2] else "🔲"
            response_text += f"{i}. {status} {task[1]}\n"
        await message.answer(response_text, parse_mode=ParseMode.MARKDOWN)
        return