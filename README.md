# SmilePalette — Dental Shade Comparator

مقارنة ظلال الأسنان بين 5 أنظمة تلوين عالمية باستخدام خوارزمية CIEDE2000.

---

## هيكل المشروع

```
smile_palette/
├── backend/
│   ├── main.py          ← API (محدّث للإنتاج)
│   ├── shade_data.py    ← بيانات الأنظمة + خوارزمية CIEDE2000
│   └── requirements.txt
├── frontend/
│   └── index.html
├── Dockerfile           ← للـ backend
├── docker-compose.yml   ← لتشغيل الكل دفعة واحدة
├── .env.example         ← انسخه وعدّله
└── .gitignore
```

---

## التشغيل المحلي (بدون Docker)

```bash
# 1. الإعداد
cd backend
pip install -r requirements.txt

# 2. التشغيل
uvicorn main:app --reload --port 8000
```

افتح `frontend/index.html` في المتصفح — الخادم يجب أن يكون شغّالاً أولاً.

---

## النشر بـ Docker (موصى به)

```bash
# 1. أنشئ ملف البيئة
cp .env.example .env
# عدّل ALLOWED_ORIGINS بنطاق موقعك الفعلي

# 2. شغّل كل شيء
docker compose up -d

# 3. تحقق من الصحة
curl http://localhost:8000/health
```

---

## النشر على خادم (Railway / Render / VPS)

### متغيرات البيئة المطلوبة

| المتغير | الوصف | القيمة الافتراضية |
|---------|-------|-------------------|
| `ALLOWED_ORIGINS` | النطاقات المسموح لها (مفصولة بفاصلة) | `http://localhost:5500` |
| `RATE_LIMIT_PER_MINUTE` | الحد الأقصى للطلبات لكل IP في الدقيقة | `60` |
| `API_KEY` | مفتاح API (اختياري — اتركه فارغاً لتعطيله) | فارغ |

### مثال للإنتاج

```
ALLOWED_ORIGINS=https://smilepalette.com,https://www.smilepalette.com
RATE_LIMIT_PER_MINUTE=30
API_KEY=your-secret-key
```

### بعد نشر الـ backend، عدّل الفرونت إند

في `frontend/index.html`، غيّر هذا السطر:
```js
// قبل:
const API_BASE = 'http://localhost:8000';

// بعد:
const API_BASE = 'https://api.smilepalette.com';   // ← رابط الخادم الفعلي
```

---

## نقاط الـ API

| Method | Endpoint | الوصف |
|--------|----------|-------|
| GET | `/health` | فحص صحة الخادم |
| GET | `/systems` | قائمة الأنظمة الخمسة |
| GET | `/shades/{system}` | ظلال نظام معين |
| GET | `/compare/{system}/{shade}` | مقارنة ظل |
| POST | `/compare` | مقارنة ظل (JSON body) |

الـ API docs: `http://localhost:8000/docs`

---

## تفسير قيمة ΔE (CIEDE2000)

| القيمة | التفسير |
|--------|---------|
| < 1.5 | ممتاز — فرق غير محسوس للعين |
| 1.5 – 3.0 | جيد — مقبول سريرياً |
| 3.0 – 6.0 | مقبول — فرق ملحوظ |
| > 6.0 | تقريبي — يُنصح بالتحقق يدوياً |

> **تنبيه:** النتائج للاسترشاد فقط. دائماً تحقق بالمقارنة اليدوية مع الدليل المادي.
