"""
Кастомный email-бэкенд для Django, использующий HTTP API сервиса Resend.

Почему HTTP, а не SMTP:
    Resend даёт бесплатно ~3000 писем в месяц через REST API. Используем
    `requests` вместо отдельной библиотеки-обёртки, чтобы не тянуть лишнюю
    зависимость и держать логику прозрачной.

Настройка:
    В settings.py:
        EMAIL_BACKEND = 'app.email_backend.ResendBackend'
        RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')
        DEFAULT_FROM_EMAIL = 'Beauty School <noreply@example.com>'

    Если RESEND_API_KEY пустой — settings.py подсовывает console.EmailBackend,
    так что в dev без ключа ничего не падает, а письма печатаются в stdout.
"""

import logging

import requests
from django.conf import settings
from django.core.mail.backends.base import BaseEmailBackend

logger = logging.getLogger(__name__)

RESEND_API_URL = 'https://api.resend.com/emails'


class ResendBackend(BaseEmailBackend):
    """Отправляет письма через Resend HTTP API."""

    def __init__(self, fail_silently=False, **kwargs):
        super().__init__(fail_silently=fail_silently, **kwargs)
        self.api_key = getattr(settings, 'RESEND_API_KEY', '')

    def send_messages(self, email_messages):
        """
        Отправляет список EmailMessage через Resend API.

        Возвращает количество успешно отправленных писем.
        """
        if not email_messages:
            return 0

        if not self.api_key:
            if not self.fail_silently:
                raise ValueError(
                    'RESEND_API_KEY не задан. Задайте переменную окружения '
                    'или используйте console.EmailBackend для разработки.'
                )
            return 0

        sent = 0
        for message in email_messages:
            if self._send(message):
                sent += 1
        return sent

    def _send(self, message):
        """Отправляет одно сообщение. Возвращает True при успехе."""
        print(f"🔑 API Key exists: {bool(self.api_key)}")
        if not self.api_key:
            print("❌ API ключ не загружен!")
            return False
        
        payload = self._build_payload(message)
        
        try:
            response = requests.post(
                RESEND_API_URL,
                json=payload,
                headers={
                    'Authorization': f'Bearer {self.api_key}',
                    'Content-Type': 'application/json',
                },
                timeout=10,
            )
        except requests.RequestException as exc:
            logger.exception('Ошибка запроса к Resend API: %s', exc)
            if not self.fail_silently:
                raise
            return False

        if response.status_code >= 400:
            logger.error(
                'Resend вернул %s: %s',
                response.status_code,
                response.text,
            )
            if not self.fail_silently:
                response.raise_for_status()
            return False

        return True

    @staticmethod
    def _build_payload(message):
        """Преобразует EmailMessage в dict для Resend API."""
        payload = {
            'from': message.from_email,
            'to': list(message.to),
            'subject': message.subject,
        }

        payload['text'] = message.body

        if message.content_subtype == 'html':
            payload['html'] = message.body
            payload.pop('text', None)
        else:
            for content, mimetype in getattr(message, 'alternatives', []):
                if mimetype == 'text/html':
                    payload['html'] = content
                    break

        if message.cc:
            payload['cc'] = list(message.cc)
        if message.bcc:
            payload['bcc'] = list(message.bcc)
        if message.reply_to:
            payload['reply_to'] = list(message.reply_to)

        return payload
