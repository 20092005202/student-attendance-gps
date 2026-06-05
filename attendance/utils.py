import math
import csv
import io
from django.utils import timezone


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Ikki GPS koordinata orasidagi masofani metrda hisoblaydi.
    Haversine formula ishlatiladi.
    """
    R = 6_371_000  # Yer radiusi (metr)

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lng2 - lng1)

    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return R * c  # metrda


def determine_status(distance_m: float, radius_m: float,
                     session_start, late_threshold_min: int = 10) -> str:
    """
    Masofaga va vaqtga qarab talaba holatini aniqlaydi.
    """
    if distance_m <= radius_m:
        if session_start:
            now = timezone.localtime(timezone.now()).time()
            from datetime import datetime, timedelta
            start_dt = datetime.combine(datetime.today(), session_start)
            late_dt  = (start_dt + timedelta(minutes=late_threshold_min)).time()
            if now > late_dt:
                return 'late'
        return 'present'
    return 'absent'


def export_attendance_csv(session) -> str:
    """
    Sessiya davomad ma'lumotlarini CSV formatga o'giradi.
    """
    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'ID', 'Talaba kodi', 'Ism Familiya', 'Guruh',
        'Holat', 'Lat', 'Lng', 'Masofa (m)', 'Vaqt', 'Izoh'
    ])

    for rec in session.attendance_records.select_related('student', 'student__group').all():
        writer.writerow([
            rec.id,
            rec.student.student_id,
            rec.student.full_name,
            rec.student.group.name if rec.student.group else '',
            rec.get_status_display(),
            rec.latitude  or '',
            rec.longitude or '',
            round(rec.distance_m, 1) if rec.distance_m is not None else '',
            rec.checked_at.strftime('%Y-%m-%d %H:%M:%S') if rec.checked_at else '',
            rec.note,
        ])

    return output.getvalue()
