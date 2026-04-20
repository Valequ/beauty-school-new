from django.conf import settings
from django.db import models


class ConsultationRequest(models.Model):
    """Заявка на бесплатную консультацию"""
    
    CONTACT_METHODS = [
        ('call', 'Позвонить'),
        ('vk', 'ВКонтакте'),
        ('max', 'MAX'),
        ('email', 'Email'),
    ]
    
    full_name = models.CharField('Имя и фамилия', max_length=255)
    phone = models.CharField('Телефон', max_length=20)
    contact_method = models.CharField(
        'Способ связи',
        max_length=20,
        choices=CONTACT_METHODS,
        default='call'
    )
    consent = models.BooleanField('Согласие на обработку', default=True)
    
    created_at = models.DateTimeField('Дата заявки', auto_now_add=True)
    is_processed = models.BooleanField('Обработано', default=False)
    
    class Meta:
        verbose_name = 'Заявка на консультацию'
        verbose_name_plural = 'Заявки на консультации'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.full_name} - {self.phone}"


class CallbackRequest(models.Model):
    """
    Запрос «перезвоните мне» из личного кабинета.

    Заводится клиентом, когда нужно связаться с менеджером, а формат курса
    или контекст не вписывается в обычную консультацию. Привязка к
    пользователю опциональна (на случай, если когда-нибудь форму вытащат
    из ЛК — модель уже готова).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='callback_requests',
        verbose_name='Пользователь',
    )
    phone = models.CharField('Телефон', max_length=20)
    comment = models.TextField('Комментарий', blank=True, max_length=1000)
    created_at = models.DateTimeField('Дата запроса', auto_now_add=True)
    is_processed = models.BooleanField('Обработано', default=False)
    processed_at = models.DateTimeField('Когда обработано', null=True, blank=True)

    class Meta:
        verbose_name = 'Запрос обратного звонка'
        verbose_name_plural = 'Запросы обратного звонка'
        ordering = ['-created_at']

    def __str__(self):
        who = self.user.full_name if self.user_id else 'Аноним'
        return f'{who} ({self.phone})'