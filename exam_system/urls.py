from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('exam_system.users.urls')),
    path('api/exams/', include('exam_system.exams.urls')),
    path('api/results/', include('exam_system.results.urls')),
]