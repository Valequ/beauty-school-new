
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0005_course_home_page_order_course_show_on_homepage'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='programblock',
            name='course',
        ),
        migrations.AddField(
            model_name='course',
            name='program',
            field=models.TextField(blank=True, help_text='Каждый пункт с новой строки. Пример:\n1. Анатомия кожи\n2. Техника массажа\n3. Практика на моделях', verbose_name='Программа обучения'),
        ),
        migrations.DeleteModel(
            name='Lesson',
        ),
        migrations.DeleteModel(
            name='ProgramBlock',
        ),
    ]
