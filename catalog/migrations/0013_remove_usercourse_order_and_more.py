
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0012_lesson_order_usercourse_userlesson'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='usercourse',
            name='order',
        ),
        migrations.AlterUniqueTogether(
            name='usercourse',
            unique_together=None,
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='course',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='tariff',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='user',
        ),
        migrations.RemoveField(
            model_name='userlesson',
            name='user_course',
        ),
        migrations.AlterUniqueTogether(
            name='userlesson',
            unique_together=None,
        ),
        migrations.RemoveField(
            model_name='userlesson',
            name='lesson',
        ),
        migrations.RemoveField(
            model_name='userlesson',
            name='user',
        ),
        migrations.AlterModelOptions(
            name='lesson',
            options={'ordering': ['course', 'order'], 'verbose_name': 'Урок', 'verbose_name_plural': 'Уроки'},
        ),
        migrations.AlterField(
            model_name='lesson',
            name='content',
            field=models.TextField(blank=True, verbose_name='Содержание урока'),
        ),
        migrations.AlterField(
            model_name='lesson',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='lessons', to='catalog.course', verbose_name='Курс'),
        ),
        migrations.DeleteModel(
            name='Order',
        ),
        migrations.DeleteModel(
            name='UserCourse',
        ),
        migrations.DeleteModel(
            name='UserLesson',
        ),
    ]
