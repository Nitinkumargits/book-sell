# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'fallback-secret-key-for-development')
    
    # Database configuration
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        raise ValueError("DATABASE_URL environment variable is required")
    
    # Convert postgres:// to postgresql:// if needed
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    
    # If using SQLite and path is relative, make it absolute under project root
    if database_url.startswith('sqlite:///'):
        raw_path = database_url.replace('sqlite:///', '', 1)
        # If not absolute (no drive letter and not starting with /), resolve it
        if not os.path.isabs(raw_path):
            project_root = os.path.dirname(os.path.abspath(__file__))
            abs_path = os.path.normpath(os.path.join(project_root, raw_path))
            database_url = f'sqlite:///{abs_path}'
    
    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')