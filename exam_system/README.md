# Mukammal Onlayn Imtihon Tizimi (Django + React + MySQL)

Bu loyiha uchta foydalanuvchi roliga ega (Admin, O'qituvchi, Talaba) bo'lgan, xavfsiz, masshtablanuvchi va real universitet muhitiga mos to'liq ishlaydigan onlayn test/imtihon tizimini taqdim etadi.

## Texnologiya Stek

- **Backend**: Python 3.12, Django 5+, Django REST Framework, MySQL (utf8mb4)
- **Frontend**: React 18+, Vite, React Router v6, Axios, Tailwind CSS
- **Ma'lumotlar almashinuvi**: REST API (session-based authentication)
- **Fayl ishlash**: Excel import/export (openpyxl)
- **Deploy**: Tizim lokalda (Windows + OSPanel) ishlashi kerak

## Foydalanuvchi Rollari

- **Admin**: Barcha funksiyalarga kirish huquqiga ega, foydalanuvchilarni boshqaradi
- **O'qituvchi**: Faqat o'z fanlariga tegishli testlar yaratadi va boshqaradi
- **Talaba**: Faqat o'z guruhiga tegishli testlarni topshiradi

## Asosiy Xususiyatlar

### Admin funksiyalari:
- Foydalanuvchilarni faol/nofaol qilish
- Guruhlar boshqaruvi
- Talabalarni Excel orqali import qilish
- Natijalarni Excel orqali eksport qilish
- Test holatini o'zgartirish (ochiq/yopiq)
- Xabar yuborish

### O'qituvchi funksiyalari:
- Test yaratish (asosiy ma'lumotlar kiritish)
- Excel orqali savollar import qilish
- Testlarni boshqarish (tahrirlash, o'chirish, ochish/yopish)

### Talaba funksiyalari:
- Mavjud testlarni ko'rish
- Test topshirish (25 ta tasodifiy savol)
- Natijalarni ko'rish
- Vaqt kuzatuv (taymer)

## O'rnatish

### Backend (Django) o'rnatish:

1. Loyihani klonlang
2. Virtual muhit yarating:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # yoki
   venv\Scripts\activate  # Windows
   ```
3. Kerakli paketlarni o'rnating:
   ```bash
   pip install -r requirements.txt
   ```
4. Ma'lumotlar bazasini sozlang (MySQL) - settings.py fayliga kiriting
5. Migratsiyalarni bajarish:
   ```bash
   python manage.py migrate
   ```
6. Superuser yaratish:
   ```bash
   python manage.py createsuperuser
   ```
7. Serverni ishga tushiring:
   ```bash
   python manage.py runserver
   ```

### Frontend (React) o'rnatish:

1. Frontend papkasiga o'ting:
   ```bash
   cd frontend
   ```
2. Kerakli paketlarni o'rnating:
   ```bash
   npm install
   ```
3. Frontend serverini ishga tushiring:
   ```bash
   npm run dev
   ```

## API Endpointlar

- `POST /api/login/` - Kirish
- `GET /api/dashboard/` - Rolga qarab dashboard
- `GET/POST /api/exams/` - O'qituvchi uchun testlar boshqaruvi
- `PUT/DELETE /api/exams/<id>/` - Test tahrirlash/o'chirish
- `POST /api/exams/<id>/import-questions/` - Savollar import qilish
- `POST /api/exams/<id>/start/` - Test boshlash
- `POST /api/results/<id>/submit/` - Natija yuborish
- `GET /api/exams/<id>/questions/` - Test savollarini olish
- `GET/POST /api/groups/` - Guruhlar boshqaruvi (admin)
- `POST /api/students/import/` - Talabalar import qilish (admin)
- `GET /api/results/export/` - Natijalarni eksport qilish (admin)

## Xavfsizlik

- CSRF himoyasi
- Parol hashlash
- Rollarga asoslangan kirish nazorati
- Excel import jarayonida validatsiya
- MySQL: utf8mb4, STRICT_TRANS_TABLES

## Loyiha Tuzilishi

```
exam_system/
├── backend/                 # Django backend
│   ├── exam_app/           # Asosiy ilova
│   │   ├── models.py       # Barcha model
│   │   ├── views.py        # Barcha view funksiyalar
│   │   ├── urls.py         # URL konfiguratsiyasi
│   │   └── ...
│   ├── exam_project/       # Loyiha sozlamalari
│   └── manage.py
└── frontend/               # React frontend
    ├── src/
    │   ├── components/     # Barcha React komponentlar
    │   ├── App.jsx         # Asosiy komponent
    │   └── main.jsx        # Ilovani ishga tushirish
    ├── package.json
    └── vite.config.js
```

## Maqsad

Loyiha 80+ guruh, 1000+ talaba, 100+ savoldan iborat testlar bilan ishlashi, o'qituvchi tez test yaratishi, talaba adashuvsiz test topshirishi, admin to'liq nazorat qilishi kerak. Barcha ma'lumotlar MySQLda saqlanadi, frontend esa Reactda interaktiv va zamonaviy ko'rinishda amalga oshiriladi.