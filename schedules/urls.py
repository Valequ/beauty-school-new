from django.urls import path
from . import views

app_name = 'schedules'

urlpatterns = [
    path('choose-slot/<int:user_course_id>/', views.choose_slot, name='choose_slot'),
    path('book-slot/<int:slot_id>/', views.book_slot, name='book_slot'),
    path('cancel-booking/<int:booking_id>/', views.cancel_booking, name='cancel_booking'),
]