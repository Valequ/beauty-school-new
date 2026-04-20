from django.contrib import admin
from django.utils.html import format_html
from .models import Course, CourseCategory, Tariff, Benefit, GlobalFAQ

class BenefitInline(admin.StackedInline):
    model = Benefit
    extra = 1
    fields = ['title', 'description', 'icon', 'order']
    ordering = ['order']

class TariffInline(admin.StackedInline):
    model = Tariff
    extra = 1
    fields = ['name', 'price', 'old_price', 'features', 'results', 'is_featured', 'order']
    ordering = ['order']

@admin.register(CourseCategory)
class CourseCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order')
    list_editable = ('order',)
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'course_type',
        'category',
        'format',
        'total_classes', 
        'level',
        'show_on_homepage',
        'home_page_order',
        'is_featured',
        'is_active'
    )
    list_filter = ('course_type', 'category', 'format', 'level', 'is_active', 'is_featured')
    search_fields = ('title', 'short_description')
    list_editable = ('show_on_homepage', 'home_page_order', 'is_featured', 'is_active')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('preview_image',)

    inlines = [BenefitInline, TariffInline]

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'slug', 'course_type', 'category', 'short_description')
        }),
        ('Офлайн‑курс', {
            'fields': ('total_classes',),
            'classes': ('collapse',)
        }),
        ('Характеристики курса', {
            'fields': ('format', 'level', 'duration_hours'),
        }),
        ('Онлайн-платформа', {
            'fields': ('getcourse_link',),
            'description': 'Ссылка, которую получит ученик после покупки '
                           'онлайн/смешанного курса.',
        }),
        ('Изображение', {
            'fields': ('main_image',),
        }),
        ('Статус и показ на сайте', {
            'fields': ('is_active', 'is_featured', 'show_on_homepage', 'home_page_order'),
        }),
    )

    def preview_image(self, obj):
        """Превью изображения"""
        if obj.main_image:
            try:
                return format_html(
                    '<img src="{}" style="max-height: 50px; max-width: 50px; border-radius: 3px;" />',
            obj.main_image.url
        )
            except (ValueError, AttributeError):
                return "Ошибка загрузки изображения"
        return "Нет изображения"
    preview_image.short_description = 'Изображение'

@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'price', 'old_price', 'is_featured')
    list_filter = ('course', 'is_featured')
    search_fields = ('name', 'course__title')
    ordering = ('course', 'order')

@admin.register(Benefit)
class BenefitAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title', 'description')
    ordering = ('course', 'order')

@admin.register(GlobalFAQ)
class GlobalFAQAdmin(admin.ModelAdmin):
    list_display = ('question_preview', 'question_type', 'order', 'is_active')
    list_filter = ('question_type', 'is_active')
    search_fields = ('question', 'answer')
    list_editable = ('order', 'is_active')
    ordering = ('question_type', 'order')

    def question_preview(self, obj):
        text = obj.question[:100] + "..." if len(obj.question) > 100 else obj.question
        return text
    question_preview.short_description = 'Вопрос'

    def answer_preview(self, obj):
        text = obj.answer[:80] + "..." if len(obj.answer) > 80 else obj.answer
        return format_html('<span style="color:#666;">{}</span>', text)
    answer_preview.short_description = 'Ответ (превью)'
