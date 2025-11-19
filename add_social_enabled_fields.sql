-- إضافة أعمدة تفعيل/تعطيل وسائل التواصل الاجتماعي

-- فيسبوك
ALTER TABLE settings ADD COLUMN facebook_enabled BOOLEAN DEFAULT 1;

-- تويتر
ALTER TABLE settings ADD COLUMN twitter_enabled BOOLEAN DEFAULT 1;

-- انستغرام
ALTER TABLE settings ADD COLUMN instagram_enabled BOOLEAN DEFAULT 1;

-- تلغرام
ALTER TABLE settings ADD COLUMN telegram_enabled BOOLEAN DEFAULT 1;

-- يوتيوب
ALTER TABLE settings ADD COLUMN youtube_enabled BOOLEAN DEFAULT 1;

-- واتساب
ALTER TABLE settings ADD COLUMN whatsapp_enabled BOOLEAN DEFAULT 1;
