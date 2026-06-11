from django.urls import path

from main import views

urlpatterns = [
    path('', views.home_view, name='index'),
    path('consultation/', views.consultation_request, name='consultation_request'),
    path('callback/', views.callback_request, name='callback_request'),
    path('policy/', views.policy_view, name='policy'),
    path('consent/', views.consent_view, name='consent'),
    path('about/', views.about_view, name='about'),
    path('contacts/', views.contacts_view, name='contacts'),
    path('education/', views.education_view, name='education'),
    path('license/', views.license_view, name='license'),
]