# Mukammal Onlayn Imtihon Tizimi

Bu loyiha to'liq funksional onlayn imtihon tizimini amalga oshiradi. Loyiha Django (backend) va React (frontend) texnologiyalaridan foydalanadi.

## Texnologik stek

- **Backend**: Python 3.12, Django 5+, Django REST Framework
- **Database**: MySQL (utf8mb4)
- **Frontend**: React 18+, Vite, Tailwind CSS
- **API**: REST API (session-based authentication)

## Foydalanuvchi rollari

1. **Admin** - tizim boshqaruvchisi
2. **O'qituvchi** - imtihonlar yaratadi va boshqaradi
3. **Talaba** - imtihonlarga kiradi va natijalarni ko'radi

## O'rnatish

### Backend (Django) qismi:

1. Loyiha papkasiga kirish:
   ```bash
   cd /workspace/exam_system/backend
   ```

2. Virtual muhit yaratish:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # yoki
   venv\Scripts\activate  # Windows
   ```

3. Kerakli paketlarni o'rnatish:
   ```bash
   pip install django djangorestframework mysql-connector-python pandas openpyxl
   ```

4. Migratsiyalarni bajarish:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. Super foydalanuvchi yaratish:
   ```bash
   python manage.py createsuperuser
   ```

6. Serverni ishga tushirish:
   ```bash
   python manage.py runserver
   ```

### Frontend (React) qismi:

1. Frontend papkasiga kirish:
   ```bash
   cd /workspace/exam_system/frontend
   ```

2. Kerakli paketlarni o'rnatish:
   ```bash
   npm install
   ```

3. Tailwind CSS ni o'rnatish:
   ```bash
   npx tailwindcss init -p
   ```

4. Frontend serverini ishga tushirish:
   ```bash
   npm run dev
   ```

## Xususiyatlar

- Rolga asoslangan autentifikatsiya
- Imtihon yaratish va boshqarish
- Excel orqali savol import/export
- Real vaqtda imtihon o'tkazish
- Avtomatik ball hisoblash
- Imtihon natijalarini saqlash va ko'rish

## API Endpointlar

- `POST /api/login/` - Kirish
- `GET /api/dashboard/` - Dashboard ma'lumotlari
- `GET/POST /api/exams/` - Imtihonlar boshqaruvi
- `POST /api/exams/{id}/start/` - Imtihon boshlash
- `POST /api/results/{id}/submit/` - Imtihon yuborish
- `POST /api/exams/{id}/import-questions/` - Savollar import qilish

## Loyiha struktura

```
exam_system/
├── backend/              # Django ilovasi
│   ├── exam_app/         # Asosiy ilova
│   └── exam_project/     # Loyiha sozlamalari
└── frontend/             # React ilovasi
    ├── src/
    │   └── components/   # React komponentlar
    └── public/
```