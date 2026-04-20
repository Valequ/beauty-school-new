from django.db import models
from django.contrib.auth import get_user_model
from catalog.models import Course, Tariff
from django.utils import timezone
import uuid

User = get_user_model()

class Order(models.Model):
    """Заказы пользователей"""
    STATUS_CHOICES = [
        ('pending', 'Ожидает оплаты'),
        ('paid', 'Оплачен'),
        ('cancelled', 'Отменён'),
    ]
    FORMAT_TYPE_CHOICES = [
        ('online', 'Онлайн'),
        ('offline', 'Офлайн'),
        ('hybrid', 'Гибридный'),
    ]
    PAYMENT_METHOD_CHOICES = [
        ('card', 'Банковская карта'),
        ('cash', 'Наличными'),
        ('transfer', 'Банковский перевод'),
        ('installment', 'Рассрочка'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    tariff = models.ForeignKey(Tariff, on_delete=models.CASCADE, related_name='orders')
    order_number = models.CharField(max_length=50, unique=True, blank=True)
    amount = models.DecimalField(max_digits=50, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    format_type = models.CharField(max_length=40, choices=FORMAT_TYPE_CHOICES, default='online')
    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHOD_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'

    def __str__(self):
        return f"Заказ {self.order_number}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            last_order = Order.objects.order_by('-id').first()
            next_id = (last_order.id + 1) if last_order else 1
            self.order_number = f"ORD-{timezone.now().year}-{next_id:05d}"
        super().save(*args, **kwargs)


class UserCourse(models.Model):
    """Курсы пользователя"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_courses')
    is_completed = models.BooleanField(default=False, verbose_name='Завершён')
    tariff = models.ForeignKey(Tariff, on_delete=models.CASCADE, verbose_name='Тариф')

    total_lessons = models.IntegerField(default=0, verbose_name='Всего уроков')
    completed_lessons_count = models.PositiveIntegerField(default=0, verbose_name='Пройдено уроков')

    total_classes = models.PositiveIntegerField(default=0, verbose_name='Всего занятий')
    completed_classes = models.PositiveIntegerField(default=0, verbose_name='Пройдено занятий')

    offline_start_date = models.DateField(null=True, blank=True, verbose_name='Дата занятия')
    offline_start_time = models.TimeField(null=True, blank=True, verbose_name='Время начала')
    offline_end_time = models.TimeField(null=True, blank=True, verbose_name='Время окончания')
    offline_location = models.CharField(max_length=255, null=True, blank=True, verbose_name='Место')
    offline_teacher = models.CharField(max_length=100, null=True, blank=True, verbose_name='Преподаватель')
    offline_notes = models.TextField(null=True, blank=True, verbose_name='Примечания')

    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name='user_course')
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'course']
        verbose_name = 'Курс пользователя'
        verbose_name_plural = 'Курсы пользователей'

    def __str__(self):
        return f"{self.user.email} - {self.course.title}"

    @property
    def progress_percent(self):
        """Прогресс в процентах"""
        if self.course.format == 'online':
            if self.total_lessons == 0:
                return 0
            return int((self.completed_lessons_count / self.total_lessons) * 100)
        else:
            if self.total_classes == 0:
                return 0
            return int((self.completed_classes / self.total_classes) * 100)

    @property
    def progress_display(self):
        """Текстовое отображение прогресса"""
        if self.course.format == 'online':
            return f"{self.completed_lessons_count} из {self.total_lessons} уроков"
        else:
            return f"{self.completed_classes} из {self.total_classes} занятий"

    def update_progress_counts(self):
        """Обновляет счётчики уроков (для онлайн)"""
        if self.course.format == 'online':
            self.total_lessons = self.course.lessons.count()
            self.completed_lessons_count = self.user_lessons.filter(is_completed=True).count()
        self.save(update_fields=['total_lessons', 'completed_lessons_count'])


class UserLesson(models.Model):
    """Прогресс по урокам (только для онлайн)"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_lessons')
    lesson = models.ForeignKey('catalog.Lesson', on_delete=models.CASCADE, related_name='user_lessons')
    user_course = models.ForeignKey(UserCourse, on_delete=models.CASCADE, related_name='user_lessons')
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['user', 'lesson']
        verbose_name = 'Прогресс по уроку'
        verbose_name_plural = 'Прогресс по урокам'

    def __str__(self):
        return f"{self.lesson.title} - {'пройден' if self.is_completed else 'не пройден'}"

    def save(self, *args, **kwargs):
        was_completed = False
        if self.pk:
            old = UserLesson.objects.filter(pk=self.pk).first()
            was_completed = old.is_completed if old else False
        super().save(*args, **kwargs)
        if was_completed != self.is_completed and self.user_course:
            self.user_course.update_progress_counts()