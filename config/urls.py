from django.contrib import admin
from django.urls import path
from analyzer_app.views import (home, chat_page, chat_api, history_page, new_chat,
                                signup_view, login_view, logout_view)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("signup/", signup_view, name="signup"),
    path("login/", login_view, name="login"),
    path("logout/", logout_view, name="logout"),
    path("history/", history_page, name="history"),
    path("newchat/", new_chat, name="newchat"),
    path("", home),
    path("chat/", chat_page),
    path("chat/<int:chat_id>/", chat_page),
    path("api/chat/", chat_api),
]