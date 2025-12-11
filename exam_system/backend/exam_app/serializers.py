from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    CustomUser, Group, Subject, SubjectGroup, Student, Exam, Question,
    StudentResult, StudentAnswer, Notification
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ['id', 'username', 'first_name', 'last_name', 'email', 'role', 'is_active']
        read_only_fields = ['id']


class GroupSerializer(serializers.ModelSerializer):
    class Meta:
        model = Group
        fields = ['id', 'name']


class SubjectSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source='teacher.get_full_name', read_only=True)
    
    class Meta:
        model = Subject
        fields = ['id', 'name', 'teacher', 'teacher_name']


class SubjectGroupSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True)
    
    class Meta:
        model = SubjectGroup
        fields = ['id', 'subject', 'group', 'subject_name', 'group_name']


class StudentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    group_name = serializers.CharField(source='group.name', read_only=True)
    
    class Meta:
        model = Student
        fields = ['id', 'user', 'group', 'group_name']


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'exam', 'text', 'option_a', 'option_b', 'option_c', 'option_d', 'correct_option', 'order']


class ExamSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source='subject.name', read_only=True)
    teacher_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    questions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = [
            'id', 'title', 'subject', 'subject_name', 'duration_minutes',
            'points_per_question', 'status', 'start_date', 'end_date',
            'created_by', 'teacher_name', 'created_at', 'updated_at',
            'questions_count'
        ]
    
    def get_questions_count(self, obj):
        return obj.questions.count()


class StudentResultSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.get_full_name', read_only=True)
    exam_title = serializers.CharField(source='exam.title', read_only=True)
    subject_name = serializers.CharField(source='exam.subject.name', read_only=True)
    
    class Meta:
        model = StudentResult
        fields = [
            'id', 'student', 'student_name', 'exam', 'exam_title', 'subject_name',
            'attempt_number', 'score', 'total_questions', 'correct_answers',
            'started_at', 'completed_at', 'time_spent_seconds'
        ]


class StudentAnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentAnswer
        fields = ['id', 'result', 'question', 'selected_option', 'is_correct', 'answered_at']