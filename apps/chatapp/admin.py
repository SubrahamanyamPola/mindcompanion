from django.contrib import admin
from .models import Message, EmotionTip

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("user", "text_emotion", "text_confidence", "created_at")
    search_fields = ("user__username","text", "bot_reply")

@admin.register(EmotionTip)
class EmotionTipAdmin(admin.ModelAdmin):
    list_display = ("emotion", "tip")
    search_fields = ("emotion","tip")
