from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from datetime import timedelta
from apps.chatapp.models import Message
from .models import EmotionLog

@login_required
def dashboard(request):
    return render(request, "dashboard.html")

@login_required
def api_mood_series(request):
    days = int(request.GET.get("days","30"))
    start = timezone.now() - timedelta(days=days)
    # Aggregate text emotions from messages
    qs = Message.objects.filter(user=request.user, created_at__gte=start)
    counts = {}
    for m in qs:
        counts[m.text_emotion] = counts.get(m.text_emotion, 0) + 1
    series = [{"emotion": k, "count": v} for k,v in counts.items()]
    return JsonResponse({"series": series, "total": sum(counts.values())})
