from rest_framework import serializers
from .models import Exam, Question, Answer
from exam_system.users.models import Subject, SubjectGroup
from exam_system.users.serializers import SubjectSerializer


class AnswerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Answer
        fields = ['id', 'question', 'text', 'is_correct']


class QuestionSerializer(serializers.ModelSerializer):
    answers = AnswerSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'exam', 'text', 'points', 'answers']


class ExamSerializer(serializers.ModelSerializer):
    subject_details = SubjectSerializer(source='subject', read_only=True)
    questions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = [
            'id', 'name', 'subject', 'subject_details', 'teacher', 'duration_minutes', 
            'points_per_question', 'status', 'start_date', 'end_date', 
            'created_at', 'updated_at', 'questions_count'
        ]
        read_only_fields = ['teacher', 'created_at', 'updated_at']
    
    def get_questions_count(self, obj):
        return obj.questions.count()


class ExamCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = [
            'id', 'name', 'subject', 'duration_minutes', 
            'points_per_question', 'status', 'start_date', 'end_date'
        ]
        read_only_fields = ['teacher']
    
    def create(self, validated_data):
        # The teacher will be set from the request user in the view
        return super().create(validated_data)


class ExamDetailSerializer(serializers.ModelSerializer):
    subject_details = SubjectSerializer(source='subject', read_only=True)
    questions = QuestionSerializer(many=True, read_only=True)
    questions_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Exam
        fields = [
            'id', 'name', 'subject', 'subject_details', 'teacher', 'duration_minutes', 
            'points_per_question', 'status', 'start_date', 'end_date', 
            'created_at', 'updated_at', 'questions', 'questions_count'
        ]
        read_only_fields = ['teacher', 'created_at', 'updated_at']
    
    def get_questions_count(self, obj):
        return obj.questions.count()


class QuestionImportSerializer(serializers.Serializer):
    question_text = serializers.CharField(max_length=1000)
    option_a = serializers.CharField(max_length=500)
    option_b = serializers.CharField(max_length=500)
    option_c = serializers.CharField(max_length=500)
    option_d = serializers.CharField(max_length=500)
    correct_option = serializers.ChoiceField(choices=['A', 'B', 'C', 'D'])