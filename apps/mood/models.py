from django.db import models
from django.contrib.auth.models import User

class EmotionLog(models.Model):
    SOURCE_CHOICES = (("text","text"),("camera","camera"))
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES)
    emotion = models.CharField(max_length=50)
    confidence = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} {self.source} {self.emotion}"
