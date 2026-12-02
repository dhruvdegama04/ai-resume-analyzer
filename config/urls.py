from django.contrib import admin
from django.urls import path
from analyzer_app.views import home, chat_page, chat_api

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home),
    path("chat/", chat_page),
    path("api/chat/", chat_api),
]