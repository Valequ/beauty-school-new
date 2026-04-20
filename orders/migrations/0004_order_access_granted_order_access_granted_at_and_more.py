
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
        ('orders', '0003_order_format_type'),
    ]

    operations = [
        migrations.AddField(
            model_name='order',
            name='access_granted',
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name='order',
            name='access_granted_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='group_number',
            field=models.CharField(blank=True, help_text='Номер учебной группы', max_length=50, null=True),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='offline_location',
            field=models.CharField(blank=True, help_text='Адрес проведения офлайн‑курса', max_length=255, null=True),
        ),
        migrations.AddField(
            model_name='usercourse',
            name='offline_start_date',
            field=models.DateField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='userlesson',
            name='started_studying_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='order',
            name='format_type',
            field=models.CharField(choices=[('offline', 'оффлайн'), ('online', 'онлайн')], max_length=20),
        ),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачен'), ('cancelled', 'Отменён')], default='pending', max_length=20),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='lesson',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons_progress', to='catalog.lesson'),
        ),
    ]
