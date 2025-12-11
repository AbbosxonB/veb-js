from django.contrib import admin
from .models import Exam, Question, Answer


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4  # Show 4 answer fields by default


class QuestionAdmin(admin.ModelAdmin):
    inlines = [AnswerInline]
    list_display = ('text', 'exam', 'points')
    list_filter = ('exam',)


class ExamAdmin(admin.ModelAdmin):
    list_display = ('name', 'subject', 'teacher', 'status', 'duration_minutes', 'created_at')
    list_filter = ('status', 'subject', 'teacher', 'created_at')


admin.site.register(Exam, ExamAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Answer)