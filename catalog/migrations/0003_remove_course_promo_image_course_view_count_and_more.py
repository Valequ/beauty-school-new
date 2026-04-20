
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0002_alter_coursecategory_options_coursecategory_order_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='course',
            name='promo_image',
        ),
        migrations.AddField(
            model_name='course',
            name='view_count',
            field=models.IntegerField(default=0, verbose_name='Просмотры'),
        ),
        migrations.AlterField(
            model_name='course',
            name='main_image',
            field=models.ImageField(help_text='Загрузите изображение с компьютера. Рекомендуемый размер: 600x400px', upload_to='courses/main/%Y/%m/', verbose_name='Основное изображение'),
        ),
    ]
