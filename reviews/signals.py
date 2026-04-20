"""
Сигналы приложения reviews.

На каждый новый отзыв шлём два письма: админу — на модерацию, клиенту —
подтверждение «отзыв принят». Тексты живут в main/emails.py, чтобы править
их из одного места, не ныряя по приложениям.
"""

import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from main import emails

from .models import Review

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Review)
def notify_about_new_review(sender, instance, created, **kwargs):
    """При создании нового отзыва шлёт письма админу и клиенту."""
    if not created:
        return

    emails.send(emails.admin_new_review(instance))
    emails.send(emails.client_review_submitted(instance))
