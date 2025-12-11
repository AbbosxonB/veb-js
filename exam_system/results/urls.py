from django.urls import path
from . import views

urlpatterns = [
    path('', views.get_results, name='results'),
    path('submit/<int:exam_id>/', views.submit_exam_answers, name='submit_answers'),
    path('export/', views.export_results_excel, name='export_results'),
    path('messages/', views.get_messages, name='messages'),
    path('messages/send/', views.send_message, name='send_message'),
    path('reset-attempt/<int:result_id>/', views.reset_attempt, name='reset_attempt'),
    path('attempts/<int:student_id>/<int:exam_id>/', views.get_student_attempts, name='student_attempts'),
]