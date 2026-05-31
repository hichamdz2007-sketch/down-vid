# 🚀 VideoJet – دليل التشغيل

## المتطلبات
- Python 3.8 أو أحدث
- ffmpeg (لدمج الصوت مع الفيديو)

---

## 1. تثبيت ffmpeg

### Windows:
1. حمّل من: https://www.gyan.dev/ffmpeg/builds/
2. فك الضغط وانسخ مسار مجلد `bin` 
3. أضفه إلى PATH من: System Properties > Environment Variables

### Mac:
```bash
brew install ffmpeg
```

### Linux (Ubuntu/Debian):
```bash
sudo apt install ffmpeg
```

---

## 2. تشغيل المشروع

افتح Terminal أو CMD داخل مجلد `videojet` ثم نفّذ:

```bash
# تثبيت المكتبات (مرة واحدة فقط)
pip install -r requirements.txt

# تشغيل التطبيق
python app.py
```

---

## 3. فتح المتصفح

بعد ظهور رسالة التشغيل، افتح:

```
http://localhost:5000
```

---

## الاستخدام

1. انسخ رابط فيديو من YouTube أو Instagram
2. الصقه في المربع واضغط **تحليل ⚡**
3. اختر الجودة المناسبة
4. يبدأ التحميل فوراً على جهازك

---

## ملاحظات
- يعمل مع YouTube وInstagram Reels
- يدعم تحميل الصوت MP3
- لا يخزّن أي فيديو على السيرفر
- لا يحتاج اتصال إنترنت خارجي غير الرابط نفسه
