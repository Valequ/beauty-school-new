
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0004_course_promo_image'),
    ]

    operations = [
        migrations.AddField(
            model_name='course',
            name='home_page_order',
            field=models.IntegerField(default=0, help_text='Чем меньше число, тем выше курс будет на главной (0 - самый верхний)', verbose_name='Порядок на главной'),
        ),
        migrations.AddField(
            model_name='course',
            name='show_on_homepage',
            field=models.BooleanField(default=False, help_text='Отметьте, чтобы показать этот курс в блоке "Популярные направления" на главной странице', verbose_name='Показывать на главной'),
        ),
    ]
