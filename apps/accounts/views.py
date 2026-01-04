# apps/accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta

from .forms import RegisterForm, ProfileForm
from apps.chatapp.models import Message


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data["password"])
            user.save()
            messages.success(request, "Account created. Please log in.")
            return redirect("login")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("chat_page")
        messages.error(request, "Invalid credentials")
    return render(request, "accounts/login.html")


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def profile_view(request):
    profile = request.user.profile

    # Handle save
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)

    # ------- Stats for the overview -------
    qs = Message.objects.filter(user=request.user)
    total_msgs = qs.count()
    last_msg = qs.order_by("-created_at").first()

    breakdown = list(
        qs.values("text_emotion")
          .annotate(c=Count("id"))
          .order_by("-c")
    )
    top_emotion = breakdown[0]["text_emotion"] if breakdown else "—"
    top_count = breakdown[0]["c"] if breakdown else 0
    top_pct = round((top_count / total_msgs) * 100, 1) if total_msgs else 0.0

    since = timezone.now() - timedelta(days=7)
    recent_count = qs.filter(created_at__gte=since).count()

    max_c = max([b["c"] for b in breakdown], default=1)
    breakdown_pct = [
        {"text_emotion": b["text_emotion"], "c": b["c"], "pct": round((b["c"] / max_c) * 100, 1)}
        for b in breakdown[:5]
    ]

    ctx = {
        "form": form,
        "u": request.user,
        "p": profile,
        "total_msgs": total_msgs,
        "recent_count": recent_count,
        "last_msg": last_msg,
        "top_emotion": top_emotion,
        "top_emotion_pct": top_pct,
        "emotion_breakdown": breakdown_pct,
    }
    return render(request, "accounts/profile.html", ctx)


@login_required
def profile_detail(request):
    user = request.user
    profile = user.profile

    # Basic stats
    qs = Message.objects.filter(user=user)
    total_msgs = qs.count()
    last_msg = qs.order_by('-created_at').first()

    # Top emotions overall
    top = (
        qs.values('text_emotion')
          .annotate(c=Count('id'))
          .order_by('-c')
    )
    top_emotion = top[0]['text_emotion'] if top else '—'
    top_emotion_count = top[0]['c'] if top else 0
    top_emotion_pct = round((top_emotion_count / total_msgs) * 100, 1) if total_msgs else 0.0

    # Last 7 days activity
    since = timezone.now() - timedelta(days=7)
    recent_count = qs.filter(created_at__gte=since).count()

    context = {
        "u": user,
        "p": profile,
        "total_msgs": total_msgs,
        "recent_count": recent_count,
        "last_msg": last_msg,
        "top_emotion": top_emotion,
        "top_emotion_pct": top_emotion_pct,
        "emotion_breakdown": list(top[:5]),  # [{'text_emotion': 'joy','c': 12}, ...]
    }
    return render(request, "accounts/profile_detail.html", context)
