"""
Все почтовые шаблоны проекта в одном месте.

Каждая функция возвращает `EmailPayload` — заголовок, текст, получатели.
Дальше `send(payload)` вызывает Django `send_mail`. Такая структура:
— собирает разрозненные тексты из разных views/signals в одну точку;
— делает тексты легко редактируемыми без правок бизнес-логики;
— держит интерфейс отправки однообразным (`send(...)`).

Если в будущем понадобится HTML-версия — дополнить `EmailPayload` полем
`html_body` и перейти на `EmailMultiAlternatives`. Пока plain text.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass

from django.conf import settings
from django.core.mail import send_mail

logger = logging.getLogger(__name__)


SIGNATURE = '— Beauty School, центр развития бьюти-специалистов'


@dataclass
class EmailPayload:
    subject: str
    body: str
    recipients: list[str]


def _site_url() -> str:
    """Безопасно возвращает SITE_URL без слеша на конце."""
    return getattr(settings, 'SITE_URL', 'http://127.0.0.1:8000').rstrip('/')


def admin_new_consultation(consultation) -> EmailPayload:
    name = consultation.full_name or 'не указано'
    phone = consultation.phone or 'не указан'
    method = consultation.get_contact_method_display()
    body = (
        f'Поступила заявка на бесплатную консультацию.\n'
        f'\n'
        f'Имя:        {name}\n'
        f'Телефон:    {phone}\n'
        f'Связь:      {method}\n'
        f'Дата:       {consultation.created_at:%d.%m.%Y %H:%M}\n'
        f'\n'
        f'Открыть в админке:\n'
        f'{_site_url()}/admin/main/consultationrequest/{consultation.pk}/change/\n'
        f'\n'
        f'{SIGNATURE}\n'
    )
    return EmailPayload(
        subject=f'Новая заявка на консультацию — {name}',
        body=body,
        recipients=[settings.ADMIN_NOTIFICATION_EMAIL],
    )


def admin_new_callback(callback) -> EmailPayload:
    if callback.user_id:
        name = callback.user.full_name or callback.user.email or callback.user.username
    else:
        name = 'Анонимный пользователь'
    comment = callback.comment or '—'
    body = (
        f'Клиент просит связаться с ним по телефону.\n'
        f'\n'
        f'От:         {name}\n'
        f'Телефон:    {callback.phone}\n'
        f'Дата:       {callback.created_at:%d.%m.%Y %H:%M}\n'
        f'\n'
        f'Комментарий:\n'
        f'{comment}\n'
        f'\n'
        f'Открыть в админке:\n'
        f'{_site_url()}/admin/main/callbackrequest/{callback.pk}/change/\n'
        f'\n'
        f'{SIGNATURE}\n'
    )
    return EmailPayload(
        subject=f'Запрос обратного звонка — {name}',
        body=body,
        recipients=[settings.ADMIN_NOTIFICATION_EMAIL],
    )


def admin_new_review(review) -> EmailPayload:
    author = review.user.full_name or review.user.email or review.user.username
    body = (
        f'Поступил новый отзыв. Требуется модерация.\n'
        f'\n'
        f'Автор:      {author}\n'
        f'Курс:       {review.course.title}\n'
        f'Оценка:     {review.rating}/5\n'
        f'Дата:       {review.created_at:%d.%m.%Y %H:%M}\n'
        f'\n'
        f'Текст отзыва:\n'
        f'{review.text}\n'
        f'\n'
        f'Одобрить или скрыть в админке:\n'
        f'{_site_url()}/admin/reviews/review/{review.pk}/change/\n'
        f'\n'
        f'{SIGNATURE}\n'
    )
    return EmailPayload(
        subject=f'Новый отзыв на модерацию — {review.course.title}',
        body=body,
        recipients=[settings.ADMIN_NOTIFICATION_EMAIL],
    )


def client_welcome(user) -> EmailPayload | None:
    """Письмо-приветствие после регистрации."""
    if not user.email:
        return None
    name = user.full_name or user.username
    body = (
        f'Здравствуйте, {name}!\n'
        f'\n'
        f'Регистрация на сайте Beauty School прошла успешно. Теперь вам\n'
        f'доступно всё обучение и функции личного кабинета:\n'
        f'\n'
        f'• выбрать программу в каталоге «Для мастеров» или «Для тренеров»;\n'
        f'• пройти бесплатный мини-курс по уходовой косметике из четырёх\n'
        f'  уроков с тестами;\n'
        f'• следить за прогрессом, расписанием и сертификатами в ЛК;\n'
        f'• связаться с поддержкой через чат на сайте или запросить\n'
        f'  обратный звонок.\n'
        f'\n'
        f'Личный кабинет:\n'
        f'{_site_url()}/users/profile/\n'
        f'\n'
        f'Если возникнут вопросы — просто ответьте на это письмо.\n'
        f'\n'
        f'{SIGNATURE}\n'
    )
    return EmailPayload(
        subject='Добро пожаловать в Beauty School',
        body=body,
        recipients=[user.email],
    )


def client_order_confirmation(order) -> EmailPayload | None:
    """Письмо клиенту после покупки курса."""
    if not order.user.email:
        return None
    course = order.course
    name = order.user.full_name or order.user.username

    lines = [
        f'Здравствуйте, {name}!',
        '',
        f'Спасибо за покупку курса «{course.title}».',
        '',
        f'Номер заказа:  {order.order_number}',
        f'Тариф:         {order.tariff.name}',
        f'Сумма:         {order.amount} ₽',
        f'Формат:        {order.get_format_type_display()}',
        '',
    ]

    if course.format in ('online', 'mixed') and course.getcourse_link:
        lines += [
            'Доступ к обучающей платформе:',
            course.getcourse_link,
            '',
        ]
    elif course.format in ('online', 'mixed'):
        lines += [
            'Ссылка на платформу обучения будет отправлена отдельным письмом',
            'в течение рабочего дня после подтверждения оплаты.',
            '',
        ]

    if course.format in ('offline', 'mixed'):
        lines += [
            'Расписание офлайн-занятий появится в личном кабинете после',
            'формирования учебной группы. Мы уведомим вас дополнительно.',
            '',
        ]

    lines += [
        'Все материалы и прогресс — в личном кабинете:',
        f'{_site_url()}/users/profile/',
        '',
        'Если появятся вопросы — напишите в чат поддержки на сайте',
        'или просто ответьте на это письмо.',
        '',
        SIGNATURE,
    ]

    return EmailPayload(
        subject=f'Доступ к курсу «{course.title}»',
        body='\n'.join(lines),
        recipients=[order.user.email],
    )


def client_review_submitted(review) -> EmailPayload | None:
    """Клиенту после того, как он оставил отзыв."""
    if not review.user.email:
        return None
    name = review.user.full_name or review.user.username
    body = (
        f'Здравствуйте, {name}!\n'
        f'\n'
        f'Спасибо за отзыв о курсе «{review.course.title}».\n'
        f'Мы проверяем отзывы в течение рабочего дня и после модерации\n'
        f'публикуем их на странице курса.\n'
        f'\n'
        f'Ваша оценка:   {review.rating}/5\n'
        f'Дата отправки: {review.created_at:%d.%m.%Y %H:%M}\n'
        f'\n'
        f'{SIGNATURE}\n'
    )
    return EmailPayload(
        subject='Ваш отзыв отправлен на модерацию',
        body=body,
        recipients=[review.user.email],
    )


def send(payload: EmailPayload | None) -> int:
    """
    Отправляет письмо. Возвращает число принятых адресов (0 или 1).
    fail_silently=True — не роняем пользовательский запрос, если SMTP/Resend
    упал; ошибка уходит в логи. В админке заявка/заказ/отзыв уже сохранены,
    email — best-effort.
    """
    if payload is None:
        return 0
    try:
        return send_mail(
            subject=payload.subject,
            message=payload.body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=payload.recipients,
            fail_silently=True,
        )
    except Exception:
        logger.exception('Не удалось отправить письмо «%s»', payload.subject)
        return 0
