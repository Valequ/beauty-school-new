
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0007_remove_customuser_telegram_customuser_vk_url'),
    ]

    operations = [
        migrations.AlterField(
            model_name='customuser',
            name='role',
            field=models.CharField(choices=[('guest', 'Гость'), ('client', 'Клиент'), ('teacher', 'Преподаватель'), ('admin', 'Администратор')], default='guest', max_length=20, verbose_name='Роль'),
        ),
    ]
