
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0012_alter_order_options_alter_usercourse_options_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='usercourse',
            name='completed_lessons_count',
            field=models.PositiveIntegerField(default=0, verbose_name='Пройдено уроков'),
        ),
    ]
