from django.contrib import admin
from django.urls import path

from catalog import views

urlpatterns = [
    path('for_trainers/', views.trainers_catalog_view, name='for_trainers'),
    path('for_masters/', views.masters_catalog_view, name='for_masters'),
    path('course/<slug:slug>/', views.course_detail_view, name='course_detail'),
    path('create-order/', views.create_order, name='create_order'),
    
]