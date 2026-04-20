
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0014_schedule'),
        ('orders', '0005_remove_usercourse_group_number_and_more'),
    ]

    operations = [
        migrations.RemoveField(
            model_name='order',
            name='access_granted',
        ),
        migrations.RemoveField(
            model_name='order',
            name='access_granted_at',
        ),
        migrations.RemoveField(
            model_name='order',
            name='format_type',
        ),
        migrations.RemoveField(
            model_name='order',
            name='payment_method',
        ),
        migrations.RemoveField(
            model_name='usercourse',
            name='schedule',
        ),
        migrations.RemoveField(
            model_name='userlesson',
            name='started_studying_at',
        ),
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('pending', 'Ожидает оплаты'), ('paid', 'Оплачен'), ('cancelled', 'Отменен')], default='pending', max_length=20),
        ),
        migrations.AlterField(
            model_name='userlesson',
            name='lesson',
            field=models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='user_lessons', to='catalog.lesson'),
        ),
    ]
