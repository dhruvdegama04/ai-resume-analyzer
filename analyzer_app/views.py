import base64
import json
from django.http import JsonResponse
from django.shortcuts import render,redirect
from pypdf import PdfReader

from ai_helper import review_resume,chat_reply,image_reply

JOB_KEYWORDS = ["python", "django", "sql", "html", "css", "git", "java", "api"]


def home(request):
    result = None
    if request.method == "POST" and request.FILES.get("resume"):
        reader = PdfReader(request.FILES["resume"])
        raw_text = ""
        for page in reader.pages:
            raw_text += page.extract_text() or ""
        request.session["resume_text"]=raw_text[:12000]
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

def chat_page(request):
    return render(request, "chat.html",{"result":request.session.get("result")})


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
        return JsonResponse({"reply": "Kuch likho ya file attach karo 🙂"})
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
    return JsonResponse({"reply": reply})