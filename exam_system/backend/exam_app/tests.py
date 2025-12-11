from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Group, Subject, Exam, Question, StudentResult

class ExamSystemTestCase(TestCase):
    def setUp(self):
        User = get_user_model()
        self.admin_user = User.objects.create_user(
            username='admin',
            password='adminpass',
            role='admin'
        )
        self.teacher_user = User.objects.create_user(
            username='teacher',
            password='teacherpass',
            role='teacher'
        )
        self.student_user = User.objects.create_user(
            username='student',
            password='studentpass',
            role='student'
        )
        
        self.group = Group.objects.create(name='T-21')
        self.subject = Subject.objects.create(
            name='Mathematics',
            teacher=self.teacher_user
        )

    def test_user_creation(self):
        User = get_user_model()
        self.assertEqual(User.objects.count(), 3)
        self.assertEqual(self.admin_user.role, 'admin')
        self.assertEqual(self.teacher_user.role, 'teacher')
        self.assertEqual(self.student_user.role, 'student')

    def test_group_creation(self):
        self.assertEqual(self.group.name, 'T-21')

    def test_subject_creation(self):
        self.assertEqual(self.subject.name, 'Mathematics')
        self.assertEqual(self.subject.teacher, self.teacher_user)

    def test_exam_creation(self):
        exam = Exam.objects.create(
            title='Midterm Exam',
            subject=self.subject,
            duration_minutes=60,
            points_per_question=1,
            created_by=self.teacher_user
        )
        self.assertEqual(exam.title, 'Midterm Exam')
        self.assertEqual(exam.subject, self.subject)
        self.assertEqual(exam.created_by, self.teacher_user)

    def test_student_result_creation(self):
        exam = Exam.objects.create(
            title='Midterm Exam',
            subject=self.subject,
            duration_minutes=60,
            points_per_question=1,
            created_by=self.teacher_user
        )
        result = StudentResult.objects.create(
            student=self.student_user,
            exam=exam,
            attempt_number=1,
            score=85.0,
            total_questions=25,
            correct_answers=21
        )
        self.assertEqual(result.student, self.student_user)
        self.assertEqual(result.exam, exam)
        self.assertEqual(result.score, 85.0)
