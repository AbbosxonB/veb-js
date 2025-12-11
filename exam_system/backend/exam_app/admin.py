from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, Group, Subject, SubjectGroup, Student, Exam, Question, StudentResult, StudentAnswer, Notification


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active')
    list_filter = ('role', 'is_active', 'date_joined')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('role', 'is_active')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('role', 'is_active')}),
    )


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'teacher')
    list_filter = ('teacher',)
    search_fields = ('name', 'teacher__username')


@admin.register(SubjectGroup)
class SubjectGroupAdmin(admin.ModelAdmin):
    list_display = ('subject', 'group')
    list_filter = ('subject', 'group')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'group')
    list_filter = ('group',)
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'group__name')


@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'duration_minutes', 'status', 'created_by', 'created_at')
    list_filter = ('status', 'subject', 'created_by', 'created_at')
    search_fields = ('title', 'subject__name', 'created_by__username')
    date_hierarchy = 'created_at'


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('exam', 'text', 'correct_option', 'order')
    list_filter = ('exam', 'exam__subject')
    search_fields = ('text', 'exam__title')
    list_per_page = 20


@admin.register(StudentResult)
class StudentResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'attempt_number', 'score', 'total_questions', 'correct_answers', 'started_at')
    list_filter = ('exam', 'attempt_number', 'student', 'started_at')
    search_fields = ('student__username', 'exam__title')
    date_hierarchy = 'started_at'


@admin.register(StudentAnswer)
class StudentAnswerAdmin(admin.ModelAdmin):
    list_display = ('result', 'question', 'selected_option', 'is_correct', 'answered_at')
    list_filter = ('is_correct', 'selected_option')
    date_hierarchy = 'answered_at'


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('title', 'recipient_type', 'sender', 'created_at', 'is_read')
    list_filter = ('recipient_type', 'is_read', 'sender', 'created_at')
    search_fields = ('title', 'message', 'sender__username')
    date_hierarchy = 'created_at'
