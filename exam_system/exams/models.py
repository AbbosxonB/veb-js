from django.db import models
from django.utils import timezone
from exam_system.users.models import CustomUser, Subject


class Exam(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('open', 'Open'),
        ('closed', 'Closed'),
    ]
    
    name = models.CharField(max_length=200)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='exams')
    teacher = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='created_exams')
    duration_minutes = models.IntegerField(default=60)
    points_per_question = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='draft')
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name
    
    @property
    def is_active(self):
        """Check if exam is currently active based on dates and status"""
        now = timezone.now()
        if self.status != 'open':
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True


class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    points = models.DecimalField(max_digits=5, decimal_places=2, default=1.00)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Question for {self.exam.name}"


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Answer for Q{self.question.id}: {self.text[:50]}..."
    
    class Meta:
        unique_together = ('question', 'text')  # Prevent duplicate answers for same question