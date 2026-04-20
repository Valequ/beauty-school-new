
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0006_customuser_bio_customuser_city_customuser_telegram'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='customuser',
            name='telegram',
        ),
        migrations.AddField(
            model_name='customuser',
            name='vk_url',
            field=models.URLField(blank=True, help_text='Укажите ссылку на вашу страницу ВКонтакте (например, https://vk.com/id12345)', verbose_name='Ссылка на ВКонтакте'),
        ),
    ]
