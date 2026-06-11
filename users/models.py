from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.utils.translation import gettext_lazy as _
from django.conf import settings
class CustomUser(AbstractUser):
    class Role(models.TextChoices):
        GUEST = 'guest', _('Гость')
        CLIENT = 'client', _('Клиент')
        TEACHER = 'teacher', _('Преподаватель')
        ADMIN = 'admin', _('Администратор')

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.GUEST,
        verbose_name='Роль'
    )
    phone = models.CharField(
        max_length=20,
        verbose_name='Номер телефона'
    )
    full_name = models.CharField(
        max_length=200,
        blank=True,
        verbose_name='ФИО'
    )
    avatar = models.ImageField(
        upload_to='avatars/',
        blank=True,
        null=True,
        verbose_name='Аватар'
    )
    
    bio = models.TextField(
        verbose_name='О себе',
        max_length=500,
        blank=True,
        null=True
    )
    
    city = models.CharField(
        verbose_name='Город',
        max_length=100,
        blank=True,
        null=True
    )
    
    vk_url = models.URLField(          
        verbose_name='Ссылка на ВКонтакте',
        max_length=200,
        blank=True,
        help_text='Укажите ссылку на вашу страницу ВКонтакте (например, https://vk.com/id12345)'
    )
    personal_consent = models.BooleanField(
        default=False,
        verbose_name='Согласие на обработку персональных данных'
    )
    
    groups = models.ManyToManyField(
        Group,
        verbose_name=_('groups'),
        blank=True,
        help_text=_('The groups this user belongs to.'),
        related_name='customuser_set',
        related_query_name='customuser',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name=_('user permissions'),
        blank=True,
        help_text=_('Specific permissions for this user.'),
        related_name='customuser_set',
        related_query_name='customuser',
    )
    
    def __str__(self):
        return f"{self.full_name or self.username}"
    
    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'