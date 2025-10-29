# controllers/auth_controller.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models.database import get_db_connection
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

bp = Blueprint('auth_controller', __name__)

@bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if not username or not password:
            flash('Usuario y contraseña son requeridos.')
            return render_template('auth/register.html')

        conn = get_db_connection()
        try:
            hashed_password = generate_password_hash(password)
            conn.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)", 
                (username, hashed_password)
            )
            conn.commit()
            flash('Registro exitoso. ¡Ahora puedes iniciar sesión!')
            return redirect(url_for('auth_controller.login'))
        except sqlite3.IntegrityError:
            flash(f'El nombre de usuario "{username}" ya está registrado.')
        finally:
            conn.close()
    return render_template('auth/register.html')


@bp.route('/login', methods=['GET','POST'])
def login():
    if 'user_id' in session: # Si ya está logueado, redirigir a dashboard (Requisito 2)
        return redirect(url_for('dashboard_controller.index'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username=?', (username,)).fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username'] # Guardamos el nombre para usarlo en base.html
            flash(f'Bienvenido, {user["username"]}!')
            return redirect(url_for('dashboard_controller.index'))
        else:
            flash('Credenciales incorrectas. Inténtalo de nuevo.')
            
    return render_template('auth/login.html')

@bp.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión.')
    return redirect(url_for('blog_controller.index'))