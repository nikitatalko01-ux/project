from flask import Flask, render_template, request, redirect, url_for
import sqlite3

# Создаем приложение Flask
app = Flask(__name__)

# Подключение к БД SQLite
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Создание таблицы, если её ещё нет
def init_db():
    with app.app_context():
        db = get_db_connection()
        db.execute('''
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                date DATE NOT NULL
            )
        ''')
        db.commit()
        db.close()

init_db()  # Инициализация БД при запуске сервера

@app.route('/')
def index():
    """Главная страница: список всех тренировок"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM workouts")
    workouts = cursor.fetchall()
    conn.close()
    return render_template('index.html', workouts=workouts)

@app.route('/add', methods=['GET', 'POST'])
def add_workout():
    """Страница добавления новой тренировки"""
    if request.method == 'POST':
        title = request.form['title']
        description = request.form['description']
        date = request.form['date']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO workouts (title, description, date) VALUES (?, ?, ?)",
            (title, description, date)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    
    return render_template('add.html')

@app.route('/delete/<int:id>', methods=['POST'])
def delete_workout(id):
    """Удаление конкретной тренировки"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM workouts WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_workout(id):
    """Редактирование существующей тренировки"""
    conn = get_db_connection()
    cursor = conn.cursor()
    if request.method == 'POST':
        new_title = request.form['title']
        new_description = request.form['description']
        new_date = request.form['date']
        
        cursor.execute(
            "UPDATE workouts SET title=?, description=?, date=? WHERE id=?",
            (new_title, new_description, new_date, id)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('index'))
    else:
        cursor.execute("SELECT * FROM workouts WHERE id=?", (id,))
        workout = cursor.fetchone()
        conn.close()
        return render_template('edit.html', workout=workout)

@app.route('/view/<int:id>')
def view_workout(id):
    """Просмотр отдельной тренировки"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM workouts WHERE id=?", (id,))
    workout = cursor.fetchone()
    conn.close()
    return render_template('view.html', workout=workout)

if __name__ == '__main__':
    app.run(debug=True)
