# demo/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path("", views.demo_lesson_page, name="demo_lesson_page"),
    path("start/", views.start_demo_lesson, name="start_demo_lesson"),
    path("response/", views.demo_lesson_response, name="demo_lesson_response"),
    path("debug/", views.demo_lesson_debug, name="demo_lesson_debug"),
]

