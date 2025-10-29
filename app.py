# app.py
from flask import Flask
from config import Config
from models.database import create_tables

def create_app():
    app = Flask(__name__, template_folder='views')
    app.config.from_object(Config)

    # Registro de Blueprints
    from controllers.auth_controller import bp as auth_controller
    app.register_blueprint(auth_controller, url_prefix='/auth')

    from controllers.dashboard_controller import bp as dashboard_controller
    app.register_blueprint(dashboard_controller, url_prefix='/dashboard')

    from controllers.blog_controller import bp as blog_controller
    app.register_blueprint(blog_controller) # No lleva url_prefix, será la ruta raíz (/)

    # Creación de tablas al iniciar la app
    with app.app_context():
        create_tables()

    return app
    
app = create_app()

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
