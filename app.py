from flask import Flask, render_template_string, request
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "gym_secret_key"

def init_db():
    conn = sqlite3.connect('gym.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT UNIQUE NOT NULL
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            date TEXT,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        today = datetime.now().strftime('%Y-%m-%d')
        
        conn = sqlite3.connect('gym.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT id FROM users WHERE phone = ?", (phone,))
        user = cursor.fetchone()
        
        if not user:
            cursor.execute("INSERT INTO users (name, phone) VALUES (?, ?)", (name, phone))
            conn.commit()
            cursor.execute("SELECT id FROM users WHERE phone = ?", (phone,))
            user = cursor.fetchone()
            
        user_id = user[0]
        
        cursor.execute("SELECT * FROM checkins WHERE user_id = ? AND date = ?", (user_id, today))
        checked_in = cursor.fetchone()
        
        if not checked_in:
            cursor.execute("INSERT INTO checkins (user_id, date) VALUES (?, ?)", (user_id, today))
            conn.commit()
            msg = "¡Asistencia registrada con éxito en Gym dad23!"
        else:
            msg = "Ya registraste tu asistencia el día de hoy."
            
        conn.close()
        return render_template_string(result_template, msg=msg, name=name)
        
    return render_template_string(form_template)

form_template = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gym dad23 - Check-in</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); width: 100%; max-width: 350px; text-align: center; }
        h2 { color: #1e3a8a; margin-bottom: 20px; }
        input { width: 100%; padding: 12px; margin: 10px 0; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; }
        button { background: #2563eb; color: white; border: none; padding: 12px; width: 100%; border-radius: 6px; font-weight: bold; cursor: pointer; margin-top: 10px; }
        button:hover { background: #1d4ed8; }
    </style>
</head>
<body>
    <div class="card">
        <h2 style="color: black;">🏋️ GYM DAD23</h2>
>
        <form method="POST">
            <input type="text" name="name" placeholder="Tu Nombre Completo" required>
            <input type="tel" name="phone" placeholder="Número de Teléfono" required>
            <button type="submit">Registrar Asistencia</button>
        </form>
    </div>
</body>
</html>
"""

result_template = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gym dad23 - Estado</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f9; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); width: 100%; max-width: 350px; text-align: center; }
        h2 { color: #1e3a8a; }
        p { color: #475569; font-size: 16px; }
        a { display: inline-block; background: #2563eb; color: white; text-decoration: none; padding: 10px 20px; border-radius: 6px; margin-top: 20px; font-weight: bold; }
    </style>
</head>
<body>
    <div class="card">
        <h2>¡Hola, {{ name }}!</h2>
        <p>{{ msg }}</p>
        <a href="/">Volver</a>
    </div>
</body>
</html>
"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
