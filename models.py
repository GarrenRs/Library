from flask_login import UserMixin
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
class Admin(UserMixin, db.Model):
    """Admin model for storing admin related details"""
    __tablename__ = 'admins'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Book(db.Model):
    """Book model for storing book related details"""
    __tablename__ = 'books'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    cover_image = db.Column(db.String(200))
    pdf_file = db.Column(db.String(200))  # اسم الملف - سيتم تخزينه في نظام الملفات
    pdf_mimetype = db.Column(db.String(100))  # نوع الملف
    views = db.Column(db.Integer, default=0)
    downloads = db.Column(db.Integer, default=0)
    size_bytes = db.Column(db.Integer, default=0)  # حجم الملف بالبايت
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    category = db.relationship('Category', backref=db.backref('books', lazy=True))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    def __repr__(self):
        return f'<Book {self.title}>'

class Category(db.Model):
    """Category model for storing category related details"""
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    icon = db.Column(db.String(50))
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<Category {self.name}>'

class Subscriber(db.Model):
    """Subscriber model for storing newsletter subscribers"""
    __tablename__ = 'subscribers'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Subscriber {self.email}>'

class Settings(db.Model):
    """Settings model for storing site configuration"""
    __tablename__ = 'settings'

    id = db.Column(db.Integer, primary_key=True)
    # General Settings
    site_name = db.Column(db.String(100), default='مكتبة نجمة')
    site_description = db.Column(db.Text, default='منصة عربية لمشاركة الكتب والمعرفة بشكل مجاني')
    footer_text = db.Column(db.String(255), default='جميع الحقوق محفوظة © مكتبة نجمة 2025')
    contact_email = db.Column(db.String(100), nullable=True)
    logo = db.Column(db.String(100), nullable=True)
    
    # Appearance Settings
    primary_color = db.Column(db.String(20), default='#234567')
    secondary_color = db.Column(db.String(20), default='#345678')
    accent_color = db.Column(db.String(20), default='#E67E22')
    text_color = db.Column(db.String(20), default='#F0F5FA')
    enable_dark_mode = db.Column(db.Boolean, default=True)
    
    # Social Media URLs
    facebook_url = db.Column(db.String(255), nullable=True)
    facebook_enabled = db.Column(db.Boolean, default=True)
    
    twitter_url = db.Column(db.String(255), nullable=True)
    twitter_enabled = db.Column(db.Boolean, default=True)
    
    instagram_url = db.Column(db.String(255), nullable=True)
    instagram_enabled = db.Column(db.Boolean, default=True)
    
    telegram_url = db.Column(db.String(255), nullable=True)
    telegram_enabled = db.Column(db.Boolean, default=True)
    
    youtube_url = db.Column(db.String(255), nullable=True)
    youtube_enabled = db.Column(db.Boolean, default=True)
    
    whatsapp_number = db.Column(db.String(20), nullable=True)
    whatsapp_enabled = db.Column(db.Boolean, default=True)
    
    # Content
    motivational_quote = db.Column(db.Text, default='وَقُلْ رَبِّ زِدْنِي عِلْمًا')
    about_content = db.Column(db.Text)
    
    # Advanced Settings
    meta_keywords = db.Column(db.Text, nullable=True)
    homepage_books_count = db.Column(db.Integer, default=6)
    
    # System Info
    database_size = db.Column(db.Integer, default=0)  # Size in bytes
    uploads_size = db.Column(db.Integer, default=0)   # Size in bytes
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return '<Settings>'
