
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
    ]

    operations = [
        migrations.CreateModel(
            name='ConsultationRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('full_name', models.CharField(max_length=255, verbose_name='Имя и фамилия')),
                ('phone', models.CharField(max_length=20, verbose_name='Телефон')),
                ('contact_method', models.CharField(choices=[('call', 'Позвонить'), ('whatsapp', 'WhatsApp')], default='call', max_length=20, verbose_name='Способ связи')),
                ('consent', models.BooleanField(default=True, verbose_name='Согласие на обработку')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Дата заявки')),
                ('is_processed', models.BooleanField(default=False, verbose_name='Обработано')),
            ],
            options={
                'verbose_name': 'Заявка на консультацию',
                'verbose_name_plural': 'Заявки на консультации',
                'ordering': ['-created_at'],
            },
        ),
    ]
