# controllers/dashboard_controller.py
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort, Response
from models.database import get_db_connection
from utils.helpers import login_required
from datetime import datetime

bp = Blueprint('dashboard_controller', __name__)

# Función auxiliar para obtener un post (usada en edit y delete)
def get_post(post_id, check_author=True):
    conn = get_db_connection()
    post = conn.execute("""
        SELECT p.id, p.title, p.content, p.user_id, u.username as author
        FROM posts p
        JOIN users u ON p.user_id = u.id
        WHERE p.id = ?
    """, (post_id,)).fetchone()
    conn.close()

    if post is None:
        abort(404) # Not found

    # Verifica si el post pertenece al usuario logueado (Requisito de seguridad)
    if check_author and post['user_id'] != session.get('user_id'):
        flash('No tienes permiso para editar este post.')
        return redirect(url_for('dashboard_controller.index'))

    return post


@bp.route('/')
@login_required
def index():
    conn = get_db_connection()
    # Solo mostrar los posts del usuario logueado
    posts = conn.execute("""
        SELECT id, title, content, created_at 
        FROM posts 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    """, (session['user_id'],)).fetchall()
    conn.close()
    return render_template('dashboard/index.html', posts=posts)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        user_id = session['user_id']

        if not title or not content:
            flash('El título y el contenido son requeridos.')
            return render_template('dashboard/create.html', title=title, content=content)

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO posts (title, content, user_id) VALUES (?, ?, ?)",
            (title, content, user_id)
        )
        conn.commit()
        conn.close()
        flash('Post creado exitosamente.')
        return redirect(url_for('dashboard_controller.index'))
    
    return render_template('dashboard/create.html')


@bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    post = get_post(id) # Usa la función auxiliar con verificación de autor

    if isinstance(post, Response): # Si get_post redirigió (por falta de permisos)
        return post

    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']

        if not title or not content:
            flash('El título y el contenido son requeridos.')
            return render_template('dashboard/edit.html', post=post)

        conn = get_db_connection()
        conn.execute(
            "UPDATE posts SET title = ?, content = ? WHERE id = ?",
            (title, content, id)
        )
        conn.commit()
        conn.close()
        flash('Post actualizado correctamente.')
        return redirect(url_for('dashboard_controller.index'))

    return render_template('dashboard/edit.html', post=post)


@bp.route('/delete/<int:id>', methods=['POST']) # Usamos POST por seguridad
@login_required
def delete(id):
    post = get_post(id) # Usa la función auxiliar con verificación de autor

    if isinstance(post, Response): # Si get_post redirigió (por falta de permisos)
        return post

    conn = get_db_connection()
    conn.execute("DELETE FROM posts WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash('Post eliminado correctamente.')
    return redirect(url_for('dashboard_controller.index'))