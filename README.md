# 🎓 Student Attendance GPS — Django Backend
**Muallif: Saidov Abbosxon Bahromo'g'li**

---

## O'rnatish

```bash
pip install django djangorestframework django-cors-headers

cd attendance_project
python manage.py migrate
python manage.py seed_data          # Demo talabalar yuklanadi
python manage.py createsuperuser    # Admin foydalanuvchi
python manage.py runserver
```

---

## API Endpointlar

| Endpoint | Metod | Tavsif |
|----------|-------|--------|
| `/` | GET | API hujjati |
| `/admin/` | GET | Django Admin |
| `/api/groups/` | GET/POST | Guruhlar |
| `/api/students/` | GET/POST | Talabalar |
| `/api/subjects/` | GET/POST | Fanlar |
| `/api/sessions/` | GET/POST | Sessiyalar |
| `/api/records/` | GET | Davomad yozuvlari |

## Maxsus Endpointlar

| Endpoint | Metod | Tavsif |
|----------|-------|--------|
| `/api/sessions/{id}/start/` | POST | Darsni boshlash |
| `/api/sessions/{id}/finish/` | POST | Darsni yakunlash |
| `/api/sessions/{id}/check-gps/` | POST | GPS tekshiruv (1 talaba) |
| `/api/sessions/{id}/check-gps-bulk/` | POST | GPS tekshiruv (ko'p talaba) |
| `/api/sessions/{id}/records/` | GET | Barcha yozuvlar |
| `/api/sessions/{id}/export-csv/` | GET | CSV yuklab olish |
| `/api/sessions/{id}/summary/` | GET | Xulosa |
| `/api/students/{id}/history/` | GET | Talaba tarixi |

---

## GPS Tekshiruv Misoli

**1. Sessiya yaratish:**
```http
POST /api/sessions/
{
  "subject": 1,
  "group": 1,
  "date": "2025-06-05",
  "radius_meters": 150,
  "late_threshold": 10
}
```

**2. Darsni boshlash:**
```http
POST /api/sessions/1/start/
```

**3. Talaba GPS yuborish:**
```http
POST /api/sessions/1/check-gps/
{
  "student_id": 1,
  "latitude": 41.2997,
  "longitude": 69.2403
}
```

**Javob:**
```json
{
  "student_id": 1,
  "status": "present",
  "status_text": "Kelgan ✅",
  "distance_m": 28.4,
  "inside_zone": true
}
```

**4. CSV eksport:**
```http
GET /api/sessions/1/export-csv/
```

---

## Modellar

```
Group → Student (ko'p talaba)
Subject + Group → Session
Session + Student → AttendanceRecord
  └── status: present | late | absent | pending
  └── latitude, longitude, distance_m
```

## GPS Algoritm (Haversine)

Campus koordinatasidan talaba koordinatasigacha bo'lgan masofa metrda hisoblanadi.
Agar masofa `radius_meters` dan kam bo'lsa → **Kelgan**.
Agar kechikkan bo'lsa → **Kech qolgan**.
Aks holda → **Kelmagan**.

---
**Admin:** http://127.0.0.1:8000/admin/ | login: admin | parol: admin123
