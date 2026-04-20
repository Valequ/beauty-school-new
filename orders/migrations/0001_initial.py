
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('catalog', '0014_schedule'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='OfflineSchedule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('weekday', models.IntegerField(choices=[(1, 'Понедельник'), (2, 'Вторник'), (3, 'Среда'), (4, 'Четверг'), (5, 'Пятница'), (6, 'Суббота'), (7, 'Воскресенье')], verbose_name='День недели')),
                ('start_time', models.TimeField(verbose_name='Время начала занятий')),
                ('end_time', models.TimeField(verbose_name='Время окончания занятий')),
                ('teacher', models.CharField(max_length=255, verbose_name='Преподаватель')),
                ('location', models.CharField(max_length=255, verbose_name='Место проведения')),
                ('max_students', models.IntegerField(default=1, verbose_name='Максимум учеников в день')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активно')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='offline_schedules', to='catalog.course', verbose_name='Курс')),
            ],
            options={
                'verbose_name': 'Расписание офлайн-курса',
                'verbose_name_plural': 'Расписания офлайн-курсов',
                'ordering': ['weekday', 'start_time'],
            },
        ),
        migrations.CreateModel(
            name='Order',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('order_number', models.CharField(blank=True, max_length=20, unique=True, verbose_name='Номер заказа')),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Сумма')),
                ('status', models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачен'), ('processing', 'В обработке'), ('completed', 'Завершен'), ('cancelled', 'Отменен')], default='pending', max_length=20, verbose_name='Статус')),
                ('format_type', models.CharField(choices=[('online', 'Онлайн'), ('offline', 'Офлайн'), ('mixed', 'Смешанный')], default='online', max_length=20, verbose_name='Формат')),
                ('start_date', models.DateField(blank=True, null=True, verbose_name='Дата начала')),
                ('payment_method', models.CharField(blank=True, max_length=50, verbose_name='Способ оплаты')),
                ('payment_id', models.CharField(blank=True, max_length=100, verbose_name='ID платежа')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')),
                ('paid_at', models.DateTimeField(blank=True, null=True, verbose_name='Дата оплаты')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Дата обновления')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='catalog.course', verbose_name='Курс')),
                ('tariff', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='catalog.tariff', verbose_name='Тариф')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
            ],
            options={
                'verbose_name': 'Заказ',
                'verbose_name_plural': 'Заказы',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='UserCourse',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('progress_percent', models.IntegerField(default=0, verbose_name='Прогресс %')),
                ('lessons_completed', models.IntegerField(default=0, verbose_name='Пройдено уроков')),
                ('total_lessons', models.IntegerField(default=0, verbose_name='Всего уроков')),
                ('started_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата начала')),
                ('completed_at', models.DateTimeField(blank=True, null=True, verbose_name='Дата завершения')),
                ('last_accessed', models.DateTimeField(auto_now=True, verbose_name='Последний доступ')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активен')),
                ('is_completed', models.BooleanField(default=False, verbose_name='Завершен')),
                ('offline_start_date', models.DateField(blank=True, null=True, verbose_name='Дата начала оффлайн')),
                ('offline_end_date', models.DateField(blank=True, null=True, verbose_name='Дата окончания оффлайн')),
                ('offline_location', models.CharField(blank=True, max_length=255, verbose_name='Место проведения')),
                ('offline_teacher', models.CharField(blank=True, max_length=100, verbose_name='Преподаватель')),
                ('offline_notes', models.TextField(blank=True, verbose_name='Заметки для студента')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_courses', to='catalog.course', verbose_name='Курс')),
                ('order', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='user_course', to='orders.order', verbose_name='Заказ')),
                ('tariff', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='user_courses', to='catalog.tariff', verbose_name='Тариф')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_courses', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
            ],
            options={
                'verbose_name': 'Курс пользователя',
                'verbose_name_plural': 'Курсы пользователей',
                'unique_together': {('user', 'course')},
            },
        ),
        
        migrations.CreateModel(
            name='UserLesson',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_completed', models.BooleanField(default=False, verbose_name='Пройдено')),
                ('completed_at', models.DateTimeField(blank=True, null=True, verbose_name='Дата прохождения')),
                ('watch_time', models.IntegerField(default=0, verbose_name='Просмотрено минут')),
                ('lesson', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to='catalog.lesson', verbose_name='Урок')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
                ('user_course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to='orders.usercourse', verbose_name='Курс пользователя')),
            ],
            options={
                'verbose_name': 'Прогресс урока',
                'verbose_name_plural': 'Прогресс уроков',
                'unique_together': {('user', 'lesson')},
            },
        ),
    ]
