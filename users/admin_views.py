"""
Админ-дашборд и CSV-экспорты.

Отдельный модуль, чтобы не мешать всё в users/views.py: тут только то,
что доступно роли admin. Шаблон — users/admin_dashboard.html, графики
через Chart.js (CDN подключён в base.html).

CSV отдаём через StreamingHttpResponse — пусть на проекте данных немного,
но поведение правильное и не упадёт, если в будущем заказов станет тысячи.
"""

import csv
from datetime import timedelta
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum
from django.http import Http404, StreamingHttpResponse
from django.shortcuts import render
from django.utils import timezone

from main.models import CallbackRequest, ConsultationRequest
from orders.models import Order, UserCourse
from reviews.models import Review
from schedules.models import ScheduleSlot

from .models import CustomUser


def admin_required(view_func):
    """
    Допускает только юзеров с role='admin' либо суперюзеров.

    `is_staff` тоже проходит — это практично: в реальности на проекте за
    админку отвечают несколько человек, и не все они `is_superuser`.
    Для неавторизованного редиректим на логин, для остальных — 404 (скрываем
    существование ручки).
    """

    @wraps(view_func)
    @login_required
    def _wrapped(request, *args, **kwargs):
        user = request.user
        if user.is_superuser or user.is_staff or getattr(user, 'role', '') == CustomUser.Role.ADMIN:
            return view_func(request, *args, **kwargs)
        raise Http404

    return _wrapped


@admin_required
def admin_dashboard(request):
    """Главная страница статистики."""
    now = timezone.now()
    today = now.date()
    start_of_week = today - timedelta(days=6)
    start_of_month = today - timedelta(days=29)

    paid = Order.objects.filter(status='paid')

    month_stats = paid.filter(created_at__date__gte=start_of_month).aggregate(
        n=Count('id'), total=Sum('amount'),
    )
    total_stats = paid.aggregate(n=Count('id'), total=Sum('amount'))

    users_total = CustomUser.objects.count()
    users_new_week = CustomUser.objects.filter(date_joined__date__gte=start_of_week).count()
    users_new_month = CustomUser.objects.filter(date_joined__date__gte=start_of_month).count()
    teachers_count = CustomUser.objects.filter(role=CustomUser.Role.TEACHER).count()

    top_courses = list(
        paid.values('course__title')
        .annotate(orders=Count('id'), revenue=Sum('amount'))
        .order_by('-orders')[:5]
    )

    active_user_courses = UserCourse.objects.filter(completed_at__isnull=True).count()
    completed_user_courses = UserCourse.objects.filter(completed_at__isnull=False).count()

    upcoming_slots = list(
        ScheduleSlot.objects
        .filter(date__in=[today, today + timedelta(days=1)], status__in=['available', 'booked'])
        .select_related('course', 'teacher_user')
        .order_by('date', 'start_time')
    )

    pending_consultations = ConsultationRequest.objects.filter(is_processed=False).count()
    pending_callbacks = CallbackRequest.objects.filter(is_processed=False).count()
    pending_reviews = Review.objects.filter(is_approved=False).count()

    
    return render(request, 'users/admin_dashboard.html', {
        'user': request.user,
        # 'today_stats': today_stats,
        # 'week_stats': week_stats,
        'month_stats': month_stats,
        'total_stats': total_stats,
        'users_total': users_total,
        'users_new_week': users_new_week,
        'users_new_month': users_new_month,
        'teachers_count': teachers_count,
        'top_courses': top_courses,
        'active_user_courses': active_user_courses,
        'completed_user_courses': completed_user_courses,
        'upcoming_slots': upcoming_slots,
        'pending_consultations': pending_consultations,
        'pending_callbacks': pending_callbacks,
        'pending_reviews': pending_reviews,

    })


from django.http import HttpResponse

def _csv_response(filename, header, rows):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response, delimiter=';')

    # UTF-8 BOM (чтобы Excel нормально открыл)
    response.write('\ufeff')

    # заголовки
    writer.writerow(header)

    # строки
    for row in rows:
        writer.writerow(row)

    return response


@admin_required
def export_orders_csv(request):
    header = [
        'Номер заказа', 'Дата', 'Пользователь', 'Email', 'Телефон',
        'Курс', 'Тариф', 'Формат', 'Способ оплаты', 'Сумма, ₽', 'Статус',
    ]

    def rows():
        qs = (
            Order.objects.select_related('user', 'course', 'tariff')
            .order_by('-created_at')
        )
        for order in qs.iterator():
            yield [
                order.order_number,
                order.created_at.strftime('%Y-%m-%d %H:%M'),
                order.user.full_name or order.user.username,
                order.user.email,
                order.user.phone,
                order.course.title,
                order.tariff.name if order.tariff_id else '',
                order.get_format_type_display(),
                order.get_payment_method_display(),
                str(order.amount),
                order.get_status_display(),
            ]

    today = timezone.now().strftime('%Y-%m-%d')
    return _csv_response(f'orders-{today}.csv', header, rows())


@admin_required
def export_users_csv(request):
    header = [
        'ID', 'Username', 'Email', 'ФИО', 'Телефон', 'Роль',
        'Дата регистрации', 'Последний вход', 'Активен',
    ]

    def rows():
        for u in CustomUser.objects.order_by('-date_joined').iterator():
            yield [
                u.id,
                u.username,
                u.email,
                u.full_name,
                u.phone,
                u.get_role_display(),
                u.date_joined.strftime('%Y-%m-%d %H:%M'),
                u.last_login.strftime('%Y-%m-%d %H:%M') if u.last_login else '',
                'да' if u.is_active else 'нет',
            ]

    today = timezone.now().strftime('%Y-%m-%d')
    return _csv_response(f'users-{today}.csv', header, rows())


@admin_required
def export_callbacks_csv(request):
    header = [
        'ID', 'Дата', 'Пользователь', 'Email', 'Телефон',
        'Комментарий', 'Обработан',
    ]

    def rows():
        qs = CallbackRequest.objects.select_related('user').order_by('-created_at')
        for c in qs.iterator():
            yield [
                c.id,
                c.created_at.strftime('%Y-%m-%d %H:%M'),
                c.user.full_name if c.user_id else 'Аноним',
                c.user.email if c.user_id else '',
                c.phone,
                (c.comment or '').replace('\n', ' ').replace('\r', ' '),
                'да' if c.is_processed else 'нет',
            ]

    today = timezone.now().strftime('%Y-%m-%d')
    return _csv_response(f'callbacks-{today}.csv', header, rows())

