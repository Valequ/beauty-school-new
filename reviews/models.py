from django.db import models
from django.contrib.auth import get_user_model
from catalog.models import Course

User = get_user_model()

class Review(models.Model):
    """Отзыв на курс"""
    RATING_CHOICES = [(i, str(i)) for i in range(1, 6)]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='reviews')
    
    rating = models.IntegerField('Оценка', choices=RATING_CHOICES)
    text = models.TextField('Текст отзыва', max_length=1000)
    
    is_approved = models.BooleanField('Опубликован', default=False)
    is_visible_on_main = models.BooleanField('Показывать на главной', default=False)
    
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)
    approved_at = models.DateTimeField('Дата публикации', null=True, blank=True)
    
    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'
        ordering = ['-created_at']
        unique_together = ['user', 'course']
    
    def __str__(self):
        return f"{self.user.full_name} - {self.course.title} - {self.rating}★"
    
    def approve(self):
        """Одобрить отзыв"""
        from django.utils import timezone
        self.is_approved = True
        self.approved_at = timezone.now()
        self.save()