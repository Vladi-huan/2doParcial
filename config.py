# config.py
import os

class Config:
    # Clave secreta necesaria para las sesiones de Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-para-el-blog-parcial'
    DATABASE = 'blog.db'