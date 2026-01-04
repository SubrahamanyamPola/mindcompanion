from django.contrib import admin
from .models import EmotionLog
@admin.register(EmotionLog)
class EmotionLogAdmin(admin.ModelAdmin):
    list_display = ("user","source","emotion","confidence","created_at")
    list_filter = ("source","emotion")
