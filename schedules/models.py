from django.db import models
from django.contrib.auth import get_user_model
from catalog.models import Course
from orders.models import UserCourse
from django.utils import timezone

User = get_user_model()


class ScheduleSlot(models.Model):
    STATUS_CHOICES = [
        ('available', 'Доступно для записи'),
        ('booked', 'Забронировано'),
        ('expired', 'Истекло'),
        ('cancelled', 'Отменено'),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='schedule_slots')
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=255, default='г. Ульяновск, ул. Северный Венец, д. 32')

    teacher = models.CharField(max_length=100, blank=True)
    teacher_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='taught_slots',
        verbose_name='Преподаватель (аккаунт)',
        limit_choices_to={'role': 'teacher'},
    )

    max_students = models.PositiveIntegerField(default=10)
    current_students = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'start_time']
        verbose_name = 'Слот расписания'
        verbose_name_plural = 'Расписание занятий'
        unique_together = ['course', 'date', 'start_time']

    def __str__(self):
        return f'{self.course.title} - {self.date} {self.start_time}'

    @property
    def is_available(self):
        return self.status == 'available' and self.current_students < self.max_students

    @property
    def free_places(self):
        return self.max_students - self.current_students

    @property
    def display_datetime(self):
        return f'{self.date.strftime("%d.%m.%Y")} {self.start_time.strftime("%H:%M")}-{self.end_time.strftime("%H:%M")}'


class Booking(models.Model):
    STATUS_CHOICES = [
        ('confirmed', 'Подтверждено'),
        ('cancelled', 'Отменено учеником'),
        ('completed', 'Проведено'),
        ('rejected', 'Отменено администратором'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    user_course = models.ForeignKey(UserCourse, on_delete=models.CASCADE, related_name='bookings')
    slot = models.ForeignKey(ScheduleSlot, on_delete=models.CASCADE, related_name='bookings')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='confirmed')
    booking_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user_course', 'slot']
        ordering = ['-booking_date']
        verbose_name = 'Запись'
        verbose_name_plural = 'Записи'

    def __str__(self):
        return f'{self.user.email} - {self.slot.course.title} - {self.slot.display_datetime}'

    def save(self, *args, **kwargs):
        if not self.pk and self.status == 'confirmed':
            self.slot.current_students += 1
            if self.slot.current_students >= self.slot.max_students:
                self.slot.status = 'booked'
            self.slot.save()
        elif self.pk:
            old = Booking.objects.filter(pk=self.pk).first()
            if old and old.status == 'confirmed' and self.status == 'cancelled':
                self.slot.current_students -= 1
                if self.slot.current_students < self.slot.max_students and self.slot.status == 'booked':
                    self.slot.status = 'available'
                self.slot.save()

        if self.status == 'confirmed' and self.slot.date < timezone.now().date():
            self.status = 'completed'

        super().save(*args, **kwargs)

        if self.status == 'completed':
            user_course = self.user_course
            if not hasattr(self, '_progress_updated'):
                user_course.completed_classes += 1
                if user_course.completed_classes >= user_course.total_classes:
                    user_course.is_completed = True
                    user_course.completed_at = timezone.now()
                user_course.save()
                self._progress_updated = True