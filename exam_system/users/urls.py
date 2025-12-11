from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('profile/', views.get_user_profile, name='profile'),
    path('groups/', views.get_groups, name='groups'),
    path('subjects/', views.get_subjects, name='subjects'),
    path('users/', views.get_users, name='get_users'),
    path('users/create/', views.create_user, name='create_user'),
    path('users/<int:user_id>/status/', views.update_user_status, name='update_user_status'),
    path('users/import-students/', views.import_students_excel, name='import_students'),
    path('subject-groups/', views.get_subject_groups, name='subject_groups'),
    path('subject-groups/create/', views.create_subject_group, name='create_subject_group'),
]