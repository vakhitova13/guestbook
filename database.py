import sqlite3
from datetime import date

DATABASE = 'guestbook.db'


def get_db_connection():
    """Устанавливает соединение с базой данных"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Создаёт таблицы, если их нет, и добавляет администратора"""
    conn = get_db_connection()
    
    # Таблица сообщений
    conn.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at DATE NOT NULL
        )
    ''')
    
    # Таблица пользователей (для авторизации)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    ''')
    
    # Добавляем администратора (если ещё нет)
    conn.execute(
        'INSERT OR IGNORE INTO users (username, password) VALUES (?, ?)',
        ('admin', '123')
    )
    
    conn.commit()
    conn.close()


def get_all_messages():
    """Возвращает все сообщения, отсортированные от новых к старым"""
    conn = get_db_connection()
    messages = conn.execute(
        'SELECT * FROM messages ORDER BY created_at DESC'
    ).fetchall()
    conn.close()
    return messages


def add_message(name, message):
    """Добавляет новое сообщение"""
    conn = get_db_connection()
    conn.execute(
        'INSERT INTO messages (name, message, created_at) VALUES (?, ?, ?)',
        (name, message, date.today().strftime('%Y-%m-%d'))
    )
    conn.commit()
    conn.close()


def delete_message(message_id):
    """Удаляет сообщение по id"""
    conn = get_db_connection()
    conn.execute('DELETE FROM messages WHERE id = ?', (message_id,))
    conn.commit()
    conn.close()


def delete_all_messages():
    """Удаляет все сообщения"""
    conn = get_db_connection()
    conn.execute('DELETE FROM messages')
    conn.commit()
    conn.close()


def get_message_count():
    """Возвращает общее количество сообщений"""
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) FROM messages').fetchone()[0]
    conn.close()
    return count


def check_user(username, password):
    """Проверяет, существует ли пользователь с таким логином и паролем"""
    conn = get_db_connection()
    user = conn.execute(
        'SELECT * FROM users WHERE username = ? AND password = ?',
        (username, password)
    ).fetchone()
    conn.close()
    return user is not None