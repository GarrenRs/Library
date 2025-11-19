#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
أداة إدارة قاعدة البيانات لمكتبة نجمة

هذا البرنامج يوفر وظائف إدارة قاعدة البيانات لمكتبة نجمة، بما في ذلك:
- إنشاء جداول قاعدة البيانات
- إضافة بيانات أولية (فئات الكتب، إعدادات الموقع)
- عرض إحصائيات عن محتوى قاعدة البيانات
- التحقق من حالة قاعدة البيانات

الاستخدام:
    python db_manager.py [الأمر]

الأوامر المتاحة:
    create: إنشاء جداول قاعدة البيانات وإضافة البيانات الأولية
    check: التحقق من حالة قاعدة البيانات وعرض إحصائيات
    reset: إعادة تعيين قاعدة البيانات (حذف وإعادة إنشاء)
"""

import sys
import argparse
import os
from app import app, db
from models import Category, Book, Subscriber, Settings, Admin
from werkzeug.security import generate_password_hash

# تعريف تصنيفات الكتب وأيقوناتها
CATEGORY_ICONS = {
    'الروايات والقصص': 'book',
    'المكتبة الإسلامية': 'moon-stars',
    'الأدب والشعر': 'pen',
    'علم النفس والمجتمع': 'people',
    'الفكر والفلسفة': 'lightbulb',
    'التنمية البشرية': 'graph-up',
    'إدارة الأعمال': 'briefcase',
    'المكتبة الطبية': 'heart',
    'المكتبة الهندسية': 'gear',
    'التقنية والبرمجة': 'code-square',
    'الكتب العلمية': 'journal-richtext',
    'الإقتصاد والتسويق': 'cash-coin',
    'الأسرة والتربية': 'people-fill',
    'كتب المرأة': 'gender-female',
    'كتب الأطفال': 'emoji-smile',
    'التعليم والتدريس': 'mortarboard',
    'مكتبة اللغات': 'translate',
    'التاريخ والجغرافيا': 'globe',
    'السياسة والقانون': 'bank',
    'كتب الرياضة': 'trophy',
    'مكتبة الزراعة': 'tree',
    'الأعمال الكاملة': 'collection',
    'مذكرات وسير': 'journal-text',
    'مجلات وصحف': 'newspaper'
}

def clean_unused_databases():
    """تنظيف قواعد البيانات غير المستخدمة وترك قاعدة البيانات النشطة فقط"""
    # الحصول على مسار قاعدة البيانات المستخدمة من ملف الإعدادات
    db_uri = app.config['SQLALCHEMY_DATABASE_URI']
    current_db_path = db_uri.replace('sqlite:///', '')
    
    # مسارات ملفات قواعد البيانات المحتملة
    root_dir = os.path.dirname(os.path.abspath(__file__))
    potential_db_files = [
        os.path.join(root_dir, 'library.db'),
        os.path.join(root_dir, 'instance', 'library.db')
    ]
    
    print("\n===== تنظيف قواعد البيانات غير المستخدمة =====")
    print(f"قاعدة البيانات النشطة: {current_db_path}")
    
    # حذف ملفات قواعد البيانات غير المستخدمة إذا كانت موجودة
    for db_file in potential_db_files:
        if os.path.exists(db_file) and db_file != current_db_path:
            try:
                # فحص حجم الملف قبل الحذف
                file_size = os.path.getsize(db_file)
                if file_size == 0:
                    os.remove(db_file)
                    print(f"تم حذف قاعدة بيانات فارغة: {db_file}")
                else:
                    print(f"تحذير: تم العثور على قاعدة بيانات غير مستخدمة بحجم {file_size} بايت: {db_file}")
                    print("لم يتم حذفها للحفاظ على البيانات المحتملة، يرجى مراجعتها يدويًا.")
            except Exception as e:
                print(f"خطأ أثناء محاولة حذف {db_file}: {e}")
    
    print("===== اكتمل تنظيف قواعد البيانات =====")

def create_database():
    """إنشاء جداول قاعدة البيانات وإضافة البيانات الأولية"""
    try:
        # التأكد من وجود مجلد instance لقاعدة البيانات
        instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
        os.makedirs(instance_dir, exist_ok=True)
        
        # إنشاء جداول قاعدة البيانات
        db.create_all()
        
        # إنشاء مجلدات التحميل إذا لم تكن موجودة
        uploads_folder = os.path.join(app.config['UPLOAD_FOLDER'])
        covers_folder = os.path.join(uploads_folder, 'covers')
        pdfs_folder = os.path.join(uploads_folder, 'pdfs')
        
        os.makedirs(uploads_folder, exist_ok=True)
        os.makedirs(covers_folder, exist_ok=True)
        os.makedirs(pdfs_folder, exist_ok=True)
        
        # إضافة الفئات
        categories_added = 0
        for name, icon in CATEGORY_ICONS.items():
            if not Category.query.filter_by(name=name).first():
                category = Category(
                    name=name,
                    icon=icon,
                    description=f'مجموعة مختارة من الكتب في مجال {name}'
                )
                db.session.add(category)
                categories_added += 1
        
        # إنشاء حساب المسؤول الافتراضي
        if not Admin.query.filter_by(username='admin').first():
            admin = Admin(
                username='admin',
                password=generate_password_hash('admin123')
            )
            db.session.add(admin)
            print("تم إنشاء حساب المسؤول الافتراضي (admin/admin123)")
            print("تنبيه: يجب تغيير كلمة المرور فور تسجيل الدخول لأول مرة!")
        
        # إنشاء إعدادات الموقع الافتراضية
        if not Settings.query.first():
            settings = Settings(
                site_name='مكتبة نجمة',
                motivational_quote='وَقُلْ رَبِّ زِدْنِي عِلْمًا',
                about_content='مكتبة نجمة هي مشروع مفتوح المصدر يهدف إلى نشر المعرفة والثقافة من خلال توفير مكتبة رقمية شاملة ومجانية.'
            )
            db.session.add(settings)
        
        # حفظ التغييرات في قاعدة البيانات
        db.session.commit()
        
        print(f"تم إنشاء قاعدة البيانات بنجاح!")
        print(f"تم إضافة {categories_added} فئة.")
        
        return True
    except Exception as e:
        print(f"خطأ في إنشاء قاعدة البيانات: {str(e)}")
        return False

def check_database():
    """التحقق من حالة قاعدة البيانات وعرض إحصائيات"""
    try:
        # إحصائيات قاعدة البيانات
        categories_count = Category.query.count()
        books_count = Book.query.count()
        subscribers_count = Subscriber.query.count()
        admins_count = Admin.query.count()
        
        print("\n=== إحصائيات قاعدة البيانات ===")
        print(f"عدد الفئات: {categories_count}")
        print(f"عدد الكتب: {books_count}")
        print(f"عدد المشتركين: {subscribers_count}")
        print(f"عدد المسؤولين: {admins_count}")
        
        # عرض معلومات الفئات
        if categories_count > 0:
            print("\n=== قائمة الفئات ===")
            categories = Category.query.all()
            for i, cat in enumerate(categories, 1):
                print(f"{i}. {cat.name} (الأيقونة: {cat.icon})")
        
        # التحقق من وجود حساب مسؤول
        if admins_count == 0:
            print("\nتحذير: لا يوجد حساب مسؤول في قاعدة البيانات!")
        
        # التحقق من إعدادات الموقع
        settings = Settings.query.first()
        if not settings:
            print("\nتحذير: لم يتم تكوين إعدادات الموقع!")
        else:
            print(f"\nاسم الموقع: {settings.site_name}")
        
        return True
    except Exception as e:
        print(f"خطأ في التحقق من قاعدة البيانات: {str(e)}")
        return False

def reset_database():
    """إعادة تعيين قاعدة البيانات (حذف وإعادة إنشاء)"""
    try:
        # حذف جميع الجداول
        db.drop_all()
        print("تم حذف جميع جداول قاعدة البيانات.")
        
        # إعادة إنشاء قاعدة البيانات
        create_database()
        
        return True
    except Exception as e:
        print(f"خطأ في إعادة تعيين قاعدة البيانات: {str(e)}")
        return False

# معالجة الأوامر من سطر الأوامر
def main():
    """معالجة الأوامر من سطر الأوامر"""
    parser = argparse.ArgumentParser(description='أداة إدارة قاعدة بيانات مكتبة نجمة')
    parser.add_argument('command', choices=['create', 'check', 'reset', 'clean'], 
                        help='الأمر الذي تريد تنفيذه')
    
    args = parser.parse_args(sys.argv[1:])
    
    # تنفيذ الأمر المطلوب
    with app.app_context():
        if args.command == 'create':
            clean_unused_databases()  # تنظيف قواعد البيانات غير المستخدمة أولاً
            create_database()
        elif args.command == 'check':
            check_database()
        elif args.command == 'reset':
            confirmation = input("هذا سيؤدي إلى حذف جميع البيانات! هل أنت متأكد؟ (y/n): ")
            if confirmation.lower() == 'y':
                reset_database()
            else:
                print("تم إلغاء العملية.")
        elif args.command == 'clean':
            clean_unused_databases()
        else:
            print(f'أمر غير معروف: {args.command}')
            sys.exit(1)

if __name__ == '__main__':
    if len(sys.argv) > 1:
        main()
    else:
        # إذا لم يتم تحديد أي أوامر، افتراضياً قم بإنشاء قاعدة البيانات
        with app.app_context():
            create_database()

