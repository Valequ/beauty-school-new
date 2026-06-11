from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db import models
from .models import ScheduleSlot, Booking
from orders.models import UserCourse


@login_required
def choose_slot(request, user_course_id):
    user_course = get_object_or_404(UserCourse, id=user_course_id, user=request.user)

    if user_course.course.format not in ['offline', 'mixed']:
        messages.error(request, 'Для этого курса не требуется запись.')
        return redirect('profile')

    existing_booking = Booking.objects.filter(user_course=user_course, status='confirmed').first()
    if existing_booking:
        messages.warning(request, f'Вы уже записаны на {existing_booking.slot.display_datetime}.')
        return redirect('profile')

    available_slots = ScheduleSlot.objects.filter(
        course=user_course.course,
        date__gte=timezone.now().date(),
        status='available'
    ).filter(current_students__lt=models.F('max_students')).order_by('date', 'start_time')

    slots_by_date = {}
    for slot in available_slots:
        date_str = slot.date.strftime('%d.%m.%Y')
        if date_str not in slots_by_date:
            slots_by_date[date_str] = []
        slots_by_date[date_str].append(slot)

    context = {
        'user_course': user_course,
        'slots_by_date': slots_by_date,
        'has_slots': available_slots.exists(),
    }
    return render(request, 'schedules/choose_slot.html', context)


@login_required
def book_slot(request, slot_id):
    slot = get_object_or_404(ScheduleSlot, id=slot_id)

    if not slot.is_available:
        messages.error(request, 'Этот слот уже занят.')
        return redirect('profile')

    if slot.date < timezone.now().date():
        messages.error(request, 'Нельзя записаться на прошедшую дату.')
        return redirect('profile')

    user_course = UserCourse.objects.filter(user=request.user, course=slot.course, is_completed=False).first()
    if not user_course:
        messages.error(request, 'Курс не найден.')
        return redirect('profile')

    existing = Booking.objects.filter(user_course=user_course, status='confirmed').first()
    if existing:
        messages.error(request, f'Вы уже записаны на {existing.slot.display_datetime}.')
        return redirect('profile')

    booking = Booking.objects.create(
        user=request.user,
        user_course=user_course,
        slot=slot,
        status='confirmed'
    )

    user_course.offline_start_date = slot.date
    user_course.offline_start_time = slot.start_time
    user_course.offline_end_time = slot.end_time
    user_course.offline_location = slot.location
    user_course.offline_teacher = slot.teacher
    user_course.save()

    messages.success(request, f'Вы успешно записались на {slot.display_datetime}.')
    return redirect('profile')

@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)

    if booking.status == 'confirmed':
        # Обновляем слот: уменьшаем количество записанных и меняем статус, если нужно
        slot = booking.slot
        slot.current_students -= 1
        if slot.current_students < slot.max_students and slot.status == 'booked':
            slot.status = 'available'
        slot.save()

        # Удаляем запись
        booking.delete()

        # Очищаем поля в UserCourse
        user_course = booking.user_course
        user_course.offline_start_date = None
        user_course.offline_start_time = None
        user_course.offline_end_time = None
        user_course.offline_location = None
        user_course.offline_teacher = None
        user_course.save()

        messages.success(request, 'Запись успешно отменена.')
    else:
        messages.error(request, 'Нельзя отменить эту запись.')

    return redirect('profile')