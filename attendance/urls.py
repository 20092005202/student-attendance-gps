from rest_framework.routers import DefaultRouter
from .views import (
    GroupViewSet, StudentViewSet, SubjectViewSet,
    SessionViewSet, AttendanceRecordViewSet,
)

router = DefaultRouter()
router.register(r'groups',    GroupViewSet)
router.register(r'students',  StudentViewSet)
router.register(r'subjects',  SubjectViewSet)
router.register(r'sessions',  SessionViewSet)
router.register(r'records',   AttendanceRecordViewSet)

urlpatterns = router.urls
