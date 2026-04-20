
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0009_remove_course_program_course_view_count'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='programblock',
            name='course',
        ),
        migrations.AlterModelOptions(
            name='coursecategory',
            options={'ordering': ['order', 'name'], 'verbose_name': 'Категория курса', 'verbose_name_plural': 'Категории курсов'},
        ),
        migrations.AddField(
            model_name='course',
            name='program',
            field=models.TextField(blank=True, help_text='Введите программу по блокам. Формат:\nНазвание блока\n• Пункт 1\n• Пункт 2\n\nНазвание блока 2\n• Пункт 1\n• Пункт 2', verbose_name='Программа обучения'),
        ),
        migrations.DeleteModel(
            name='Lesson',
        ),
        migrations.DeleteModel(
            name='ProgramBlock',
        ),
    ]
