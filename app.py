from flask import Flask, render_template, request, redirect, session
from database import (
    init_db, get_all_messages, add_message, 
    delete_message, delete_all_messages, get_message_count, check_user,
    get_db_connection
)
from datetime import date

app = Flask(__name__)
app.secret_key = 'секретный_ключ_для_гостевой_книги_12345'

# Инициализируем базу данных
init_db()


@app.route('/')
def index():
    """Главная страница - показывает все сообщения"""
    messages = get_all_messages()
    total_count = get_message_count()
    today_date = date.today().strftime('%Y-%m-%d')
    
    return render_template(
        'index.html',
        messages=messages,
        total_count=total_count,
        today=today_date,
        logged_in=session.get('logged_in', False),
        username=session.get('username')
    )


@app.route('/add', methods=['POST'])
def add():
    """Обрабатывает отправку нового сообщения"""
    name = request.form.get('name', '').strip()
    message = request.form.get('message', '').strip()
    
    if name and message:
        add_message(name, message)
    
    return redirect('/')


@app.route('/delete/<int:message_id>')
def delete(message_id):
    """Удаляет сообщение (только для авторизованных)"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    delete_message(message_id)
    return redirect('/')


@app.route('/delete-all')
def delete_all_page():
    """Страница подтверждения удаления всех сообщений"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    return render_template('delete_all.html')


@app.route('/delete-all-confirm', methods=['POST'])
def delete_all_confirm():
    """Подтверждение удаления всех сообщений"""
    if not session.get('logged_in'):
        return redirect('/login')
    
    delete_all_messages()
    return redirect('/')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Страница входа"""
    error = None
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if check_user(username, password):
            session['logged_in'] = True
            session['username'] = username
            return redirect('/')
        else:
            error = 'Неверный логин или пароль'
    
    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    """Выход из аккаунта"""
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect('/')


# ========== СОРТИРОВКА ==========

@app.route('/sort/newest')
def sort_newest():
    """Сортировка: сначала новые"""
    messages = get_all_messages()
    total_count = get_message_count()
    return render_template(
        'index.html',
        messages=messages,
        total_count=total_count,
        logged_in=session.get('logged_in', False),
        username=session.get('username')
    )


@app.route('/sort/oldest')
def sort_oldest():
    """Сортировка: сначала старые"""
    conn = get_db_connection()
    messages = conn.execute(
        'SELECT * FROM messages ORDER BY created_at ASC'
    ).fetchall()
    conn.close()
    total_count = get_message_count()
    return render_template(
        'index.html',
        messages=messages,
        total_count=total_count,
        logged_in=session.get('logged_in', False),
        username=session.get('username')
    )


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=500)