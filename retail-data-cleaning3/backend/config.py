"""Application configuration constants."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'cleaning.db')}"
UPLOAD_DIR = os.path.join(BASE_DIR, 'uploads')
