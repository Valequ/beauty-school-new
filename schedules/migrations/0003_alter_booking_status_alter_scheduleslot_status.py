
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('schedules', '0002_alter_booking_status_alter_scheduleslot_status'),
    ]

    operations = [
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('confirmed', 'Подтверждено'), ('cancelled', 'Отменено учеником'), ('completed', 'Проведено'), ('rejected', 'Отменено администратором')], default='confirmed', max_length=20, verbose_name='Статус'),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='status',
            field=models.CharField(choices=[('available', 'Доступно для записи'), ('booked', 'Забронировано'), ('expired', 'Истекло'), ('cancelled', 'Отменено')], default='available', max_length=20, verbose_name='Статус'),
        ),
    ]
