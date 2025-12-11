from django.db import models
from exam_system.users.models import CustomUser
from exam_system.exams.models import Exam


class StudentResult(models.Model):
    student = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='results')
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    score = models.DecimalField(max_digits=6, decimal_places=2, default=0.00)
    time_spent = models.IntegerField(help_text="Time spent in seconds")  # Time in seconds
    completed_at = models.DateTimeField(auto_now_add=True)
    attempt_number = models.PositiveIntegerField(default=1)
    answers_json = models.JSONField(blank=True, null=True, help_text="Stores student's answers as JSON")
    
    class Meta:
        unique_together = ('student', 'exam', 'attempt_number')  # Each student can have multiple attempts
    
    def __str__(self):
        return f"{self.student.username} - {self.exam.name} - Attempt #{self.attempt_number}"


class Message(models.Model):
    """
    For sending announcements/notifications to students
    """
    TYPE_CHOICES = [
        ('announcement', 'Announcement'),
        ('reminder', 'Reminder'),
        ('alert', 'Alert'),
    ]
    
    title = models.CharField(max_length=200)
    content = models.TextField()
    message_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='announcement')
    sender = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='sent_messages')
    groups = models.ManyToManyField('users.Group', blank=True, related_name='received_messages')
    all_students = models.BooleanField(default=False)  # If True, send to all students regardless of groups
    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.message_type.title()}: {self.title}"