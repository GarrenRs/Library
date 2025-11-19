#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
سكريبت لتهيئة إعدادات مكتبة نجمة وضمان وجود روابط وسائل التواصل الاجتماعي

هذا السكريبت سيقوم بإنشاء أو تحديث سجل الإعدادات في قاعدة البيانات
"""

import os
import sys
from datetime import datetime

# إضافة المجلد الحالي إلى مسار Python
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# استيراد التطبيق وقاعدة البيانات من ملف app.py
from app import app, db
from models import Settings

def format_url(url):
    """إضافة بروتوكول HTTPS إلى الروابط التي لا تحتوي على بروتوكول"""
    if not url:
        return url
        
    # معالجة حالات الخطأ الشائعة
    if 'https://http://' in url:
        url = url.replace('https://http://', 'https://')
    if 'http://https://' in url:
        url = url.replace('http://https://', 'https://')
            
    # التأكد من وجود البروتوكول
    if url and not url.startswith(('http://', 'https://')):
        url = f"https://{url}"
            
    return url

def init_settings():
    """تهيئة إعدادات مكتبة نجمة وضمان وجود روابط وسائل التواصل الاجتماعي"""
    # التأكد من وجود مجلد instance للتأكد من وجود قاعدة البيانات
    instance_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'instance')
    os.makedirs(instance_dir, exist_ok=True)
    
    with app.app_context():
        # إنشاء جداول قاعدة البيانات إذا لم تكن موجودة
        db.create_all()
        
        # التحقق من وجود سجل الإعدادات
        settings = Settings.query.first()
        
        if not settings:
            print("إنشاء سجل إعدادات جديد...")
            settings = Settings(
                # إعدادات عامة
                site_name='مكتبة نجمة',
                site_description='منصة عربية لمشاركة الكتب والمعرفة بشكل مجاني',
                footer_text='جميع الحقوق محفوظة © مكتبة نجمة 2025',
                
                # وسائل التواصل الاجتماعي
                facebook_url='https://facebook.com',
                facebook_enabled=True,
                
                twitter_url='https://twitter.com',
                twitter_enabled=True,
                
                instagram_url='https://instagram.com',
                instagram_enabled=True,
                
                telegram_url='https://telegram.org',
                telegram_enabled=True,
                
                youtube_url='https://youtube.com',
                youtube_enabled=True,
                
                whatsapp_number='+966500000000',
                whatsapp_enabled=True,
                
                # محتوى
                motivational_quote='وَقُلْ رَبِّ زِدْنِي عِلْمًا',
                about_content='مكتبة نجمة هي مشروع مفتوح المصدر يهدف إلى نشر المعرفة والثقافة من خلال توفير مكتبة رقمية شاملة ومجانية.'
            )
            db.session.add(settings)
            db.session.commit()
            print("تم إنشاء سجل الإعدادات بنجاح!")
        else:
            print("تحديث سجل الإعدادات الموجود...")
            # التأكد من وجود حقول تفعيل وسائل التواصل الاجتماعي
            if not hasattr(settings, 'facebook_enabled') or settings.facebook_enabled is None:
                settings.facebook_enabled = True
            if not hasattr(settings, 'twitter_enabled') or settings.twitter_enabled is None:
                settings.twitter_enabled = True
            if not hasattr(settings, 'instagram_enabled') or settings.instagram_enabled is None:
                settings.instagram_enabled = True
            if not hasattr(settings, 'telegram_enabled') or settings.telegram_enabled is None:
                settings.telegram_enabled = True
            if not hasattr(settings, 'youtube_enabled') or settings.youtube_enabled is None:
                settings.youtube_enabled = True
            if not hasattr(settings, 'whatsapp_enabled') or settings.whatsapp_enabled is None:
                settings.whatsapp_enabled = True
                
            # التأكد من وجود عناوين URL وتنسيقها بشكل صحيح
            if not settings.facebook_url:
                settings.facebook_url = "https://facebook.com"
            else:
                settings.facebook_url = format_url(settings.facebook_url)
                
            if not settings.twitter_url:
                settings.twitter_url = "https://twitter.com"
            else:
                settings.twitter_url = format_url(settings.twitter_url)
                
            if not settings.instagram_url:
                settings.instagram_url = "https://instagram.com"
            else:
                settings.instagram_url = format_url(settings.instagram_url)
                
            if not settings.telegram_url:
                settings.telegram_url = "https://telegram.org"
            else:
                settings.telegram_url = format_url(settings.telegram_url)
                
            if not settings.youtube_url:
                settings.youtube_url = "https://youtube.com"
            else:
                settings.youtube_url = format_url(settings.youtube_url)
                
            if not settings.whatsapp_number:
                settings.whatsapp_number = "+966500000000"
                
            db.session.commit()
            print("تم تحديث سجل الإعدادات بنجاح!")
            
        # عرض الإعدادات الحالية
        print("\nإعدادات وسائل التواصل الاجتماعي الحالية:")
        print(f"فيسبوك: {settings.facebook_url} (مفعّل: {settings.facebook_enabled})")
        print(f"تويتر: {settings.twitter_url} (مفعّل: {settings.twitter_enabled})")
        print(f"انستغرام: {settings.instagram_url} (مفعّل: {settings.instagram_enabled})")
        print(f"تلغرام: {settings.telegram_url} (مفعّل: {settings.telegram_enabled})")
        print(f"يوتيوب: {settings.youtube_url} (مفعّل: {settings.youtube_enabled})")
        print(f"واتساب: {settings.whatsapp_number} (مفعّل: {settings.whatsapp_enabled})")
        
        return settings

if __name__ == '__main__':
    init_settings()
    print("\nاكتملت تهيئة الإعدادات بنجاح! يجب أن تظهر أيقونات وسائل التواصل الاجتماعي في تذييل الصفحة الآن.")
