
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_alter_consultationrequest_contact_method'),
    ]

    operations = [
        migrations.AlterField(
            model_name='consultationrequest',
            name='contact_method',
            field=models.CharField(choices=[('call', 'Позвонить'), ('vk', 'ВКонтакте'), ('max', 'MAX'), ('email', 'Email')], default='call', max_length=20, verbose_name='Способ связи'),
        ),
    ]
