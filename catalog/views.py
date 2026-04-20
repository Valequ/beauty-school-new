import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string

from catalog.models import Course, CourseCategory, GlobalFAQ, Tariff
from orders.models import Order, UserCourse, UserLesson
from reviews.models import Review

logger = logging.getLogger(__name__)


def masters_catalog_view(request):
    """Каталог с поддержкой AJAX и обычных запросов"""
    search_query = request.GET.get('search', '').strip()
    category_slug = request.GET.get('category', '')
    formats = request.GET.getlist('format')
    levels = request.GET.getlist('level')

    courses = Course.objects.filter(
        course_type__in=['master', 'trainer'],
        is_active=True,
    )

    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query)
            | Q(short_description__icontains=search_query)
        )

    if category_slug:
        courses = courses.filter(category__slug=category_slug)

    if formats:
        courses = courses.filter(format__in=formats)

    if levels:
        courses = courses.filter(level__in=levels)

    courses = courses.order_by('-is_featured', '-created_at')

    categories = CourseCategory.objects.all().order_by('order', 'name')

    faqs = GlobalFAQ.objects.filter(
        is_active=True,
    ).filter(
        Q(question_type='master') | Q(question_type='general')
    ).order_by('order')[:8]

    available_formats = Course.objects.filter(
        course_type='master', is_active=True,
    ).values_list('format', flat=True).distinct()

    available_levels = Course.objects.filter(
        course_type='master', is_active=True,
    ).values_list('level', flat=True).distinct()

    approved_reviews = Review.objects.filter(
        is_approved=True,
    ).select_related('user', 'course').order_by('-created_at')[:6]

    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    if is_ajax:
        html = render_to_string('catalog/partials/courses_container.html', {
            'courses': courses,
            'search_query': search_query,
            'selected_category': category_slug,
            'selected_formats': formats,
            'selected_levels': levels,
        })
        return HttpResponse(html)

    context = {
        'courses': courses,
        'categories': categories,
        'faqs': faqs,
        'search_query': search_query,
        'selected_category': category_slug,
        'selected_formats': formats,
        'selected_levels': levels,
        'available_formats': available_formats,
        'available_levels': available_levels,
        'FORMAT_CHOICES': dict(Course.FORMAT_CHOICES),
        'LEVEL_CHOICES': dict(Course.LEVEL_CHOICES),
        'global_reviews': approved_reviews,
    }
    return render(request, 'catalog/for_masters.html', context)


def trainers_catalog_view(request):
    """Страница для тренеров"""
    trainer_courses = Course.objects.filter(
        course_type='trainer',
        is_active=True,
    ).order_by('-is_featured', '-created_at')

    faqs = GlobalFAQ.objects.filter(
        is_active=True,
    ).filter(
        Q(question_type='trainer') | Q(question_type='general')
    ).order_by('order')[:8]

    approved_reviews = Review.objects.filter(
        is_approved=True,
    ).select_related('user', 'course').order_by('-created_at')[:6]

    context = {
        'trainer_courses': trainer_courses,
        'faqs': faqs,
        'global_reviews': approved_reviews,
    }
    return render(request, 'catalog/for_trainers.html', context)


def course_detail_view(request, slug):
    """Детальная страница курса."""
    course = get_object_or_404(Course, slug=slug, is_active=True)

    back_url = '/for_trainers/' if course.course_type == 'trainer' else '/for_masters/'

    if request.GET.get('show_login'):
        messages.warning(request, 'Для покупки необходимо войти в аккаунт')

    course_reviews = Review.objects.filter(
        course=course, is_approved=True,
    ).select_related('user').order_by('-created_at')[:6]
    if not course_reviews.exists():
        course_reviews = Review.objects.filter(
            is_approved=True,
        ).select_related('user', 'course').order_by('-created_at')[:6]

    return render(request, 'catalog/course_card.html', {
        'course': course,
        'back_url': back_url,
        'global_reviews': course_reviews,
    })


@login_required
def create_order(request):
    """
    Создаёт заказ и доступ к курсу. Принимает JSON-payload от страницы курса.

    Пока не подключён реальный платёжный шлюз — статус сразу `paid`,
    как и в исходной версии. После создания заказа клиенту уходит письмо
    с ссылкой на GetCourse (если курс онлайн/смешанный и ссылка задана).
    """
    if request.method != 'POST':
        return JsonResponse(
            {'status': 'error', 'message': 'Метод не поддерживается'},
            status=405,
        )

    try:
        data = json.loads(request.body or b'{}')
    except json.JSONDecodeError:
        return JsonResponse(
            {'status': 'error', 'message': 'Невалидный JSON'}, status=400,
        )

    course_id = data.get('course_id')
    tariff_id = data.get('tariff_id')
    format_type = data.get('format', 'online')
    payment_method = data.get('payment_method', 'card')

    course = get_object_or_404(Course, id=course_id)
    tariff = get_object_or_404(Tariff, id=tariff_id)

    if UserCourse.objects.filter(user=request.user, course=course).exists():
        return JsonResponse(
            {
                'status': 'error',
                'message': 'Вы уже записаны на этот курс. '
                           'Откройте его в личном кабинете.',
            },
            status=400,
        )

    try:
        order = Order.objects.create(
            user=request.user,
            course=course,
            tariff=tariff,
            amount=tariff.price,
            format_type=format_type,
            payment_method=payment_method,
            status='paid',
        )

        user_course, created = UserCourse.objects.get_or_create(
            user=request.user,
            course=course,
            defaults={
                'tariff': tariff,
                'order': order,
                'total_lessons': course.lessons.count(),
            },
        )

        if created:
            UserLesson.objects.bulk_create([
                UserLesson(
                    user=request.user,
                    lesson=lesson,
                    user_course=user_course,
                )
                for lesson in course.lessons.all()
            ])
    except Exception as exc:
        logger.exception('Ошибка при создании заказа')
        return JsonResponse(
            {'status': 'error', 'message': str(exc)}, status=400,
        )

    _send_order_confirmation(order)

    return JsonResponse({
        'status': 'success',
        'order_id': order.id,
        'redirect_url': '/users/profile/#dashboard-section',
        'message': 'Курс успешно добавлен!',
    })


def _send_order_confirmation(order):
    """
    Отправляет клиенту подтверждение заказа. Всё, что касается содержимого
    письма, вынесено в `main.emails`.
    """
    from main import emails
    emails.send(emails.client_order_confirmation(order))
