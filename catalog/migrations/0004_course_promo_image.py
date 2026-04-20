
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0003_remove_course_promo_image_course_view_count_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='course',
            name='promo_image',
            field=models.ImageField(blank=True, help_text='Дополнительное промо изображение (не обязательно)', null=True, upload_to='courses/promo/%Y/%m/', verbose_name='Промо изображение'),
        ),
    ]
