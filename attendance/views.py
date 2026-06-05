from django.http import HttpResponse
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Group, Student, Subject, Session, AttendanceRecord
from .serializers import (
    GroupSerializer, StudentSerializer, SubjectSerializer,
    SessionSerializer, AttendanceRecordSerializer,
    GPSCheckSerializer, BulkGPSCheckSerializer,
)
from .utils import haversine_distance, determine_status, export_attendance_csv


# ─── Groups ─────────────────────────────────────────────────────────
class GroupViewSet(viewsets.ModelViewSet):
    queryset = Group.objects.all()
    serializer_class = GroupSerializer

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        """Guruh talabalari ro'yxati"""
        group = self.get_object()
        qs = group.students.filter(is_active=True)
        return Response(StudentSerializer(qs, many=True).data)


# ─── Students ────────────────────────────────────────────────────────
class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.select_related('group').filter(is_active=True)
    serializer_class = StudentSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        group_id = self.request.query_params.get('group')
        search   = self.request.query_params.get('search')
        if group_id:
            qs = qs.filter(group_id=group_id)
        if search:
            qs = qs.filter(full_name__icontains=search)
        return qs

    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        """Talabaning davomad tarixi"""
        student = self.get_object()
        records = AttendanceRecord.objects.filter(
            student=student
        ).select_related('session', 'session__subject').order_by('-session__date')[:30]
        return Response(AttendanceRecordSerializer(records, many=True).data)


# ─── Subjects ────────────────────────────────────────────────────────
class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer


# ─── Sessions ────────────────────────────────────────────────────────
class SessionViewSet(viewsets.ModelViewSet):
    queryset = Session.objects.select_related('subject', 'group').all()
    serializer_class = SessionSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        status_f = self.request.query_params.get('status')
        group_id = self.request.query_params.get('group')
        if status_f:
            qs = qs.filter(status=status_f)
        if group_id:
            qs = qs.filter(group_id=group_id)
        return qs

    # ── Darsni boshlash ──────────────────────────────────────────────
    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        session = self.get_object()
        if session.status != 'pending':
            return Response(
                {'error': 'Dars allaqachon boshlangan yoki yakunlangan'},
                status=status.HTTP_400_BAD_REQUEST
            )
        session.status     = 'active'
        session.start_time = timezone.localtime(timezone.now()).time()
        session.save()

        # Barcha talabalar uchun "pending" yozuvlarini yaratish
        students = Student.objects.filter(group=session.group, is_active=True)
        records  = [
            AttendanceRecord(session=session, student=st, status='pending')
            for st in students
            if not AttendanceRecord.objects.filter(session=session, student=st).exists()
        ]
        AttendanceRecord.objects.bulk_create(records)

        return Response({
            'message': f'Dars boshlandi. {len(records)} talaba ro\'yxati yaratildi.',
            'session': SessionSerializer(session).data,
        })

    # ── Darsni yakunlash ─────────────────────────────────────────────
    @action(detail=True, methods=['post'])
    def finish(self, request, pk=None):
        session = self.get_object()
        if session.status != 'active':
            return Response(
                {'error': 'Dars faol emas'},
                status=status.HTTP_400_BAD_REQUEST
            )
        session.status   = 'finished'
        session.end_time = timezone.localtime(timezone.now()).time()
        session.save()

        # Hali tekshirilmaganlarni "absent" qilib belgilash
        session.attendance_records.filter(status='pending').update(status='absent')

        return Response({
            'message': 'Dars yakunlandi',
            'summary': session.attendance_summary,
        })

    # ── GPS tekshiruv (bitta talaba) ─────────────────────────────────
    @action(detail=True, methods=['post'], url_path='check-gps')
    def check_gps(self, request, pk=None):
        session = self.get_object()
        if session.status != 'active':
            return Response(
                {'error': 'Dars faol emas. Avval darsni boshlang.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        serializer = GPSCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        try:
            record = AttendanceRecord.objects.get(
                session=session, student_id=data['student_id']
            )
        except AttendanceRecord.DoesNotExist:
            return Response(
                {'error': 'Bu talaba bu sessiyaga tegishli emas'},
                status=status.HTTP_404_NOT_FOUND
            )

        distance = haversine_distance(
            data['latitude'], data['longitude'],
            session.campus_lat, session.campus_lng,
        )
        att_status = determine_status(
            distance, session.radius_meters,
            session.start_time, session.late_threshold,
        )

        record.latitude   = data['latitude']
        record.longitude  = data['longitude']
        record.distance_m = round(distance, 2)
        record.status     = att_status
        record.checked_at = timezone.now()
        record.note       = data.get('note', '')
        record.save()

        labels = {'present': 'Kelgan ✅', 'late': 'Kech qolgan ⚠️', 'absent': 'Kelmagan ❌'}
        return Response({
            'student_id':  data['student_id'],
            'status':      att_status,
            'status_text': labels.get(att_status, att_status),
            'distance_m':  round(distance, 1),
            'inside_zone': att_status in ('present', 'late'),
            'record':      AttendanceRecordSerializer(record).data,
        })

    # ── GPS tekshiruv (ko'p talaba) ──────────────────────────────────
    @action(detail=True, methods=['post'], url_path='check-gps-bulk')
    def check_gps_bulk(self, request, pk=None):
        session = self.get_object()
        if session.status != 'active':
            return Response({'error': 'Dars faol emas'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = BulkGPSCheckSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        checks  = serializer.validated_data['checks']
        results = []

        for item in checks:
            try:
                record = AttendanceRecord.objects.get(
                    session=session, student_id=item['student_id']
                )
            except AttendanceRecord.DoesNotExist:
                results.append({'student_id': item['student_id'], 'error': 'Topilmadi'})
                continue

            distance   = haversine_distance(
                item['latitude'], item['longitude'],
                session.campus_lat, session.campus_lng,
            )
            att_status = determine_status(
                distance, session.radius_meters,
                session.start_time, session.late_threshold,
            )
            record.latitude   = item['latitude']
            record.longitude  = item['longitude']
            record.distance_m = round(distance, 2)
            record.status     = att_status
            record.checked_at = timezone.now()
            record.note       = item.get('note', '')
            record.save()

            results.append({
                'student_id': item['student_id'],
                'status':     att_status,
                'distance_m': round(distance, 1),
                'inside':     att_status in ('present', 'late'),
            })

        return Response({
            'checked': len(results),
            'results': results,
            'summary': session.attendance_summary,
        })

    # ── Davomad ro'yxati ─────────────────────────────────────────────
    @action(detail=True, methods=['get'])
    def records(self, request, pk=None):
        session = self.get_object()
        qs = session.attendance_records.select_related(
            'student', 'student__group'
        ).all()
        status_f = request.query_params.get('status')
        if status_f:
            qs = qs.filter(status=status_f)
        return Response(AttendanceRecordSerializer(qs, many=True).data)

    # ── CSV eksport ──────────────────────────────────────────────────
    @action(detail=True, methods=['get'], url_path='export-csv')
    def export_csv(self, request, pk=None):
        session  = self.get_object()
        csv_data = export_attendance_csv(session)
        filename = f"davomad_{session.group.name}_{session.date}.csv"
        response = HttpResponse(
            '\ufeff' + csv_data,
            content_type='text/csv; charset=utf-8',
        )
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response

    # ── Xulosa ───────────────────────────────────────────────────────
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        session = self.get_object()
        return Response({
            'session':  SessionSerializer(session).data,
            'summary':  session.attendance_summary,
            'records':  AttendanceRecordSerializer(
                session.attendance_records.select_related('student').all(),
                many=True,
            ).data,
        })


# ─── AttendanceRecord ────────────────────────────────────────────────
class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.select_related(
        'student', 'session', 'student__group'
    ).all()
    serializer_class = AttendanceRecordSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        session_id = self.request.query_params.get('session')
        student_id = self.request.query_params.get('student')
        status_f   = self.request.query_params.get('status')
        if session_id:
            qs = qs.filter(session_id=session_id)
        if student_id:
            qs = qs.filter(student_id=student_id)
        if status_f:
            qs = qs.filter(status=status_f)
        return qs
