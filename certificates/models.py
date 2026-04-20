"""
Модель сертификата о прохождении курса.

Один UserCourse — один сертификат. Генерируется по действию админа в
UserCourseAdmin, PDF сохраняется в MEDIA_ROOT/certificates/ под UUID,
чтобы ссылка не раскрывала ни id пользователя, ни порядковый номер.
"""

import uuid

from django.conf import settings
from django.db import models


class Certificate(models.Model):
    """Сертификат о прохождении курса."""

    number = models.CharField(
        'Номер сертификата',
        max_length=40,
        unique=True,
        help_text='Формируется автоматически при создании.',
    )
    user_course = models.OneToOneField(
        'orders.UserCourse',
        on_delete=models.CASCADE,
        related_name='certificate',
        verbose_name='Курс пользователя',
    )
    pdf_file = models.FileField(
        'PDF сертификата',
        upload_to='certificates/',
        blank=True,
        null=True,
    )
    issued_at = models.DateTimeField('Дата выдачи', auto_now_add=True)
    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='issued_certificates',
        verbose_name='Выдал',
    )

    class Meta:
        verbose_name = 'Сертификат'
        verbose_name_plural = 'Сертификаты'
        ordering = ['-issued_at']

    def __str__(self):
        return f'{self.number} — {self.user_course}'

    def save(self, *args, **kwargs):
        if not self.number:
            self.number = f'BS-{uuid.uuid4().hex[:8].upper()}'
        super().save(*args, **kwargs)
