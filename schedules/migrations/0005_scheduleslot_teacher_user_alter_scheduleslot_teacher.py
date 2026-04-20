
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('schedules', '0004_alter_booking_booking_date_alter_booking_slot_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='scheduleslot',
            name='teacher_user',
            field=models.ForeignKey(blank=True, limit_choices_to={'role': 'teacher'}, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='taught_slots', to=settings.AUTH_USER_MODEL, verbose_name='Преподаватель (аккаунт)'),
        ),
        migrations.AlterField(
            model_name='scheduleslot',
            name='teacher',
            field=models.CharField(blank=True, max_length=100),
        ),
    ]
