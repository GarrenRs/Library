import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Secret key for session management
SECRET_KEY = os.environ.get('SECRET_KEY', 'najma_library_secret_key')

# Database configuration
SQLALCHEMY_DATABASE_URI = os.environ.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///najma_library.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Upload folder for book covers and PDFs
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static', 'uploads')

# Maximum file size for uploads (16MB)
MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))

# Allowed file extensions for security
ALLOWED_EXTENSIONS = {
    'pdf': ['application/pdf'],
    'image': ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
}

# Debug mode
DEBUG = os.environ.get('DEBUG', 'True').lower() in ('true', '1', 't')

# Application port
PORT = int(os.environ.get('PORT', 5001))
