from django.contrib import admin
from django.utils import timezone

from .models import CallbackRequest, ConsultationRequest


@admin.register(ConsultationRequest)
class ConsultationRequestAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'phone', 'contact_method', 'created_at', 'is_processed']
    list_filter = ['contact_method', 'is_processed', 'created_at']
    search_fields = ['full_name', 'phone']
    list_editable = ['is_processed']
    readonly_fields = ['created_at']

    fieldsets = (
        ('Контактные данные', {
            'fields': ('full_name', 'phone', 'contact_method'),
        }),
        ('Статус', {
            'fields': ('is_processed', 'created_at'),
        }),
    )


@admin.register(CallbackRequest)
class CallbackRequestAdmin(admin.ModelAdmin):
    """
    Очередь запросов «перезвоните мне» из ЛК.

    Менеджер видит список новых заявок, отмечает обработанные через
    действие — оно ставит флаг и фиксирует время.
    """

    list_display = (
        'created_at', '_user_repr', 'phone', 'short_comment', 'is_processed',
    )
    list_filter = ('is_processed', 'created_at')
    search_fields = ('phone', 'comment', 'user__email', 'user__full_name')
    readonly_fields = ('created_at', 'processed_at')
    list_editable = ('is_processed',)
    actions = ('mark_processed',)

    fieldsets = (
        ('Заявка', {
            'fields': ('user', 'phone', 'comment'),
        }),
        ('Статус', {
            'fields': ('is_processed', 'processed_at', 'created_at'),
        }),
    )

    @admin.display(description='Клиент')
    def _user_repr(self, obj):
        if obj.user_id:
            return obj.user.full_name or obj.user.email
        return '— не авторизован —'

    @admin.display(description='Комментарий')
    def short_comment(self, obj):
        if not obj.comment:
            return '—'
        return obj.comment[:60] + ('…' if len(obj.comment) > 60 else '')

    @admin.action(description='Отметить как обработанные')
    def mark_processed(self, request, queryset):
        updated = queryset.filter(is_processed=False).update(
            is_processed=True,
            processed_at=timezone.now(),
        )
        self.message_user(request, f'Обновлено заявок: {updated}')
