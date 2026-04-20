from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from certificates.models import Certificate
from main.forms import CallbackRequestForm
from main.models import CallbackRequest
from orders.models import Order, UserCourse
from reviews.models import Review
from schedules.models import Booking, ScheduleSlot

from .forms import CustomAuthenticationForm, CustomUserCreationForm, ProfileEditForm
from .models import CustomUser


def _safe_next_url(request, candidate):
    """
    Возвращает `candidate`, если это относительный URL на нашем же хосте.
    Иначе — URL профиля. Защита от open-redirect.
    """
    if candidate and url_has_allowed_host_and_scheme(
        url=candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return reverse('profile')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('profile')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)

            from main import emails
            emails.send(emails.client_welcome(user))

            messages.success(request, f'Добро пожаловать, {user.full_name}!')
            return redirect(_safe_next_url(request, request.POST.get('next')))
    else:
        form = CustomUserCreationForm()

    return render(request, 'users/register.html', {
        'form': form,
        'title': 'Регистрация',
        'next': request.GET.get('next', ''),
    })


def login_view(request):
    if request.user.is_authenticated:
        return redirect(_safe_next_url(request, request.GET.get('next')))

    if request.GET.get('show_login_message') and request.method == 'GET':
        messages.info(
            request,
            'Войдите в аккаунт — и мы продолжим оформление курса.',
        )

    next_url = request.GET.get('next', '') or request.POST.get('next', '')

    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {user.full_name}!')
                return redirect(_safe_next_url(request, next_url))
    else:
        form = CustomAuthenticationForm()

    return render(request, 'users/login.html', {
        'form': form,
        'title': 'Вход',
        'next': next_url,
    })

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из системы')
    return redirect('index')


def password_recovery_view(request):
    """
    Страница-заглушка восстановления пароля. Полноценный Django-reset-flow
    через email пока не подключён (Resend в sandbox не шлёт на чужие адреса).
    Вместо него — инструкция: написать в чат поддержки, админ сбросит пароль
    вручную из Django admin.
    """
    return render(request, 'users/password_recovery.html')


def _render_teacher_profile(request):
    """
    Личный кабинет преподавателя.

    Отдельная функция (не view), чтобы не дублировать `@login_required`
    и не плодить URL-ы — роутинг идёт из `profile_view`, проверяющего роль.
    Показываем будущие слоты и для каждого — список подтверждённых записей.
    """
    user = request.user
    today = timezone.now().date()

    upcoming_slots = (
        ScheduleSlot.objects
        .filter(teacher_user=user, date__gte=today)
        .select_related('course')
        .prefetch_related('bookings__user', 'bookings__user_course')
        .order_by('date', 'start_time')
    )

    past_slots_count = ScheduleSlot.objects.filter(
        teacher_user=user, date__lt=today,
    ).count()

    active_students = (
        Booking.objects
        .filter(slot__teacher_user=user, slot__date__gte=today, status='confirmed')
        .values('user').distinct().count()
    )

    return render(request, 'users/teacher_profile.html', {
        'user': user,
        'upcoming_slots': upcoming_slots,
        'past_slots_count': past_slots_count,
        'active_students': active_students,
        'upcoming_slots_count': upcoming_slots.count(),
    })


@login_required
def profile_view(request):
    user = request.user

    if request.method == 'GET' and (
        user.is_superuser or user.is_staff or user.role == CustomUser.Role.ADMIN
    ):
        from .admin_views import admin_dashboard
        return admin_dashboard(request)

    if user.role == CustomUser.Role.TEACHER and request.method == 'GET':
        return _render_teacher_profile(request)

    if request.method == 'POST':
        if request.POST.get('course_id') and request.POST.get('rating'):
            from reviews.views import create_review
            return create_review(request)

        form = ProfileEditForm(request.POST, request.FILES, instance=user)

        if request.POST.get('delete_avatar') == 'on':
            if user.avatar:
                user.avatar.delete(save=False)
                user.avatar = None

        if form.is_valid():
            saved_user = form.save(commit=False)
            if request.POST.get('delete_avatar') == 'on':
                saved_user.avatar = None
            saved_user.save()
            messages.success(request, 'Профиль успешно обновлён!')
            return redirect('profile')
        else:
            messages.error(request, 'Пожалуйста, исправьте ошибки')

    form = ProfileEditForm(instance=user)

    user_courses = UserCourse.objects.filter(user=user).select_related('course')

    active_user_courses = user_courses.filter(is_completed=False)
    completed_user_courses = user_courses.filter(is_completed=True)

    user_reviews = Review.objects.filter(user=user).select_related('course').order_by('-created_at')
    completed_courses_for_review = completed_user_courses

    user_orders = (
        Order.objects.filter(user=user)
        .select_related('course', 'tariff')
        .order_by('-created_at')
    )

    today = timezone.now().date()

    user_bookings = (
        Booking.objects.filter(user=user, status='confirmed', slot__date__gte=today)
        .select_related('slot', 'slot__course', 'user_course')
        .order_by('slot__date', 'slot__start_time')
    )

    next_booking = user_bookings.first()
    if next_booking:
        next_lesson = {
            'start_time': next_booking.slot.date,
            'start_time_only': next_booking.slot.start_time,
            'title': next_booking.slot.course.title,
        }
    else:
        next_lesson = None

    callback_form = CallbackRequestForm(initial={'phone': user.phone or ''})
    last_callback = (
        CallbackRequest.objects.filter(user=user).order_by('-created_at').first()
    )

    user_certificates = (
        Certificate.objects
        .filter(user_course__user=user)
        .select_related('user_course__course')
        .order_by('-issued_at')
    )

    context = {
        'user': user,
        'form': form,
        'user_courses': user_courses,
        'active_user_courses': active_user_courses,
        'completed_user_courses': completed_user_courses,
        'completed_courses_for_review': completed_courses_for_review,
        'active_courses': active_user_courses.count(),
        'completed_courses': completed_user_courses.count(),
        'next_lesson': next_lesson,
        'user_orders': user_orders,
        'user_reviews': user_reviews,
        'user_bookings': user_bookings,
        'callback_form': callback_form,
        'last_callback': last_callback,
        'user_certificates': user_certificates,
    }

    return render(request, 'users/profile.html', context)
