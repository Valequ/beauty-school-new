
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0014_usercourse_offline_location_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='offline_end_time',
            field=models.TimeField(blank=True, help_text='Время окончания для офлайн-курса', null=True, verbose_name='Время окончания занятия'),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='offline_notes',
            field=models.TextField(blank=True, help_text='Дополнительная информация для пользователя', null=True, verbose_name='Примечания'),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='offline_start_time',
            field=models.TimeField(blank=True, help_text='Время начала для офлайн-курса', null=True, verbose_name='Время начала занятия'),
        ),
    ]
