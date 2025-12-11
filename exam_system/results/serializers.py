from rest_framework import serializers
from .models import StudentResult, Message
from exam_system.users.serializers import UserSerializer, GroupSerializer
from exam_system.exams.serializers import ExamSerializer


class StudentResultSerializer(serializers.ModelSerializer):
    student_details = UserSerializer(source='student', read_only=True)
    exam_details = ExamSerializer(source='exam', read_only=True)
    
    class Meta:
        model = StudentResult
        fields = [
            'id', 'student', 'student_details', 'exam', 'exam_details', 
            'score', 'time_spent', 'completed_at', 'attempt_number', 'answers_json'
        ]
        read_only_fields = ['student', 'completed_at']


class MessageSerializer(serializers.ModelSerializer):
    sender_details = UserSerializer(source='sender', read_only=True)
    groups_details = GroupSerializer(source='groups', many=True, read_only=True)
    
    class Meta:
        model = Message
        fields = [
            'id', 'title', 'content', 'message_type', 'sender', 'sender_details',
            'groups', 'groups_details', 'all_students', 'created_at', 'sent_at'
        ]
        read_only_fields = ['sender', 'created_at']