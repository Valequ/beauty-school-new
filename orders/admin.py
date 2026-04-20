from django.contrib import admin, messages
from django.utils import timezone
from django.utils.html import format_html
from .models import Order, UserCourse


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'user',
        'course',
        'tariff',
        'amount',
        'status',
        'format_type',
        'payment_method',
        'created_at',
        'paid_at'
    )
    list_filter = (
        'status',
        'format_type',
        'payment_method',
        'created_at'
    )
    search_fields = ('order_number', 'user__email', 'course__title')
    readonly_fields = ('created_at', 'paid_at')

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'course', 'tariff', 'order_number')
        }),
        ('Финансовые данные', {
            'fields': ('amount', 'status', 'payment_method')
        }),
        ('Детали заказа', {
            'fields': ('format_type', 'created_at', 'paid_at')
        }),
    )


@admin.register(UserCourse)
class UserCourseAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'course',
        'progress_display',
        'is_completed',
        'started_at',
        'completed_at'
    )
    list_editable = ('is_completed',)
    list_filter = ('is_completed', 'course', 'started_at')
    search_fields = ('user__email', 'course__title')
    readonly_fields = (
        'progress_display',
        'total_lessons',
        'completed_lessons_count',
        'started_at',
        'completed_at',
    )
    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'course', 'tariff', 'order')
        }),
        ('Прогресс курса', {
            'fields': (
                'progress_display',
                'total_classes',
                'completed_classes',
                'is_completed'
            )
        }),
        ('Даты', {
            'fields': ('started_at', 'offline_start_date', 'completed_at')
        }),
    )
    actions = ('generate_certificates',)

    def progress_display(self, obj):
        return format_html(
            '<strong>{}</strong> ({}%)',
            obj.progress_display,
            obj.progress_percent
        )
    progress_display.short_description = 'Прогресс'

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if obj.is_completed and not obj.completed_at:
            obj.completed_at = timezone.now()
            obj.save(update_fields=['completed_at'])
        elif not obj.is_completed and obj.completed_at:
            obj.completed_at = None
            obj.save(update_fields=['completed_at'])
        obj.update_progress_counts()

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

    def changelist_view(self, request, extra_context=None):
        """
        После массового редактирования через list_editable (галочки 'Завершён'
        в списке) Django вызывает save_model — но до версии 4.x он не всегда
        триггерит наш автозапись completed_at. Гарантируем синхронизацию
        на уровне запроса: все is_completed=True с пустым completed_at
        получают дату сейчас, а снятие галки — сбрасывает дату.
        """
        response = super().changelist_view(request, extra_context)
        if request.method == 'POST' and '_save' in request.POST:
            UserCourse.objects.filter(
                is_completed=True, completed_at__isnull=True,
            ).update(completed_at=timezone.now())
            UserCourse.objects.filter(
                is_completed=False, completed_at__isnull=False,
            ).update(completed_at=None)
        return response

    @admin.action(description='Сгенерировать сертификат (только для завершённых)')
    def generate_certificates(self, request, queryset):
        """
        Генерирует PDF-сертификат для каждого выбранного завершённого курса.

        Если у UserCourse уже есть сертификат — PDF перегенерируется поверх,
        номер остаётся прежним. Это удобно при смене ФИО пользователя или
        правках шаблона.
        """
        from certificates.models import Certificate
        from certificates.pdf import build_certificate_file

        created = 0
        regenerated = 0
        skipped = 0
        for uc in queryset:
            if not uc.is_completed:
                skipped += 1
                continue
            cert, was_created = Certificate.objects.get_or_create(
                user_course=uc,
                defaults={'issued_by': request.user},
            )
            if not was_created and cert.pdf_file:
                cert.pdf_file.delete(save=False)
            build_certificate_file(cert)
            if was_created:
                created += 1
            else:
                regenerated += 1

        parts = []
        if created:
            parts.append(f'создано: {created}')
        if regenerated:
            parts.append(f'перегенерировано: {regenerated}')
        if skipped:
            parts.append(f'пропущено (не завершён): {skipped}')
        self.message_user(
            request,
            'Сертификаты — ' + ', '.join(parts) if parts else 'Нечего делать',
            level=messages.SUCCESS if (created or regenerated) else messages.WARNING,
        )
