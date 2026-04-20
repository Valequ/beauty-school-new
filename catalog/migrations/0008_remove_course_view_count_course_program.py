
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0007_remove_course_program_programblock_lesson'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='course',
            name='view_count',
        ),
        migrations.AddField(
            model_name='course',
            name='program',
            field=models.TextField(blank=True, help_text='Введите программу обучения. Каждый пункт с новой строки. Пример:\n1. Введение в анатомию\n2. Техника безопасности\n3. Практические занятия', verbose_name='Программа обучения'),
        ),
    ]
