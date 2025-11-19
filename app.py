from flask import Flask, render_template, request, redirect, url_for, flash, send_file, abort, session
from sqlalchemy import func, text
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import os
from datetime import datetime
from sqlalchemy import func
import io
import json
import csv
from utils import allowed_file, check_mimetype, safe_filename, delete_file, get_file_size_formatted, validate_email

# Initialize Flask app
app = Flask(__name__)
app.config.from_pyfile('config.py')

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'admin_login'

from models import db, Book, Category, Subscriber, Admin, Settings
db.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

# Routes for the main website
@app.route('/')
def index():
    """Render the homepage with all books"""
    categories = Category.query.all()
    books = Book.query.order_by(Book.created_at.desc()).all()
    now = datetime.now()
    return render_template('index.html', books=books, categories=categories, now=now)

@app.route('/category/<int:category_id>')
def category(category_id):
    """Show books filtered by category"""
    categories = Category.query.all()
    category = Category.query.get_or_404(category_id)
    books = Book.query.filter_by(category_id=category_id).order_by(Book.created_at.desc()).all()
    return render_template('category.html', books=books, categories=categories, category=category)

# Newsletter subscription
@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email')
    if not email:
        flash('الرجاء إدخال البريد الإلكتروني', 'danger')
        return redirect(url_for('index'))
    
    # Validate email format
    if not validate_email(email):
        flash('البريد الإلكتروني غير صالح', 'danger')
        return redirect(url_for('index'))
    
    existing_subscriber = Subscriber.query.filter_by(email=email).first()
    if existing_subscriber:
        flash('هذا البريد الإلكتروني مشترك بالفعل', 'warning')
        return redirect(url_for('index'))
    
    new_subscriber = Subscriber(email=email)
    db.session.add(new_subscriber)
    db.session.commit()
    
    flash('تم الاشتراك في النشرة البريدية بنجاح', 'success')
    return redirect(url_for('index'))

# Book routes
@app.route('/book/<int:book_id>')
def book_details(book_id):
    """Book details page"""
    book = Book.query.get_or_404(book_id)
    # Increment view count
    book.views += 1
    db.session.commit()
    return render_template('book_details.html', book=book)

@app.route('/book/<int:book_id>/download')
def download_book(book_id):
    """Download book file"""
    book = Book.query.get_or_404(book_id)
    # Increment download count
    book.downloads += 1
    db.session.commit()
    return send_file(os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs', book.pdf_file), as_attachment=True)

@app.route('/about')
def about():
    """Render the about page"""
    return render_template('about.html')

@app.route('/search')
def search():
    """Search for books"""
    query = request.args.get('q', '')
    if query:
        books = Book.query.filter(
            (Book.title.ilike(f'%{query}%')) |
            (Book.description.ilike(f'%{query}%'))
        ).all()
    else:
        books = []
    return render_template('search.html', books=books, query=query)

@app.route('/newest')
def newest_books():
    """Show newest books"""
    books = Book.query.order_by(Book.created_at.desc()).all()
    now = datetime.now()
    return render_template('newest_books.html', books=books, now=now)

@app.route('/most-downloaded')
def most_downloaded():
    """Show most downloaded books"""
    books = Book.query.order_by(Book.downloads.desc()).all()
    return render_template('most_downloaded.html', books=books)

# Admin authentication routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if current_user.is_authenticated:
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        admin = Admin.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password, password):
            login_user(admin)
            next_page = request.args.get('next')
            flash('تم تسجيل الدخول بنجاح', 'success')
            return redirect(next_page if next_page else url_for('admin_dashboard'))
        flash('خطأ في اسم المستخدم أو كلمة المرور', 'danger')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
@login_required
def admin_logout():
    logout_user()
    flash('تم تسجيل الخروج بنجاح', 'success')
    return redirect(url_for('index'))

# Admin required decorator
def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('يجب تسجيل الدخول أولاً', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function
    flash('تم تسجيل الخروج بنجاح', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin')
@login_required
def admin_dashboard():
    """Admin dashboard page"""
    # Obtener estadísticas básicas
    total_books = Book.query.count()
    total_categories = Category.query.count()
    total_subscribers = Subscriber.query.count()
    
    # Añadir estadísticas de vistas y descargas
    # Estos valores pueden ser calculados desde tu base de datos si tienes esas columnas
    # De lo contrario, usamos valores de ejemplo para demostración
    total_downloads = db.session.query(func.sum(Book.downloads)).scalar() or 0
    total_views = db.session.query(func.sum(Book.views)).scalar() or 0
    
    # Información de fecha actual y último login
    from datetime import datetime
    today_date = datetime.now().strftime('%Y-%m-%d')
    # Último login debería ser obtenido de tu sistema de usuarios
    last_login = session.get('last_login', today_date)
    
    # Obtener libros recientes (formato completo para el listado)
    recent_books = []
    for book in Book.query.order_by(Book.created_at.desc()).limit(5).all():
        recent_books.append({
            'id': book.id,
            'title': book.title,
            'cover': url_for('static', filename=f'uploads/covers/{book.cover_image}') if book.cover_image else url_for('static', filename='img/default-cover.jpg'),
            'created_at': book.created_at.strftime('%Y-%m-%d') if book.created_at else 'غير معروف'
        })
    
    # Información del tamaño de la base de datos y archivos
    # Estos valores pueden ser calculados desde tu sistema
    import os
    db_size = '2.4 MB'  # Valor de ejemplo
    
    # Calcular tamaño total de archivos PDF (si existen)
    uploads_dir = os.path.join(app.static_folder, 'uploads')
    files_size = '0 MB'
    if os.path.exists(uploads_dir):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(uploads_dir):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if os.path.exists(fp):
                    total_size += os.path.getsize(fp)
        # Convertir a MB
        files_size = f"{total_size / (1024 * 1024):.1f} MB"
    
    # Get latest books
    latest_books = Book.query.order_by(Book.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                           total_books=total_books,
                           total_categories=total_categories,
                           total_subscribers=total_subscribers,
                           total_downloads=total_downloads,
                           total_views=total_views,
                           latest_books=latest_books,
                           recent_books=recent_books,
                           today_date=today_date,
                           last_login=last_login,
                           db_size=db_size,
                           files_size=files_size)

@app.route('/admin/books')
@login_required
def admin_books():
    """Admin books management page"""
    books = Book.query.order_by(Book.created_at.desc()).all()
    categories = Category.query.all()
    return render_template('admin/books.html', books=books, categories=categories)

@app.route('/admin/books/<int:book_id>')
@login_required
def get_book(book_id):
    """Get book data for editing"""
    book = Book.query.get_or_404(book_id)
    categories = Category.query.all()
    return jsonify({
        'id': book.id,
        'title': book.title,
        'description': book.description,
        'category_id': book.category_id,
        'cover_image': book.cover_image,
        'pdf_file': book.pdf_file,
        'categories': [{'id': c.id, 'name': c.name} for c in categories]
    })

@app.route('/admin/books/add', methods=['POST'])
@login_required
def admin_add_book():
    """Add a new book"""
    title = request.form.get('title')
    description = request.form.get('description')
    category_id = request.form.get('category_id')
    
    # Handle file uploads
    cover_image = request.files.get('cover_image')
    pdf_file = request.files.get('pdf_file')
    
    if not title or not description or not category_id or not pdf_file:
        flash('جميع الحقول مطلوبة', 'danger')
        return redirect(url_for('admin_books'))
    
    # Validate file types
    if pdf_file and not allowed_file(pdf_file.filename, 'pdf'):
        flash('صيغة ملف PDF غير مسموح بها', 'danger')
        return redirect(url_for('admin_books'))
        
    if cover_image and cover_image.filename and not allowed_file(cover_image.filename, 'image'):
        flash('صيغة ملف الغلاف غير مسموح بها', 'danger')
        return redirect(url_for('admin_books'))
    
    # Save cover image if provided
    cover_filename = None
    if cover_image and cover_image.filename:
        cover_filename = safe_filename(cover_image.filename)
        cover_image.save(os.path.join(app.config['UPLOAD_FOLDER'], 'covers', cover_filename))
    
    # Save PDF file
    pdf_filename = safe_filename(pdf_file.filename)
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs', pdf_filename)
    pdf_file.save(pdf_path)
    
    # Get file size and MIME type
    file_size = os.path.getsize(pdf_path)
    file_type = pdf_file.mimetype
    
    # Create new book
    new_book = Book(
        title=title,
        description=description,
        category_id=category_id,
        cover_image=cover_filename,
        pdf_file=pdf_filename,
        pdf_mimetype=file_type,
        size_bytes=file_size
    )
    
    db.session.add(new_book)
    db.session.commit()
    
    flash('تم إضافة الكتاب بنجاح', 'success')
    return redirect(url_for('admin_books'))

@app.route('/admin/books/<int:book_id>/edit', methods=['POST'])
@login_required
def admin_edit_book(book_id):
    """Edit an existing book"""
    book = Book.query.get_or_404(book_id)
    
    # Get form data
    title = request.form.get('title')
    description = request.form.get('description')
    category_id = request.form.get('category_id')
    
    # Handle file uploads
    cover_file = request.files.get('cover')
    pdf_file = request.files.get('pdf')
    
    # Save files if provided
    if cover_file and cover_file.filename:
        # Delete old cover image if it exists
        if book.cover_image:
            old_cover_path = os.path.join(app.config['UPLOAD_FOLDER'], 'covers', book.cover_image)
            if os.path.exists(old_cover_path):
                os.remove(old_cover_path)
        
        cover_filename = secure_filename(cover_file.filename)
        cover_file.save(os.path.join(app.config['UPLOAD_FOLDER'], 'covers', cover_filename))
        book.cover_image = cover_filename
    
    if pdf_file and pdf_file.filename:
        # Delete old PDF if it exists
        if book.pdf_file:
            old_pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs', book.pdf_file)
            if os.path.exists(old_pdf_path):
                os.remove(old_pdf_path)
        
        pdf_filename = secure_filename(f"{datetime.now().timestamp()}_{pdf_file.filename}")
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs', pdf_filename)
        pdf_file.save(pdf_path)
        book.pdf_file = pdf_filename
        book.pdf_mimetype = pdf_file.mimetype
        book.size_bytes = os.path.getsize(pdf_path)
    
    db.session.commit()
    flash('تم تحديث الكتاب بنجاح', 'success')
    return redirect(url_for('admin_books'))

@app.route('/admin/books/<int:book_id>/delete', methods=['POST'])
@login_required
def admin_delete_book(book_id):
    """Delete a book"""
    book = Book.query.get_or_404(book_id)
    
    # Delete associated files
    if book.cover_image:
        cover_path = os.path.join(app.config['UPLOAD_FOLDER'], 'covers', book.cover_image)
        if os.path.exists(cover_path):
            os.remove(cover_path)
    
    if book.pdf_file:
        pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs', book.pdf_file)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
    
    db.session.delete(book)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'تم حذف الكتاب بنجاح'})

@app.route('/admin/appearance', methods=['GET', 'POST'])
@login_required
def admin_appearance():
    """Admin appearance settings page"""
    try:
        with open('settings.json', 'r', encoding='utf-8') as f:
            settings = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        settings = {
            'primary_color': '#007bff',
            'secondary_color': '#6c757d',
            'logo_text': 'مكتبة نجمة',
            'footer_text': 'جميع الحقوق محفوظة © مكتبة نجمة 2025'
        }
    
    if request.method == 'POST':
        settings = {
            'primary_color': request.form.get('primary_color', '#007bff'),
            'secondary_color': request.form.get('secondary_color', '#6c757d'),
            'logo_text': request.form.get('logo_text', 'مكتبة نجمة'),
            'footer_text': request.form.get('footer_text', 'جميع الحقوق محفوظة © مكتبة نجمة 2025')
        }
        
        with open('settings.json', 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
        
        flash('تم حفظ إعدادات المظهر بنجاح', 'success')
        return redirect(url_for('admin_appearance'))
    
    return render_template('admin/appearance.html', settings=settings)

@app.route('/admin/categories')
@login_required
def admin_categories():
    """Admin categories page"""
    categories = Category.query.all()
    return render_template('admin/categories.html', categories=categories)

@app.route('/admin/statistics')
@login_required
def admin_statistics():
    """Admin statistics page"""
    # Get total counts
    total_books = Book.query.count()
    total_categories = Category.query.count()
    total_subscribers = Subscriber.query.count()
    
    # Get most viewed books
    most_viewed_books = Book.query.order_by(Book.views.desc()).limit(5).all()
    
    # Get most downloaded books
    most_downloaded_books = Book.query.order_by(Book.downloads.desc()).limit(5).all()
    
    # Get categories with most books
    categories_with_books = db.session.query(
        Category,
        func.count(Book.id).label('book_count')
    ).outerjoin(Book).group_by(Category.id).order_by(func.count(Book.id).desc()).limit(5).all()
    
    # Get recent subscribers
    recent_subscribers = Subscriber.query.order_by(Subscriber.created_at.desc()).limit(5).all()
    
    return render_template('admin/statistics.html',
        total_books=total_books,
        total_categories=total_categories,
        total_subscribers=total_subscribers,
        most_viewed_books=most_viewed_books,
        most_downloaded_books=most_downloaded_books,
        categories_with_books=categories_with_books,
        recent_subscribers=recent_subscribers
    )

@app.route('/admin/subscribers')
@login_required
def admin_subscribers():
    """Admin subscribers management page"""
    subscribers = Subscriber.query.order_by(Subscriber.created_at.desc()).all()
    return render_template('admin/subscribers.html', subscribers=subscribers)

@app.route('/admin/subscribers/delete/<int:subscriber_id>', methods=['POST'])
@login_required
def admin_delete_subscriber(subscriber_id):
    """Delete a subscriber"""
    subscriber = Subscriber.query.get_or_404(subscriber_id)
    db.session.delete(subscriber)
    db.session.commit()
    
    flash('تم حذف المشترك بنجاح', 'success')
    return redirect(url_for('admin_subscribers'))

@app.route('/admin/subscribers/export')
@login_required
def admin_export_subscribers():
    """Export subscribers list as CSV"""
    subscribers = Subscriber.query.order_by(Subscriber.created_at.desc()).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['البريد الإلكتروني', 'تاريخ الاشتراك'])
    
    for subscriber in subscribers:
        writer.writerow([subscriber.email, subscriber.created_at.strftime('%Y-%m-%d')])
    
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=subscribers.csv'}
    )

@app.route('/admin/categories/add', methods=['POST'])
@login_required
def admin_add_category():
    """Add a new category"""
    name = request.form.get('name')
    icon = request.form.get('icon', 'book')
    description = request.form.get('description', '')
    
    if not name:
        flash('يرجى إدخال اسم التصنيف', 'danger')
        return redirect(url_for('admin_categories'))
    
    category = Category(name=name, icon=icon, description=description)
    db.session.add(category)
    db.session.commit()
    
    flash('تم إضافة التصنيف بنجاح', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/categories/<int:category_id>/edit', methods=['POST'])
@login_required
def admin_edit_category(category_id):
    """Edit an existing category"""
    category = Category.query.get_or_404(category_id)
    
    category.name = request.form.get('name', category.name)
    category.icon = request.form.get('icon', category.icon)
    category.description = request.form.get('description', category.description)
    
    db.session.commit()
    
    flash('تم تحديث التصنيف بنجاح', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/categories/<int:category_id>/delete', methods=['POST'])
@login_required
def admin_delete_category(category_id):
    """Delete a category"""
    category = Category.query.get_or_404(category_id)
    
    # Check if category has books
    if Book.query.filter_by(category_id=category_id).first():
        flash('لا يمكن حذف التصنيف لأنه يحتوي على كتب', 'danger')
        return redirect(url_for('admin_categories'))
    
    db.session.delete(category)
    db.session.commit()
    
    flash('تم حذف التصنيف بنجاح', 'success')
    return redirect(url_for('admin_categories'))

@app.route('/admin/settings/save', methods=['POST'])
@login_required
def admin_save_settings():
    """Save all site settings"""
    # Get settings record or create new one if it doesn't exist
    settings = Settings.query.first()
    if not settings:
        settings = Settings()
        db.session.add(settings)
    
    # General Settings
    settings.site_name = request.form.get('site_name', 'مكتبة نجمة')
    settings.site_description = request.form.get('site_description', '')
    settings.footer_text = request.form.get('footer_text', 'جميع الحقوق محفوظة © مكتبة نجمة 2025')
    settings.contact_email = request.form.get('contact_email', '')
    
    # Appearance Settings
    settings.primary_color = request.form.get('primary_color', '#234567')
    settings.secondary_color = request.form.get('secondary_color', '#345678')
    settings.accent_color = request.form.get('accent_color', '#E67E22')
    settings.text_color = request.form.get('text_color', '#F0F5FA')
    settings.enable_dark_mode = 'enable_dark_mode' in request.form
    
    # معالجة روابط وسائل التواصل الاجتماعي بشكل صحيح
    def format_url(url):
        """دالة لتنسيق روابط URL بشكل صحيح وإضافة البروتوكول المناسب إذا كان مفقودًا.
        
        - تزيل المسافات الزائدة من بداية ونهاية الرابط
        - تتعامل مع حالات تكرار البروتوكول مثل https://https://
        - تضيف https:// إذا لم يكن موجودًا بالفعل
        - تعيد رابطًا فارغًا إذا كان المدخل فارغًا
        """
        # تخطي الروابط الفارغة
        if not url or not url.strip():
            return ''
            
        # إزالة المسافات الزائدة
        url = url.strip()
        
        # معالجة تكرار البروتوكول
        if 'https://https://' in url:
            url = url.replace('https://https://', 'https://')
        if 'http://http://' in url:
            url = url.replace('http://http://', 'http://')
        if 'https://http://' in url:
            url = url.replace('https://http://', 'https://')
        if 'http://https://' in url:
            url = url.replace('http://https://', 'https://')
            
        # التأكد من وجود البروتوكول
        if url and not url.startswith(('http://', 'https://')):
            url = f"https://{url}"
            
        return url
    
    # تطبيق معالجة URL على جميع روابط وسائل التواصل الاجتماعي وحالة التمكين/التعطيل
    # Facebook
    settings.facebook_url = format_url(request.form.get('facebook_url', ''))
    settings.facebook_enabled = 'facebook_enabled' in request.form
    
    # Twitter
    settings.twitter_url = format_url(request.form.get('twitter_url', ''))
    settings.twitter_enabled = 'twitter_enabled' in request.form
    
    # Instagram
    settings.instagram_url = format_url(request.form.get('instagram_url', ''))
    settings.instagram_enabled = 'instagram_enabled' in request.form
    
    # Telegram
    settings.telegram_url = format_url(request.form.get('telegram_url', ''))
    settings.telegram_enabled = 'telegram_enabled' in request.form
    
    # YouTube
    settings.youtube_url = format_url(request.form.get('youtube_url', ''))
    settings.youtube_enabled = 'youtube_enabled' in request.form
    
    # WhatsApp
    whatsapp_number = request.form.get('whatsapp_number', '').strip()
    # إزالة أي أحرف غير رقمية (باستثناء + في البداية)
    settings.whatsapp_number = ''.join(c for c in whatsapp_number if c.isdigit() or c == '+')
    settings.whatsapp_enabled = 'whatsapp_enabled' in request.form
    
    # Content
    settings.motivational_quote = request.form.get('motivational_quote', 'وَقُلْ رَبِّ زِدْنِي عِلْمًا')
    settings.about_content = request.form.get('about_content', '')
    
    # Advanced Settings
    settings.meta_keywords = request.form.get('meta_keywords', '')
    settings.homepage_books_count = int(request.form.get('homepage_books_count', '6'))
    
    # Save logo if uploaded
    logo_file = request.files.get('logo')
    if logo_file and logo_file.filename:
        # Ensure the filename is secure
        logo_filename = secure_filename(logo_file.filename)
        # Create a unique filename to avoid overwriting
        file_ext = os.path.splitext(logo_filename)[1]
        unique_filename = f"logo_{datetime.now().strftime('%Y%m%d%H%M%S')}{file_ext}"
        # Save the file
        # Use forward slashes for web URLs
        logo_path = f"static/img/{unique_filename}"
        full_path = os.path.join(app.root_path, 'static', 'img', unique_filename)
        
        # Create the img directory if it doesn't exist
        img_dir = os.path.join(app.root_path, 'static', 'img')
        os.makedirs(img_dir, exist_ok=True)
        
        logo_file.save(full_path)
        # Update the settings with the new path
        settings.logo = logo_path
    
    # Calculate database and uploads size
    settings.database_size = os.path.getsize('library.db') if os.path.exists('library.db') else 0
    uploads_size = 0
    uploads_folder = os.path.join(app.root_path, app.config['UPLOAD_FOLDER'])
    for dirpath, dirnames, filenames in os.walk(uploads_folder):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            uploads_size += os.path.getsize(fp)
    settings.uploads_size = uploads_size
    
    # Save to database
    db.session.commit()
    
    flash('تم حفظ جميع الإعدادات بنجاح', 'success')
    return redirect(url_for('admin_settings'))


@app.route('/admin/settings')
@login_required
def admin_settings():
    """Admin settings page"""
    # Get current settings or create if they don't exist
    try:
        settings = Settings.query.first()
        if not settings:
            # Create default settings
            settings = Settings(
                site_name='مكتبة نجمة',
                site_description='منصة عربية لمشاركة الكتب والمعرفة بشكل مجاني',
                footer_text='جميع الحقوق محفوظة © مكتبة نجمة ' + str(datetime.now().year),
                primary_color='#234567',
                secondary_color='#345678',
                accent_color='#E67E22',
                text_color='#F0F5FA',
                enable_dark_mode=True,
                motivational_quote='وَقُلْ رَبِّ زِدْنِي عِلْمًا',
                homepage_books_count=6
            )
            db.session.add(settings)
            db.session.commit()
            flash('تم إنشاء الإعدادات الافتراضية', 'info')
    except Exception as e:
        # Handle potential database structure issues
        db.session.rollback()
        print(f"خطأ في الوصول إلى جدول الإعدادات: {e}")
        
        # Backup existing settings if possible
        try:
            existing_settings = db.session.execute(text("SELECT * FROM settings LIMIT 1")).fetchone()
        except:
            existing_settings = None
        
        # Recreate the settings table
        db.session.execute(text("DROP TABLE IF EXISTS settings"))
        db.session.commit()
        db.create_all()
        
        # Create new settings with defaults
        settings = Settings(
            site_name='مكتبة نجمة',
            site_description='منصة عربية لمشاركة الكتب والمعرفة بشكل مجاني',
            footer_text='جميع الحقوق محفوظة © مكتبة نجمة ' + str(datetime.now().year),
            primary_color='#234567',
            secondary_color='#345678',
            accent_color='#E67E22',
            text_color='#F0F5FA'
        )
        
        # Recover values from old settings if possible
        if existing_settings:
            if hasattr(existing_settings, 'site_name'):
                settings.site_name = existing_settings.site_name
            if hasattr(existing_settings, 'primary_color'):
                settings.primary_color = existing_settings.primary_color
            if hasattr(existing_settings, 'secondary_color'):
                settings.secondary_color = existing_settings.secondary_color
            if hasattr(existing_settings, 'accent_color'):
                settings.accent_color = existing_settings.accent_color
        
        db.session.add(settings)
        db.session.commit()
        
        flash('تم تحديث هيكل قاعدة البيانات للإعدادات', 'info')
    
    # Get system information for advanced settings
    db_size = os.path.getsize('library.db') if os.path.exists('library.db') else 0
    
    return render_template('admin/settings.html', settings=settings, db_size=db_size)

# Initialize the database and create an admin user if it doesn't exist
def initialize_db():
    db.create_all()
    
    # Create default categories if they don't exist
    default_categories = [
        "الروايات والقصص", "المكتبة الإسلامية", "الأدب والشعر", "علم النفس والمجتمع", 
        "الفكر والفلسفة", "التنمية البشرية", "إدارة الأعمال", "المكتبة الطبية", 
        "المكتبة الهندسية", "التقنية والبرمجة", "الكتب العلمية", "الإقتصاد والتسويق", 
        "الأسرة والتربية", "كتب المرأة", "كتب الأطفال", "التعليم والتدريس", 
        "مكتبة اللغات", "التاريخ والجغرافيا", "السياسة والقانون", "كتب الرياضة", 
        "مكتبة الزراعة", "الأعمال الكاملة", "مذكرات وسير", "مجلات وصحف"
    ]
    
    for category_name in default_categories:
        if not Category.query.filter_by(name=category_name).first():
            category = Category(name=category_name)
            db.session.add(category)
    
    # Create admin user if it doesn't exist
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(username='admin', password=generate_password_hash('admin123'))
        db.session.add(admin)
    
    db.session.commit()

# Custom template filters
@app.template_filter('truncate_description')
def truncate_description(text, length=100):
    """Truncate text to specified length"""
    if len(text) <= length:
        return text
    return text[:length] + '...'

# Context processor to make settings available to all templates
@app.context_processor
def inject_settings():
    """Inject settings and current year into all templates"""
    # Get settings from database
    db_settings = Settings.query.first()
    
    if db_settings:
        # Convert DB settings model to dictionary
        settings = {
            # General Settings
            'site_name': db_settings.site_name,
            'site_description': db_settings.site_description,
            'footer_text': db_settings.footer_text,
            'contact_email': db_settings.contact_email,
            'logo': db_settings.logo,
            
            # Appearance Settings
            'primary_color': db_settings.primary_color,
            'secondary_color': db_settings.secondary_color,
            'accent_color': db_settings.accent_color,
            'text_color': db_settings.text_color,
            'enable_dark_mode': db_settings.enable_dark_mode,
            
            # Social Media URLs
            'facebook_url': db_settings.facebook_url,
            'facebook_enabled': getattr(db_settings, 'facebook_enabled', True),
            
            'twitter_url': db_settings.twitter_url,
            'twitter_enabled': getattr(db_settings, 'twitter_enabled', True),
            
            'instagram_url': db_settings.instagram_url,
            'instagram_enabled': getattr(db_settings, 'instagram_enabled', True),
            
            'telegram_url': db_settings.telegram_url,
            'telegram_enabled': getattr(db_settings, 'telegram_enabled', True),
            
            'youtube_url': db_settings.youtube_url,
            'youtube_enabled': getattr(db_settings, 'youtube_enabled', True),
            
            'whatsapp_number': db_settings.whatsapp_number,
            'whatsapp_enabled': getattr(db_settings, 'whatsapp_enabled', True),
            
            # Content
            'motivational_quote': db_settings.motivational_quote,
            'about_content': db_settings.about_content,
            
            # Advanced Settings
            'meta_keywords': db_settings.meta_keywords,
            'homepage_books_count': db_settings.homepage_books_count
        }
    else:
        # Default settings if none exist in the database
        settings = {
            'primary_color': '#234567',
            'secondary_color': '#345678',
            'accent_color': '#E67E22',
            'text_color': '#F0F5FA',
            'site_name': 'مكتبة نجمة',
            'footer_text': 'جميع الحقوق محفوظة © مكتبة نجمة 2025'
        }
    
    return {
        'settings': settings,
        'current_year': datetime.now().year
    }

if __name__ == '__main__':
    # Create upload directories if they don't exist
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'covers'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'pdfs'), exist_ok=True)
    
    with app.app_context():
        db.create_all()
        
        # Create admin user if it doesn't exist
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(username='admin', password=generate_password_hash('admin123'))
            db.session.add(admin)
            db.session.commit()
    
    # Run the app on port 5001
    app.run(debug=True, port=5001)
