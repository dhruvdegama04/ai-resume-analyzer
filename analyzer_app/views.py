import base64
import json
from django.http import JsonResponse
from django.shortcuts import render, redirect
from pypdf import PdfReader
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

from ai_helper import review_resume, chat_reply, image_reply
from analyzer_app.models import ChatSession, ChatMessage

JOB_KEYWORDS = ["python", "django", "sql", "html", "css", "git", "java", "api"]


@login_required
def home(request):
    result = None
    if request.method == "POST" and request.FILES.get("resume"):
        reader = PdfReader(request.FILES["resume"])
        raw_text = ""
        for page in reader.pages:
            raw_text += page.extract_text() or ""
        request.session["resume_text"] = raw_text[:12000]
        text = raw_text.lower()
        found = [k for k in JOB_KEYWORDS if k in text]
        missing = [k for k in JOB_KEYWORDS if k not in text]
        try:
            review = review_resume(raw_text)
        except Exception:
            review = "AI review abhi available nahi hai. Thodi der baad try karo."
        result = {
            "found": found,
            "missing": missing,
            "score": len(found),
            "total": len(JOB_KEYWORDS),
            "review": review,
        }
        request.session["result"] = result
        return redirect("/chat/")
    return render(request, "home.html", {"result": result})


@login_required
def chat_page(request, chat_id=None):
    result = request.session.get("result")
    messages = []
    if chat_id:
        chat_obj = ChatSession.objects.filter(id=chat_id, user=request.user).first()
        if chat_obj:
            request.session["chat_id"] = chat_obj.id
            result = None
            messages = list(chat_obj.messages.all().values("role", "content"))
    return render(request, "chat.html", {"result": result, "messages": messages})


@login_required
def chat_api(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=405)
    message = request.POST.get("message", "").strip()
    uploaded = request.FILES.get("file")
    file_text = ""
    image_b64 = None
    mime = None
    if uploaded:
        name = uploaded.name.lower()
        if name.endswith(".pdf"):
            reader = PdfReader(uploaded)
            for page in reader.pages:
                file_text += page.extract_text() or ""
        elif name.endswith(".txt"):
            file_text = uploaded.read().decode("utf-8", "ignore")
        elif name.endswith((".jpg", ".jpeg", ".png")):
            if uploaded.size > 3 * 1024 * 1024:
                return JsonResponse({"reply": "Photo 3MB se chhoti honi chahiye."})
            image_b64 = base64.b64encode(uploaded.read()).decode("utf-8")
            mime = "image/png" if name.endswith(".png") else "image/jpeg"
        else:
            return JsonResponse({"reply": "Abhi sirf PDF, TXT, JPG aur PNG chalegi."})
    if not message and not file_text and not image_b64:
        return JsonResponse({"reply": "Kuch likho ya file attach karo"})

    full_message = message
    if file_text:
        full_message = message + "\n\nAttached file content:\n" + file_text[:12000]
    resume = request.session.get("resume_text", "")
    if resume:
        full_message = "My resume:\n" + resume + "\n\nMy question: " + full_message
    try:
        history = json.loads(request.POST.get("history", "[]"))
        if image_b64:
            reply = image_reply(message, image_b64, mime)
        else:
            reply = chat_reply(full_message, history)
    except Exception:
        reply = "AI abhi available nahi hai. Thodi der baad try karo."
    chat_id = request.session.get("chat_id")
    chat_obj = None
    if chat_id:
        chat_obj = ChatSession.objects.filter(id=chat_id, user=request.user).first()
    if chat_obj is None:
        chat_obj = ChatSession.objects.create(user=request.user, title=(message or "New chat")[:60])
        request.session["chat_id"] = chat_obj.id
    ChatMessage.objects.create(session=chat_obj, role="user", content=message or "(file attached)")
    ChatMessage.objects.create(session=chat_obj, role="assistant", content=reply)
    return JsonResponse({"reply": reply})


@login_required
def history_page(request):
    chats = ChatSession.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "history.html", {"chats": chats})


@login_required
def new_chat(request):
    request.session.pop("chat_id", None)
    request.session.pop("result", None)
    return JsonResponse({"ok": True})


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        p1 = request.POST.get("password1", "")
        p2 = request.POST.get("password2", "")
        if not username or not p1:
            return render(request, "signup.html", {"error": "Username and password are required."})
        if p1 != p2:
            return render(request, "signup.html", {"error": "Passwords do not match."})
        if len(p1) < 6:
            return render(request, "signup.html", {"error": "Password must be at least 6 characters."})
        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {"error": "This username is already taken."})
        user = User.objects.create_user(username=username, email=email, password=p1)
        login(request, user)
        return redirect("/")
    return render(request, "signup.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("/")
        return render(request, "login.html", {"error": "Wrong username or password."})
    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("/login/")