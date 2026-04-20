
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0016_course_total_classes'),
        ('orders', '0019_alter_order_amount_alter_order_course_and_more'),
        ('schedules', '0003_alter_booking_status_alter_scheduleslot_status'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='booking',
            name='booking_date',
            field=models.DateTimeField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name='booking',
            name='slot',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='schedules.scheduleslot'),
        ),
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('confirmed', 'Подтверждено'), ('cancelled', 'Отменено учеником'), ('completed', 'Проведено'), ('rejected', 'Отменено администратором')], default='confirmed', max_length=20),
        ),
        migrations.AlterField(
            model_name='booking',
            name='updated_at',
            field=models.DateTimeField(auto_now=True),
        ),
        migrations.AlterField(
            model_name='booking',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='booking',
            name='user_course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='bookings', to='orders.usercourse'),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='schedule_slots', to='catalog.course'),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='current_students',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='date',
            field=models.DateField(),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='end_time',
            field=models.TimeField(),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='location',
            field=models.CharField(default='г. Ульяновск, ул. Северный Венец, д. 32', max_length=255),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='max_students',
            field=models.PositiveIntegerField(default=10),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='start_time',
            field=models.TimeField(),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='status',
            field=models.CharField(choices=[('available', 'Доступно для записи'), ('booked', 'Забронировано'), ('expired', 'Истекло'), ('cancelled', 'Отменено')], default='available', max_length=20),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='teacher',
            field=models.CharField(max_length=100),
        ),
    ]
