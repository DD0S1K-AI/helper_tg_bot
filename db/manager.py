import sqlite3
import logging

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'tasks.db')

def connect_db():
    try:
        return sqlite3.connect(DB_PATH)
    except sqlite3.Error as e:
        logging.error(f"Ошибка подключения к БД: {e}")
        return None

def execute_db(query, params=None):
    conn = connect_db()
    if not conn:
        return None
    try:
        cursor = conn.cursor()
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
        return cursor
    except sqlite3.Error as e:
        logging.error(f"Ошибка выполнения запроса: {e}")
        return None
    finally:
        conn.close()

class DailyTaskManager:
    def add(self, user_id, text):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO daily_tasks (user_id, text) VALUES (?, ?)',
            (user_id, text))
        conn.commit()
        conn.close()

    def list(self, user_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, text, done FROM daily_tasks WHERE user_id = ?',
            (user_id,))
        tasks = cursor.fetchall()
        conn.close()
        return tasks

    def mark_done(self, task_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE daily_tasks SET done = 1 WHERE id = ?',
            (task_id,))
        conn.commit()
        conn.close()

    def unmark_done(self, task_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE daily_tasks SET done = 0 WHERE id = ?',
            (task_id,))
        conn.commit()
        conn.close()

    def delete(self, task_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM daily_tasks WHERE id = ?',
            (task_id,))
        conn.commit()
        conn.close()

    def get(self, task_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id, text, done FROM daily_tasks WHERE id = ?', (task_id,))
        task = cursor.fetchone()
        conn.close()
        return task

    def edit_task(self, task_id, new_text):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('UPDATE daily_tasks SET text = ? WHERE id = ?', (new_text, task_id))
        conn.commit()
        conn.close()

    def delete_all(self, user_id: int):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM daily_tasks WHERE user_id = ?',
            (user_id,)
        )
        conn.commit()
        conn.close()

class GoalTrackerManager:
    def add(self, user_id, full_name, short_name, total_weeks):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO goal_tracker (user_id, full_name, short_name, total_weeks) VALUES (?, ?, ?, ?)',
            (user_id, full_name, short_name, total_weeks))
        new_goal_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return new_goal_id

    def list(self, user_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT id, full_name, short_name, start_date, total_weeks FROM goal_tracker WHERE user_id = ?',
            (user_id,))
        goals = cursor.fetchall()
        conn.close()
        return goals
    
    def update(self, goal_id, new_full_name=None, new_short_name=None):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        if new_full_name:
            cursor.execute('UPDATE goal_tracker SET full_name = ? WHERE id = ?', (new_full_name, goal_id))
        if new_short_name:
            cursor.execute('UPDATE goal_tracker SET short_name = ? WHERE id = ?', (new_short_name, goal_id))
        conn.commit()
        conn.close()

    def delete(self, goal_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'DELETE FROM goal_progress WHERE goal_id = ?',
            (goal_id,))
        cursor.execute(
            'DELETE FROM goal_tracker WHERE id = ?',
            (goal_id,))
        conn.commit()
        conn.close()

    def delete_all_goals(self, user_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM goal_tracker WHERE user_id = ?', (user_id))
        goal_ids = [row[0] for row in cursor.fetchall()]

        if goal_ids:
            placeholders = ','.join('?' * len(goal_ids))
            cursor.execute(
                f'DELETE FROM goal_progress WHERE goal_id IN ({placeholders})',
                goal_ids
            )
        cursor.execute('DELETE FROM goal_tracker WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()

    def mark_day_status(self, goal_id, week_number, day_of_week, status):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            '''
            INSERT OR REPLACE INTO goal_progress
            (goal_id, week_number, day_of_week, status)
            VALUES (?, ?, ?, ?)
            ''',
            (goal_id, week_number, day_of_week, status)
        )
        conn.commit()
        conn.close()

    def get_week_progress(self, goal_id, week_number):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT day_of_week, status FROM goal_progress WHERE goal_id = ? AND week_number = ?',
            (goal_id, week_number)
        )
        progress_data = cursor.fetchall()
        conn.close()
        return progress_data
    
    def get_max_week_number(self, goal_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT MAX(week_number) FROM goal_progress WHERE goal_id = ?',
            (goal_id,)
        )
        max_week = cursor.fetchone()[0]
        conn.close()
        return max_week if max_week is not None else 1 
    
    def get_goal_stats(self, goal_id):
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(status) FROM goal_progress WHERE goal_id = ? AND status = "✅"',
            (goal_id,)
        )
        count_done = cursor.fetchone()[0]
        cursor.execute(
            'SELECT COUNT(status) FROM goal_progress WHERE goal_id = ? AND status = "❌"',
            (goal_id,)
        )
        count_missed = cursor.fetchone()[0]
        conn.close()
        return count_done, count_missed


    