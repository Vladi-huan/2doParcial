# controllers/blog_controller.py
from flask import Blueprint, render_template
from models.database import get_db_connection

bp = Blueprint('blog_controller', __name__)

@bp.route('/')
def index():
    conn = get_db_connection()
    # Hacemos un JOIN para obtener el nombre del autor
    posts = conn.execute("""
        SELECT 
            p.id, p.title, p.content, p.created_at, u.username as author
        FROM posts p
        JOIN users u ON p.user_id = u.id
        ORDER BY p.created_at DESC
    """).fetchall()
    conn.close()
    
    # Redirigimos a una vista blog/index.html
    return render_template('blog/index.html', posts=posts)