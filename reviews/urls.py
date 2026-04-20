from django.urls import path
from . import views

app_name = 'reviews'

urlpatterns = [
    path('create/', views.create_review, name='create_review'),
    path('<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('<int:review_id>/delete/', views.delete_review, name='delete_review'),
    path('course/<slug:course_slug>/', views.course_reviews, name='course_reviews'),
]