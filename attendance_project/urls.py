from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static


def api_root(request):
    return JsonResponse({
        'project': 'Student Attendance GPS — Saidov Abbosxon',
        'version': '1.0',
        'endpoints': {
            'groups':   '/api/groups/',
            'students': '/api/students/',
            'subjects': '/api/subjects/',
            'sessions': '/api/sessions/',
            'records':  '/api/records/',
            'admin':    '/admin/',
        },
        'special_actions': {
            'start_session':    'POST /api/sessions/{id}/start/',
            'finish_session':   'POST /api/sessions/{id}/finish/',
            'gps_check':        'POST /api/sessions/{id}/check-gps/',
            'gps_bulk_check':   'POST /api/sessions/{id}/check-gps-bulk/',
            'session_records':  'GET  /api/sessions/{id}/records/',
            'export_csv':       'GET  /api/sessions/{id}/export-csv/',
            'summary':          'GET  /api/sessions/{id}/summary/',
            'student_history':  'GET  /api/students/{id}/history/',
        }
    })


urlpatterns = [
    path('',       api_root),
    path('admin/', admin.site.urls),
    path('api/',   include('attendance.urls')),
    path('api-auth/', include('rest_framework.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
