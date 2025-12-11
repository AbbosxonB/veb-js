from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from datetime import timedelta


class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Admin'),
        ('teacher', 'Teacher'),
        ('student', 'Student'),
    )
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    is_active = models.BooleanField(default=True)  # Admin can deactivate students
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class Group(models.Model):
    name = models.CharField(max_length=100, unique=True, help_text="Group name, e.g. 'T-21', 'IK-23'")
    
    def __str__(self):
        return self.name


class Subject(models.Model):
    name = models.CharField(max_length=100)
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'teacher'})
    
    def __str__(self):
        return self.name


class SubjectGroup(models.Model):
    """
    Link subjects to groups - allows teachers to specify which groups can take their subject exams
    """
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    
    class Meta:
        unique_together = ('subject', 'group')
    
    def __str__(self):
        return f"{self.subject.name} - {self.group.name}"


class Student(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} - {self.group.name if self.group else 'No Group'}"


class Exam(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('closed', 'Closed'),
    )
    
    title = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    duration_minutes = models.PositiveIntegerField(help_text="Duration in minutes")
    points_per_question = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='closed')
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='exams_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.title
    
    @property
    def is_active(self):
        """Check if exam is currently active based on dates and status"""
        if self.status != 'open':
            return False
        
        now = timezone.now()
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True


class Question(models.Model):
    exam = models.ForeignKey(Exam, related_name='questions', on_delete=models.CASCADE)
    text = models.TextField()
    option_a = models.CharField(max_length=500)
    option_b = models.CharField(max_length=500)
    option_c = models.CharField(max_length=500)
    option_d = models.CharField(max_length=500)
    correct_option = models.CharField(
        max_length=1,
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D')]
    )
    order = models.PositiveIntegerField(default=0, help_text="Order in which the question appears")
    
    class Meta:
        ordering = ['order']
    
    def __str__(self):
        return f"{self.exam.title} - {self.text[:50]}..."


class StudentResult(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    attempt_number = models.PositiveIntegerField(default=1)
    score = models.FloatField(validators=[MinValueValidator(0)])
    total_questions = models.PositiveIntegerField()
    correct_answers = models.PositiveIntegerField()
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(null=True, blank=True)
    
    class Meta:
        unique_together = ('student', 'exam', 'attempt_number')
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.title} (Attempt {self.attempt_number})"


class StudentAnswer(models.Model):
    """
    Store individual answers given by students during an exam attempt
    """
    result = models.ForeignKey(StudentResult, related_name='answers', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.CharField(
        max_length=1,
        choices=[('A', 'A'), ('B', 'B'), ('C', 'C'), ('D', 'D'), ('', 'Not answered')],
        blank=True
    )
    is_correct = models.BooleanField(default=False)
    answered_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('result', 'question')
    
    def __str__(self):
        return f"{self.result.student.username} - {self.question.text[:30]}... - {self.selected_option}"


class Notification(models.Model):
    """
    System notifications for students (e.g. exam announcements, results)
    """
    RECIPIENT_TYPE_CHOICES = (
        ('all', 'All Students'),
        ('group', 'Specific Group'),
        ('individual', 'Individual Student'),
    )
    
    title = models.CharField(max_length=200)
    message = models.TextField()
    recipient_type = models.CharField(max_length=20, choices=RECIPIENT_TYPE_CHOICES, default='all')
    recipient_group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True, blank=True)
    recipient_student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, 
                                         limit_choices_to={'role': 'student'})
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_notifications')
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.title} - {self.get_recipient_type_display()}"
