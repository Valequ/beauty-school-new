
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
        ('orders', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveField(
            model_name='offlineschedule',
            name='course',
        ),
        migrations.AlterModelOptions(
            name='order',
            options={'ordering': ['-created_at']},
        ),
        migrations.AlterModelOptions(
            name='usercourse',
            options={},
        ),
        migrations.AlterModelOptions(
            name='userlesson',
            options={},
        ),
        migrations.RemoveField(
            model_name='order',
            name='format_type',
        ),
        migrations.RemoveField(
            model_name='order',
            name='payment_id',
        ),
        migrations.RemoveField(
            model_name='order',
            name='start_date',
        ),
        migrations.RemoveField(
            model_name='order',
            name='updated_at',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='is_active',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='is_completed',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='last_accessed',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='lessons_completed',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_end_date',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_location',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_notes',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_start_date',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='offline_teacher',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='progress_percent',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='tariff',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='total_lessons',
        ),
        migrations.RemoveField(
            model_name='userlesson',
            name='watch_time',
        ),
        migrations.AlterField(
            model_name='order',
            name='amount',
            field=models.DecimalField(decimal_places=2, max_digits=10),
        ),
        migrations.AlterField(
            model_name='order',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='catalog.course'),
        ),
        migrations.AlterField(
            model_name='order',
            name='created_at',
            field=models.DateTimeField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name='order',
            name='order_number',
            field=models.CharField(blank=True, max_length=20, unique=True),
        ),
        migrations.AlterField(
            model_name='order',
            name='paid_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='order',
            name='payment_method',
            field=models.CharField(choices=[('bank', 'Банковская карта'), ('sbp', 'СБП'), ('installment', 'Рассрочка')], max_length=30),
        ),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачен'), ('cancelled', 'Отменен')], default='pending', max_length=20),
        ),
        migrations.AlterField(
            model_name='order',
            name='tariff',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='catalog.tariff'),
        ),
        migrations.AlterField(
            model_name='order',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='usercourse',
            name='completed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='usercourse',
            name='course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='catalog.course'),
        ),
        migrations.AlterField(
            model_name='usercourse',
            name='order',
            field=models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='user_course', to='orders.order'),
        ),
        migrations.AlterField(
            model_name='usercourse',
            name='started_at',
            field=models.DateTimeField(auto_now_add=True),
        ),
        migrations.AlterField(
            model_name='usercourse',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_courses', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='completed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='is_completed',
            field=models.BooleanField(default=False),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='lesson',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to='catalog.lesson'),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='user',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to=settings.AUTH_USER_MODEL),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='user_course',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to='orders.usercourse'),
        ),

        migrations.DeleteModel(
            name='OfflineSchedule',
        ),
    ]
