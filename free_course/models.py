"""
Модели бесплатного мини-курса.

Структура:
    FreeLesson           — урок (теория + мини-тест)
      └─ FreeQuestion    — вопрос теста
            └─ FreeAnswer — вариант ответа
    UserFreeProgress     — прогресс пользователя по одному уроку

Весь мини-курс предполагается короткий (4 урока по 3-4 вопроса),
поэтому ORM-модель плоская, без лишних абстракций вроде отдельного
«Quiz» над вопросами.
"""

from django.conf import settings
from django.db import models
from django.urls import reverse


class FreeLesson(models.Model):
    """Один урок бесплатного мини-курса: теория + тест."""

    order = models.PositiveIntegerField(
        'Порядок',
        default=0,
        help_text='Чем меньше — тем раньше урок в списке.',
    )
    title = models.CharField('Название', max_length=200)
    slug = models.SlugField('URL', unique=True, max_length=200)
    short_description = models.CharField(
        'Краткое описание',
        max_length=300,
        blank=True,
        help_text='1-2 предложения для карточки на лендинге.',
    )
    theory_text = models.TextField(
        'Теория',
        help_text='Основной текст урока. Поддерживает абзацы через пустые строки.',
    )
    test_intro = models.CharField(
        'Подводка к тесту',
        max_length=300,
        blank=True,
        help_text='Показывается над формой теста.',
    )
    pass_threshold = models.PositiveIntegerField(
        'Порог прохождения теста (%)',
        default=60,
        help_text='Сколько правильных ответов (в процентах) нужно, чтобы тест считался сданным.',
    )

    class Meta:
        verbose_name = 'Урок мини-курса'
        verbose_name_plural = 'Уроки мини-курса'
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.order}. {self.title}'

    def get_theory_url(self):
        return reverse('free_course:lesson_theory', kwargs={'slug': self.slug})

    def get_test_url(self):
        return reverse('free_course:lesson_test', kwargs={'slug': self.slug})

    def next_lesson(self):
        """Возвращает следующий урок по полю order (или None)."""
        return (
            FreeLesson.objects
            .filter(order__gt=self.order)
            .order_by('order', 'id')
            .first()
        )


class FreeQuestion(models.Model):
    """Вопрос теста одного урока."""

    lesson = models.ForeignKey(
        FreeLesson,
        on_delete=models.CASCADE,
        related_name='questions',
        verbose_name='Урок',
    )
    order = models.PositiveIntegerField('Порядок', default=0)
    text = models.TextField('Вопрос')

    class Meta:
        verbose_name = 'Вопрос теста'
        verbose_name_plural = 'Вопросы теста'
        ordering = ['order', 'id']

    def __str__(self):
        return self.text[:80]


class FreeAnswer(models.Model):
    """Вариант ответа на вопрос. Ровно один правильный на вопрос."""

    question = models.ForeignKey(
        FreeQuestion,
        on_delete=models.CASCADE,
        related_name='answers',
        verbose_name='Вопрос',
    )
    text = models.CharField('Текст ответа', max_length=500)
    is_correct = models.BooleanField('Правильный', default=False)

    class Meta:
        verbose_name = 'Вариант ответа'
        verbose_name_plural = 'Варианты ответа'
        ordering = ['id']

    def __str__(self):
        return f'{"✓" if self.is_correct else "✗"} {self.text[:60]}'


class UserFreeProgress(models.Model):
    """Прогресс пользователя по одному уроку."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='free_progress',
        verbose_name='Пользователь',
    )
    lesson = models.ForeignKey(
        FreeLesson,
        on_delete=models.CASCADE,
        related_name='progress',
        verbose_name='Урок',
    )
    is_theory_read = models.BooleanField('Теория прочитана', default=False)
    test_attempts = models.PositiveIntegerField('Попыток теста', default=0)
    best_score = models.PositiveIntegerField(
        'Лучший результат (%)',
        default=0,
        help_text='Процент правильных ответов в лучшей попытке.',
    )
    is_test_passed = models.BooleanField('Тест сдан', default=False)
    completed_at = models.DateTimeField('Дата завершения', null=True, blank=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)

    class Meta:
        verbose_name = 'Прогресс мини-курса'
        verbose_name_plural = 'Прогресс по мини-курсу'
        unique_together = ['user', 'lesson']
        ordering = ['lesson__order']

    def __str__(self):
        return f'{self.user} — {self.lesson.title} ({self.best_score}%)'

    @property
    def is_completed(self):
        """Урок считается пройденным, когда и теория, и тест закрыты."""
        return self.is_theory_read and self.is_test_passed
