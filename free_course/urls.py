"""URL-ы бесплатного мини-курса."""

from django.urls import path

from . import views

app_name = 'free_course'

urlpatterns = [
    path('', views.index, name='index'),
    path('<slug:slug>/theory/', views.lesson_theory, name='lesson_theory'),
    path('<slug:slug>/test/', views.lesson_test, name='lesson_test'),
    path('<slug:slug>/test/submit/', views.lesson_test_submit, name='lesson_test_submit'),
    path('<slug:slug>/result/', views.lesson_result, name='lesson_result'),
]
