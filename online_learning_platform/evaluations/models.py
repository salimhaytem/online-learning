from django.db import models
from django.contrib.auth import get_user_model
from courses.models import Course

User = get_user_model()

class Evaluation(models.Model):
    EVALUATION_TYPES = (
        ('course', 'Évaluation de cours'),
        ('instructor', 'Évaluation de formateur'),
        ('platform', 'Évaluation de la plateforme'),
    )
    
    student = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    evaluation_type = models.CharField(max_length=20, choices=EVALUATION_TYPES, default='course')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    feedback = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'course', 'evaluation_type')
    
    def __str__(self):
        return f"{self.student.username} - {self.course.title} - {self.rating}/5"

class Criteria(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class CriteriaEvaluation(models.Model):
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE)
    criteria = models.ForeignKey(Criteria, on_delete=models.CASCADE)
    score = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    
    class Meta:
        unique_together = ('evaluation', 'criteria')
