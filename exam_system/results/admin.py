from django.contrib import admin
from .models import StudentResult, Message


class StudentResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'score', 'time_spent', 'attempt_number', 'completed_at')
    list_filter = ('exam', 'attempt_number', 'completed_at')
    search_fields = ('student__username', 'exam__name')
    readonly_fields = ('completed_at',)


class MessageAdmin(admin.ModelAdmin):
    list_display = ('title', 'sender', 'message_type', 'all_students', 'created_at')
    list_filter = ('message_type', 'all_students', 'created_at')
    filter_horizontal = ('groups',)


admin.site.register(StudentResult, StudentResultAdmin)
admin.site.register(Message, MessageAdmin)