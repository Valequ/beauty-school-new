
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0015_remove_course_promo_image_remove_course_view_count'),
    ]

    operations = [
        migrations.AddField(
            model_name='course',
            name='total_classes',
            field=models.PositiveIntegerField(blank=True, default=0, help_text='Для офлайн‑курсов — общее количество занятий', null=True, verbose_name='Общее количество занятий'),
        ),
    ]
