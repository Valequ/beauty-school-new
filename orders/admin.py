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
            'fields': ('started_at', 'completed_at')
        }),
    )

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



