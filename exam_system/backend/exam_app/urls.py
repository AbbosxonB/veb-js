from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.user_login, name='login'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Exam management (for teachers)
    path('exams/', views.manage_exams, name='manage_exams'),
    path('exams/<int:exam_id>/', views.exam_detail, name='exam_detail'),
    path('exams/<int:exam_id>/questions/', views.exam_questions, name='exam_questions'),
    path('exams/<int:exam_id>/import-questions/', views.import_questions, name='import_questions'),
    
    # Exam taking
    path('exams/<int:exam_id>/start/', views.start_exam, name='start_exam'),
    path('results/<int:result_id>/submit/', views.submit_exam, name='submit_exam'),
    
    # Admin functions
    path('groups/', views.manage_groups, name='manage_groups'),
    path('students/import/', views.import_students, name='import_students'),
    path('results/export/', views.export_results, name='export_results'),
]