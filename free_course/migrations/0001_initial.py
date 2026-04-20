
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='FreeLesson',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(default=0, help_text='Чем меньше — тем раньше урок в списке.', verbose_name='Порядок')),
                ('title', models.CharField(max_length=200, verbose_name='Название')),
                ('slug', models.SlugField(max_length=200, unique=True, verbose_name='URL')),
                ('short_description', models.CharField(blank=True, help_text='1-2 предложения для карточки на лендинге.', max_length=300, verbose_name='Краткое описание')),
                ('theory_text', models.TextField(help_text='Основной текст урока. Поддерживает абзацы через пустые строки.', verbose_name='Теория')),
                ('test_intro', models.CharField(blank=True, help_text='Показывается над формой теста.', max_length=300, verbose_name='Подводка к тесту')),
                ('pass_threshold', models.PositiveIntegerField(default=60, help_text='Сколько правильных ответов (в процентах) нужно, чтобы тест считался сданным.', verbose_name='Порог прохождения теста (%)')),
            ],
            options={
                'verbose_name': 'Урок мини-курса',
                'verbose_name_plural': 'Уроки мини-курса',
                'ordering': ['order', 'id'],
            },
        ),
        migrations.CreateModel(
            name='FreeQuestion',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order', models.PositiveIntegerField(default=0, verbose_name='Порядок')),
                ('text', models.TextField(verbose_name='Вопрос')),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='questions', to='free_course.freelesson', verbose_name='Урок')),
            ],
            options={
                'verbose_name': 'Вопрос теста',
                'verbose_name_plural': 'Вопросы теста',
                'ordering': ['order', 'id'],
            },
        ),
        migrations.CreateModel(
            name='FreeAnswer',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('text', models.CharField(max_length=500, verbose_name='Текст ответа')),
                ('is_correct', models.BooleanField(default=False, verbose_name='Правильный')),
                ('question', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='answers', to='free_course.freequestion', verbose_name='Вопрос')),
            ],
            options={
                'verbose_name': 'Вариант ответа',
                'verbose_name_plural': 'Варианты ответа',
                'ordering': ['id'],
            },
        ),
        migrations.CreateModel(
            name='UserFreeProgress',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_theory_read', models.BooleanField(default=False, verbose_name='Теория прочитана')),
                ('test_attempts', models.PositiveIntegerField(default=0, verbose_name='Попыток теста')),
                ('best_score', models.PositiveIntegerField(default=0, help_text='Процент правильных ответов в лучшей попытке.', verbose_name='Лучший результат (%)')),
                ('is_test_passed', models.BooleanField(default=False, verbose_name='Тест сдан')),
                ('completed_at', models.DateTimeField(blank=True, null=True, verbose_name='Дата завершения')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Обновлено')),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='progress', to='free_course.freelesson', verbose_name='Урок')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='free_progress', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
            ],
            options={
                'verbose_name': 'Прогресс мини-курса',
                'verbose_name_plural': 'Прогресс по мини-курсу',
                'ordering': ['lesson__order'],
                'unique_together': {('user', 'lesson')},
            },
        ),
    ]
