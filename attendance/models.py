from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Group(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Guruh nomi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Guruh"
        verbose_name_plural = "Guruhlar"
        ordering = ['name']

    def __str__(self):
        return self.name


class Student(models.Model):
    student_id  = models.CharField(max_length=20, unique=True, verbose_name="Talaba ID")
    full_name   = models.CharField(max_length=150, verbose_name="To'liq ismi")
    group       = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, related_name='students')
    phone       = models.CharField(max_length=20, blank=True, verbose_name="Telefon")
    email       = models.EmailField(blank=True, verbose_name="Email")
    is_active   = models.BooleanField(default=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Talaba"
        verbose_name_plural = "Talabalar"
        ordering = ['full_name']

    def __str__(self):
        return f"{self.student_id} — {self.full_name}"


class Subject(models.Model):
    name        = models.CharField(max_length=100, verbose_name="Fan nomi")
    teacher     = models.CharField(max_length=100, verbose_name="O'qituvchi")
    schedule    = models.CharField(max_length=50, blank=True, verbose_name="Dars vaqti")

    class Meta:
        verbose_name = "Fan"
        verbose_name_plural = "Fanlar"
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.teacher})"


class Session(models.Model):
    STATUS_CHOICES = [
        ('pending',  'Kutilmoqda'),
        ('active',   'Faol'),
        ('finished', 'Yakunlangan'),
    ]
    subject         = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='sessions')
    group           = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='sessions')
    date            = models.DateField(default=timezone.localdate, verbose_name="Sana")
    start_time      = models.TimeField(null=True, blank=True, verbose_name="Boshlanish")
    end_time        = models.TimeField(null=True, blank=True, verbose_name="Tugash")
    status          = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    campus_lat      = models.FloatField(default=41.2995, verbose_name="Campus Lat")
    campus_lng      = models.FloatField(default=69.2401, verbose_name="Campus Lng")
    radius_meters   = models.PositiveIntegerField(default=150, verbose_name="Radius (m)")
    late_threshold  = models.PositiveIntegerField(default=10, verbose_name="Kech chegarasi (daqiqa)")
    created_by      = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Dars sessiyasi"
        verbose_name_plural = "Dars sessiyalari"
        ordering = ['-date', '-created_at']

    def __str__(self):
        return f"{self.subject.name} | {self.group.name} | {self.date}"

    @property
    def attendance_summary(self):
        records = self.attendance_records.all()
        return {
            'total':   records.count(),
            'present': records.filter(status='present').count(),
            'late':    records.filter(status='late').count(),
            'absent':  records.filter(status='absent').count(),
        }


class AttendanceRecord(models.Model):
    STATUS_CHOICES = [
        ('present', 'Kelgan'),
        ('late',    'Kech qolgan'),
        ('absent',  'Kelmagan'),
        ('pending', 'Tekshirilmagan'),
    ]
    session     = models.ForeignKey(Session, on_delete=models.CASCADE, related_name='attendance_records')
    student     = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance_records')
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    latitude    = models.FloatField(null=True, blank=True, verbose_name="Talaba Lat")
    longitude   = models.FloatField(null=True, blank=True, verbose_name="Talaba Lng")
    distance_m  = models.FloatField(null=True, blank=True, verbose_name="Campus masofasi (m)")
    checked_at  = models.DateTimeField(null=True, blank=True, verbose_name="Tekshirilgan vaqt")
    note        = models.TextField(blank=True, verbose_name="Izoh")

    class Meta:
        verbose_name = "Davomad yozuvi"
        verbose_name_plural = "Davomad yozuvlari"
        unique_together = ('session', 'student')
        ordering = ['student__full_name']

    def __str__(self):
        return f"{self.student.full_name} — {self.get_status_display()}"
