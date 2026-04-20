
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0013_remove_usercourse_order_and_more'),
    ]

    operations = [
        migrations.CreateModel(
            name='Schedule',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('start_date', models.DateField(verbose_name='Дата начала')),
                ('end_date', models.DateField(blank=True, null=True, verbose_name='Дата окончания')),
                ('places_available', models.IntegerField(default=0, verbose_name='Свободных мест')),
                ('places_total', models.IntegerField(default=0, verbose_name='Всего мест')),
                ('location', models.CharField(blank=True, max_length=255, verbose_name='Место проведения')),
                ('teacher', models.CharField(blank=True, max_length=100, verbose_name='Преподаватель')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активно')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='schedules', to='catalog.course', verbose_name='Курс')),
            ],
            options={
                'verbose_name': 'Расписание',
                'verbose_name_plural': 'Расписания',
                'ordering': ['start_date'],
            },
        ),
    ]
