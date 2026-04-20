
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('schedules', '0001_initial'),
    ]

    operations = [
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('confirmed', 'Подтверждено'), ('completed', 'Проведено'), ('cancelled', 'Отменено')], default='confirmed', max_length=20, verbose_name='Статус'),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='status',
            field=models.CharField(choices=[('available', 'Доступно'), ('booked', 'Забронировано'), ('expired', 'Истекло'), ('cancelled', 'Отменено')], default='available', max_length=20, verbose_name='Статус'),
        ),
    ]
