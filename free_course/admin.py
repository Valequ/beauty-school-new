"""Админка мини-курса с инлайнами для вопросов и ответов."""

from django.contrib import admin

from .models import FreeAnswer, FreeLesson, FreeQuestion, UserFreeProgress


class FreeAnswerInline(admin.TabularInline):
    """Варианты ответа прямо внутри вопроса — быстрое заполнение."""

    model = FreeAnswer
    extra = 4
    fields = ('text', 'is_correct')


@admin.register(FreeQuestion)
class FreeQuestionAdmin(admin.ModelAdmin):
    list_display = ('lesson', 'order', 'short_text')
    list_filter = ('lesson',)
    search_fields = ('text',)
    ordering = ('lesson__order', 'order')
    inlines = [FreeAnswerInline]

    @admin.display(description='Вопрос')
    def short_text(self, obj):
        return obj.text[:80] + ('…' if len(obj.text) > 80 else '')


class FreeQuestionInline(admin.StackedInline):
    """
    Сами вопросы инлайним внутрь урока, чтобы админу было видно,
    сколько их в уроке (без варианта раскрыть ответы — варианты
    редактируем через отдельную страницу FreeQuestionAdmin).
    """

    model = FreeQuestion
    extra = 0
    fields = ('order', 'text')
    show_change_link = True
    ordering = ('order',)


@admin.register(FreeLesson)
class FreeLessonAdmin(admin.ModelAdmin):
    list_display = ('order', 'title', 'slug', 'pass_threshold', 'questions_count')
    list_display_links = ('title',)
    list_editable = ('order',)
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ('title', 'theory_text')
    ordering = ('order',)
    inlines = [FreeQuestionInline]

    fieldsets = (
        ('Основное', {
            'fields': ('order', 'title', 'slug', 'short_description'),
        }),
        ('Контент', {
            'fields': ('theory_text', 'test_intro'),
        }),
        ('Тест', {
            'fields': ('pass_threshold',),
        }),
    )

    @admin.display(description='Вопросов')
    def questions_count(self, obj):
        return obj.questions.count()


@admin.register(UserFreeProgress)
class UserFreeProgressAdmin(admin.ModelAdmin):
    """
    Только просмотр: админ не правит прогресс руками — это статистика.
    Редактирование отдельных записей возможно, но скрывать add/delete
    не стоит (может пригодиться при ручном сбросе).
    """

    list_display = (
        'user', 'lesson', 'is_theory_read', 'test_attempts',
        'best_score', 'is_test_passed', 'updated_at',
    )
    list_filter = ('lesson', 'is_test_passed')
    search_fields = ('user__email', 'user__full_name', 'lesson__title')
    readonly_fields = ('updated_at', 'completed_at')
    ordering = ('-updated_at',)
