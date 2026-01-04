from django.db import models
from django.contrib.auth.models import User

class EmotionTip(models.Model):
    emotion = models.CharField(max_length=50)
    tip = models.TextField()
    link = models.URLField(blank=True)

    def __str__(self):
        return f"{self.emotion}: {self.tip[:30]}..."

class Message(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    bot_reply = models.TextField(blank=True)
    text_emotion = models.CharField(max_length=50, blank=True)
    text_confidence = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} @ {self.created_at:%Y-%m-%d %H:%M}"
