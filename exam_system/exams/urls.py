from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_exams, name='exams'),
    path('<int:exam_id>/', views.get_exam_detail, name='exam_detail'),
    path('create/', views.create_exam, name='create_exam'),
    path('<int:exam_id>/update/', views.update_exam, name='update_exam'),
    path('<int:exam_id>/delete/', views.delete_exam, name='delete_exam'),
    path('<int:exam_id>/import-questions/', views.import_questions_excel, name='import_questions'),
    path('<int:exam_id>/for-student/', views.get_exam_for_student, name='exam_for_student'),
    path('available-for-student/', views.get_available_exams_for_student, name='available_exams_student'),
]