import logging

from catalog.models import Course
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
import re
from reviews.models import Review
from .forms import CallbackRequestForm
from .models import CallbackRequest, ConsultationRequest

logger = logging.getLogger(__name__)


def home_view(request):
    """Главная страница"""
    popular_courses = Course.get_homepage_courses(limit=3)
    
    if not popular_courses.exists():
        popular_courses = Course.objects.filter(
            course_type='master',
            is_active=True
        ).order_by('-created_at')[:3]
    
    approved_reviews = Review.objects.filter(
        is_approved=True
    ).select_related('user', 'course').order_by('-created_at')[:6]
    
    context = {
        'popular_courses': popular_courses,
        'global_reviews': approved_reviews,
    }
    

    if request.user.is_authenticated:
        context['user_full_name'] = request.user.full_name
        context['user_phone'] = request.user.phone
    
    return render(request, 'main/index.html', context)


import re  # ← ДОБАВЬТЕ ЭТОТ ИМПОРТ В НАЧАЛО ФАЙЛА

def consultation_request(request):
    if request.method == 'POST':
        full_name = request.POST.get('fullName')
        phone = request.POST.get('phone')
        contact_method = request.POST.get('contactMethod', 'call')
        consent = request.POST.get('consent') == 'on'

        # Проверка согласия
        if not consent:
            messages.error(request, 'Необходимо согласие на обработку данных')
            return redirect(f"{request.META.get('HTTP_REFERER', '/')}#consultation")

        # Очистка телефона от лишних символов
        phone_clean = re.sub(r'\D', '', phone)

        # Приведение к формату 11 цифр
        if len(phone_clean) == 10:
            phone_clean = '7' + phone_clean

        # Проверка длины
        if len(phone_clean) != 11:
            messages.error(request, 'Введите корректный номер телефона (11 цифр)')
            return redirect(f"{request.META.get('HTTP_REFERER', '/')}#consultation")

        # Проверка первой цифры
        if phone_clean[0] not in ['7', '8']:
            messages.error(request, 'Номер должен начинаться с +7 или 8')
            return redirect(f"{request.META.get('HTTP_REFERER', '/')}#consultation")
        
        # Замена 8 на +7
        if phone_clean.startswith('8'):
            phone_clean = '7' + phone_clean[1:]

        # Создаём заявку с очищенным номером
        consultation = ConsultationRequest.objects.create(
            full_name=full_name,
            phone=phone_clean,  # ← сохраняем очищенный номер
            contact_method=contact_method,
            consent=consent,
        )

        _notify_admin_about_consultation(consultation)

        messages.success(request, 'Заявка отправлена! Мы свяжемся с вами в ближайшее время.')
        return redirect(f"{request.META.get('HTTP_REFERER', '/')}#consultation")

    return redirect('index')


def _notify_admin_about_consultation(consultation):
    """Шлёт письмо админу о новой заявке на консультацию."""
    from . import emails
    emails.send(emails.admin_new_consultation(consultation))


def policy_view(request):
    """Политика конфиденциальности."""
    return render(request, 'main/policy.html', {'today': timezone.now()})


def consent_view(request):
    """Согласие на обработку персональных данных."""
    return render(request, 'main/consent.html', {'today': timezone.now()})


def about_view(request):
    """Отдельная страница «О центре». Не якорь на главной, полноценная."""
    return render(request, 'main/about.html')


def contacts_view(request):
    """Отдельная страница «Контакты»."""
    return render(request, 'main/contacts.html')


def education_view(request):
    """
    Отдельная страница «Направления обучения». Раньше шапка вела
    на якорь `#obucheniya` на главной — но с других страниц якорь
    выглядел пустым редиректом. Теперь здесь полноценный обзор по
    типам курсов со ссылками на каталоги и карточки.
    """
    master_courses = Course.objects.filter(
        course_type='master', is_active=True,
    ).order_by('-is_featured', '-created_at')
    trainer_courses = Course.objects.filter(
        course_type='trainer', is_active=True,
    ).order_by('-is_featured', '-created_at')
    return render(request, 'main/education.html', {
        'master_courses': master_courses,
        'trainer_courses': trainer_courses,
    })


@login_required
@require_POST
def callback_request(request):
    """
    Принимает форму «перезвоните мне» из личного кабинета.

    GET-а у этого view нет — форма всегда рендерится прямо в profile.html.
    После сохранения возвращаем пользователя обратно в ЛК с сообщением.
    """
    form = CallbackRequestForm(request.POST)
    profile_url = reverse('profile')

    if not form.is_valid():
        for field, errors in form.errors.items():
            for error in errors:
                messages.error(request, f'{form.fields[field].label}: {error}')
        return redirect(profile_url + '#callback-section')

    callback = form.save(commit=False)
    callback.user = request.user
    callback.save()

    _notify_admin_about_callback(callback)

    messages.success(
        request,
        'Заявка принята. Менеджер перезвонит в течение рабочего дня.',
    )
    return redirect(profile_url + '#callback-section')


def _notify_admin_about_callback(callback):
    """Шлёт админу письмо о новом запросе обратного звонка."""
    from . import emails
    emails.send(emails.admin_new_callback(callback))


def license_view(request):
    return render(request, 'main/license.html')