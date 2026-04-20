
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('catalog', '0015_remove_course_promo_image_remove_course_view_count'),
        ('orders', '0015_usercourse_offline_end_time_usercourse_offline_notes_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='ScheduleSlot',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('date', models.DateField(verbose_name='Дата занятия')),
                ('start_time', models.TimeField(verbose_name='Время начала')),
                ('end_time', models.TimeField(verbose_name='Время окончания')),
                ('location', models.CharField(default='г. Ульяновск, ул. Северный Венец, д. 32', max_length=255, verbose_name='Место проведения')),
                ('teacher', models.CharField(max_length=100, verbose_name='Преподаватель')),
                ('max_students', models.PositiveIntegerField(default=10, verbose_name='Максимум студентов')),
                ('current_students', models.PositiveIntegerField(default=0, verbose_name='Записано студентов')),
                ('status', models.CharField(choices=[('available', 'Доступно для записи'), ('booked', 'Забронировано'), ('expired', 'Истекло'), ('cancelled', 'Отменено')], default='available', max_length=20, verbose_name='Статус')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='schedule_slots', to='catalog.course', verbose_name='Курс')),
            ],
            options={
                'verbose_name': 'Слот расписания',
                'verbose_name_plural': 'Расписание занятий',
                'ordering': ['date', 'start_time'],
                'unique_together': {('course', 'date', 'start_time')},
            },
        ),
        migrations.CreateModel(
            name='Booking',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(choices=[('confirmed', 'Подтверждено'), ('cancelled', 'Отменено учеником'), ('completed', 'Проведено'), ('rejected', 'Отменено администратором')], default='confirmed', max_length=20, verbose_name='Статус')),
                ('booking_date', models.DateTimeField(auto_now_add=True, verbose_name='Дата записи')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Дата обновления')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to=settings.AUTH_USER_MODEL, verbose_name='Ученик')),
                ('user_course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='orders.usercourse', verbose_name='Курс ученика')),
                ('slot', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='schedules.scheduleslot', verbose_name='Слот')),
            ],
            options={
                'verbose_name': 'Запись',
                'verbose_name_plural': 'Записи',
                'ordering': ['-booking_date'],
                'unique_together': {('user_course', 'slot')},
            },
        ),
    ]
