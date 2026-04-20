
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0015_usercourse_offline_end_time_usercourse_offline_notes_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='completed_classes',
            field=models.PositiveIntegerField(default=0, verbose_name='Пройдено занятий'),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='total_classes',
            field=models.PositiveIntegerField(default=0, verbose_name='Всего занятий'),
        ),
    ]
