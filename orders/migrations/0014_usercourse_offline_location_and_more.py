
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0013_usercourse_completed_lessons_count'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='offline_location',
            field=models.CharField(blank=True, help_text='Адрес для офлайн-занятий', max_length=255, null=True, verbose_name='Адрес проведения'),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='offline_teacher',
            field=models.CharField(blank=True, help_text='Преподаватель для офлайн-курса', max_length=100, null=True, verbose_name='Преподаватель'),
        ),
    ]
