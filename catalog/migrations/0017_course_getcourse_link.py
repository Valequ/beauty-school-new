
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0016_course_total_classes'),
    ]

    operations = [
        migrations.AddField(
            model_name='course',
            name='getcourse_link',
            field=models.URLField(blank=True, help_text='Куда отправлять ученика после покупки онлайн-курса. Пока можно положить любую ссылку-заглушку — например, https://example.getcourse.ru/course-slug.', verbose_name='Ссылка на GetCourse'),
        ),
    ]
