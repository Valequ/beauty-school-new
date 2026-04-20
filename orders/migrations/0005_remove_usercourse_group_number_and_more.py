
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
        ('orders', '0004_order_access_granted_order_access_granted_at_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='usercourse',
            name='group_number',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_location',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_start_date',
        ),
        migrations.AddField(
            model_name='usercourse',
            name='schedule',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='enrollments', to='catalog.schedule', verbose_name='Расписание'),
        ),
    ]
