
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0010_usercourse_tariff_usercourse_total_lessons'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='is_completed',
            field=models.BooleanField(default=False, help_text='Отметка о завершении всего курса', verbose_name='Завершён'),
        ),
    ]
