from django.db import models
from exams.models import ExamSession

class ProctoringLog(models.Model):
    session = models.ForeignKey(ExamSession, on_delete=models.CASCADE)
    timestamp = models.DateTimeField(auto_now_add=True)
    violation_type = models.CharField(max_length=100)
    description = models.TextField()
    screenshot = models.ImageField(upload_to='screenshots/', blank=True)

    def __str__(self):
        return f"{self.session} - {self.violation_type}"