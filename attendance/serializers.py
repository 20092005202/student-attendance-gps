from rest_framework import serializers
from .models import Group, Student, Subject, Session, AttendanceRecord


class GroupSerializer(serializers.ModelSerializer):
    student_count = serializers.SerializerMethodField()

    class Meta:
        model = Group
        fields = ['id', 'name', 'student_count', 'created_at']

    def get_student_count(self, obj):
        return obj.students.filter(is_active=True).count()


class StudentSerializer(serializers.ModelSerializer):
    group_name = serializers.CharField(source='group.name', read_only=True)

    class Meta:
        model = Student
        fields = ['id', 'student_id', 'full_name', 'group', 'group_name',
                  'phone', 'email', 'is_active', 'created_at']


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'name', 'teacher', 'schedule']


class AttendanceRecordSerializer(serializers.ModelSerializer):
    student_name    = serializers.CharField(source='student.full_name', read_only=True)
    student_code    = serializers.CharField(source='student.student_id', read_only=True)
    group_name      = serializers.CharField(source='student.group.name', read_only=True)
    status_display  = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = AttendanceRecord
        fields = ['id', 'session', 'student', 'student_name', 'student_code',
                  'group_name', 'status', 'status_display',
                  'latitude', 'longitude', 'distance_m', 'checked_at', 'note']
        read_only_fields = ['distance_m', 'checked_at']


class SessionSerializer(serializers.ModelSerializer):
    subject_name    = serializers.CharField(source='subject.name', read_only=True)
    group_name      = serializers.CharField(source='group.name', read_only=True)
    status_display  = serializers.CharField(source='get_status_display', read_only=True)
    summary         = serializers.SerializerMethodField()

    class Meta:
        model = Session
        fields = ['id', 'subject', 'subject_name', 'group', 'group_name',
                  'date', 'start_time', 'end_time', 'status', 'status_display',
                  'campus_lat', 'campus_lng', 'radius_meters', 'late_threshold',
                  'summary', 'created_at']

    def get_summary(self, obj):
        return obj.attendance_summary


class GPSCheckSerializer(serializers.Serializer):
    """Talaba GPS koordinatasini yuboradi"""
    student_id  = serializers.IntegerField()
    latitude    = serializers.FloatField()
    longitude   = serializers.FloatField()
    note        = serializers.CharField(required=False, allow_blank=True, default='')


class BulkGPSCheckSerializer(serializers.Serializer):
    """Bir vaqtda ko'p talabalarni tekshirish"""
    checks = GPSCheckSerializer(many=True)
