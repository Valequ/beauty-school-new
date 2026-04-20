
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='consultationrequest',
            name='contact_method',
            field=models.CharField(choices=[('call', 'Позвонить'), ('telegram', 'Telegram'), ('email', 'Email')], default='call', max_length=20, verbose_name='Способ связи'),
        ),
    ]
